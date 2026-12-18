#ifndef PR_TARGET_H
#define PR_TARGET_H

/* The regular build embeds the published catalogue. A development build can
 * point at a separate, verified catalogue without touching that release. */
#ifndef PR_VERSION
#define PR_VERSION "1.0.1"
#endif
#ifndef PR_ENGINE_VERSION
#define PR_ENGINE_VERSION "2.8.42"
#endif
#define PR_TITLE "PlaylistResume v" PR_VERSION
#define PR_WIDE_INNER(x) L##x
#define PR_WIDE(x) PR_WIDE_INNER(x)
#define PR_WTITLE L"PlaylistResume v" PR_WIDE(PR_VERSION)
#define PR_INTRO "Vollständiger Installer für Wallpaper Engine " PR_ENGINE_VERSION " (Steam).\r\nInstalliert den Mod direkt oder aktualisiert eine vorhandene Installation."
#define PR_DETECTED "Wallpaper Engine " PR_ENGINE_VERSION " (Steam): geprüfte Dateien erkannt."
#define PR_UNSUPPORTED "Wallpaper Engine " OBSERVED_ENGINE " erkannt (Dateiversion " OBSERVED_FILE_VERSION ")"
#define PR_NO_RECIPE "Dieser Installer unterstützt nur Wallpaper Engine " PR_ENGINE_VERSION ". Die Dateien bleiben unverändert."
#endif
