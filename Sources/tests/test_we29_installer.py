"""Install/restore on an in-memory Steam folder using the 2.9 input files."""
import ctypes as c
import hashlib
import os
from pathlib import Path
import unittest

from test_engine_update import temporary_engine, observation
from test_installer_core import Disk, CATALOG, ORIGINALS, load_catalog, apply
from patch_catalog import PATCHES, UI_LANGUAGES


class Upgrade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = Path(os.environ.get('WE_TEST_CATALOG', PATCHES))
        cls.catalog = load_catalog(directory)
        cls.version = cls.catalog['receipt']['engine']
        assert cls.version in ('2.9.50', '2.9.74')
        cls.context = temporary_engine(observation(), directory, cls.version)
        cls.engine = cls.context.__enter__()
        cls.engine.pr_run_language.argtypes = [*cls.engine.pr_run.argtypes, c.c_uint]

    @classmethod
    def tearDownClass(cls):
        cls.context.__exit__(None, None, None)

    def disk(self, legacy=False, receipt=False):
        disk = Disk(engine=self.engine)
        if legacy:
            for file in CATALOG['current']['files'][3:]:
                disk.files[file['filename']] = bytes.fromhex(file['contents_hex'])
        if receipt:
            disk.files['bin/playlist-resume-install.json'] = CATALOG['receipt_bytes']
        disk.files['bin/playlist-resume.bin'] = b'keep position'
        disk.files['config.json'] = b'keep settings'
        disk.files['playlist-resume-backup/wallpaper32.exe'] = b'backup of 2.8.42'
        return disk

    def test_roundtrip(self):
        for legacy, receipt in [(False, False), (True, False), (True, True)]:
            with self.subTest(dlls=legacy, receipt=receipt):
                disk = self.disk(legacy, receipt)
                state = disk.status()
                self.assertTrue(state.can_install, (state.label, state.detail))
                self.assertEqual(disk.run(), 0, disk.logs)
                self.assertEqual(disk.status().version, 1)
                for file in self.catalog['current']['files']:
                    data = disk.files[file['filename']]
                    self.assertEqual(hashlib.sha256(data).hexdigest(), file['patched_sha256'])
                for path, data in ORIGINALS.items():
                    self.assertEqual(disk.files['playlist-resume-backup/'+self.version+'/'+path], data)
                self.assertEqual(disk.files['bin/playlist-resume-install.json'], self.catalog['receipt_bytes'])
                self.assertEqual(disk.run(2), 0, disk.logs)
                self.assertEqual(disk.runtime(), self.disk().runtime())
                self.assertEqual(disk.files['playlist-resume-backup/wallpaper32.exe'], b'backup of 2.8.42')
                disk.assert_no_temps(self)

    def retained(self):
        if self.version != '2.9.74':
            self.skipTest('2.9.74 migration test')
        disk = self.disk()
        previous = next(x for x in self.catalog['legacy'] if x['version'] == '1.1.0-test')
        for f in previous['files'][2:]:
            name = f['filename']
            disk.files[name] = apply(ORIGINALS.get(name), f)
        disk.files['bin/playlist-resume-install.json'] = previous['receipt_bytes']
        return disk

    def test_retained_ui_and_language_changes(self):
        disk = self.retained()
        receipt = 'bin/playlist-resume-install.json'
        script = 'ui/dist/scripts/scripts.js'
        self.assertEqual(hashlib.sha256(disk.files[script]).hexdigest(),
                         'f02814cbc8c8cce3ce7c995b6e94773b1fbd18e39b5c26a302f339f37830bb73')
        self.assertEqual(disk.status().version, 6)
        for index, language in enumerate(('de','en','ja','zh','pl','ru')):
            with self.subTest(language=language):
                run = self.engine.pr_run_language
                self.assertEqual(run(c.byref(disk.fs), 1, index), 0, disk.logs)
                self.assertEqual(disk.status().version, 1)
                m = self.catalog['current']['ui_languages'][language]
                self.assertEqual(disk.files[script], apply(ORIGINALS[script], m))
                self.assertEqual(disk.files[receipt], self.catalog['localized_receipts'][language])
                self.assertEqual(disk.files['bin/playlist-resume.bin'], b'keep position')
                self.assertEqual(disk.files['config.json'], b'keep settings')
                before = disk.files.copy()
                self.assertEqual(run(c.byref(disk.fs), 1, index), 0)
                self.assertEqual(disk.files, before)
        self.assertNotEqual(run(c.byref(disk.fs), 1, 6), 0)
        self.assertEqual(disk.files, before)
        disk.files[receipt] = self.catalog['receipt_bytes']
        self.assertEqual(disk.status().version, 6)
        self.assertEqual(disk.run(2), 0, disk.logs)
        self.assertEqual(disk.runtime(), self.disk().runtime())
        disk.assert_no_temps(self)

    def test_retained_ui_without_receipt_or_dlls(self):
        disk = self.retained()
        for path in ('PlaylistResume32.dll','PlaylistResume64.dll','bin/playlist-resume-install.json'):
            del disk.files[path]
        self.assertEqual(disk.run(), 0, disk.logs)
        self.assertEqual(disk.status().version, 1)
        self.assertEqual(disk.run(2), 0, disk.logs)
        self.assertEqual(disk.runtime(), self.disk().runtime())

    def test_interrupted_repair(self):
        disk = self.retained()
        before = disk.runtime()
        disk.fail_rename = 4
        self.assertNotEqual(disk.run(), 0)
        self.assertTrue(disk.failed)
        self.assertEqual(disk.runtime(), before)
        disk.assert_no_temps(self)

    def test_test2_to_stable_in_all_languages(self):
        if self.catalog['current']['version'] != '1.1.0':
            self.skipTest('release migration test')
        receipt = 'bin/playlist-resume-install.json'
        variants = [r for r in self.catalog['legacy'] if r['version']=='1.1.0-test.2']
        self.assertEqual(len(variants), len(UI_LANGUAGES))
        for index, language in enumerate(UI_LANGUAGES):
            with self.subTest(language=language):
                preview = next(r for r in variants if r['language']==language)
                disk = self.disk()
                for m in preview['files']:
                    disk.files[m['filename']] = apply(ORIGINALS.get(m['filename']),m)
                disk.files[receipt] = preview['receipt_bytes']
                before = disk.runtime()
                self.assertEqual(disk.status().version,12)
                self.assertEqual(self.engine.pr_run_language(c.byref(disk.fs),1,index),0,disk.logs)
                self.assertEqual(disk.status().version,1)
                self.assertEqual(disk.files[receipt],self.catalog['localized_receipts'][language])
                self.assertEqual(disk.runtime(),{**before,receipt:disk.files[receipt]})
                self.assertEqual([p for op,p in disk.events if op=='replace'],[receipt])
                self.assertEqual(disk.run(2),0,disk.logs)
                self.assertEqual(disk.runtime(),self.disk().runtime())
                disk.assert_no_temps(self)

    def test_refuse_mixed_files(self):
        for path in [*ORIGINALS, 'PlaylistResume32.dll', 'bin/playlist-resume-install.json']:
            disk = self.disk(True, True)
            disk.files[path] = bytes([disk.files[path][0] ^ 1]) + disk.files[path][1:]
            before = disk.files.copy()
            state = disk.status()
            self.assertFalse(state.can_install or state.can_restore)
            if path.endswith('scripts.js'):
                self.assertIn(b'scripts.js', state.label)
            self.assertEqual(disk.run(), 1)
            self.assertEqual(disk.run(2), 1)
            self.assertFalse(disk.events)
            self.assertEqual(disk.files, before)

    def test_rollback(self):
        disk = self.disk(True, True)
        disk.fail_rename = 3
        before = disk.runtime()
        self.assertNotEqual(disk.run(), 0)
        self.assertTrue(disk.failed)
        self.assertEqual(disk.runtime(), before)
        disk.assert_no_temps(self)


if __name__ == '__main__':
    unittest.main(verbosity=2)
