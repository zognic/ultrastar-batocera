[← Back to the README](../../README.md)

# Options and gamepad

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
