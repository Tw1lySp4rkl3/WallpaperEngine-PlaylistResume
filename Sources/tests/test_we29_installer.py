"""Install/restore on an in-memory Steam folder using the 2.9.50 input files."""
import hashlib
import os
from pathlib import Path
import unittest

from test_engine_update import temporary_engine, observation
from test_installer_core import Disk, CATALOG, ORIGINALS, load_catalog


class Upgrade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = Path(os.environ['WE_TEST_CATALOG'])
        cls.catalog = load_catalog(directory)
        assert cls.catalog['receipt']['engine'] == '2.9.50'
        cls.context = temporary_engine(observation(), directory, '2.9.50')
        cls.engine = cls.context.__enter__()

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
                    self.assertEqual(disk.files['playlist-resume-backup/2.9.50/'+path], data)
                self.assertEqual(disk.files['bin/playlist-resume-install.json'], self.catalog['receipt_bytes'])
                self.assertEqual(disk.run(2), 0, disk.logs)
                self.assertEqual(disk.runtime(), self.disk().runtime())
                self.assertEqual(disk.files['playlist-resume-backup/wallpaper32.exe'], b'backup of 2.8.42')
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
