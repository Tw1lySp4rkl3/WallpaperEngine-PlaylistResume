"""Build the native Windows installer with all patch recipes embedded."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,shutil
import argparse,re
import pefile
from patch_catalog import PATCHES, UI_LANGUAGES, load_catalog
from engine_probe import observation, header
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('WE_INSTALLER_BUILD',ROOT/'build'));OUT.mkdir(parents=True,exist_ok=True)
zig_input=os.environ.get('PIRS_ZIG') or shutil.which('zig')
if not zig_input:raise SystemExit('Zig 0.17.0 bereitstellen und PIRS_ZIG auf die Zig-Datei setzen.')
ZIG=Path(zig_input).resolve()
HEADERS=ZIG.parent/'lib/libc/include/any-windows-any'
def main(preview=None):
    catalog=load_catalog(preview or PATCHES)['current']
    version=catalog['version']
    target=catalog['engine_version']
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+',target):
        raise ValueError('Invalid engine version')
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:-test(?:\.[0-9]+)?)?',version):
        raise ValueError('Invalid build version')
    if bool(preview)!=('-test' in version):
        raise ValueError('Preview and release catalogues must be kept separate')
    if (ROOT/'installer/observed.h').read_text(encoding='utf-8')!=header(observation()):
        raise ValueError('Refresh the diagnostic header with engine_probe.py --header')
    major,minor,patch=map(int,version.split('-')[0].split('.'))
    numeric=f'{major}.{minor}.{patch}.0'
    resources=OUT/'resources'
    resources.mkdir(exist_ok=True)
    for name in ('installer.rc','installer.manifest'):
        data=(ROOT/'installer'/name).read_text(encoding='utf-8')
        data=data.replace('1.0.1.0',numeric).replace('1,0,1,0',numeric.replace('.',','))
        data=data.replace('v1.0.1<','v'+version+'<').replace('"1.0.1"','"'+version+'"')
        if preview:data=data.replace('FILEFLAGS 0x0L','FILEFLAGS 0x2L')
        (resources/name).write_text(data,encoding='utf-8')
    payload=OUT/'test-payloads.c' if preview else ROOT/'installer/payloads.c'
    subprocess.run([sys.executable,str(ROOT/'tools/generate_installer_payloads.py'),
                    '--catalog',str(preview or PATCHES),'--output',str(payload)],check=True)
    obj=(OUT/'installer-resources.o').resolve()
    subprocess.run([str(ZIG),'rc','/:no-preprocess','/:target','X86','/:output-format','coff','/fo',str(obj),'installer.rc'],cwd=resources,check=True)
    dest=OUT/'PlaylistResumeSetup-test.exe' if preview else ROOT.parent/'PlaylistResumeSetup.exe'
    sources=['installer_gui.c','installer_language.c','installer_windows.c','installer_core.c','sha256.c']
    args=[str(ZIG),'cc','-target','x86-windows-gnu','-isystem',str(HEADERS),'-O2','-ffreestanding','-fno-builtin',
          '-fno-stack-protector','-mstackrealign','-nostdlib','-Wl,--entry,WinMainCRTStartup','-Wl,--subsystem,windows',
          '-I',str(ROOT/'installer'),'-DPR_VERSION="'+version+'"','-DPR_ENGINE_VERSION="'+target+'"',
          '-o',str(dest),*[str(ROOT/'installer'/f) for f in sources],str(payload),str(obj),'-lkernel32','-luser32','-lgdi32','-lshell32','-lole32','-ladvapi32']
    subprocess.run(args,check=True)
    data=bytearray(dest.read_bytes());p=pefile.PE(data=data)
    import struct
    struct.pack_into('<I',data,p.FILE_HEADER.get_field_absolute_offset('TimeDateStamp'),0)
    struct.pack_into('<I',data,p.OPTIONAL_HEADER.get_field_absolute_offset('CheckSum'),0)
    # Zig/LLD adds a nondeterministic CodeView/PDB build ID although no PDB is
    # distributed. It is debug-only metadata; keep the section layout and all
    # executable bytes intact while removing the directory and its raw data.
    for section in p.sections:
        if section.Name.rstrip(b'\0')==b'.buildid':
            start=section.PointerToRawData;end=start+section.SizeOfRawData
            for item in getattr(p,'DIRECTORY_ENTRY_DEBUG',[]):
                assert start<=item.struct.get_file_offset()<end
                assert not item.struct.SizeOfData or start<=item.struct.PointerToRawData<end
            data[start:end]=b'\0'*(end-start)
    debug=p.OPTIONAL_HEADER.DATA_DIRECTORY[6]
    struct.pack_into('<II',data,debug.get_file_offset(),0,0)
    checksum=pefile.PE(data=data).generate_checksum()
    struct.pack_into('<I',data,p.OPTIONAL_HEADER.get_field_absolute_offset('CheckSum'),checksum)
    dest.write_bytes(data);p=pefile.PE(data=data)
    # The matching PDB is a compiler intermediate, not a runtime dependency.
    pdb=dest.with_suffix('.pdb')
    if pdb.exists():pdb.unlink()
    assert p.verify_checksum() and p.OPTIONAL_HEADER.Subsystem==2
    assert not p.OPTIONAL_HEADER.DATA_DIRECTORY[6].VirtualAddress
    assert not any(s.Characteristics&0x20000000 and s.Characteristics&0x80000000 for s in p.sections)
    assert p.VS_FIXEDFILEINFO[0].FileVersionMS==(major<<16 | minor) and p.VS_FIXEDFILEINFO[0].FileVersionLS==(patch<<16)
    report={'filename':dest.name,'project_version':version,'engine_version':target,'architecture':'x86 (also runs on x64 Windows)',
            'installer_languages':list(UI_LANGUAGES),'default_language':'Windows UI language, fallback English',
            'playlist_languages':list(catalog.get('ui_languages',{})),
            'size':len(data),'sha256':hashlib.sha256(data).hexdigest(),'subsystem':'Windows GUI',
            'imports':[i.dll.decode() for i in p.DIRECTORY_ENTRY_IMPORT],
            'runtime_payload':'Test build' if preview else 'Published catalogue'}
    (OUT/('INSTALLER-TEST-BUILD.json' if preview else 'INSTALLER-BUILD.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',type=Path,help='Use the separate runtime test catalogue')
    main(parser.parse_args().preview)
