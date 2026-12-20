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

## Supported runtime inputs

The preview builder selects one complete set of originals by SHA-256.
Keep a copy of the files in their own input directory. Use separate output
directories for each build. The two archived releases still target **2.8.42**.

### Wallpaper Engine 2.9.74 · v1.1.0

Use these files for **v1.1.0** and the matching **1.1.0-test.2** runtime. The two Steam EXEs report file version
2.9.0.74. The updated installation retained the previous patched script
(SHA-256 `f02814cbc8c8cce3ce7c995b6e94773b1fbd18e39b5c26a302f339f37830bb73`).
Reversing the previous patch yielded the exact UI base below. A separate clean
Steam installation of 2.9.74 has yet to be verified. Other scripts are rejected.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| wallpaper32.exe | 5,708,248 | `00e95f8b5c63329296d39beaa0d4bd06dc0ce905e3c0576ef5b8562e40b2f28a` |
| wallpaper64.exe | 6,850,520 | `e5260200ee4ff67bc5b9e4fddacbba52b63c4184f57e21439c2933b4101c236e` |
| scripts.js | 1,703,955 | `2682b09461600afa568ab49fef78cca96bdbc09d45c435b69f57565917a1f0be` |

For development, place the three original files side by side. The installer
itself recognizes the retained preview script, DLLs and receipt using the embedded
legacy catalogue. It restores the script in memory before applying
the selected UI language. A previous installer is unnecessary.

### Older preview for Wallpaper Engine 2.9.50

The Steam EXEs report file version 2.9.0.50. Copy these three original files
side by side, taking the UI file from `ui/dist/scripts/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| wallpaper32.exe | 5,704,656 | `c8f4f8bca6300b8e002280b3b9455ba2e88201937e6a263be7dfc065d124cef9` |
| wallpaper64.exe | 6,847,448 | `8d25c14c6f139a964bcc031f4201785cd988c034317cf500650615a8121faa5a` |
| scripts.js | 1,703,955 | `2682b09461600afa568ab49fef78cca96bdbc09d45c435b69f57565917a1f0be` |

### Build and check either 2.9 preview

Run from `Sources`. For the earlier preview, use the 2.9.50 input directory
and separate output directories.

```bash
export PIRS_ZIG=/path/to/zig
export WE_ORIGINALS=/path/to/2.9.74/originals
export WE_BUILD_OUTPUT="$PWD/build-runtime29"
export WE_INSTALLER_BUILD="$PWD/build-installer29"
export WE_TEST_CATALOG="$WE_BUILD_OUTPUT"
python3 tools/build_runtime.py
python3 tools/build_installer.py --preview "$WE_TEST_CATALOG"
node --test tests/startup.test.cjs tests/manual-selection.test.cjs
python3 tests/test_we29_native.py
python3 tests/test_we29_dll.py
python3 tests/test_we29_installer.py
python3 tests/test_installer_gui.py
python3 tests/test_we29_gui.py
```

The self-contained result is `build-installer29/PlaylistResumeSetup-test.exe`.
The preview data includes v1.0.1 so the installer can recognize retained DLLs
and receipts. The published catalogues, root installer and ZIPs stay unchanged.

The first field report in `patches/observed.json` contains a different UI file
of 1,703,648 bytes. The diagnostic command `python3 tools/engine_probe.py DIR`
compares only against that earlier report. The offline HTML comparison recognizes
both revisions. Only the exact set above is eligible for the 2.9.50 test build.

### Regression build for 2.8.42

Repeat the build with the three pinned 2.8.42 originals and separate output
directories. After the two Python build commands, use the following checks.

```bash
node --test tests/*.test.cjs
python3 tests/test_startup_native.py
python3 tests/test_r04_native.py
python3 tests/test_r04_windows_dll.py
python3 tests/test_installer_core.py
python3 tests/test_engine_update.py
python3 tests/test_installer_gui.py
```

Keep all manufacturer files private.

## Build the v1.1.0 installer for Wallpaper Engine 2.9.74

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
Run `python3 tools/package_release.py` from `Sources` to reproduce the standalone
release ZIP and update the SHA-256 files. The package script checks the embedded
installer version and excludes manufacturer files.

The archived 2.8.42 catalogues under `patches/2.8.42/` supply the older test
cases. The regular installer always uses `patches/patches.json` and
`patches/legacy.json`. To test the release itself follow [TESTING.md](TESTING.md).

## Runtime build outputs

The preview build produces both patched EXEs, the patched UI script, both
runtime DLLs, individual intermediate manifests and combined catalogues.
Never include the original or patched manufacturer EXEs or UI bundle in a
source distribution.

The 2.8.42 adapter uses `build_r02.py` and `build_r04.py`. The 2.9.50 and 2.9.74
adapters in `build_we29.py` share the PE writer and DLL build logic. The
selector, playlist group layout, saved settings and UI callbacks are version-specific.

## Adding a future release

Before replacing current patch data, preserve that release in **the same
`legacy.json`**:

1. Copy its version and full `files` list from the previous `patches.json` into a
   new legacy release record. Give it an unused `compatibility_id` and set
   `preview` to `false` for a public release. IDs 1 and 6 are reserved for current
   and partial installations. IDs 10, 11 and 12 are already assigned.
2. Include its installation `receipt`, as returned by
   `tools/patch_catalog.py`'s `load_catalog()['receipt']` for that old release.
   The receipt contains the old project version, engine version and payload
   fingerprint. The reader validates it and serializes its fields canonically.
3. Update the current catalogue and runtime recipes to the new project version.
   Existing `same_as` aliases can refer to the newly archived version. For example,
   the R04 alias refers to version 1.0 and continues to resolve when 1.0 is archived.
4. Update the installer title, Windows version resources and release text for the
   new project version. The catalogue does not automatically rewrite GUI resources.
5. When archiving a localized build, preserve **every** script hash and its
   matching receipt. The test.2 alias uses `localized_receipts` to point to
   the identical current runtime. Before replacing v1.1.0 with different
   runtime bytes, archive all six variants and update that alias. Test
   migration from each locale before shipping.
6. Rebuild and test recognition, direct upgrade and restore for the archived
   version. Run the installer and runtime checks described in [TESTING.md](TESTING.md).

`test_archived_v1_receipt_upgrade_and_restore` simulates this with v1.0 archived
and a later current catalogue. It compiles the actual installation core and
generated payload and checks version recognition, update and direct restore.
