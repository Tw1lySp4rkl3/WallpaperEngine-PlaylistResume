"""Execute the 2.9 UI adapters, parser, group lookup and sorted selector.
Only ownership, I/O, renderer and the JSON object API are simulated.
"""
import json
import struct

from test_r04_native import Core, Engine, native, OUT, NODE, SP, API_PREPARE, API_COMMIT, setup_arena
import test_startup_native as startup


class Core29(Core):
    def __init__(self, bits):
        super().__init__(bits, we29=True)


class Engine29(Engine):
    def init_playlist(self, p, items, flags, checkpoint, mode=1, order=1):
        self.wide = self.bits == 64
        self.desc = 0x50 if self.wide else 0x38
        self.flag_offset = 0x58 if self.wide else 0x34
        self.start_offset = 0x101 if self.wide else 0xa9
        self.group = self.alloc(32)
        self.groups = p + (0x30 if self.wide else 0x18)
        self.group_size = 32 if self.wide else 20
        self.wp(self.groups, self.group)
        self.wp(self.groups+self.ptr, self.group+self.group_size)
        self.wp(self.groups+2*self.ptr, self.group+self.group_size)
        self.w32(self.group+4, checkpoint)
        self.wp(p, items)
        self.wp(p+self.ptr, items+self.count*self.desc)
        self.wp(p+2*self.ptr, items+self.count*self.desc)
        self.f = p+self.flag_offset
        self.w32(self.f-12, order)
        self.w32(self.f-8, mode)
        self.w32(self.f, flags)
        for i, (path, preset) in enumerate(zip(self.paths, self.presets)):
            self.string(items+i*self.desc, path)
            self.string(items+i*self.desc+self.preset_offset, preset)
        recipe = json.loads((OUT/f'wallpaper{self.bits}.patch.json').read_text())
        self.updated = recipe['version'] == '2.9.74'
        self.code = [(h['code_rva'], h['code_rva']+h['code_size']) for h in recipe['hooks']]

    @property
    def flags(self):
        return self.read(self.f, 1)[0] | (self.read(self.f+5, 1)[0] << 9)

    @property
    def checkpoint(self):
        return self.r32(self.group+4)

    def parse_settings(self, values):
        self.settings = values
        self.write(self.f, bytes([int(values.get('beginfirst', False))*8 |
                                  int(values.get('playintro', False))*16]))
        self.write(native.JSON_OBJECT+8, b'\x07')
        self.reg(self.spname, SP)
        if self.wide:
            self.reg('rbx', native.JSON_OBJECT)
            self.reg('r14', self.playlist)
            self.run(0x794b0, 0x794b7, 'settings')
            assert self.reg('r8') == self.playlist+0x68 and self.reg('rdx') == native.JSON_OBJECT
        else:
            self.reg('ebx', native.JSON_OBJECT)
            self.reg('edi', self.playlist)
            self.run(0x61bef, 0x61bf4, 'settings')
            assert self.rp(SP-4) == self.playlist+0x40 and self.rp(SP-8) == native.JSON_OBJECT
        # Run the actual live copy, including the two adjacent timestamps.
        staged = self.alloc(0x100)
        self.write(self.f+4, b'\x01')
        self.write(self.f+6, b'\x23\x01\x56\x04')
        self.write(staged, self.read(self.playlist, 0x80))
        self.write(self.f+4, b'\x00'*6)
        if self.wide:
            self.reg('r15', staged)
            self.reg('rbp', self.playlist)
            self.run(0x6a464, 0x6a47e, 'copy')
        else:
            self.reg('esi', staged)
            self.reg('edi', self.playlist)
            self.run(0x557ee, 0x55805, 'copy')
        assert self.read(self.f+4, 6) == self.read(staged+self.flag_offset+4, 6)
        return self.flags

    def hook(self, u, address, size, opaque):
        if address in (API_PREPARE, API_COMMIT):
            return super().hook(u, address, size, opaque)
        if address == self.stop:
            u.emu_stop()
            return
        a = address-self.base
        if any(lo <= a < hi for lo, hi in self.code):
            return
        wide = self.wide
        sp = self.reg(self.spname)
        arg = lambda i:self.rp(sp+self.ptr*(i+1))
        cx = self.reg('rcx' if wide else 'ecx')
        dx = self.reg('rdx') if wide else arg(0)
        if a == (0x89ee0 if wide else 0x6eb90 if self.updated else 0x6eba0):
            assert cx == native.JSON_OBJECT
            end = self.reg('r8') if wide else arg(1)
            key = self.read(dx, end-dx).decode()
            values = self.settings if self.phase == 'settings' else self.request_payload
            self.json_value(values.get(key))
            return self.ret(native.JSON_VALUE if key in values else 0, 0 if wide else 8)
        if a == (0x89190 if wide else 0x6e1b0 if self.updated else 0x6e1c0):
            return self.ret(self.rp(cx))
        if a == (0x6bcf0 if wide else 0x56900):
            self.write(cx, self.read(dx, self.desc))
            return self.ret(cx, 0 if wide else 4)
        if a == (0x669b0 if wide else 0x155f0):
            return self.ret(int(self.get_string(cx) not in self.invalid))
        if a == (0xfc40 if wide else 0xe1c0):
            self.string(cx, self.read(dx, self.reg('r8') if wide else arg(1)).decode())
            return self.ret(cx, 0 if wide else 8)
        if not wide and a == 0x14b20:
            return self.ret()
        if a == (0x88680 if wide else 0x6d6a0):
            assert dx == native.JSON_OBJECT
            self.persisted_payload = self.request_payload.copy()
            self.write(cx+8, b'\x07')
            self.wp(cx, native.JSON_OBJECT+0x500)
            return self.ret(cx, 0 if wide else 4)
        if a == (0x8b710 if wide else 0x6fa00 if self.updated else 0x6fa10):
            assert cx == native.JSON_OBJECT+0x500
            key = self.read(self.rp(dx), self.r32(dx+self.ptr)>>2).decode()
            self.persisted_payload.pop(key, None)
            return self.ret(1, 0 if wide else 4)
        if a == (0x7a5b0 if wide else 0x62580):
            assert dx == NODE+(0x30 if wide else 0x20)
            return self.ret(0, 0 if wide else 8)
        if a == (0x6adf0 if wide else 0x55d50):
            manager = (0x6472b0, 0x548f60) if self.updated else (0x6452b0, 0x547f60)
            assert cx == self.base+manager[0 if wide else 1]
            assert dx == NODE+(0x10 if wide else 8)
            assert (self.reg('r8') if wide else arg(1)) == 1
            assert (self.reg('r9') if wide else arg(2)) == 0
            assert self.flags & 0x40
            self.dispatches.append(self.read(self.f+10, 2))
            return self.ret(0, 0 if wide else 12)
        if a == (0x6caa0 if wide else 0x572d0):
            assert dx & 255 == 1
            return self.ret(0, 0 if wide else 4)
        allowed = ([(0x794b0, 0x794b7), (0x6a464, 0x6a47e), (0x6b175, 0x6b8ab),
                    (0x62c20, 0x62c51), (0x62dee, 0x62df5), (0x6bc7e, 0x6bc83),
                    (0x69d3b, 0x69d40), (0x69de4, 0x69de9)] if wide else
                   [(0x61bef, 0x61bf4), (0x557ee, 0x55805), (0x55f8e, 0x565d7),
                    (0x4fbd0, 0x4fbed), (0x4fc38, 0x4fc3c), (0x568b3, 0x568bb),
                    (0x55602, 0x55607), (0x55644, 0x55649)])
        assert any(lo <= a < hi for lo, hi in allowed), (self.bits, self.phase, hex(a))

    def manual_click(self, position, settings=None, **options):
        self.parse_settings(settings or self.settings)
        self.request_payload = dict(settings=self.settings, resumeposition=position)
        self.reg(self.spname, SP)
        dest = native.JSON_OBJECT+0x100
        if self.wide:
            self.reg('rcx', dest)
            self.reg('rdx', native.JSON_OBJECT)
            self.run(0x69d3b, 0x69d40, 'config')
            self.reg('rsi', native.JSON_OBJECT)
            self.reg('rdx', NODE+0x30)
            self.reg('rbx', NODE+0x30)
            self.reg('rdi', NODE+0x10)
            self.run(0x69de4, 0x69de9, 'apply')
        else:
            self.reg('ecx', dest)
            self.wp(SP, native.JSON_OBJECT)
            self.run(0x55602, 0x55607, 'config')
            self.reg('ebx', SP+0x100)
            self.wp(SP+0x10c, native.JSON_OBJECT)
            self.reg('esi', NODE+0x20)
            self.reg('edi', NODE+8)
            self.reg('esp', SP-8)
            self.wp(SP-8, NODE+0x20)
            self.wp(SP-4, self.playlist)
            self.run(0x55644, 0x55649, 'apply')
        assert self.persisted_payload == dict(settings=self.settings)
        assert not self.flags & 0x40 and self.reg(self.spname) == SP
        if not self.dispatches:
            return None
        # Resume at the captured synchronous dispatch boundary.
        assert self.dispatches == [struct.pack('<H', position)]
        self.dispatches.clear()
        self.write(self.f, bytes([(self.flags & 255) | 0x40]))
        return self.select(force=True, **options)

    def select(self, commit=True, force=False, effective_preset=None):
        self.reg(self.spname, SP)
        if self.wide:
            self.reg('rbp', SP+0x100)
            self.reg('rsi', NODE)
            self.reg('rbx', int(force))
            self.reg('r15', 0)
            result = SP+0x60
        else:
            bp = SP+0x180
            self.reg('ebp', bp)
            self.reg('edi', self.playlist)
            self.reg('ebx', 0)
            self.wp(bp-0xc, NODE)
            self.w32(bp+0xc, int(force))
            result = bp-0x7c
        self.string(result, '')
        self.string(result+self.preset_offset, '')
        start, end = (0x6b175, 0x6b8ab) if self.wide else (0x55f8e, 0x565d7)
        self.run(start, end, 'select')
        path = self.get_string(result)
        preset = self.get_string(result+self.preset_offset)
        self.string(native.RENDERER+(0xe0 if self.wide else 0x94), path)
        self.string(native.RENDERER+(0x120 if self.wide else 0xc4),
                    preset if effective_preset is None else effective_preset)
        assert self.reg(self.spname) == SP
        if commit:
            self.reg('rdi' if self.wide else 'esi', native.RENDERER)
            start, end = (0x6bc7e, 0x6bc83) if self.wide else (0x568b3, 0x568bb)
            self.run(start, end, 'commit')
            assert self.reg(self.spname) == SP
        return self.paths.index(path)+1


def main():
    setup_arena()
    startup.Core, startup.Engine = Core29, Engine29
    for bits in (32, 64):
        startup.check(bits)
        core = Core29(bits)
        for moved in (False, True):
            core.clear()
            e = startup.configured(core, bits, -1, relocated=moved)
            for bad in (None, True, 2.5, '2', -2, 0, 11, 32769, 2**32+1):
                assert e.manual_click(bad) is None
            assert e.manual_click(8, effective_preset='Default') == 8
            assert core.records()[0]['index'] == 7
            assert e.select() == 9
            assert e.manual_click(1) == 1 and e.select() == 2
            e.close()
        core.clear()
        e = startup.configured(core, bits, 2, presets=['custom']*10)
        before = e.select()
        assert before == 1
        assert e.manual_click(4, effective_preset='wrong') == 4
        assert core.records()[0]['index'] == 7
        e.write(e.f+1, b'\x01')
        assert e.parse_settings(e.settings) == 8
        assert e.manual_click(3) is None
        e.close()
        print(bits, 'bit UI and preset checks passed')


if __name__ == '__main__':
    main()
