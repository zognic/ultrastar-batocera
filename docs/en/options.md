[← Back to the README](../../README.md)

# Options and gamepad

## Options in EmulationStation

On the "UltraStar Deluxe" entry: **Start → Advanced game options**, or the Karaoké system options.
The choices are written to `config.ini` at every launch. The choice marked **(default)** is UltraStar's own default: there is no need to select it.
An option left on **Auto** is not changed: the value set inside the game is kept.

| Menu | Options |
|---|---|
| **Songs** | songs in the list (on / off) |
| **Game** | score database, language, difficulty, song sorting, list style (list, roulette, chessboard), folders, show scores, action after choosing a song, quit without confirmation (Q), check songs at startup; with songs in the list: ask who sings, number of singers |
| **Singing** | microphone delay, microphone threshold (background noise), boost, lyrics effect, note lines, line bonus, score while singing, time bar |
| **Microphones** | the microphone of each player, 1 to 4 |
| **Display** | resolution (auto = screen resolution), fullscreen, max FPS, theme (Neon, Carbon, Modern, Deluxe), theme colour, videos, video preview, video size, visualization, screen fade, lyrics on the DMD, their sync and delay |
| **Sound** | background music and its volume, preview volume, ReplayGain |
| **Controls** | gamepad layout (Xbox / Nintendo), gamepad in UltraStar, mouse |

### Score databases

*Game → Score database* keeps separate high scores and statistics: **Main** (`Ultrastar.db`, the default),
**Family**, **Party**, **Friends** or **Practice** (`configs/ultrastar/scores/<name>.db`, created when first used).
Set it for the whole system, or per game with *Start → Advanced game options*. Avatars and covers stay shared.

### Songs in the list

*Songs → Songs in the list* (off by default; or `/userdata/system/services/ultrastar songs on|off`) makes the songs of
`roms/karaoke` the games of the Karaoké system: pick one and it starts right away, with a name, cover, fanart and video
taken from the song file (see [Covers and images](songs.md#covers-and-images-in-the-game-list)).

- It needs the modified UltraStar build, which the service installs. If anything is missing, the system stays as it was.
- **UltraStar Deluxe** becomes the first entry of the list (a favourite, set once) and the songs' folders are not shown.
- Restart EmulationStation after changing it (the first time, twice: the service downloads the build in between).
- The options below appear only with it on.

### Singers (songs in the list)

- **Game → Ask who sings**: *Always* (default) shows the "who sings" screen before the song, **left / right** picks a name
  with the gamepad, **A** starts, **B** goes back. *Never* sings right away with the singers of the last session.
- **Game → Singers**: how many people sing (1, 2, 3, 4 or 6). Can also be set per song.

### Microphones

Microphones are given to the players **automatically**, with no setting needed:

- **At every launch** (the UltraStar entry or a song), the connected microphones are written to the `[Record]` section of
  `config.ini`: USB microphones go to the players in order, and a stereo SingStar adapter gives its left channel to
  player 1 and its right channel to player 2. If no microphone is connected, UltraStar's own settings are left alone.
- **On a machine with no microphone set yet**, the service does the same when it starts, so they are ready before the
  first launch.
- **Microphones → Player 1 to 4**: *Automatic* (default), or a microphone to force, or *None*. A microphone plugged in
  for the first time appears in the choices after EmulationStation restarts.

## Gamepad

- **Gamepad in UltraStar is on by default**: the service sets `Joypad=On` in `config.ini` when it is missing, and the
  menu shows *Yes (default)*. An existing value is never overwritten.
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
  | R3 (right stick click) | F5 | reload the songs (after adding some) |

  Batocera's own hotkeys (Hotkey + Start to quit, etc.) still work. The service updates this file with new
  releases only if you have not edited it; an edited file is kept.
