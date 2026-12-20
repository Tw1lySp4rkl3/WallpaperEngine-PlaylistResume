"""Generate an isolated test catalogue from a complete, pinned runtime."""
from copy import deepcopy
import json
import build_r04
import build_we29
from patch_catalog import PATCHES, ARCHIVE_28, load_catalog

TEST_VERSION = '1.1.0-test'
NAMES = ['wallpaper32.patch.json', 'wallpaper64.patch.json', 'scripts.patch.json',
         'PlaylistResume32.patch.json', 'PlaylistResume64.patch.json']


def main():
    out = build_r04.OUT
    if out.resolve() == PATCHES.resolve() or PATCHES.resolve() in out.resolve().parents:
        raise ValueError('Keep development outputs separate from release data')
    catalog = load_catalog(ARCHIVE_28)
    current = catalog['current']
    legacy = json.loads((ARCHIVE_28 / 'legacy.json').read_text(encoding='utf-8'))
    # Existing aliases continue to refer to the exact published runtime.
    legacy['releases'].append(dict(version=current['version'], compatibility_id=10,
                                   preview=False, files=deepcopy(current['files']),
                                   receipt=catalog['receipt']))
    base = build_r04.previous
    actual = {name:base.sha((base.INPUT / name).read_bytes()) for name in build_we29.PINS}
    version = TEST_VERSION
    if actual == build_we29.Builder74.pins:
        version = '1.1.0-test.2'
        current['engine_version'] = build_we29.Builder74.engine
        legacy['releases'].append(json.loads((PATCHES/'preview-2.9.50.json').read_text(encoding='utf-8')))
        current['ui_languages'] = build_we29.main(build_we29.Builder74)
        for recipe in current['ui_languages'].values():
            recipe['revision'] = version
    elif actual == build_we29.PINS:
        current['engine_version'] = build_we29.ENGINE
        build_we29.main()
    elif actual == base.PINNED_SHA:
        build_r04.main()
    else:
        raise ValueError('Expected a complete set of pinned originals. SHA-256: ' + str(actual))
    current['version'] = version
    current['files'] = []
    for name in NAMES:
        path = out / name
        recipe = json.loads(path.read_text(encoding='utf-8'))
        recipe['revision'] = version
        current['files'].append(recipe)
        path.write_text(json.dumps(recipe, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for name, data in [('patches.json', current), ('legacy.json', legacy)]:
        (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    load_catalog(out)


if __name__ == '__main__':
    main()
