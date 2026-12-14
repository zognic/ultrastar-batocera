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

Tools in this folder:
- build-release.sh : builds the theme archive and the standalone service (dist/ folder).
- make_bg.py : 1920x1080 backgrounds (night gradient, neon glows, vignette, grain). Usage: python3 make_bg.py <folder>.
- make_tex.py : first textures (buttons, bars). Several were later redrawn at screen aspect:
  the files in theme/themes/Neon/ are the reference.
