# PlaylistResume v1.1.0

**Wallpaper Engine 2.9.74 · Steam · Windows · x86 / x64**

[**Download PlaylistResume_v1.1.0.zip**](https://github.com/Tw1lySp4rkl3/WallpaperEngine-PlaylistResume/releases/download/v1.1.0/PlaylistResume_v1.1.0.zip) · [Latest release](https://github.com/Tw1lySp4rkl3/WallpaperEngine-PlaylistResume/releases/latest) · [SHA-256](downloads/SHA256SUMS) · [English](#english) · [Deutsch](#deutsch)

| PlaylistResume | Wallpaper Engine (Steam) | Details |
| --- | --- | --- |
| [v1.1.0](https://github.com/Tw1lySp4rkl3/WallpaperEngine-PlaylistResume/releases/tag/v1.1.0) | **2.9.74** | Windows 2.9.0.74 |
| [v1.0.1](https://github.com/Tw1lySp4rkl3/WallpaperEngine-PlaylistResume/releases/tag/v1.0.1) | 2.8.42 only / nur 2.8.42 | [Older instructions](https://github.com/Tw1lySp4rkl3/WallpaperEngine-PlaylistResume/blob/v1.0.1/README.md) |
| [v1.0](https://github.com/Tw1lySp4rkl3/WallpaperEngine-PlaylistResume/releases/tag/v1.0) | 2.8.42 only / nur 2.8.42 | [Older instructions](https://github.com/Tw1lySp4rkl3/WallpaperEngine-PlaylistResume/blob/v1.0/README.md) |

**Deutsch · English · 日本語 · 简体中文 · Polski · Русский**

## English

Start with your favourite wallpaper, then pick up your playlist where you left off.
You can also resume straight away or skip the last wallpaper. PlaylistResume
remembers your position for each monitor and ordered playlist. The resumed
wallpaper gets a full timer interval.

### Install or update

1. Download and extract **PlaylistResume_v1.1.0.zip** under **Assets**. All required mod files are included.
2. Fully exit Wallpaper Engine using its system tray icon. Leave any existing mod files in place.
3. Run **PlaylistResumeSetup.exe**. Select your language and the `wallpaper_engine` folder containing both EXEs.
4. Choose **Install**, including when repair is offered. Start Wallpaper Engine when setup finishes.
5. Open a **sorted, timer-based playlist**. Choose **Configure startup …**, select a mode, click **Apply** and confirm the playlist settings. Save your monitor profile again if you use one.

The installer language also controls the PlaylistResume button and dialog.
To switch later, exit Wallpaper Engine and install again in your preferred language.
The rest of Wallpaper Engine keeps its own language.

### Playback

With **−1**, start on the next wallpaper. With **0**, replay the last one.
Choose **1–5** to play that many entries from the start before resuming.
Select **Last wallpaper** or **Next wallpaper** to decide where to continue.
The example position in the preview is for illustration. To change the actual
position, click a wallpaper in the lower playlist strip. The playlist wraps
to the beginning after the final entry. Shuffle and day/night modes keep
their native behaviour.

### Compatibility and removal

Steam updates may replace the EXEs while leaving the button visible. Check
the status in the matching installer. This release requires the exact
[verified files](docs/BUILD.md) for 2.9.74. The supported UI base was recovered
from a retained 2.9.50 preview script. A fresh Steam installation with a
different UI file will be rejected. Leave unknown files unchanged.

To remove the mod, fully exit Wallpaper Engine and choose **Restore original**
in this installer. Saved positions and settings are retained. Changing the
order, file paths, presets or monitor ID can create a new playlist identity.

## Deutsch

Bei langen Playlists kommst du oft nur bis zu denselben ersten Bildern. Mit
PlaylistResume kannst du dich beim Start von deinem Lieblingswallpaper begrüßen
lassen und danach an der gespeicherten Stelle weiterschauen. Auf Wunsch geht
es gleich mit dem letzten oder nächsten Bild los. Die Position wird pro Monitor
und Playlist gespeichert. Nach dem Neustart läuft das volle Zeitintervall.

### Installation und Update

1. Unter **Assets** die Datei **PlaylistResume_v1.1.0.zip** herunterladen und entpacken. Eine frühere Version brauchst du nicht.
2. Wallpaper Engine über das Symbol neben der Uhr ganz beenden. Vorhandene Mod-Dateien im Ordner lassen.
3. **PlaylistResumeSetup.exe** starten. Sprache und den Ordner `wallpaper_engine` mit beiden EXE-Dateien auswählen.
4. Auf **Installieren** klicken, auch bei „Reparatur möglich“. Anschließend Wallpaper Engine starten.
5. Die Einstellungen einer **zeitgesteuerten, sortierten Playlist** öffnen. Unter **Startverhalten konfigurieren …** den Regler einstellen, auf **Übernehmen** klicken und die Playlist-Einstellungen bestätigen. Falls du ein Monitorprofil nutzt, speichere es erneut.

Die gewählte Sprache gilt auch für unseren Button und den Dialog. Zum Wechseln
Wallpaper Engine beenden, im Installer die neue Sprache auswählen und erneut
installieren. Wallpaper Engine selbst behält seine Sprache.

### Was passiert nach dem Neustart?

Mit **−1** geht es direkt zum nächsten Bild, mit **0** siehst du das letzte
Bild erneut. Bei **1 bis 5** laufen zuerst entsprechend viele Bilder vom Anfang
der Playlist. Danach geht es je nach Auswahl beim letzten oder nächsten Bild
weiter. Die Vorschau zeigt nur ein Beispiel. Die tatsächliche Position änderst
du mit einem Klick in der unteren Playlist-Leiste. Nach dem letzten Eintrag
folgt wieder Bild 1. Zufallswiedergabe und Tag/Nacht bleiben unverändert.

### Kompatibilität und Deinstallation

Steam kann beim Update beide EXEs ersetzen. Der Button kann dabei sichtbar
bleiben, obwohl der Mod inaktiv ist. Prüfe den Status im passenden Installer.
Diese Ausgabe unterstützt die [geprüften Dateien](docs/BUILD.md) für 2.9.74.
Die verwendete Oberfläche ließ sich aus der verbliebenen Testversion für
2.9.50 rekonstruieren. Bei einer abweichenden `scripts.js` sperrt der Installer
die Installation, auch wenn beide EXEs passen.

Zum Entfernen Wallpaper Engine beenden und **Original wiederherstellen** wählen.
Positionen und Einstellungen bleiben erhalten. Änderungen an Reihenfolge, Pfaden,
Voreinstellungen oder Monitor-ID können zu einer neuen Playlist-Zuordnung führen.

### Last shown / Zuletzt lief · 8

| Slider / Regler | Replay / Letztes Bild | Skip / Nächstes Bild |
| --- | --- | --- |
| −1 | — | **9 → 10** |
| 0 | **8 → 9** | — |
| 1 | 1 → 8 → 9 | 1 → 9 → 10 |
| 2 | 1 → 2 → 8 → 9 | 1 → 2 → 9 → 10 |
| 3 | 1 → 2 → 3 → 8 → 9 | 1 → 2 → 3 → 9 → 10 |
| 4 | 1 → 2 → 3 → 4 → 8 → 9 | 1 → 2 → 3 → 4 → 9 → 10 |
| 5 | 1 → 2 → 3 → 4 → 5 → 8 → 9 | 1 → 2 → 3 → 4 → 5 → 9 → 10 |

The startup wallpapers leave the saved position intact. The playlist wraps
after its last entry. Clicking a row during startup takes priority.

Die Startbilder überschreiben die gespeicherte Position nicht. Nach dem
letzten Eintrag folgt Bild 1. Ein Klick in die Playlist hat Vorrang.

## Files and verification / Dateien und Prüfung

- [Interactive demo and local file check / Vorschau und lokaler Dateivergleich](https://raw.githubusercontent.com/Tw1lySp4rkl3/WallpaperEngine-PlaylistResume/main/docs/PlaylistResume-Test.html) · Save the HTML and open it locally. Die HTML-Datei speichern und im Browser öffnen.
- [ZIP checksums](downloads/SHA256SUMS) · [Installer checksum](SHA256SUMS) · [Changelog](CHANGELOG.md)
- [Build](docs/BUILD.md) · [Architecture](docs/ARCHITECTURE.md) · [Tests](docs/TESTING.md) · [Contributing](CONTRIBUTING.md)

The unsigned installer updates both EXEs and the UI script locally, adds two
DLLs and backs up the originals under `playlist-resume-backup/2.9.74/`.
The runtime files match the Windows-tested **1.1.0-test.2** build. The release
installer also recognizes its installation receipts in all six languages.

Der unsignierte Installer ändert beide EXEs und die Benutzeroberfläche vor Ort,
ergänzt zwei DLLs und sichert die Originale in `playlist-resume-backup/2.9.74/`.
Die Wiedergabedateien entsprechen der unter Windows getesteten Version
**1.1.0-test.2**. Das Setup erkennt die Testinstallation in allen sechs Sprachen.

## License / Lizenz

Unofficial community project for personal, noncommercial use. Commercial use
and independent distribution require separate permission. Contributions are welcome.

Inoffizielles Community-Projekt zur privaten, nicht kommerziellen Nutzung.
Kommerzielle Nutzung und eigenständige Weiterverbreitung erfordern eine gesonderte
Erlaubnis. Beiträge sind willkommen.

[License / Lizenz](LICENSE) · [Third-party notices / Hinweise zu Fremdmaterial](THIRD_PARTY_NOTICES.md)
