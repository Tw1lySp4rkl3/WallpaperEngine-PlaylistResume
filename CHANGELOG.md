# Changelog

## v1.1.0 · 2026-12-20 · Wallpaper Engine 2.9.74 (Steam)

- Choose the next wallpaper (−1), replay the last one (0), or show one to five
  opening wallpapers before continuing at the last or the next entry.
- Use the installer, playlist button and preview in German, English, Japanese,
  Simplified Chinese, Polish or Russian.
- Repair the known 2.9.50 UI left behind by a Steam update to 2.9.74.
- Keep the runtime tested in v1.1.0-test.2. Recognize and upgrade its six
  language variants while preserving positions and settings.
- Both earlier public releases, v1.0 and v1.0.1, require Wallpaper Engine 2.8.42.

## v1.1.0-test.2 · Wallpaper Engine 2.9.74

- Support the verified Wallpaper Engine 2.9.74 Steam executables and the
  known UI base. Repair installations that retained the 2.9.50 preview UI.
- Offer German, English, Japanese, Simplified Chinese, Polish and Russian.
  Install applies the chosen language to the playlist button and its dialog.
- Recognize each translated UI and its matching installation receipt.
  Restore the original files without removing playlist positions.
- Identify the retained button after a Steam update in the offline file checker.

## v1.1.0-test · Wallpaper Engine 2.9.50

- Add a separate build for the pinned Wallpaper Engine 2.9.50 Steam files.
- Select the next wallpaper with −1, replay with 0 or start with up to five
  wallpapers and choose whether to replay or skip the last saved row.
- Handle clicks in the new playlist strip and preserve per-monitor checkpoints.
- Recognize remaining v1.0.1 DLLs after Steam updates and separate backups by engine version.
- Keep the original v1.0 and v1.0.1 packages for Wallpaper Engine 2.8.42.

## v1.0.1 - 2026-11-04

- Fix a saved playlist click being replayed at startup and overwriting the latest position.
- Restore the startup sequence of wallpaper 1 followed by the last saved wallpaper.
- Keep the v1.0 and test builds recognizable for direct upgrades and restore.

Supported engine version: Wallpaper Engine 2.8.42 Steam Edition.

## v1.0 - 2026-10-31

- Remember sorted playlist positions separately for each monitor and playlist.
- Play the first wallpaper as an intro, then replay the saved position and continue.
- Keep checkpoints across restarts and loading monitor profiles.
- Choose a new position by clicking an entry in the lower playlist strip.
- Supply a standalone Windows installer with Steam detection, manual directory
  selection, installed-version status, restore, and German/English language selection.
- Preserve supported preview migrations in a single legacy catalogue.
- Publish source, build instructions, tests, and noncommercial license terms.

The public package keeps the tested v1.0 installer and runtime bytes unchanged.
Publication adds documentation, license terms, contribution guidance, and checksums.
Supported engine version: Wallpaper Engine 2.8.42 Steam Edition.
