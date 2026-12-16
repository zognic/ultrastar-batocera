<p align="center"><img src="screenshots/logo.png" alt="UltraStar Karaoké" width="560"></p>

# UltraStar Deluxe for Batocera — "Karaoké" system, song downloader and Neon theme

A Batocera service that installs [UltraStar Deluxe](https://github.com/UltraStar-Deluxe/USDX) as a real
**Karaoké** system in EmulationStation, with its settings available from the game options menu, gamepad support,
**Neon**, a modern theme designed for 16:9 screens, and, if you turn it on,
[USDB Syncer](https://github.com/bohning/usdb_syncer) to download songs right from the TV.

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
   copies the fallback fonts from the AppImage, and checks for a **new release** of this repository;
7. in the background, **only if you turned it on**: installs or updates **USDB Syncer** and its
   "USDB Syncer — Add songs" entry (see [With USDB Syncer](#with-usdb-syncer-optional)).

The service never deletes or overwrites anything except the files it generates itself.
Before changing `config.ini`, it keeps a copy (`config.ini.before-service`, then `config.ini.bak`).

## Installation

The Batocera machine needs internet. Three steps, without typing any command:

**1. Copy the service file.** On another computer, download [this file](https://raw.githubusercontent.com/zognic/ultrastar-batocera/main/service/ultrastar)
(right-click → *Save link as*). It must be named exactly **`ultrastar`**, with no extension: if the browser
saves `ultrastar.txt`, rename it (show file extensions to check). Open the Batocera network share
(`\\BATOCERA\share` on Windows, `smb://batocera/share` on macOS and Linux) and copy the file into
**`system/services/`** (create the `services` folder if it does not exist).

**2. Turn it on.** In EmulationStation: **Main menu → System settings → Services → ULTRASTAR → On**.

**3. Restart Batocera** (Main menu → Quit → Restart system), then wait a few minutes: the service downloads
UltraStar (~60 MB) and the theme in the background. The **Karaoké** system then appears in EmulationStation
(if not yet: Main menu → Game settings → Update gamelists).

That's it. Optional next steps: [add songs](#adding-songs) and, if you want it,
[turn on USDB Syncer](#with-usdb-syncer-optional). The log is in `/userdata/system/configs/ultrastar/service.log`.

**Over SSH instead** (same result):

```bash
curl -fsSL -o /userdata/system/services/ultrastar https://raw.githubusercontent.com/zognic/ultrastar-batocera/main/service/ultrastar
chmod +x /userdata/system/services/ultrastar
batocera-services enable ultrastar     # at every boot
batocera-services start ultrastar      # right now
```

### Or from Batocera's content downloader (pacman)

This project has its own pacman repository, so UltraStar can be installed like any other package:

1. Through the network share, open **`system/pacman/pacman.conf`** and add at the end:
   ```ini
   [ultrastar-batocera]
   Server = https://zognic.github.io/ultrastar-batocera/pacman
   ```
2. In EmulationStation: **Main menu → Updates & downloads → Content downloader → Misc →
   ultrastar-deluxe → Install**. The package contains the service only: it turns it on and starts it, and the
   service does the rest (allow a few minutes, as above).
3. New versions show up in the same menu (*Update*). Removing the package stops the service, turns it off and
   removes it; songs, scores, settings and the Karaoké system are kept (see [Uninstall](#uninstall) to remove
   them too).

The repository is published on this project's GitHub Pages; it is not Batocera's official store.

**No internet on the Batocera machine:** take `ultrastar-standalone` from the
[latest release](https://github.com/zognic/ultrastar-batocera/releases/latest). It is the same service with the
whole release built in. Rename it to `ultrastar` in `system/services/`. It does not replace itself on `upgrade`:
download the new `ultrastar-standalone` to update it. The AppImage must then be copied by hand into
`/userdata/system/configs/ultrastar/` (and linked as `UltraStarDeluxe.AppImage`). USDB Syncer, if turned on,
needs internet anyway.

Quit UltraStar before running the service: it does not touch the theme or `config.ini` while the game is running.

### Already using UltraStar from Ports?

- Your data (`~/.ultrastardx`) is **moved** automatically into `configs/ultrastar`: scores, avatars, settings and
  themes are kept. If `configs/ultrastar/config.ini` already exists, nothing is moved (the log says so; merge by hand).
- Your songs are **not** moved: put them in `/userdata/roms/karaoke` (a simple `mv` if they are on the same disk).

## Adding songs

Each song is a folder in `/userdata/roms/karaoke`, with its `.txt` file, the audio and, ideally, the video and
cover. UltraStar picks up new songs the next time it starts (or press R3 in the song list).

### Example song

So that a new machine has something to sing right away, the service installs **one example song** on a first
install whose song folder is still empty: **Systemabsturz – Verdächtig** (German, 2019), taken from the official
[UltraStar Deluxe song repository](https://github.com/UltraStar-Deluxe/songs/tree/master/Creative%20Commons/Systemabsturz%20-%20Verd%C3%A4chtig).

It is there **as an example only**, and it is free: its lyrics, audio and background image are in the
**public domain (Creative Commons Zero, [CC0](https://creativecommons.org/publicdomain/zero/1.0/))**, so it can be
used, copied and shared without any condition (details in the song's `license.txt`; the cover is not mentioned
there). The files are downloaded from a fixed version of that repository and checked one by one (SHA-256); this
repository does not redistribute them.

Delete the folder if you do not want it: it is not installed again. A folder that already has songs never gets
it. To install it by hand: `/userdata/system/services/ultrastar example`.

### With USDB Syncer (optional)

[USDB Syncer](https://github.com/bohning/usdb_syncer) is a third-party program that downloads songs:
lyrics from [usdb.animux.de](https://usdb.animux.de) (free account needed), audio and video from YouTube.
**It is off by default**, because those songs are mostly protected by copyright (see [Legal notice](#legal-notice)).

**To turn it on:**
1. In EmulationStation: **Main menu → Game settings → Per system advanced configuration → Karaoké →
   SONG DOWNLOADER → USDB SYNCER (SONG DOWNLOADER) → On**. The option's description says exactly what it does.
2. **Restart Batocera** and wait a few minutes (internet needed, ~270 MB): the service downloads USDB Syncer and
   deno, and adds **"USDB Syncer — Add songs"** to the Karaoké system, set to download into `roms/karaoke`.
   It then keeps them up to date.

Over SSH: `karaoke.syncer=1` in `/userdata/system/batocera.conf`, then `/userdata/system/services/ultrastar syncer`
to install it right away.
Turned back off, USDB Syncer is no longer updated (nothing is deleted: remove `/userdata/system/usdb_syncer` and
the two `USDB Syncer.sh*` files to uninstall it). A machine that already had it (v1.3.0–v1.5.0) keeps it turned on.

- **Controls:** a mouse and keyboard are easiest (a keyboard is needed to log in and search). With a gamepad,
  the left stick moves the mouse, **A** clicks, **B** right-clicks, Start = Enter, Select = Escape, X = Tab.
- **Log in:** *USDB → USDB Login*. Batocera has no system keyring, so the password is **kept in memory only**,
  never written to disk: type it again after each restart of USDB Syncer.
- **Your songs are protected:** "auto update" and "trash remotely deleted songs" are always off, whatever the
  settings say. USDB Syncer only downloads what you select.
- **YouTube limits downloads:** after many downloads in a row it answers *"Sign in to confirm you're not a bot"*
  and the audio is missing. This project does not try to get around that limit: download a few songs at a time,
  and try again later.

Everything of USDB Syncer is in **`/userdata/system/usdb_syncer/`**: the program, deno, its settings
(`config/`), its database, log and add-ons (`data/usdb_syncer/`) and its cache (`cache/`). To back it up or remove
it, that folder is all there is. The settings and database of an earlier install (`~/.config/bohning`,
`~/.local/share/usdb_syncer`) are moved there once.

How it works on Batocera: three small add-ons (in `data/usdb_syncer/addons/`, from [`syncer/addons`](syncer/addons))
provide the in-memory keyring, the TV-friendly window and the song protection. The window opens maximized, in the
Inter font of the UltraStar themes, with taller rows. At its first start USDB Syncer also uses its own dark theme,
in the colour of the UltraStar theme, with a narrow ID column; anything changed afterwards in **View** is kept. The Linux
build of USDB Syncer does not include **deno**, the JavaScript runtime yt-dlp needs for YouTube, so the service
installs the version USDB Syncer is built with in `/userdata/system/usdb_syncer/bin/`.

### From another computer

USDB Syncer also runs on Windows, macOS and Linux: set its song folder to `roms/karaoke` on the Batocera network
share (`\\BATOCERA\share\roms\karaoke`).

## Songs in the list (optional)

By default the Karaoké system has one entry, UltraStar Deluxe, with its own song list. Since v1.11.0 your songs can be
the games of the system instead: pick a song in EmulationStation, choose who sings, sing, and you are back in the list.

Turn it on in **Game settings → Per system advanced configuration → Karaoké → Songs → Songs in the list**, or with
`/userdata/system/services/ultrastar songs on`, then restart Batocera. The first time, the service has to download an
UltraStar build (internet needed) after the first restart, so **restart a second time**.

- UltraStar Deluxe and USDB Syncer move into an **Outils** folder of the system.
- Before each song: who sings. **A** starts, **B** goes back, **left / right on the name** picks a singer without a
  keyboard. If you define name templates in UltraStar, only those names are offered. Option *Ask who sings* to skip it.
- Options per system or per song: number of singers, one microphone per player.
- Songs whose audio file is missing are hidden, and shown again once the audio is there. Songs added later appear
  after a restart.
- To have the songs directly in the list rather than one folder each: **Select → View options → Show folders → only
  if multiple games**.

UltraStar Deluxe has no option to start a given song, so this uses an
[unofficial build of v2026.12.0](https://github.com/zognic/USDX/releases), installed next to the official one and only
used for songs started from the list. Tested on Batocera 45 (x86_64).

Turn the option off (or `ultrastar songs off`) and everything goes back to how it was.

## Options in EmulationStation

On the "UltraStar Deluxe" entry: **Start → Advanced game options**, or the Karaoké system options.
The choices are written to `config.ini` at every launch. The choice marked **(default)** is UltraStar's own default: there is no need to select it.
An option left on **Auto** is not changed: the value set inside the game is kept.

| Menu | Options |
|---|---|
| **Game** | score database, language, difficulty, song sorting, list style (list, roulette, chessboard), folders, show scores, action after choosing a song, quit without confirmation (Q), check songs at startup |
| **Singing** | microphone delay, microphone threshold (background noise), boost, lyrics effect, note lines, line bonus, score while singing, time bar |
| **Display** | resolution (auto = screen resolution), fullscreen, max FPS, theme (Neon, Carbon, Modern, Deluxe), theme colour, videos, video preview, video size, visualization, screen fade, lyrics on the DMD, their sync and delay |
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

## Hardware

### Microphones

**Recommended: SingStar microphones with their USB adapter.** The wired SingStar mics (PS2 / PS3) come with a
small USB adapter that takes **two microphones**. They are cheap second-hand, made for singing games, and need no
driver: Batocera sees the adapter as one USB sound card with one channel per microphone. The
[Open Music Games FAQ](https://open-music-games.org/faq/) confirms that USB SingStar mics work with UltraStar
Deluxe (and Vocaluxe, Performous, Tune Perfect, Melody Mania; not with UltraStar Play for now).

Setting them up in UltraStar, once: **Options → Record** (microphone settings), choose the SingStar adapter, then give its
first channel to player 1 and its second channel to player 2. UltraStar remembers it in `config.ini`.

Other choices mentioned by the same FAQ:

| Players | Microphones |
|---|---|
| 2 | wireless SingStar mics, or the wired mics of *Let's Sing* |
| 3 and more | one wireless USB mic per player, through a USB hub (for instance Lioncast USB mics at home, Phenyx Pro PTU-5000A for bigger events) |
| any | "Any USB mic for karaoke on PC should work" — it is more a matter of budget and kind of event |

A single USB microphone (for example the *Logitech USB Microphone* sold with Rock Band / Guitar Hero) works too,
for one player: it is what this project was tested with.

### Tips

- **Plug the microphones directly into the machine**, without a long extension or an unpowered hub. A USB mic that
  loses contact disappears for a moment and comes back under a new name ("… (2)"), and UltraStar may no longer
  give it to the right player. If that happens, check the cable and the port, then the microphone settings.
- **Avoid Bluetooth** for the microphones and for the sound: the delay makes the scores wrong. Put the TV in
  **Game** mode, and fine-tune *SINGING → MIC DELAY* in the EmulationStation options if notes still seem late.
- In a noisy room, raise *SINGING → MIC THRESHOLD* so that background noise does not count as singing.
- Built-in microphones (laptop, webcam, TV remote) also pick up the music: use a microphone you hold.

### Gamepad, keyboard, mouse

UltraStar is played with any gamepad Batocera knows (Xbox and Nintendo layouts, see [Gamepad](#gamepad)).
A **keyboard and mouse** are useful for USDB Syncer (logging in, searching songs) and to type player names.

### Lyrics on a DMD

<p align="center"><img src="screenshots/dmd-lyrics.gif" alt="Karaoke lyrics scrolling on a 128x32 DMD" width="640"></p>

With a **DMD** (dot-matrix display, 128x32, such as a ZeDMD), the lyrics of the song being sung can scroll on it:
the sung part lights up in colour and the next line is shown below; in duets each singer has a row. During the
intro the title and artist are shown, and the previous picture (the game logo) comes back when the song ends.

1. Turn on the DMD server: *Main menu → System settings → Services → DMD_REAL* (or *DMD_SIMULATOR* to try it
   without a DMD).
2. Turn on *DISPLAY → DMD LYRICS* in the Karaoké system options (off by default).
3. *DISPLAY → DMD LYRICS SYNC* is on *Auto*: the lyrics follow the sound itself. If they still seem a little
   early because of the TV sound delay, adjust *DISPLAY → DMD LYRICS DELAY* (steps of 0.1 s).

UltraStar does not tell other programs what it plays, so `dmd-lyrics.py` watches it: it finds the song from the
audio file UltraStar has open, and the start of the singing when UltraStar reads the song's `.TXT` again. Then it
listens to the sound sent to the TV (never recorded) and matches it against the song's audio file every second
or so: the lyrics stay in time to about a hundredth of a second, also after a pause or a skip with L2 / R2.
*Timing only* does without listening (start of the song and clock). What it detects is written to
`configs/ultrastar/logs/dmd-lyrics.log`.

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

### The Carbon theme

Same layout as Neon, in the spirit of EmulationStation's **Carbon** theme: dark carbon-fibre backgrounds, deep
red accent, light grey text, silver logo. Choose it in the Karaoké system options: **DISPLAY → THEME → Carbon**
(skin **Fibre**, colour **Red**).

In both themes, the selected buttons, the selected song and the bar at the bottom of the screen follow the
**theme colour**: *DISPLAY → THEME COLOR* in the system options, or *Options → Themes → Color* in UltraStar
(blue, green, pink, red, violet, orange, yellow, brown, black). Neon keeps it bright, Carbon deep, with grey
buttons when not selected. It is generated from Neon by `tools/make_carbon.py`: nothing is taken from
EmulationStation's theme, the fibre pattern and the backgrounds are drawn by the script.

What the themes cannot change (it is in UltraStar's code): team colours, reflections in the player carousel,
the line-start marker next to the lyrics (cyan in solo), the party mode descriptions.

## Updates

A new release is **never installed silently**. At boot, the service only writes in its log that a newer release
is available. Install it with:

```bash
/userdata/system/services/ultrastar upgrade
```

This installs the service, the EmulationStation files, the launcher and the theme from the same release, so they
always match. The previous theme is backed up in `configs/ultrastar/backups/` (only when it changes), the previous service as
`configs/ultrastar/backups/ultrastar.service.bak`. Your `config.ini`, `UltraStar Deluxe.sh.keys` and `gamelist.xml` are kept (in `gamelist.xml`, only a description
of UltraStar Deluxe shipped by an earlier release is updated, after a backup; one you wrote stays).

The UltraStar AppImage and USDB Syncer (if turned on) are programs from other projects: the service installs their
latest version at boot (the previous one is kept), and never while they are running. The USDB Syncer launcher, add-ons
and keys are replaced by new releases only if you have not edited them; an edited file is kept (the log says so).

To install new releases automatically at boot instead, add `karaoke.autoupdate=1` to
`/userdata/system/batocera.conf`. Only published releases are used, never the `main` branch.

## Service commands

| Command | Effect |
|---|---|
| `batocera-services start ultrastar` | install / check (same as at boot) |
| `/userdata/system/services/ultrastar status` | installed and available versions |
| `/userdata/system/services/ultrastar upgrade` | install the latest release |
| `/userdata/system/services/ultrastar update` | look for a new UltraStar AppImage and USDB Syncer now |
| `/userdata/system/services/ultrastar example` | install the example song (public domain) |
| `/userdata/system/services/ultrastar syncer` | install / repair USDB Syncer now, if turned on (program, deno, entry, add-ons) |
| `/userdata/system/services/ultrastar theme` | reinstall the Neon and Carbon themes (the current ones are backed up if they differ) |

## Installed files

| Path | Content |
|---|---|
| `/userdata/system/services/ultrastar` | the service |
| `/userdata/system/configs/emulationstation/es_systems_ultrastar.cfg` | Karaoké system |
| `/userdata/system/configs/emulationstation/es_features_ultrastar.cfg` | options in ES |
| `/userdata/system/configs/ultrastar/` | AppImage, `config.ini`, themes, fonts, scores, avatars, `launch.sh`, `apply-options.py`, `dmd-lyrics.py`, logs |
| `/userdata/system/.ultrastardx` | link to the folder above |
| `/userdata/roms/karaoke/` | songs, `UltraStar Deluxe.sh` and `USDB Syncer.sh` (+ `.keys`), `gamelist.xml` |
| `/userdata/system/usdb_syncer/` | all of USDB Syncer: program, `launch.sh`, `bin/deno`, `config/` (settings), `data/usdb_syncer/` (database, log, `addons/`), `cache/` — only if turned on |
| `/userdata/system/batocera.conf` | `karaoke.emulator=sh`, `karaoke.core=sh`, `karaoke.bezel=none`, chosen options |

## Uninstall

```bash
batocera-services disable ultrastar
rm /userdata/system/services/ultrastar
rm /userdata/system/configs/emulationstation/es_systems_ultrastar.cfg \
   /userdata/system/configs/emulationstation/es_features_ultrastar.cfg
sed -i '/^karaoke\./d' /userdata/system/batocera.conf
# USDB Syncer, with its settings and database
rm -r /userdata/system/usdb_syncer "/userdata/roms/karaoke/USDB Syncer.sh" "/userdata/roms/karaoke/USDB Syncer.sh.keys"
```

Songs (`roms/karaoke`) and data (`configs/ultrastar`) stay in place.

## Legal notice

This project installs software only: UltraStar Deluxe and, if you turn it on, USDB Syncer, both open source and
downloaded from their official releases. **It does not host, provide or distribute any song**, except the
public-domain [example song](#example-song), downloaded from the official UltraStar Deluxe repository.

Most songs are protected by copyright, and YouTube's terms of service restrict downloading. **You alone are
responsible** for what you download and for respecting copyright and those terms in your country. Free sources
exist: the [Creative Commons songs](https://github.com/UltraStar-Deluxe/songs) of the UltraStar Deluxe project,
or your own music files turned into UltraStar songs.

## Compatibility

Tested on Batocera 45 (x86_64) with UltraStar Deluxe v2026.12.0 (official Linux AppImage) and USDB Syncer v0.27.0.
USDB Syncer only has an x86_64 Linux build.

## Development

- [`service/ultrastar`](service/ultrastar): the installer service.
- [`batocera/`](batocera): files installed for Batocera — `es_systems_ultrastar.cfg`, `es_features_ultrastar.cfg`
  (options), `launch.sh` and `apply-options.py` (options → `config.ini`, gamepad layout), the
  `UltraStar Deluxe.sh` entry, its pad2key `.keys` file and `gamelist.xml`.
- [`syncer/`](syncer): USDB Syncer integration — `launch.sh`, the `USDB Syncer.sh` entry and its `.keys` file,
  `gamelist-entry.xml` (added to an existing `gamelist.xml`) and the `addons/`.
- [`theme/`](theme): the theme as installed (`themes/Neon.ini`, `themes/Neon/`, `themes/Carbon.ini`, `themes/Carbon/`, `fonts/`, `media/`).
- [`tools/build-release.sh`](tools/build-release.sh) `vX.Y.Z`: builds the release files in `dist/`
  (`ultrastar-batocera.tar.gz`, `ultrastar-standalone`, and `ultrastar-neon-theme.tar.gz` for v1.0.x services).
  `SERVICE_VERSION` in the service must match.
- [`pacman/`](pacman) and [`tools/build-pacman.py`](tools/build-pacman.py): the `ultrastar-deluxe` package
  (the service + a batoexec file that turns it on / off) and its repository database, built in `dist/pacman/`;
  [`tools/publish-pacman.sh`](tools/publish-pacman.sh) publishes them to the `gh-pages` branch. After each
  release: `python3 tools/build-pacman.py && tools/publish-pacman.sh`.
- [`tools/NOTES-theme.md`](tools/NOTES-theme.md): what was learned while building the theme (16:9, texture types,
  settings that crash UltraStar).
- `tools/make_bg.py`, `tools/make_tex.py`: generate the backgrounds and the first textures (Python + Pillow).
- `tools/make_icons.py`: redraws the icons in one flat line style (help-bar keys, song badges, default cover
  and avatar, pause screen, party trophy). Usage: `python3 tools/make_icons.py theme/themes/Neon`.
- `tools/make_carbon.py`: generates the Carbon theme from Neon (rerun it after any change to Neon; the release
  build refuses an out-of-date Carbon).
- `tools/make_dmd_gif.py`: draws `screenshots/dmd-lyrics.gif`, a demo song (made-up lyrics) on a 128x32 DMD, with
  the drawing of `dmd-lyrics.py` itself.

The service, its log messages and the EmulationStation options are in English.

## Licences

- Service, theme and tools: **GPL-2.0**, like UltraStar Deluxe. The Neon and Carbon themes are derived from UltraStar
  Deluxe's *Modern* theme (see [LICENSE](LICENSE)).
- Inter font: SIL Open Font License 1.1 (`theme/fonts/Inter/LICENSE.txt`).
- USDB Syncer add-ons (`syncer/addons`): GPL-3.0-or-later, like USDB Syncer, which they extend. USDB Syncer and deno
  are not redistributed here: the service downloads them from their official GitHub releases.
- UltraStar Deluxe is not included: the service downloads the official AppImage from
  [UltraStar-Deluxe/USDX](https://github.com/UltraStar-Deluxe/USDX/releases).
