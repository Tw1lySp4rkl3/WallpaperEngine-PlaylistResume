# Architecture

## Startup options in v1.1.0

The playlist settings dialog has a button for sorted, timed playlists.
It stages changes until Apply. The example uses an adjustable previous
position and has no access to the saved checkpoint. Only the settings
`resumestart` and `resumenext` are added. The existing `rememberposition`
switch still enables the feature. Apply selects the required native
first-start option and clears the native intro-only option.

The parser accepts integer modes −1 through 5. Codes 1 through 7 in bits
9–11 encode those values. Bit 12 selects the following row after the intro.
Missing or invalid modes default to one startup wallpaper and replay. The row-click
marker in bit 8 and its one-based index in bits 16–31 remain independent.

At first activation on each monitor, −1 selects the successor, wrapping
at the end. Zero repeats the last confirmed row. Positive values play the
first N entries, followed by either the saved row or its successor. At least
one regular row remains for short lists. Without a checkpoint playback
starts at 1. If the final startup row is itself the target, the next change
continues to the following row. A manual selection ends startup immediately.
Temporary startup rows never replace an existing saved checkpoint.

## Wallpaper Engine 2.9.50 and 2.9.74

The engine stores progress in a group vector. For an enabled, sorted timer
playlist the runtime accepts exactly one ordinary group with ID zero. It checks
the group before accessing its index. Day/night groups and unsupported layouts
are left alone. The shared checkpoint key and disk format are unchanged.

The parser stores the mode and skip choice in a byte of alignment padding
before sunrise. The ordinary playlist copy carries that byte into the live
node. A marked click supplies a one-based row in the two padding bytes after
sunset only for the synchronous selection. The adapter translates these fields
into the logical flags described above. Native flags are written one byte at a
time so the adjacent day/night fields remain intact. A UI request is removed
from the configuration copy before the live selection executes.

The 2.9.74 executables use different addresses for the playlist manager and
three x86 JSON operations. The builder selects the adapter by all three input
hashes and checks the original instruction bytes before editing.

## Installer

`Sources/installer/installer_gui.c` creates a standard Win32 window with version,
directory selection, installed status, install, restore and log controls.
`installer_language.c` translates the installer into German, English, Japanese,
Simplified Chinese, Polish and Russian. Language changes redraw the
cached status and existing log without rereading or modifying the engine files.
Windows error codes are retained separately for localized descriptions.

The 2.9.74 release uses `ui/locales.json` for the playlist button and dialog.
Each language has a reversible script recipe and a receipt covering the
corresponding five files. Install selects one recipe. The UI keeps that language
even if Wallpaper Engine changes languages. Restore uses the detected script,
regardless of the current installer selection. A receipt from another known
language triggers repair. Unknown files or receipts block writes.

The Windows adapter handles Unicode paths, Steam registry/library discovery,
process enumeration and file operations. It checks the installer's own directory,
Steam registry paths and `steamapps/libraryfolders.vdf`. A running Wallpaper Engine
or UI process prevents a modifying operation. The installer does not kill processes,
install services, set an autorun entry or use the network.

## Current and legacy data

Two catalogues authorize installation and restoration. The separate
`observed.json` identifies the first reported 2.9.50 file set for diagnostics. All three primary
file sizes and hashes must match the observation. Older DLLs can survive a
Steam update, so they cannot establish compatibility. Legacy recipes for
primary files must reconstruct the target engine's exact original bytes.
Backups for 2.8.42 retain the original folder. Other targets use a separate
subdirectory named after their engine version.


- `patches.json`: the current five runtime recipes and project/engine versions.
- `legacy.json`: all earlier supported releases, their rollback recipes, optional
  installation receipts and aliases to identical payloads.

The schema reader validates both files before generating C data. Each of the
six test.2 receipts is bound to the corresponding localized release recipe
via an alias. The 2.8.42 catalogues in `patches/2.8.42/` are separate regression
fixtures. They are never selected as the installation target for v1.1.0.
The R04 entry is
an alias to 1.0, avoiding duplicate recipes. Earlier releases remain supported for
upgrade and restore. The generated installer embeds the recipes and a legacy
release table; it has no runtime dependency on either JSON file.

Each installed file is checked by exact length and SHA-256. A version receipt is
accepted only if it belongs to the current or a catalogued legacy release.
Status classification also checks the matching release's file set and receipt.
Known mixed installations remain repairable; unknown files or receipts stop the
operation before program changes.

For updates, known old patches are reversed into the original bytes in memory,
then the current recipes are applied. This is a full installation, not a sequence
of earlier patch installers. Restore reconstructs the originals using the matching
recipe and can work without an existing backup directory.

## File transaction

All target data is generated and validated before modifying program files.
Originals and existing state are backed up under `playlist-resume-backup`.
Changed original backups are rejected. Files are prepared using exclusively
created temporary files, flushed, then replaced with `MoveFileExW`.

New DLLs are installed before their users; obsolete DLLs are removed after replacing
the EXEs. Position/log migration and the installation receipt belong to the same
transaction. Commit failures restore the previous state in reverse order; incomplete
rollback is explicitly reported. Restore retains user settings and saved positions.

## Runtime

The two runtime DLLs use Kernel32 and execute within Wallpaper Engine. They do not
need a service, background thread, open settings window or shutdown callback.
Native hooks call `ResumePrepare` before selecting a wallpaper and `ResumeCommit`
after the actual renderer is known.

The startup wallpaper is protected from overwriting the regular checkpoint.
The first regular selection replays the saved wallpaper or advances to its successor,
according to the selected mode. A manual click in the lower playlist strip carries a one-shot
row index at the top level of the selection message. The live selectPlaylist
path reads it from the incoming message and removes it from the copy used for
configuration. Older settings.resumeposition values are ignored by the native
parser and discarded by the UI when loading or serializing playlist settings.
Compatibility prompts recheck that the monitor, list and clicked row are still
current before applying the request. The renderer must match the selected file
and any explicitly named preset before the checkpoint is committed. If the
playlist leaves the preset unspecified, the engine may resolve an effective preset.

The state key combines the monitor ID and ordered file/preset pairs. The binary
`WPRS0001` format contains a header, record count, CRC32 and fixed-size records
with the key, list length, zero-based position and use counter. The runtime supports
up to 512 records, 64 monitor sessions and 64 active call frames. Known earlier
state is migrated without replacing an existing valid neutral state file.

Runtime files:

- `PlaylistResume32.dll`, `PlaylistResume64.dll` in the engine folder.
- `bin/playlist-resume.bin`: saved positions.
- `bin/playlist-resume.log`: runtime event log.
- `bin/playlist-resume-install.json`: project version and payload fingerprint.
