# Testing and verification limits

## v1.1.0 for Wallpaper Engine 2.9.74

The maintainer confirmed the 1.1.0-test.2 runtime on Windows after a Steam
update. The released runtime matches that preview byte for byte for both
architectures and all six languages. The release installer carries its own
version, accepts the preview receipts and was tested with simulated Windows
APIs. A separate clean Steam installation was not independently checked.

From `Sources`, use the pinned 2.9.74 inputs and tools in [BUILD.md](BUILD.md).

```bash
export PIRS_ZIG=/path/to/zig
export WE_ORIGINALS=/path/to/2.9.74/originals
export WE_INSTALLER_BUILD="$PWD/build-installer"
export WE_BUILD_OUTPUT="$PWD/build-runtime"
unset WE_TEST_CATALOG
python3 tools/build_runtime.py
python3 tools/build_installer.py
python3 tests/test_we29_native.py
python3 tests/test_we29_dll.py
python3 tests/test_we29_installer.py
python3 tests/test_installer_gui.py
python3 tests/test_we29_gui.py
WE_TEST_CATALOG="$PWD/patches" node --test tests/manual-selection.test.cjs tests/startup.test.cjs
```

See [release verification](../Sources/tests/RELEASE-VALIDATION.json) and
[GUI emulation results](../Sources/tests/INSTALLER-GUI-RESULTS.json).


The 2.9.50 and 2.9.74 tests run selection instructions from both pinned EXEs with
controlled JSON, string, renderer and filesystem boundaries. They cover 53
startup cases per architecture, manual selection, duplicate files, presets
and unsupported groups. Separate tests exercise the Windows DLLs and the
compiled installer with simulated platform calls. Installation, interrupted
replacement, rollback and byte-exact restore use the actual pinned inputs.

For 2.9.74 the suite also simulates both new EXEs with the previous patched
script, with and without retained DLLs and a receipt. It checks all six UI
variants, language changes, mismatched receipts and interrupted repair.

### Suggested Windows checks

1. Fully exit Wallpaper Engine. Leave the two old DLLs and receipt in place
   if Steam replaced the original program files. Select a language different
   from the host, install and check the button and its dialog in that language.
2. Open a sorted timer playlist with at least ten entries. Apply mode −1 and
   confirm the outer settings window. Click row 8 in the strip and wait for it
   to display. Exit via the tray, restart and expect row 9, then 10.
3. Re-select row 8 before each repeat. Mode 0 should give 8 → 9. Mode 2 with
   replay should give 1 → 2 → 8 → 9. With skip it should give 1 → 2 → 9 → 10.
4. Test a manual click during startup, a second monitor and the last row
   wrapping to 1. Check that day/night and random playlists remain native.
5. Exit via the tray, choose another language in setup and install
   again. Confirm the new labels, saved position and settings.
6. Exit via the tray and use the same installer to restore the originals.

The maintainer’s Windows confirmation does not imply that every configuration was exercised.

### Published v1.0.1

The project author confirmed on Windows that the 1.0.1-test preview fixes the
startup regression. v1.0.1 embeds the same runtime bytes as that preview.
The release installer changes the displayed version and recognizes the test
receipt and v1.0 for upgrades and restore.

The installer is built as an x86 Windows GUI executable. Automated checks
execute its compiled code with substituted Win32 APIs. These checks cover the
tested scenarios. Real Windows file permissions and other setups can differ.

## Historical checks for Wallpaper Engine 2.8.42

Use the archived 2.8.42 catalogues and the matching originals from `Sources`.

```bash
unset WE_TEST_CATALOG
export WE_ORIGINALS=/path/to/2.8.42/originals
export WE_INSTALLER_BUILD="$PWD/build-installer"
export WE_BUILD_OUTPUT="$PWD/build-runtime"
python3 tests/test_installer_core.py
python3 tests/test_engine_update.py
node --test tests/*.test.cjs
```

The portable C tests compile the actual core and embedded recipes, replacing only
filesystem/process calls. They check original and legacy versions, full install,
repeat install, repair, exact restore, state migration, unknown files/receipts,
process guards, backup integrity and failure rollback. Allocation counts must
return to zero. An additional generated build treats the current version as an archived release
and tests its receipt, direct upgrade and restore.

The GUI checks boot the real executable and invoke its window handlers in Unicorn.
They cover system-language defaults, switching all six languages in the rebuilt installer, status detection,
Unicode Steam paths, folder-picker prompts, error dialogs, worker access failures,
translated retained logs, locked controls, DPI geometry, calling conventions and
heap cleanup. Program-file hashes and status logic are not substituted.

Node tests independently check the byte transforms, restore and migration, plus
the actual patched UI templates and selection callbacks. `reference-patcher.cjs`
is a test reference; it is not the installer and is not needed by end users.

Historical core, R04 instruction and R04 DLL reports refer to the 2.8.42
runtime. The installer build, GUI and release validation reports refer to v1.1.0.

## Optional runtime instruction tests

After rebuilding the runtime with original files, the native selector and Windows
DLL scenarios can be run with:

```bash
python3 tests/test_r04_native.py
python3 tests/test_r04_windows_dll.py
```

These use actual x86/x64 instructions or DLL exports at the tested boundaries,
while replacing operating-system calls and selected host callbacks. They provide
additional evidence but do not replace the target program's Windows behavior test.
