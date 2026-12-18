"""Generate an isolated test catalogue from the pinned 2.8.42 runtime."""
from copy import deepcopy
import json
import build_r04
from patch_catalog import PATCHES, load_catalog

TEST_VERSION = '1.1.0-test'
NAMES = ['wallpaper32.patch.json', 'wallpaper64.patch.json', 'scripts.patch.json',
         'PlaylistResume32.patch.json', 'PlaylistResume64.patch.json']


def main():
    out = build_r04.OUT
    if out.resolve() == PATCHES.resolve():
        raise ValueError('Keep development outputs separate from release data')
    catalog = load_catalog()
    current = catalog['current']
    legacy = json.loads((PATCHES / 'legacy.json').read_text(encoding='utf-8'))
    # Existing aliases continue to refer to the exact published runtime.
    legacy['releases'].append(dict(version=current['version'], compatibility_id=10,
                                   preview=False, files=deepcopy(current['files']),
                                   receipt=catalog['receipt']))
    build_r04.main()
    current['version'] = TEST_VERSION
    current['files'] = []
    for name in NAMES:
        path = out / name
        recipe = json.loads(path.read_text(encoding='utf-8'))
        recipe['revision'] = TEST_VERSION
        current['files'].append(recipe)
        path.write_text(json.dumps(recipe, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for name, data in [('patches.json', current), ('legacy.json', legacy)]:
        (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    load_catalog(out)


if __name__ == '__main__':
    main()
