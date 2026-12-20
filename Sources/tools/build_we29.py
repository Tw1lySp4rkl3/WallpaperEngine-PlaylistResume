"""Offline, reversible PlaylistResume test recipes for the exact Steam build."""
import json

import build_r02 as base
from build_r04 import BuilderR04, OUT, ROOT, build_dlls

ENGINE = '2.9.50'  # PE version 2.9.0.50
PINS = {
    'wallpaper32.exe': 'c8f4f8bca6300b8e002280b3b9455ba2e88201937e6a263be7dfc065d124cef9',
    'wallpaper64.exe': '8d25c14c6f139a964bcc031f4201785cd988c034317cf500650615a8121faa5a',
    'scripts.js': '2682b09461600afa568ab49fef78cca96bdbc09d45c435b69f57565917a1f0be',
}
STACK_38 = bytes.fromhex('01 04 01 00 04 62 00 00')


class Builder29(BuilderR04):
    pins = PINS
    engine = ENGINE
    manager64 = 0x6452b0
    manager32 = 0x947f60
    lookup32 = 0x46eba0
    boolean32 = 0x46e1c0
    erase32 = 0x46fa10

    def settings(self):
        # The byte immediately following the flags now belongs to day/night.
        # Use the alignment byte before sunrise for the four option bits.
        # The copy also transfers the first timestamp, copied again by WE.
        wide = self.bits == 64
        site, before, after = (
            (0x6a464, '41 0f b6 47 5c 88 45 5c', '41 8b 47 5c 89 45 5c 90') if wide else
            (0x557ee, '0f b6 46 38 88 47 38', '8b 46 38 89 47 38 90'))
        assert self.pe.get_data(site, len(bytes.fromhex(before))) == bytes.fromhex(before)
        self.write(site, bytes.fromhex(after), 'copy_startup_option_with_playlist')
        p, off, obj, result = ('r14', 0x58, 'rbx', 'rax') if wide else ('edi', 0x34, 'ebx', 'eax')
        flags = f'[{p}+{off}]'
        option = f'[{p}+{off+5}]'
        boolean = 'mov rcx, rax\n call 0x140089190' if wide else f'mov ecx, eax\n call {self.boolean32}'

        def lookup(start, end, key, length):
            if wide:
                return f'''mov rcx, rbx
                    lea rdx, [rip+{start}]
                    lea r8, [rip+{end}]
                    call 0x140089ee0
                    test rax, rax
                    jz done'''
            return f'''mov ecx, ebx
                push {key+length}
                push {key}
                call {self.lookup32}
                test eax, eax
                jz done'''

        # Only a signed -1 is valid. In particular UINT64_MAX is not -1.
        number = '''mov rax, qword ptr [rax]
                    cmp rax, -1
                    jne positive
                    test ecx, ecx
                    jnz done
                    jmp encode
                  positive:
                    cmp rax, 5
                    ja done''' if wide else '''
                    mov edx, dword ptr [eax+4]
                    mov eax, dword ptr [eax]
                    test edx, edx
                    jz positive
                    test ecx, ecx
                    jnz done
                    cmp edx, -1
                    jne done
                    cmp eax, -1
                    jne done
                    jmp encode
                  positive:
                    cmp eax, 5
                    ja done'''
        code = f'''
            mov byte ptr {option}, 0
            cmp byte ptr [{obj}+8], 7
            jne done
            cmp dword ptr [{p}+{off-12}], 1
            jne done
            cmp dword ptr [{p}+{off-8}], 1
            jne done
            cmp byte ptr [{p}+{off+1}], 0
            jne done
            test byte ptr {flags}, 8
            jz done
            {lookup(0x1234, 0x5678, self.key, 16)}
            cmp byte ptr [{result}+8], 5
            jne done
            {boolean}
            test al, al
            jz done
            and byte ptr {flags}, 0x0f
            or byte ptr {flags}, 0x20
            {lookup(0x6111, 0x6222, self.start_key, 11)}
            movzx ecx, byte ptr [{result}+8]
            sub ecx, 1
            cmp ecx, 1
            ja done
            {number}
          encode:
            add eax, 2
            mov byte ptr {option}, al
            {lookup(0x6333, 0x6444, self.next_key, 10)}
            cmp byte ptr [{result}+8], 5
            jne done
            {boolean}
            test al, al
            jz done
            or byte ptr {option}, 8
          done:
        '''
        if wide:
            self.code(code+'''
                lea r8, [r14+0x68]
                mov rdx, rbx
                jmp 0x1400794b7
            ''', 'read_startup_options', 0x794b0, '4d 8d 46 68 48 8b d3', rip_key=True)
        else:
            self.code(code+'''
                lea eax, [edi+0x40]
                push eax
                push ebx
                jmp 0x461bf4
            ''', 'read_startup_options', 0x61bef, '8d 47 40 50 53')

    def manual(self):
        # The engine saves a copy of the UI payload, then updates a live
        # monitor. Discard resumeposition from the copy. Read it only on an
        # explicit UI apply. Two bytes between sunset and transition hold
        # the live row until the synchronous selector consumes the marker.
        if self.bits == 64:
            copy = self.code('''
                sub rsp, 0x38
                call 0x140088680
                cmp byte ptr [rax+8], 7
                jne done
                mov qword ptr [rsp+0x20], rax
                lea rdx, [rip+0x3333]
                mov qword ptr [rsp+0x28], rdx
                mov qword ptr [rsp+0x30], 56
                mov rcx, qword ptr [rax]
                lea rdx, [rsp+0x28]
                call 0x14008b710
                mov rax, qword ptr [rsp+0x20]
              done:
                add rsp, 0x38
                ret
            ''', 'omit_click_request_from_saved_playlist', own_unwind=STACK_38)
            self.call_hook(0x69d3b, copy, 0x88680, 'copy_playlist_without_click_request')
            update = self.code('''
                sub rsp, 0x38
                call 0x14007a5b0
                mov qword ptr [rsp+0x20], rax
                movzx eax, byte ptr [rbx+0x60]
                and eax, 0x28
                cmp eax, 0x28
                jne done
                cmp byte ptr [rbx+0x61], 0
                jne done
                cmp byte ptr [rsi+8], 7
                jne done
                mov rcx, rsi
                lea rdx, [rip+0x3333]
                lea r8, [rip+0x4444]
                call 0x140089ee0
                test rax, rax
                jz done
                movzx ecx, byte ptr [rax+8]
                sub ecx, 1
                cmp ecx, 1
                ja done
                mov rax, qword ptr [rax]
                cmp rax, 1
                jb done
                cmp rax, 32768
                ja done
                imul ecx, eax, 0x50
                mov rdx, qword ptr [rbx+0x10]
                sub rdx, qword ptr [rbx+8]
                cmp rdx, rcx
                jb done
                mov word ptr [rbx+0x6a], ax
                or byte ptr [rbx+0x60], 0x40
                lea rcx, [rip+0x5555]
                mov rdx, rdi
                mov r8d, 1
                xor r9d, r9d
                call 0x14006adf0
                and byte ptr [rbx+0x60], 0xbf
                mov dl, 1
                call 0x14006caa0
              done:
                mov rax, qword ptr [rsp+0x20]
                add rsp, 0x38
                ret
            ''', 'select_clicked_live_entry', own_unwind=STACK_38)
            self.call_hook(0x69de4, update, 0x7a5b0, 'apply_playlist_and_select_requested_row')
        else:
            copy = self.code(f'''
                push dword ptr [esp+4]
                call 0x46d6a0
                cmp byte ptr [eax+8], 7
                jne done
                push eax
                mov ecx, dword ptr [eax]
                push 56
                push {self.manual_key}
                push esp
                call {self.erase32}
                add esp, 8
                pop eax
              done:
                ret 4
            ''', 'omit_click_request_from_saved_playlist')
            self.call_hook(0x55602, copy, 0x6d6a0, 'copy_playlist_without_click_request')
            update = self.code(f'''
                push dword ptr [esp+8]
                push dword ptr [esp+8]
                call 0x462580
                push eax
                movzx eax, byte ptr [esi+0x38]
                and eax, 0x28
                cmp eax, 0x28
                jne done
                cmp byte ptr [esi+0x39], 0
                jne done
                mov ecx, dword ptr [ebx+0xc]
                cmp byte ptr [ecx+8], 7
                jne done
                push {self.manual_key+14}
                push {self.manual_key}
                call {self.lookup32}
                test eax, eax
                jz done
                movzx ecx, byte ptr [eax+8]
                sub ecx, 1
                cmp ecx, 1
                ja done
                cmp dword ptr [eax+4], 0
                jne done
                mov eax, dword ptr [eax]
                cmp eax, 1
                jb done
                cmp eax, 32768
                ja done
                imul ecx, eax, 0x38
                mov edx, dword ptr [esi+8]
                sub edx, dword ptr [esi+4]
                cmp edx, ecx
                jb done
                mov word ptr [esi+0x42], ax
                or byte ptr [esi+0x38], 0x40
                mov ecx, {self.manager32}
                push 0
                push 1
                push edi
                call 0x455d50
                and byte ptr [esi+0x38], 0xbf
                push 1
                call 0x4572d0
              done:
                pop eax
                ret 8
            ''', 'select_clicked_live_entry')
            self.call_hook(0x55644, update, 0x62580, 'apply_playlist_and_select_requested_row')

    def selector(self):
        if self.bits == 64:
            self.code('''
                mov rcx, rsi
                mov rdx, rsp
                call qword ptr [rip+0x1111]
                lea rcx, [rsi+0x38]
                call 0x140062c20
                jmp 0x14006b17e
            ''', 'prepare_independent_checkpoint', 0x6b175, '48 8d 4e 38 e8 a2 7a ff ff')
            self.code('''
                mov rcx, rsp
                mov rdx, rdi
                call qword ptr [rip+0x2222]
                lea rcx, [rsp+0x60]
                jmp 0x14006bc83
            ''', 'commit_successful_regular_checkpoint', 0x6bc7e, '48 8d 4c 24 60')
        else:
            self.code(f'''
                push ebp
                push dword ptr [ebp-0xc]
                call dword ptr [{self.prepare_iat}]
                add esp, 8
                mov ecx, edi
                call 0x44fbd0
                jmp 0x455f95
            ''', 'prepare_independent_checkpoint', 0x55f8e, '8b cf e8 3b 9c ff ff')
            commit = self.code(f'''
                push ecx
                push esi
                push ebp
                call dword ptr [{self.commit_iat}]
                add esp, 8
                pop ecx
                jmp 0x414b20
            ''', 'commit_successful_regular_checkpoint')
            self.call_hook(0x568b6, commit, 0x14b20, 'commit_wrapper_before_descriptor_cleanup')

    def build(self):
        self.settings()
        self.manual()
        self.selector()
        self.finish_image()


class Builder74(Builder29):
    engine = '2.9.74'  # PE version 2.9.0.74
    pins = {
        'wallpaper32.exe': '00e95f8b5c63329296d39beaa0d4bd06dc0ce905e3c0576ef5b8562e40b2f28a',
        'wallpaper64.exe': 'e5260200ee4ff67bc5b9e4fddacbba52b63c4184f57e21439c2933b4101c236e',
        # Confirmed by reversing the retained 2.9.50 UI patch byte for byte.
        'scripts.js': PINS['scripts.js'],
    }
    manager64 = 0x6472b0
    manager32 = 0x948f60
    lookup32 = 0x46eb90
    boolean32 = 0x46e1b0
    erase32 = 0x46fa00


def build_ui(engine=ENGINE, labels=None, save=True):
    original = (base.INPUT / 'scripts.js').read_bytes()
    if base.sha(original) != PINS['scripts.js']:
        raise ValueError('Unknown original: scripts.js')
    script = original.decode('utf-8')
    edits = []

    def replace(before, after):
        nonlocal script
        if script.count(before) != 1:
            raise ValueError(f'Expected one UI anchor: {before[:80]}')
        edits.append(dict(before=before, after=after))
        script = script.replace(before, after, 1)

    ui = ROOT / 'ui'
    dialog = (ui/'startup-dialog.js').read_text(encoding='utf-8')
    source = 'resumeTranslate.use()'
    if labels is not None:
        # Keep the older preview and the standalone demo byte-compatible.
        # The installed modal gets one fixed locale, independent of the host.
        start = dialog.index('    var de =')
        dialog = dialog[:start] + dialog[dialog.index('    var count =', start):]
        start = dialog.index('        label:de ?')
        dialog = dialog[:start] + '        label:language' + dialog[dialog.index('\n    };', start):]
        source = json.dumps(labels, ensure_ascii=False, separators=(',', ':'))
    replace('videosequence:!1,updateonpause:!1}}function be()',
            'videosequence:!1,updateonpause:!1,rememberposition:!1}}function be()')
    replace('"utils","data",function(t,e,i,n,a,r,o,s){i.orderOptions=',
            '"utils","data","$translate",function(t,e,i,n,a,r,o,s,resumeTranslate){'
            + (ui/'startup.js').read_text(encoding='utf-8')
            + dialog
            + 'i.orderOptions=')
    replace('i.settings=angular.copy(s.settings),i.settings.delay=',
            'i.settings=angular.copy(s.settings),i.settings.rememberposition=i.settings.rememberposition===true,'
            'resumeDialog(i,s.items,' + source + ',e,typeof document==="undefined"?null:document),'
            'i.resumeEnabled=function(){return i.settings.mode==="timer"&&i.settings.order==="sorted"'
            '&&i.settings.beginfirst&&i.settings.rememberposition},i.settings.delay=')
    replace('i.settings.beginfirst&&(i.settings.playintro=!i.settings.playintro)},',
            'i.settings.beginfirst&&!i.resumeEnabled()&&(i.settings.playintro=!i.settings.playintro)},'
            'i.$watch(i.resumeEnabled,function(v){if(v)i.settings.playintro=false}),')
    old = r"effectiveTiming() != \'timer\' || !settings.beginfirst"
    for pattern in ['ng-attr-style="opacity: {{('+old+')?0.7:1.0}}"', 'cb-disabled="'+old+'"']:
        replace(pattern, pattern.replace(old, old+' || resumeEnabled()'))
    anchor = script.index('<checkbox id="inputPlayIntro"')
    tail = ' </div> </div>'
    row = script[anchor:script.index(tail, anchor)+len(tail)]
    template = (ui/'startup-dialog.html').read_text(encoding='utf-8')
    replace(row, row+json.dumps(template, ensure_ascii=False)[1:-1].replace("'", "\\'").replace(r'\"', '"'))

    replace('function lt(e){return{settings:angular.copy(e.settings),name:',
            'function resumeSettings(e){var s=angular.copy(e);if(s)delete s.resumeposition;return s}'
            'function lt(e){return{settings:resumeSettings(e.settings),name:')
    replace('function ct(e){var i={settings:angular.copy(e.settings),name:',
            'function ct(e){var i={settings:resumeSettings(e.settings),name:')
    # End the host's comma expression before declaring the helper functions.
    replace(',D.callbackWallpaperSelected=function(e){',
            ';' + (ui/'selection-we29.js').read_text(encoding='utf-8') +
            'D.callbackWallpaperSelected=function(e,resumeSelection){')
    replace('D.currentSelection!==e&&(t=R.when()', '(D.currentSelection!==e||resumeSelection)&&(t=R.when()')
    replace('"installed"===(D.currentSelection=e).status&&c(e)',
            'resumeSelection?applyResumePlaylistEntry(e,resumeSelection):"installed"===(D.currentSelection=e).status&&c(e)')
    fallback = 'angular.isFunction(b.callbackWallpaperSelected)&&b.callbackWallpaperSelected(t.wallpaper)'
    replace(fallback, '(angular.isFunction(b.callbackPlaylistEntrySelected)?b.callbackPlaylistEntrySelected(t):'+fallback+')')

    data = script.encode('utf-8')
    restored = script
    for change in reversed(edits):
        assert restored.count(change['after']) == 1
        restored = restored.replace(change['after'], change['before'], 1)
    assert restored.encode('utf-8') == original
    recipe = dict(filename='ui/dist/scripts/scripts.js', kind='text', version=engine,
                  original_sha256=base.sha(original), patched_sha256=base.sha(data),
                  original_size=len(original), patched_size=len(data), replacements=edits)
    if save:
        (OUT/'scripts.js').write_bytes(data)
        (OUT/'scripts.patch.json').write_text(json.dumps(recipe, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return recipe


def main(builder=Builder29):
    build_dlls(builder.engine)
    for bits in (32, 64):
        builder(bits).build()
    if builder is Builder29:
        build_ui()
        return
    locales = json.loads((ROOT/'ui/locales.json').read_text(encoding='utf-8'))
    for lang, labels in locales.items():
        if labels.keys() != locales['de'].keys() or not all(isinstance(s, str) and s.strip() for s in labels.values()):
            raise ValueError('Incomplete startup translation: ' + lang)
    return {lang: build_ui(builder.engine, labels, save=lang == 'de') for lang, labels in locales.items()}
