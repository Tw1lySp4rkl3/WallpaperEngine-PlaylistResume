"""Reproduce the Steam-replaced files and retained mod files in the built GUI."""
from pathlib import Path
import hashlib
from test_installer_gui import Gui, INPUT, CURRENT, PREVIEW, load_catalog
from patch_catalog import ARCHIVE_28, PATCHES


def main():
    target = CURRENT['engine_version']
    assert target in ('2.9.50','2.9.74')
    steam = r'C:\Program Files (x86)\Steam'
    root = r'G:\steam\steamapps\common\wallpaper_engine'
    files = {steam+r'\steamapps\libraryfolders.vdf': b'"libraryfolders" { "1" { "path" "G:\\\\steam" } }'}
    for file in CURRENT['files'][:3]:
        files[root+'\\'+file['filename'].replace('/', '\\')] = (INPUT/Path(file['filename']).name).read_bytes()
    if target=='2.9.74':
        old = next(r for r in load_catalog(PREVIEW or PATCHES)['legacy'] if r['version']=='1.1.0-test')
        ui = old['files'][2]
        js = root+r'\ui\dist\scripts\scripts.js'
        for change in ui['replacements']:
            files[js] = files[js].replace(change['before'].encode(),change['after'].encode(),1)
        assert hashlib.sha256(files[js]).hexdigest()==ui['patched_sha256']
        dlls = old['files'][3:]
    else:
        old = load_catalog(ARCHIVE_28)
        dlls = old['current']['files'][3:]
    for file in dlls:
        files[root+'\\'+file['filename']] = bytes.fromhex(file['contents_hex'])
    files[root+r'\bin\playlist-resume-install.json'] = old['receipt_bytes']
    gui = Gui(files)
    gui.run()
    gui.validate_layout()
    assert gui.exit == 0 and gui.by_id(100)['text'] == root
    assert gui.by_id(103)['enabled']
    assert any('Reparatur möglich' in x['text'] for x in gui.controls.values())
    print('Retained mod files + pinned',target,'EXEs: Install enabled', flush=True)
    js = root+r'\ui\dist\scripts\scripts.js'
    files[js] = files[js][:-307]
    gui = Gui(files)
    gui.run()
    assert gui.exit == 0 and not gui.by_id(103)['enabled'] and not gui.by_id(104)['enabled']
    assert any('Abweichende scripts.js' in x['text'] for x in gui.controls.values())
    print('Different UI (simulated size change): both actions disabled', flush=True)


if __name__ == '__main__':
    main()
