"""Simulate Steam updates with retained mod files and exact diagnostic fingerprints."""
from contextlib import contextmanager
import ctypes as c
from pathlib import Path
import hashlib
import json
import os
import subprocess
import tempfile
import unittest

from test_installer_core import ROOT, Disk, lib, CATALOG, ORIGINALS, load_catalog, HISTORICAL_PAYLOAD
from engine_probe import observation, header
from generate_installer_payloads import main as generate


@contextmanager
def temporary_engine(report, catalog=None, target='2.8.42'):
    # Compile a copy of the real installer against a synthetic observation.
    # This keeps SHA-256, full-file comparison and transaction logic intact.
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        (work/'observed.h').write_text(header(report))
        for filename in ['installer_core.c', 'installer_language.c']:
            (work/filename).write_bytes((ROOT/'installer'/filename).read_bytes())
        payload = HISTORICAL_PAYLOAD
        if catalog:
            payload = work/'payloads.c'
            generate(catalog, payload)
        output = work/'test.so'
        subprocess.run(['gcc', '-shared', '-fPIC', '-O2', '-Wall', '-Wextra', '-Werror',
                        '-Wno-misleading-indentation', '-I', str(ROOT/'installer'),
                        '-DPR_ENGINE_VERSION="' + target + '"', '-o', str(output),
                        str(work/'installer_core.c'), str(work/'installer_language.c'),
                        str(ROOT/'installer/sha256.c'), str(ROOT/'installer/test_allocator.c'),
                        str(payload)], check=True)
        engine = c.CDLL(str(output))
        for f in ['pr_alloc', 'pr_hash', 'pr_run', 'pr_status', 'pr_test_allocations']:
            getattr(engine, f).argtypes = getattr(lib, f).argtypes
            getattr(engine, f).restype = getattr(lib, f).restype
        engine.pr_localize.argtypes = [c.c_int, c.c_char_p, c.c_char_p, c.c_size_t]
        yield engine
        assert engine.pr_test_allocations() == 0


class EngineUpdate(unittest.TestCase):
    def test_header_matches_observation(self):
        self.assertEqual(header(observation()), (ROOT/'installer/observed.h').read_text())
        self.assertEqual(CATALOG['current']['engine_version'], '2.8.42')

    def test_observation_is_diagnostic_only(self):
        report = observation()
        files = {}
        for file in report['files']:
            data = ('synthetic-' + file['filename']).encode()
            files[file['filename']] = data
            file.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
        with temporary_engine(report) as engine:
            disk = Disk('current', engine=engine)
            disk.files.update(files)
            disk.files['bin/playlist-resume-install.json'] = CATALOG['receipt_bytes']
            before = disk.files.copy()
            state = disk.status()
            self.assertTrue(state.found)
            self.assertIn(b'2.9.0.50', state.label)
            self.assertIn(b'2.8.42', state.detail)
            for entry in [state.label, state.detail]:
                translated = c.create_string_buffer(512)
                self.assertEqual(engine.pr_localize(1, entry, translated, 512), 1)
                self.assertIn(b'Wallpaper Engine', translated.value)
                self.assertNotEqual(entry, translated.value)
            self.assertFalse(state.supported or state.can_install or state.can_restore)
            self.assertEqual(disk.run(1), 1)
            self.assertEqual(disk.run(2), 1)
            self.assertFalse(disk.events)
            self.assertEqual(disk.files, before)
            for key, data in files.items():
                disk.files[key] = b'!' + data[1:]
                state = disk.status()
                self.assertNotIn(b'2.9.0.50', state.label)
                self.assertFalse(state.supported or state.can_install or state.can_restore)
                disk.files[key] = data

    def test_versioned_backups_do_not_touch_previous_originals(self):
        with temporary_engine(observation(), target='2.8.43') as engine:
            disk = Disk(engine=engine)
            old = 'playlist-resume-backup/wallpaper32.exe'
            disk.files[old] = b'older engine backup'
            self.assertEqual(disk.run(1), 0, disk.logs)
            self.assertEqual(disk.files[old], b'older engine backup')
            for path, data in ORIGINALS.items():
                self.assertEqual(disk.files['playlist-resume-backup/2.8.43/'+path], data)
            self.assertEqual(disk.run(2), 0)
            disk.check_original(self)

    @unittest.skipUnless(os.environ.get('WE_TEST_CATALOG'), 'build the separate test catalogue first')
    def test_preview_upgrade_and_steam_replacement(self):
        catalog = Path(os.environ['WE_TEST_CATALOG'])
        preview = load_catalog(catalog)
        self.assertEqual(preview['receipt']['version'], '1.1.0-test')
        with temporary_engine(observation(), catalog) as engine:
            for steam_replaced_primary in (False, True):
                disk = Disk('current', engine=engine)
                disk.files['bin/playlist-resume-install.json'] = CATALOG['receipt_bytes']
                disk.files['bin/playlist-resume.bin'] = b'keep position'
                if steam_replaced_primary:
                    disk.files.update(ORIGINALS)
                    self.assertEqual(disk.status().version, 6)
                else:
                    self.assertEqual(disk.status().version, 10)
                self.assertEqual(disk.run(), 0, disk.logs)
                self.assertEqual(disk.status().version, 1)
                for file in preview['current']['files']:
                    self.assertEqual(hashlib.sha256(disk.files[file['filename']]).hexdigest(), file['patched_sha256'])
                self.assertEqual(disk.run(2), 0)
                disk.check_original(self)
                self.assertEqual(disk.files['bin/playlist-resume.bin'], b'keep position')

    def test_wrong_original_even_with_known_legacy_bytes(self):
        # A future recipe for another build may never accept an older patched EXE.
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            current = json.loads((ROOT/'patches/patches.json').read_text())
            current['files'][0]['original_sha256'] = '00' * 32
            (folder/'patches.json').write_text(json.dumps(current))
            (folder/'legacy.json').write_bytes((ROOT/'patches/legacy.json').read_bytes())
            with temporary_engine(observation(), folder) as engine:
                disk = Disk('1.0', engine=engine)
                self.assertFalse(disk.status().supported)
                self.assertEqual(disk.run(), 1)
                self.assertFalse(disk.events)


if __name__ == '__main__':
    unittest.main(verbosity=2)
