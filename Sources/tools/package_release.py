"""Package the verified installer without any Wallpaper Engine files."""
from hashlib import sha256
from pathlib import Path
import json
import os
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pefile
from patch_catalog import load_catalog

ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(os.environ.get('WE_INSTALLER_BUILD', ROOT/'Sources/build'))
DOWNLOADS = ROOT/'downloads'


def checksums(files):
    return ''.join(f'{sha256(data).hexdigest()}  {name}\n' for name,data in files.items())


def main():
    current = load_catalog()['current']
    version = current['version']
    if '-' in version:
        raise ValueError('Use the published catalogue for release packages')
    name = 'PlaylistResumeSetup.exe'
    exe = (ROOT/name).read_bytes()
    report = json.loads((BUILD/'INSTALLER-BUILD.json').read_text(encoding='utf-8'))
    if (report['project_version'] != version or report['engine_version'] != current['engine_version']
        or report['sha256'] != sha256(exe).hexdigest() or report['size'] != len(exe)):
        raise ValueError('Build report does not match the installer or catalogue')
    pe = pefile.PE(data=exe)
    info = pe.VS_FIXEDFILEINFO[0]
    major, minor, patch = map(int,version.split('.'))
    if (not pe.verify_checksum() or info.FileFlags & 2 or info.FileVersionMS != (major<<16 | minor)
        or info.FileVersionLS != patch<<16):
        raise ValueError('Incorrect Windows build metadata or checksum')
    for recipe in current['files'] + list(current['ui_languages'].values()):
        if bytes.fromhex(recipe['patched_sha256']) not in exe:
            raise ValueError('Missing runtime fingerprint')
    files = {name:exe}
    for path in ('README.md','LICENSE','THIRD_PARTY_NOTICES.md'):
        files[path] = (ROOT/path).read_bytes()
    files['SHA256SUMS'] = checksums(files).encode()
    package = DOWNLOADS/f'PlaylistResume_v{version}.zip'
    with ZipFile(package,'w') as archive:
        for path,data in files.items():
            entry = ZipInfo(path,(2026,12,20,0,0,0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(package) as archive:
        if archive.testzip() or archive.namelist()!=list(files) or any(archive.read(k)!=v for k,v in files.items()):
            raise ValueError('Package verification failed')
    (ROOT/'SHA256SUMS').write_bytes(checksums({name:exe}).encode())
    sums = DOWNLOADS/'SHA256SUMS'
    older = [line for line in sums.read_text(encoding='utf-8').splitlines() if not line.endswith('  '+package.name)]
    digest = checksums({package.name:package.read_bytes()})
    sums.write_bytes((''.join(line+'\n' for line in older)+digest).encode())
    print(digest,end='')


if __name__ == '__main__':
    main()
