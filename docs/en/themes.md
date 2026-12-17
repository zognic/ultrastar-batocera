[← Back to the README](../../README.md)

# The themes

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

### The Noël theme

![The Noël theme](../../screenshots/theme-noel.jpg)

Same layout, in a winter version: pine-green night, falling snow, firs and a chalet in fine pixels, and every now and
then Santa's sleigh in the sky. The menu background is a looping video, which UltraStar plays by itself.
Choose it in the Karaoké system options: **DISPLAY → THEME → Noël** (skin **Sapin**, colour **Red**).
It is generated from Neon by `tools/make_noel.py` (Pillow + ffmpeg).

In both themes, the selected buttons, the selected song and the bar at the bottom of the screen follow the
**theme colour**: *DISPLAY → THEME COLOR* in the system options, or *Options → Themes → Color* in UltraStar
(blue, green, pink, red, violet, orange, yellow, brown, black). Neon keeps it bright, Carbon deep, with grey
buttons when not selected. It is generated from Neon by `tools/make_carbon.py`: nothing is taken from
EmulationStation's theme, the fibre pattern and the backgrounds are drawn by the script.

What the themes cannot change (it is in UltraStar's code): team colours, reflections in the player carousel,
the line-start marker next to the lyrics (cyan in solo), the party mode descriptions.
