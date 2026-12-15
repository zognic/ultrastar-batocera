# UltraStar "Neon" theme (skin "Nuit")

Installed in /userdata/system/configs/ultrastar/ (= ~/.ultrastardx):
- themes/Neon.ini          : theme (BaseTheme=Modern) — reference copy = theme/themes/Neon.ini
- themes/Neon/Nuit.ini     : skin (textures; added entries NeonVideoFrame, NeonPanelTop/Bottom, NeonR1, NeonLogo)
- themes/Neon/*.png|jpg    : textures
- fonts/fonts.ini + fonts/Inter/ : Inter font (first font = interface font), Stretch=0.75 everywhere
- config.ini : Theme=Neon, Skin=Nuit, Color=Violet, LyricsFont=Inter

Lessons learned:
- UltraStar draws in 800x600 and stretches it to 16:9: draw every texture at SCREEN aspect
  (width x2.4 / height x1.8 per virtual unit), then resize it to the texture size.
- Covers / avatars / frames: W = 0.75 × H.
- A section present in Neon.ini replaces the whole Modern section (inheritance is per section).
- Type=Colorized only replaces the hue (saturation and value are kept); Type=Transparent multiplies.
- Do not remove FadeTex from [DefaultFadeButton] (crash, exit 217). Type=Transparent on [SongListSelectSong] crashes.
- Relaunching too quickly after a kill can crash at OpenGL init: wait a few seconds.
- NoAvatar_P* is multiplied by the player's colour (UScreenName.pas): keep it grey.
- Type=Colorized with Color=White keeps grey levels only: a saturated pixel would turn red (hue 0).
  A saturated red, on the other hand, takes the team colour ([party]Joker.png).
- The tournament winner's name is written in Bronze on [tournament]winner.png: keep the plate dark.
- Accent = ColorDark (the colour chosen in Options > Themes > Color, system colours in UThemes.pas
  GetSystemColor) times Int / DInt / SBGInt / SBGDInt (brightness multipliers, also for Transparent
  buttons). Neon: Int 0.85, DInt 0.25 (dark tint). Carbon: Int 0.62, DColor = Gray (exact grey) with
  DInt 0.36 (neutral grey). Type=Colorized only takes the hue: used for [SongListSelectSong] and the
  bottom bars (DefaultBar1/2). An exact grey colour turns a Colorized texture into grey levels.
- fonts.ini is shared by all themes and UltraStar does not check the Font index of a theme: a theme
  that uses a font missing from fonts.ini crashes. Carbon keeps Inter (Font = 0).
- Help-bar icons are 32x30 boxes (1.42 on screen): gamepad buttons are pills (L1, R1, SELECT),
  keyboard keys are rounded squares ([button]c, j, 13, az, ins, del).
- Unused copies of the Modern skin (blue/fall/summer/winter backgrounds, ribbon.mov) were removed
  in v1.7.0: only [bg-load]neon.jpg and [bg-main]neon.jpg are referenced.

Tools in this folder:
- build-release.sh : builds the theme archive and the standalone service (dist/ folder).
- make_bg.py : 1920x1080 backgrounds (night gradient, neon glows, vignette, grain). Usage: python3 make_bg.py <folder>.
- make_tex.py : first textures (buttons, bars). Several were later redrawn at screen aspect:
  the files in theme/themes/Neon/ are the reference.
- make_carbon.py : Carbon theme generated from Neon (colours in Carbon.ini, skin Fibre.ini, purple
  textures recoloured, backgrounds / logo / cover redrawn). Rerun after any change to Neon.
- make_icons.py : icons in one flat line style, drawn at screen aspect (keys, song badges, default
  cover and avatar, pause screen, joker, trophy, winner plate). Usage: python3 make_icons.py <folder>.
