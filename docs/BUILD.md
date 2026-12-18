# Building PlaylistResume

The installer can be built offline from the included patch catalogues. A runtime
rebuild and tests that execute original program instructions additionally require
the exact original Wallpaper Engine files; these are not distributed here.

## Tools

- Python 3 with `Sources/requirements-analysis.txt` installed.
- Zig **0.17.0** and its Windows headers.
- GCC for the portable C core tests under Linux/WSL.
- Node.js for the independent JavaScript/UI regression tests.

These are development dependencies. End users only need the supplied installer.

## Startup preview on this branch

The branch labels the local preview **1.1.0-test**. It uses the supported
**2.8.42** originals for development. The patch builder still rejects files
with other hashes. Keep the two build directories separate from the published
catalogue and the input directory.

From `Sources` with the original 2.8.42 files in one directory, run the following.

```bash
export PIRS_ZIG=/path/to/zig
export WE_ORIGINALS=/path/to/2.8.42/originals
export WE_BUILD_OUTPUT="$PWD/build-runtime"
export WE_INSTALLER_BUILD="$PWD/build-installer"
export WE_TEST_CATALOG="$WE_BUILD_OUTPUT"
python3 tools/build_runtime.py
python3 tools/build_installer.py --preview "$WE_TEST_CATALOG"
node --test tests/*.test.cjs
python3 tests/test_startup_native.py
python3 tests/test_r04_native.py
python3 tests/test_r04_windows_dll.py
python3 tests/test_installer_core.py
python3 tests/test_engine_update.py
python3 tests/test_installer_gui.py
```

This creates `build-installer/PlaylistResumeSetup-test.exe`. The two test
catalogues are isolated under `build-runtime`. The builder archives v1.0.1
there so the test installer can recognize an existing installation. The setup
at the repository root and the files under `Sources/patches` stay unchanged.

### Checking the reported update

`python3 tools/engine_probe.py /path/to/wallpaper_engine` compares the two
executables and UI script against the reported 2.9.0.50 fingerprints by length
and SHA-256. It also accepts a folder with all three files side by side.
A match identifies only the reported build. It grants no write access.
The installer reads the diagnostic data compiled from `patches/observed.json`.
Refresh the header after changing those observations with
`python3 tools/engine_probe.py --header`.

To support a new engine build, validate the actual binaries, selector data
layout, settings parser, UI template and program flow against that build.
Update the pinned recipes, rerun the tests and verify on Windows before release.
Keep all manufacturer files private.

## Build with the published v1.0.1 catalogue

Unset `WE_TEST_CATALOG` when testing a build from the published catalogue.

From `Sources` under Linux/WSL:

```bash
export PIRS_ZIG=/path/to/zig
export WE_INSTALLER_BUILD="$PWD/build-installer"
python3 tools/build_installer.py
```

The result is `../PlaylistResumeSetup.exe`. The build first reads
`patches/patches.json` and `patches/legacy.json`, generates `installer/payloads.c`,
and embeds all required data. The executable does not read the source JSON files
at installation time. The generated C file is also included for inspection.

## Runtime build outputs

The preview build produces both patched EXEs, the patched UI script, both
runtime DLLs, individual intermediate manifests and combined catalogues.
Never include the original or patched manufacturer EXEs or UI bundle in a
source distribution.

The runtime builder uses two implementation modules: `build_r02.py` supplies the
native selector/UI foundation and `build_r04.py` adds persistent checkpoints and
explicit playlist-row selection. They are build dependencies of the current
runtime, rather than installers applied in sequence.

## Adding a future release

Before replacing current patch data, preserve that release in **the same
`legacy.json`**:

1. Copy its version and full `files` list from the previous `patches.json` into a
   new legacy release record. Give it an unused `compatibility_id` and set
   `preview` to `false` for a public release. IDs 1 and 6 are reserved for current
   and partial installations; the existing previews use 2–5.
2. Include its installation `receipt`, as returned by
   `tools/patch_catalog.py`'s `load_catalog()['receipt']` for that old release.
   The receipt contains the old project version, engine version and payload
   fingerprint. The reader validates it and serializes its fields canonically.
3. Update the current catalogue and runtime recipes to the new project version.
   Existing `same_as` aliases can refer to the newly archived version. For example,
   the R04 alias refers to version 1.0 and continues to resolve when 1.0 is archived.
4. Update the installer title, Windows version resources and release text for the
   new project version. The catalogue does not automatically rewrite GUI resources.
5. Rebuild and test recognition, direct upgrade and restore for the archived
   version. Run the installer and runtime checks described in [TESTING.md](TESTING.md).

`test_archived_v1_receipt_upgrade_and_restore` simulates this with v1.0 archived
and a later current catalogue. It compiles the actual installation core and
generated payload and checks version recognition, update and direct restore.
