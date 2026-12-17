[← Back to the README](../../README.md)

# Microphones and hardware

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

UltraStar is played with any gamepad Batocera knows (Xbox and Nintendo layouts, see [Gamepad](options.md#gamepad)).
A **keyboard and mouse** are useful for USDB Syncer (logging in, searching songs) and to type player names.

### Lyrics on a DMD

<p align="center"><img src="../../screenshots/dmd-lyrics.gif" alt="Karaoke lyrics scrolling on a 128x32 DMD" width="640"></p>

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
