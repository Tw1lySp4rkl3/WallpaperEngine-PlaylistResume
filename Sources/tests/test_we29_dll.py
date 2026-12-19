"""Run Windows x86 and x64 PlaylistResume DLLs with 2.9.50 group storage."""
import struct
from test_r04_windows_dll import Dll, NODE, ITEMS, CACHE, TRACE


class Dll29(Dll):
    @property
    def flags_off(self):
        return 0x90 if self.bits == 64 else 0x58

    @property
    def index_off(self):
        return 0x304

    def node(self, monitor, mode=1, skip=False):
        wide = self.bits == 64
        self.w(NODE, bytes(0x400))
        self.string(NODE+(0x10 if wide else 8), monitor)
        p = NODE+(0x38 if wide else 0x24)
        desc = 0x50 if wide else 0x38
        self.wp(p, ITEMS)
        self.wp(p+self.ptr, ITEMS+desc*10)
        group = NODE+0x300
        self.groups = p+(0x30 if wide else 0x18)
        self.wp(self.groups, group)
        self.wp(self.groups+self.ptr, group+(32 if wide else 20))
        self.f = NODE+self.flags_off
        self.w32(self.f-12, 1)
        self.w32(self.f-8, 1)
        self.w(self.f, bytes([0x28, 0, 0, 1, 1, mode+2+8*skip, 100, 1, 204, 4]))
        self.string(NODE+(0xc0 if wide else 0x78), '')
        for i in range(10):
            self.string(ITEMS+desc*i, f'WP_{i+1:05}')
            self.string(ITEMS+desc*i+(0x28 if wide else 0x1c), '')

    def click(self, row, actual=None):
        self.w(self.f+10, struct.pack('<H', row))
        self.w(self.f, bytes([self.r(self.f, 1)[0] | 0x40]))
        self.prepare()
        assert self.r32(NODE+self.index_off) == row-1 and not self.r(self.f, 1)[0] & 0x40
        self.commit(row, actual_position=actual)

    def expect(self, row):
        adjacent = self.r(self.f+1, 9)
        self.prepare()
        assert self.r32(NODE+self.index_off) == row-1
        self.commit(row)
        assert self.r(self.f+1, 9) == adjacent


def index(files):
    return struct.unpack_from('<I', files[CACHE], 36)[0]+1


def main():
    for bits in (32, 64):
        for mode in range(-1, 6):
            for skip in (False, True):
                files = {}
                dll = Dll29(bits, files)
                dll.click(8)
                assert index(files) == 8
                before = files[CACHE]
                dll.click(4, actual=3)
                assert files[CACHE] == before and b'renderer-mismatch' in files[TRACE]
                dll.close()
                dll = Dll29(bits, files, relocated=True)
                dll.node('DISPLAY_TEST_1', mode, skip)
                for row in range(1, mode+1):
                    dll.expect(row)
                    assert files[CACHE] == before
                target = 9 if mode == -1 or (mode > 0 and skip) else 8
                dll.expect(target)
                assert index(files) == target
                dll.expect(target+1)
                assert index(files) == target+1
                dll.click(2)
                assert index(files) == 2
                dll.close()
        for case in ('daynight', 'multiple', 'empty', 'nonzero group', 'different active group'):
            files = {}
            dll = Dll29(bits, files)
            dll.node('DISPLAY_TEST_1', -1)
            if case == 'daynight':
                dll.w(dll.f+1, b'\x01')
            if case == 'multiple':
                dll.wp(dll.groups+dll.ptr, NODE+0x300+(64 if bits == 64 else 40))
            if case == 'empty':
                dll.wp(dll.groups+dll.ptr, NODE+0x300)
            if case == 'nonzero group':
                dll.w(NODE+0x300, b'\x01')
            if case == 'different active group':
                dll.w(dll.f+2, b'\x01')
            dll.w32(NODE+dll.index_off, 8)
            before = dll.r(NODE, 0x400)
            dll.prepare()
            assert dll.r(NODE, 0x400) == before and CACHE not in files
            dll.close()
        print(bits, 'bit Windows DLL restart, manual selection and group isolation passed')


if __name__ == '__main__':
    main()
