[← Back to the README](../../README.md)

# Example song and USDB Syncer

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
**It is off by default**, because those songs are mostly protected by copyright (see [Legal notice](../../README.md#legal-notice)).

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

How it works on Batocera: three small add-ons (in `data/usdb_syncer/addons/`, from [`syncer/addons`](../../syncer/addons))
provide the in-memory keyring, the TV-friendly window and the song protection. The window opens maximized, in the
Inter font of the UltraStar themes, with taller rows. At its first start USDB Syncer also uses its own dark theme,
in the colour of the UltraStar theme, with a narrow ID column; anything changed afterwards in **View** is kept. The Linux
build of USDB Syncer does not include **deno**, the JavaScript runtime yt-dlp needs for YouTube, so the service
installs the version USDB Syncer is built with in `/userdata/system/usdb_syncer/bin/`.

### From another computer

USDB Syncer also runs on Windows, macOS and Linux: set its song folder to `roms/karaoke` on the Batocera network
share (`\\BATOCERA\share\roms\karaoke`).
