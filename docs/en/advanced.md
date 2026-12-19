[← Back to the README](../../README.md)

# Advanced install and internals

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
   "USDB Syncer — Add songs" entry (see [With USDB Syncer](songs.md#with-usdb-syncer-optional)).

The service never deletes or overwrites anything except the files it generates itself.
Before changing `config.ini`, it keeps a copy (`config.ini.before-service`, then `config.ini.bak`).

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

The UltraStar AppImage (built from the [zognic/USDX](https://github.com/zognic/USDX) fork, which merges each official release) and USDB Syncer (if turned on) are programs from other projects: the service installs their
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

## Development

- [`service/ultrastar`](../../service/ultrastar): the installer service.
- [`batocera/`](../../batocera): files installed for Batocera — `es_systems_ultrastar.cfg`, `es_features_ultrastar.cfg`
  (options), `launch.sh` and `apply-options.py` (options → `config.ini`, gamepad layout), the
  `UltraStar Deluxe.sh` entry, its pad2key `.keys` file and `gamelist.xml`.
- [`syncer/`](../../syncer): USDB Syncer integration — `launch.sh`, the `USDB Syncer.sh` entry and its `.keys` file,
  `gamelist-entry.xml` (added to an existing `gamelist.xml`) and the `addons/`.
- [`theme/`](../../theme): the theme as installed (`themes/Neon.ini`, `themes/Neon/`, `themes/Carbon.ini`, `themes/Carbon/`, `fonts/`, `media/`).
- [`tools/build-release.sh`](../../tools/build-release.sh) `vX.Y.Z`: builds the release files in `dist/`
  (`ultrastar-batocera.tar.gz`, `ultrastar-standalone`, and `ultrastar-neon-theme.tar.gz` for v1.0.x services).
  `SERVICE_VERSION` in the service must match.
- [`pacman/`](../../pacman) and [`tools/build-pacman.py`](../../tools/build-pacman.py): the `ultrastar-deluxe` package
  (the service + a batoexec file that turns it on / off) and its repository database, built in `dist/pacman/`;
  [`tools/publish-pacman.sh`](../../tools/publish-pacman.sh) publishes them to the `gh-pages` branch. After each
  release: `python3 tools/build-pacman.py && tools/publish-pacman.sh`.
- [`tools/NOTES-theme.md`](../../tools/NOTES-theme.md): what was learned while building the theme (16:9, texture types,
  settings that crash UltraStar).
- `tools/make_bg.py`, `tools/make_tex.py`: generate the backgrounds and the first textures (Python + Pillow).
- `tools/make_icons.py`: redraws the icons in one flat line style (help-bar keys, song badges, default cover
  and avatar, pause screen, party trophy). Usage: `python3 tools/make_icons.py theme/themes/Neon`.
- `tools/make_carbon.py`: generates the Carbon theme from Neon (rerun it after any change to Neon; the release
  build refuses an out-of-date Carbon).
- `tools/make_dmd_gif.py`: draws `screenshots/dmd-lyrics.gif`, a demo song (made-up lyrics) on a 128x32 DMD, with
  the drawing of `dmd-lyrics.py` itself.

The service, its log messages and the EmulationStation options are in English.
