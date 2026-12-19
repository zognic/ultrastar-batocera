<p align="center"><img src="screenshots/logo.png" alt="UltraStar Karaoké" width="560"></p>

# UltraStar Deluxe for Batocera

Karaoke on the TV, with a gamepad. This service adds a **Karaoké** system to Batocera: it installs
[UltraStar Deluxe](https://github.com/UltraStar-Deluxe/USDX), sets it up and keeps it up to date.

**[📖 Illustrated guide](https://zognic.github.io/ultrastar-batocera/guide/)** · *[Version française](README.fr.md)*

![Neon theme main menu](screenshots/menu-principal.png)

- Played entirely with a gamepad, options in the EmulationStation menus
- Three themes made for 16:9 TVs: Neon, Carbon and Noël (Christmas)
- Your songs can show up directly in EmulationStation, like games
- Optional: download songs from the TV, lyrics on a DMD

## Install

You need: Batocera with internet, a USB microphone, and 5 minutes.

1. Download [the `ultrastar` file](https://raw.githubusercontent.com/zognic/ultrastar-batocera/main/service/ultrastar)
   (right-click → *Save link as*, **with no** `.txt` extension).
2. Copy it into **`system/services/`** on the Batocera network share
   (`\\BATOCERA\share` on Windows, `smb://batocera/share` on macOS and Linux). Create the folder if it is missing.
3. Turn it on: **Main menu → System settings → Services → ULTRASTAR → On**.
4. Restart Batocera and wait a few minutes: the **Karaoké** system appears.

Other ways (SSH, pacman, no internet): [advanced install](docs/en/advanced.md).

## Add songs

One song = one folder (`.txt` + audio, ideally video and cover) in **`roms/karaoke`**.
An example song is already there to try.

## Show the songs directly in EmulationStation

Pick a song in the list, choose who sings, sing, and you are back in the list.

1. **Game settings → Per system advanced configuration → Karaoké → Songs → Songs in the list → On**
2. Restart Batocera. **The first time, restart twice** (the service downloads an UltraStar build in between,
   internet needed).

Good to know:

- On the "who sings" screen: **left / right** picks a name, **A** starts, **B** goes back.
- UltraStar Deluxe and USDB Syncer are the first two entries, and the songs' folders are not shown.
- A song with no audio is hidden. A song you add appears after a restart.
- This needs a [modified UltraStar build](https://github.com/zognic/USDX/releases), installed by the service (see below).
  Turn the option off and everything goes back to how it was.

## Download songs from the TV

[USDB Syncer](https://github.com/bohning/usdb_syncer) is off by default.

1. **Main menu → Game settings → Per system advanced configuration → Karaoké → SONG DOWNLOADER → On**
2. Restart Batocera and wait a few minutes (~270 MB).
3. Start **USDB Syncer — Add songs**, log in with a free [usdb.animux.de](https://usdb.animux.de) account
   (*USDB → USDB Login*, a keyboard is needed), search, download.

YouTube blocks after many downloads in a row: go a few songs at a time. [All the details](docs/en/songs.md#with-usdb-syncer-optional).

## Update

```bash
/userdata/system/services/ultrastar upgrade
```

## Going further

| I want to… | Page |
|---|---|
| Tune the game, the scores, the gamepad buttons | [Options and gamepad](docs/en/options.md) |
| Pick microphones, show lyrics on a DMD | [Microphones and hardware](docs/en/hardware.md) |
| Change the theme or its colour | [The themes](docs/en/themes.md) |
| Understand USDB Syncer, the example song | [Songs](docs/en/songs.md) |
| SSH, pacman, commands, files, uninstall | [Advanced install and internals](docs/en/advanced.md) |

Tested on Batocera 45 (x86_64) with UltraStar Deluxe v2026.12.0 and USDB Syncer v0.27.0.

## Legal notice

This project installs software only: UltraStar Deluxe and, if you turn it on, USDB Syncer, both open source and
downloaded from their official releases. **It does not host, provide or distribute any song**, except the
public-domain [example song](docs/en/songs.md#example-song), downloaded from the official UltraStar Deluxe repository.

Most songs are protected by copyright, and YouTube's terms of service restrict downloading. **You alone are
responsible** for what you download and for respecting copyright and those terms in your country. Free sources
exist: the [Creative Commons songs](https://github.com/UltraStar-Deluxe/songs) of the UltraStar Deluxe project,
or your own music files turned into UltraStar songs.

## Licences

- Service, theme and tools: **GPL-2.0**, like UltraStar Deluxe. The Neon and Carbon themes are derived from UltraStar
  Deluxe's *Modern* theme (see [LICENSE](LICENSE)).
- Inter font: SIL Open Font License 1.1 (`theme/fonts/Inter/LICENSE.txt`).
- USDB Syncer add-ons (`syncer/addons`): GPL-3.0-or-later, like USDB Syncer, which they extend. USDB Syncer and deno
  are not redistributed here: the service downloads them from their official GitHub releases.
- UltraStar Deluxe is not included: the service downloads the AppImage from
  [zognic/USDX](https://github.com/zognic/USDX/releases), a fork of the official game. It is the official game with
  one purpose only: **start a single song directly from EmulationStation** and **let the player pick a profile**
  (the name) with the pad, without a keyboard. Nothing else is changed. Pull requests are open upstream
  ([#1534](https://github.com/UltraStar-Deluxe/USDX/pull/1534), [#1535](https://github.com/UltraStar-Deluxe/USDX/pull/1535))
  so that a future official release supports it. Meanwhile the fork merges every official release automatically.
