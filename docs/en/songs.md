[← Back to the README](../../README.md)

# Example song and adding songs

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

### Adding songs

The service downloads no songs. Put yours in **`/userdata/roms/karaoke`**, one folder per song (the `.txt`
file with its audio, video and cover), then restart EmulationStation or press **R3** (F5) in UltraStar to reload
them. From another computer, that folder is on the Batocera network share (`\\BATOCERA\share\roms\karaoke`).
Free songs: the [Creative Commons songs](https://github.com/UltraStar-Deluxe/songs) of the UltraStar Deluxe project,
or your own music files turned into UltraStar songs.

### Covers and images in the game list

With the option **Songs in the list** on (see [Options](options.md#songs-in-the-list)), every song of `roms/karaoke` is a game
of the Karaoké system, and everything shown about it comes from its **`.txt` file**:

| In the list | Taken from |
|---|---|
| Name | `Artist - Title` (plus "(Duo)" for a duet), from `#ARTIST` and `#TITLE` |
| Genre, year | `#GENRE`, `#YEAR` |
| Cover (image and thumbnail) | the file named by `#COVER` |
| Fanart (background) | the file named by `#BACKGROUND` |
| Video | the file named by `#VIDEO` |

- The files must be in the song's folder.
- **Fallback cover**: with no `#COVER`, or if the file it names is missing, a PNG or JPEG image of the song's folder is the
  cover: one with `[CO]` or `cover` in its name first, otherwise the first one in alphabetical order. The `#BACKGROUND`
  image is never used as a cover.
- A song with no audio file is hidden, and so is a `.txt` that is not a song (it is shown again once the audio is there).
- Nothing is created per song. An entry already in the list is only **completed** where its image, thumbnail or fanart
  is empty: anything already set, your own edits included, is kept. The entry of a deleted `.txt` is removed.
- Nothing is done when the option is off.

### For information: USDB Syncer

[USDB Syncer](https://github.com/bohning/usdb_syncer) is a third-party program, **not part of this project and no
longer installed or updated by the service** (up to v1.12.x it could be). It downloads songs: lyrics from
[usdb.animux.de](https://usdb.animux.de) (free account needed), audio and video from YouTube. It runs on Windows,
macOS and Linux: if you use it, run it on your computer and set its song folder to `roms/karaoke` on the Batocera
network share. Those songs are mostly protected by copyright (see [Legal notice](../../README.md#legal-notice)),
and YouTube limits downloads in a row (*"Sign in to confirm you're not a bot"*): this project does not try to
get around that, and does not support USDB Syncer.

**If you had it installed on Batocera** (v1.3.0 to v1.12.x), the service now removes only what it had generated:
the `USDB Syncer.sh` entry and its keys, its game-list entry, the add-ons it had installed and `karaoke.syncer`.
The program and its data in `/userdata/system/usdb_syncer/` (settings, database, cache) and your songs are left as
they are: delete that folder if you do not need it.
