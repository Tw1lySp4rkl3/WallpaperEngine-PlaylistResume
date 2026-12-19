"""Reproduce the Steam-replaced files and retained 1.0.1 DLLs in the built GUI."""
from pathlib import Path
from test_installer_gui import Gui, INPUT, CURRENT, load_catalog


def main():
    assert CURRENT['engine_version'] == '2.9.50'
    steam = r'C:\Program Files (x86)\Steam'
    root = r'G:\steam\steamapps\common\wallpaper_engine'
    files = {steam+r'\steamapps\libraryfolders.vdf': b'"libraryfolders" { "1" { "path" "G:\\\\steam" } }'}
    for file in CURRENT['files'][:3]:
        files[root+'\\'+file['filename'].replace('/', '\\')] = (INPUT/Path(file['filename']).name).read_bytes()
    old = load_catalog()
    for file in old['current']['files'][3:]:
        files[root+'\\'+file['filename']] = bytes.fromhex(file['contents_hex'])
    files[root+r'\bin\playlist-resume-install.json'] = old['receipt_bytes']
    gui = Gui(files)
    gui.run()
    gui.validate_layout()
    assert gui.exit == 0 and gui.by_id(100)['text'] == root
    assert gui.by_id(103)['enabled']
    assert any('Reparatur möglich' in x['text'] for x in gui.controls.values())
    print('Retained 1.0.1 files + pinned 2.9.50 originals: Install enabled', flush=True)
    js = root+r'\ui\dist\scripts\scripts.js'
    files[js] = files[js][:-307]
    gui = Gui(files)
    gui.run()
    assert gui.exit == 0 and not gui.by_id(103)['enabled'] and not gui.by_id(104)['enabled']
    assert any('Abweichende scripts.js' in x['text'] for x in gui.controls.values())
    print('Different UI (simulated size change): both actions disabled', flush=True)


if __name__ == '__main__':
    main()
