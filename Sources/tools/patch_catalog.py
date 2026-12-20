"""Read the current patch bundle and the single historical-release catalogue.

No originals are included. An alias can refer to the current version or to an
archived release, so it remains valid when that current version becomes legacy.
"""
from pathlib import Path
import hashlib,json,re

# Keep this order in sync with PrLanguage in installer_language.h.
UI_LANGUAGES=('de','en','ja','zh','pl','ru')
PATCHES=Path(__file__).resolve().parents[1]/'patches'
ARCHIVE_28=PATCHES/'2.8.42'
FILENAMES=('wallpaper32.exe','wallpaper64.exe','ui/dist/scripts/scripts.js',
           'PlaylistResume32.dll','PlaylistResume64.dll')

def receipt_bytes(value):
    fields=('project','version','engine','payload')
    if set(value)!=set(fields):raise ValueError('Unexpected installation receipt fields')
    return json.dumps({key:value[key] for key in fields},ensure_ascii=False,separators=(',',':')).encode()+b'\r\n'

def load_catalog(directory=PATCHES):
    directory=Path(directory)
    current=json.loads((directory/'patches.json').read_text(encoding='utf-8'))
    legacy=json.loads((directory/'legacy.json').read_text(encoding='utf-8'))
    for bundle in (current,legacy):
        if bundle.get('schema_version')!=1 or bundle.get('project')!='PlaylistResume':
            raise ValueError('Unsupported patch catalogue schema or project')
    version=current['version']
    if not re.fullmatch(r'[A-Za-z0-9._-]+',version):raise ValueError('Invalid project version')
    files=current['files']
    if len(files)!=5 or {m['filename'] for m in files}!=set(FILENAMES):
        raise ValueError('Current catalogue must contain exactly the five runtime files')
    files=sorted(files,key=lambda m:FILENAMES.index(m['filename']))
    current['files']=files
    for m in files:
        if m.get('revision')!=version or m.get('version')!=current['engine_version']:
            raise ValueError('Runtime recipe version does not match its catalogue')
    fingerprint=hashlib.sha256(''.join(m['patched_sha256'] for m in files).encode()).hexdigest()
    receipt={'project':'PlaylistResume','version':version,'engine':current['engine_version'],'payload':fingerprint}
    localized = {}
    if 'ui_languages' in current:
        variants=current['ui_languages']
        if set(variants)!=set(UI_LANGUAGES) or variants['de']!=files[2]:
            raise ValueError('Invalid UI languages or default recipe')
        hashes=set()
        for language in UI_LANGUAGES:
            m=variants[language]
            for field in ('filename','kind','revision','version','original_sha256','original_size'):
                if m[field]!=files[2][field]:raise ValueError('Mismatched UI recipe: '+language)
            if m['patched_sha256'] in hashes:raise ValueError('Duplicate UI recipe')
            hashes.add(m['patched_sha256'])
            hashes_for_install=[f['patched_sha256'] for f in files]
            hashes_for_install[2]=m['patched_sha256']
            payload=hashlib.sha256(''.join(hashes_for_install).encode()).hexdigest()
            localized[language]=receipt_bytes(dict(receipt,payload=payload))
        variants['de']=files[2]
    current_receipt=receipt
    records=legacy['releases'];versions={version:current};ids=set()
    for release in records:
        name=release['version'];code=release['compatibility_id']
        if not re.fullmatch(r'[A-Za-z0-9._-]+',name) or name in versions:
            raise ValueError('Invalid or duplicate legacy version')
        if type(code) is not int or code<2 or code==6 or code in ids:
            raise ValueError('Legacy compatibility IDs must be unique; 1 and 6 are reserved')
        if type(release.get('preview')) is not bool:
            raise ValueError('Each legacy release must declare preview true or false')
        if ('files' in release)==('same_as' in release):
            raise ValueError('Each legacy release needs files or same_as, exclusively')
        ids.add(code);versions[name]=release
    def resolve(name,chain=()):
        if name in chain:raise ValueError('Cyclic legacy alias')
        if name not in versions:raise ValueError('Legacy alias refers to a missing version')
        value=versions[name]
        if 'same_as' in value:return resolve(value['same_as'],chain+(name,))
        result=value['files']
        if not result or len({m['filename'] for m in result})!=len(result):
            raise ValueError('Empty legacy release or duplicate filenames')
        return result
    resolved=[]
    for release in sorted(records,key=lambda r:r['compatibility_id']):
        value=dict(release);value['files']=resolve(release['version'])
        # Localized previews can share their entire runtime with the release.
        # Each receipt must still match exactly the files of its own locale.
        if 'localized_receipts' in value:
            target=versions.get(value.get('same_as'), {})
            variants=target.get('ui_languages', {})
            receipts=value['localized_receipts']
            if target is not current or 'receipt' in value or set(receipts)!=set(UI_LANGUAGES) or set(variants)!=set(UI_LANGUAGES):
                raise ValueError('Missing or ambiguous localized release data')
            for lang in UI_LANGUAGES:
                variant=dict(value,language=lang,files=list(value['files']))
                variant['files'][2]=variants[lang]
                old_receipt=receipts[lang]
                expected=hashlib.sha256(''.join(f['patched_sha256'] for f in variant['files']).encode()).hexdigest()
                if old_receipt!=dict(project='PlaylistResume',version=value['version'],engine=target['engine_version'],payload=expected):
                    raise ValueError('Archived receipt does not match the '+lang+' runtime')
                variant.update(receipt=old_receipt,receipt_bytes=receipt_bytes(old_receipt))
                resolved.append(variant)
            continue
        if value.get('receipt') is not None:
            receipt=value['receipt']
            if receipt.get('project')!='PlaylistResume' or receipt.get('version')!=value['version']:
                raise ValueError('Legacy receipt does not match its release')
            by_name={m['filename']:m for m in value['files']}
            if set(by_name)!=set(FILENAMES):raise ValueError('A receipted release needs all five runtime recipes')
            fingerprint=hashlib.sha256(''.join(by_name[name]['patched_sha256'] for name in FILENAMES).encode()).hexdigest()
            if receipt.get('payload')!=fingerprint:raise ValueError('Legacy receipt payload fingerprint does not match')
            value['receipt_bytes']=receipt_bytes(receipt)
        else:value['receipt_bytes']=b''
        resolved.append(value)
    return {'current':current,'legacy':resolved,'receipt':current_receipt,'receipt_bytes':receipt_bytes(current_receipt),
            'localized_receipts':localized}
