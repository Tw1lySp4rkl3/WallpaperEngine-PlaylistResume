# Testing and verification limits

For the startup preview, follow [the development build steps](BUILD.md).
The 2.9.50 and 2.9.74 tests run selection instructions from both pinned EXEs with
controlled JSON, string, renderer and filesystem boundaries. They cover 53
startup cases per architecture, manual selection, duplicate files, presets
and unsupported groups. Separate tests exercise the Windows DLLs and the
compiled installer with simulated platform calls. Installation, interrupted
replacement, rollback and byte-exact restore use the actual pinned inputs.

For 2.9.74 the suite also simulates both new EXEs with the previous patched
script, with and without retained DLLs and a receipt. It checks all six UI
variants, language changes, mismatched receipts and interrupted repair.

### Windows acceptance test for v1.1.0-test.2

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
5. Exit via the tray, choose another language in the test setup and install
   again. Confirm the new labels, saved position and settings.
6. Exit via the tray and use the same test installer to restore the originals.

A real Windows session with Steam and live rendering is still pending.

### Published v1.0.1

The project author confirmed on Windows that the 1.0.1-test preview fixes the
startup regression. v1.0.1 embeds the same runtime bytes as that preview.
The release installer changes the displayed version and recognizes the test
receipt and v1.0 for upgrades and restore.

The installer is built as an x86 Windows GUI executable. Automated checks
execute its compiled code with substituted Win32 APIs. These checks cover the
tested scenarios. Real Windows file permissions and other setups can differ.

## Run checks for the published 2.8.42 installer

Build the installer first, then run from `Sources` with the exact originals:

```bash
export WE_ORIGINALS=/path/to/original/files
export WE_INSTALLER_BUILD="$PWD/build-installer"
export WE_BUILD_OUTPUT="$PWD/build-runtime"
python3 tests/test_installer_core.py
python3 tests/test_installer_gui.py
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

Detailed reports are included in `Sources/tests/INSTALLER-CORE-RESULTS.json`,
`INSTALLER-GUI-RESULTS.json`, `INSTALLER-BUILD.json` and `RELEASE-VALIDATION.json`.
The native instruction and DLL reports cover the v1.0.1 runtime.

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
