<p align="center"><img src="screenshots/logo.png" alt="UltraStar Karaoké" width="560"></p>

# UltraStar Deluxe for Batocera — "Karaoké" system and Neon theme

A Batocera service that installs [UltraStar Deluxe](https://github.com/UltraStar-Deluxe/USDX) as a real
**Karaoké** system in EmulationStation, with its settings available from the game options menu, gamepad support,
and **Neon**, a modern theme designed for 16:9 screens.

*[Version française](README.fr.md)*

![Neon theme main menu](screenshots/menu-principal.png)

| Tools menu | Options |
|---|---|
| ![Tools menu](screenshots/menu-outils.png) | ![Options](screenshots/options.png) |
| **Game options** | |
| ![Game options](screenshots/options-jeu.png) | |

Rating medals on the score screen (from "Tone Deaf" to "Ultrastar"):

![Medals](screenshots/medailles.png)

> The screenshots show UltraStar in French. The interface language can be changed in the options (see below).

## What the service does

The service is a small installer. On its first start it downloads the latest release of this repository
(EmulationStation files, launcher, options script, Neon theme) and installs it. On every Batocera boot, it:

1. checks that the **Karaoké** system is installed in EmulationStation (`es_systems_ultrastar.cfg`) with its
   **options** (`es_features_ultrastar.cfg`);
2. creates the song folder **`/userdata/roms/karaoke`** if it does not exist;
3. keeps all UltraStar data (configuration, themes, scores, avatars) in
   **`/userdata/system/configs/ultrastar`**, and makes `~/.ultrastardx` a link to that folder;
4. adds base settings to `config.ini` (gamepad enabled, French, Inter font, Neon theme)
   **without ever overwriting an existing value**;
5. installs the "UltraStar Deluxe" entry of the Karaoké system, with gamepad keys (pad2key)
   and **no decoration** (bezel disabled);
6. in the background: downloads the **latest UltraStar AppImage** when a newer one is out,
   copies the fallback fonts from the AppImage, and checks for a **new release** of this repository.

The service never deletes or overwrites anything except the files it generates itself.
Before changing `config.ini`, it keeps a copy (`config.ini.before-service`, then `config.ini.bak`).

## Installation

From another computer, through the Batocera network share (`\\BATOCERA\share`), copy
[`service/ultrastar`](service/ultrastar) into `system/services/`. Or over SSH:

```bash
curl -fsSL -o /userdata/system/services/ultrastar \
  https://raw.githubusercontent.com/zognic/ultrastar-batocera/main/service/ultrastar
chmod +x /userdata/system/services/ultrastar
batocera-services enable ultrastar     # at boot
batocera-services start ultrastar      # right now
```

The AppImage (~60 MB) and the theme download in the background: allow about a minute, then reload the
EmulationStation game list (or reboot). The log is in `/userdata/system/configs/ultrastar/service.log`.

**No internet on the Batocera machine:** take `ultrastar-standalone` from the
[latest release](https://github.com/zognic/ultrastar-batocera/releases/latest). It is the same service with the
whole release built in. Rename it to `ultrastar` in `system/services/`. It does not replace itself on `upgrade`:
download the new `ultrastar-standalone` to update it. The AppImage must then be copied by hand into
`/userdata/system/configs/ultrastar/` (and linked as `UltraStarDeluxe.AppImage`).

Quit UltraStar before running the service: it does not touch the theme or `config.ini` while the game is running.

### Already using UltraStar from Ports?

- Your data (`~/.ultrastardx`) is **moved** automatically into `configs/ultrastar`: scores, avatars, settings and
  themes are kept. If `configs/ultrastar/config.ini` already exists, nothing is moved (the log says so; merge by hand).
- Your songs are **not** moved: put them in `/userdata/roms/karaoke` (a simple `mv` if they are on the same disk).

## Adding songs

Each song is a folder in `/userdata/roms/karaoke`, with its `.txt` file, the audio and, ideally, the video and
cover. [USDB Syncer](https://github.com/bohning/usdb_syncer) downloads songs from
[usdb.animux.de](https://usdb.animux.de): set its song folder to `roms/karaoke` (directly or through the network
share). UltraStar picks up new songs the next time it starts.

## Options in EmulationStation

On the "UltraStar Deluxe" entry: **Start → Advanced game options**, or the Karaoké system options.
The choices are written to `config.ini` at every launch. The choice marked **(default)** is UltraStar's own default: there is no need to select it.
An option left on **Auto** is not changed: the value set inside the game is kept.

| Menu | Options |
|---|---|
| **Game** | score database, language, difficulty, song sorting, list style (list, roulette, chessboard), folders, show scores, action after choosing a song, check songs at startup |
| **Singing** | microphone delay, microphone threshold (background noise), boost, lyrics effect, note lines, line bonus, score while singing, time bar |
| **Display** | resolution (auto = screen resolution), fullscreen, max FPS, theme (Neon, Modern, Deluxe), videos, video preview, video size, visualization, screen fade |
| **Sound** | background music and its volume, preview volume, ReplayGain |
| **Controls** | gamepad layout (Xbox / Nintendo), gamepad in UltraStar, mouse |

### Score databases

*Game → Score database* keeps separate high scores and statistics: **Main** (`Ultrastar.db`, the default),
**Family**, **Party**, **Friends** or **Practice** (`configs/ultrastar/scores/<name>.db`, created when first used).
Set it for the whole system, or per game with *Start → Advanced game options*. Avatars and covers stay shared.

## Gamepad

- UltraStar handles the gamepad natively: d-pad and right stick to move, **A** to confirm, **B** to go back,
  **Y** song menu, **X** random song. The left stick moves a mouse cursor.
- **Nintendo layout** (A on the right, B at the bottom): select it in *Controls → Gamepad layout*.
  A/B and X/Y are swapped for UltraStar only, and the help icons at the bottom of the screen follow.
- Keys added by pad2key (`roms/karaoke/UltraStar Deluxe.sh.keys`):

  | Button | Key | Action |
  |---|---|---|
  | Start | P | pause / play while singing |
  | Select | P | choose a playlist in the song list |
  | L1 / R1 | Page Up / Page Down | previous / next letter in the list |
  | L2 / R2 | Ctrl + ← / Ctrl + → | back / forward 5 seconds while singing (skip a long intro) |
  | L3 (left stick click) | Tab | show / hide the help of the screen |
  | R3 (right stick click) | F5 | reload the songs (after adding some with USDB Syncer) |

  Batocera's own hotkeys (Hotkey + Start to quit, etc.) still work. The service updates this file with new
  releases only if you have not edited it; an edited file is kept.

## The Neon theme

Based on *Modern* (UltraStar's default theme), skin **Nuit**:

- dark purple/pink backgrounds with neon glows, rounded panels and flat buttons;
- **[Inter](https://rsms.me/inter/)** font for the interface and the lyrics;
- 8 songs per screen in the list, framed video preview, "UltraStar Karaoké" logo;
- redrawn notes, gauges, score counter and score column;
- rating medals instead of the animals on the score screen;
- gamepad icons in the help bar at the bottom of the screen;
- **16:9 compensation**: UltraStar draws in 800×600 and stretches the picture. Textures are drawn at the screen's
  proportions, square frames are narrowed, and `fonts.ini` sets every font to `Stretch=0.75`. This `fonts.ini`
  setting applies to all themes: on a 4:3 screen, set `Stretch` back to 1.

Suggested colour for player 1: **Violet** (player screen), so notes and gauges match the theme.

What the theme cannot change (it is in UltraStar's code): team colours, reflections in the player carousel,
the line-start marker next to the lyrics (cyan in solo), the party mode descriptions.

## Updates

A new release is **never installed silently**. At boot, the service only writes in its log that a newer release
is available. Install it with:

```bash
/userdata/system/services/ultrastar upgrade
```

This installs the service, the EmulationStation files, the launcher and the theme from the same release, so they
always match. The previous theme is backed up in `configs/ultrastar/backups/`, the previous service as
`ultrastar.bak`. Your `config.ini`, `UltraStar Deluxe.sh.keys` and `gamelist.xml` are kept.

To install new releases automatically at boot instead, add `karaoke.autoupdate=1` to
`/userdata/system/batocera.conf`. Only published releases are used, never the `main` branch.

## Service commands

| Command | Effect |
|---|---|
| `batocera-services start ultrastar` | install / check (same as at boot) |
| `/userdata/system/services/ultrastar status` | installed and available versions |
| `/userdata/system/services/ultrastar upgrade` | install the latest release |
| `/userdata/system/services/ultrastar update` | look for a new UltraStar AppImage now |
| `/userdata/system/services/ultrastar theme` | reinstall the Neon theme (the current one is backed up) |

## Installed files

| Path | Content |
|---|---|
| `/userdata/system/services/ultrastar` | the service |
| `/userdata/system/configs/emulationstation/es_systems_ultrastar.cfg` | Karaoké system |
| `/userdata/system/configs/emulationstation/es_features_ultrastar.cfg` | options in ES |
| `/userdata/system/configs/ultrastar/` | AppImage, `config.ini`, themes, fonts, scores, avatars, `launch.sh`, `apply-options.py`, log |
| `/userdata/system/.ultrastardx` | link to the folder above |
| `/userdata/roms/karaoke/` | songs, `UltraStar Deluxe.sh` (+ `.keys`), `gamelist.xml` |
| `/userdata/system/batocera.conf` | `karaoke.emulator=sh`, `karaoke.core=sh`, `karaoke.bezel=none`, chosen options |

## Uninstall

```bash
batocera-services disable ultrastar
rm /userdata/system/services/ultrastar
rm /userdata/system/configs/emulationstation/es_systems_ultrastar.cfg \
   /userdata/system/configs/emulationstation/es_features_ultrastar.cfg
sed -i '/^karaoke\./d' /userdata/system/batocera.conf
```

Songs (`roms/karaoke`) and data (`configs/ultrastar`) stay in place.

## Compatibility

Tested on Batocera 45 (x86_64) with UltraStar Deluxe v2026.12.0 (official Linux AppImage).

## Development

- [`service/ultrastar`](service/ultrastar): the installer service.
- [`batocera/`](batocera): files installed for Batocera — `es_systems_ultrastar.cfg`, `es_features_ultrastar.cfg`
  (options), `launch.sh` and `apply-options.py` (options → `config.ini`, gamepad layout), the
  `UltraStar Deluxe.sh` entry, its pad2key `.keys` file and `gamelist.xml`.
- [`theme/`](theme): the theme as installed (`themes/Neon.ini`, `themes/Neon/`, `fonts/`, `media/`).
- [`tools/build-release.sh`](tools/build-release.sh) `vX.Y.Z`: builds the release files in `dist/`
  (`ultrastar-batocera.tar.gz`, `ultrastar-standalone`, and `ultrastar-neon-theme.tar.gz` for v1.0.x services).
  `SERVICE_VERSION` in the service must match.
- [`tools/NOTES-theme.md`](tools/NOTES-theme.md): what was learned while building the theme (16:9, texture types,
  settings that crash UltraStar).
- `tools/make_bg.py`, `tools/make_tex.py`: generate the backgrounds and the first textures (Python + Pillow).

The service, its log messages and the EmulationStation options are in English.

## Licences

- Service, theme and tools: **GPL-2.0**, like UltraStar Deluxe. The Neon theme is derived from UltraStar Deluxe's
  *Modern* theme (see [LICENSE](LICENSE)).
- Inter font: SIL Open Font License 1.1 (`theme/fonts/Inter/LICENSE.txt`).
- UltraStar Deluxe is not included: the service downloads the official AppImage from
  [UltraStar-Deluxe/USDX](https://github.com/UltraStar-Deluxe/USDX/releases).
