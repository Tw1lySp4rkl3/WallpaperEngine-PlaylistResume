"""Run the new settings parser and sorted selector against the pinned engine in Unicorn."""
from test_r04_native import Core, Engine, setup_arena


def configured(core, bits, mode, last=8, count=10, skip=False, **kwargs):
    engine = Engine(core, bits, checkpoint=last, count=count, **kwargs)
    settings = dict(beginfirst=True, rememberposition=True, playintro=False,
                    resumestart=mode, resumenext=skip)
    flags = engine.parse_settings(settings)
    assert flags == (0x28 | ((mode + 2) << 9) | (0x1000 if skip else 0)), hex(flags)
    return engine


def check(bits):
    core = Core(bits)
    checks = 0
    for relocated in (False, True):
        for mode in range(-1, 6):
            for skip in (False, True):
                core.clear()
                engine = configured(core, bits, mode, skip=skip, relocated=relocated)
                for row in range(1, mode + 1):
                    assert engine.select() == row
                    assert core.records()[0]['index'] == 7
                target = 9 if mode == -1 or (mode > 0 and skip) else 8
                assert engine.select() == target
                assert core.records()[0]['index'] == target - 1
                assert engine.select() == target + 1
                engine.close()
                checks += 1
    for mode, last, count, expected in [
        (-1, 10, 10, [1, 2, 3]), (-1, 0, 10, [1, 2, 3]),
        (0, 0, 10, [1, 2, 3]), (5, 0, 10, list(range(1, 8))),
        (2, 2, 10, [1, 2, 3, 4]), (5, 3, 3, [1, 2, 3, 1]),
        (5, 1, 1, [1, 1]), (-1, 1, 1, [1, 1]),
    ]:
        core.clear()
        e = configured(core, bits, mode, last, count)
        actual = [e.select() for _ in expected]
        e.close()
        assert actual == expected, (bits, mode, last, count, actual)
        checks += 1

    # Restarting in the middle of a prelude must retain the previous real row.
    core.clear()
    e = configured(core, bits, 5)
    assert [e.select(), e.select()] == [1, 2]
    e.close()
    core.restart()
    e = configured(core, bits, 2, last=0)
    assert [e.select(), e.select(), e.select()] == [1, 2, 8]
    e.close()
    core.restart()
    e = configured(core, bits, -1, last=0)
    assert e.select() == 9
    e.close()
    core.restart()
    e = configured(core, bits, -1, last=0)
    assert e.select() == 10
    e.close()
    checks += 1

    # Reapplying the same profile should neither restart nor consume the prelude.
    core.clear()
    e = configured(core, bits, 3)
    assert [e.select(), e.select()] == [1, 2]
    e.close()
    e = configured(core, bits, 3, last=0)
    assert [e.select(), e.select(), e.select()] == [2, 3, 8]
    e.close()
    checks += 1

    core.clear()
    e = configured(core, bits, 5)
    assert e.select() == 1
    assert e.manual_click(6, settings=e.settings) == 6
    assert e.flags & 0x1e00 == 7 << 9
    assert core.records()[0]['index'] == 5 and e.select() == 7
    e.close()
    checks += 1

    core.clear()
    for monitor, mode, last, expected in [('A', 2, 8, [1, 2, 8]), ('B', -1, 2, [3, 4, 5])]:
        e = configured(core, bits, mode, last, monitor=monitor)
        assert [e.select() for _ in expected] == expected
        e.close()
    assert sorted(record['index'] for record in core.records()) == [4, 7]
    checks += 1

    # Bad values fall back to the original v1.0.x path. The native JSON ABI
    # distinguishes booleans, integers, doubles and null.
    for bad in (None, True, 2.5, '2', -2, 6, 2**32, 2**64 - 1, -(2**32) - 1):
        core.clear()
        e = Engine(core, bits, checkpoint=8)
        f = e.parse_settings(dict(beginfirst=True, rememberposition=True, resumestart=bad))
        assert f == 0x28 and [e.select(), e.select()] == [1, 8], (bits, bad, hex(f))
        e.close()
        checks += 1
    for enabled, first, mode, order in [(False, True, 1, 1), (True, False, 1, 1),
                                       (True, True, 2, 1), (True, True, 1, 2)]:
        core.clear()
        e = Engine(core, bits, mode=mode, order=order)
        f = e.parse_settings(dict(beginfirst=first, rememberposition=enabled, resumestart=-1))
        assert not f & 0x1e00
        e.close()
        checks += 1
    print(bits, 'bit startup scenarios passed:', checks)


if __name__ == '__main__':
    setup_arena()
    for arch in (32, 64):
        check(arch)
