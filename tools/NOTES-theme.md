# Thème UltraStar « Neon » (skin « Nuit »)

Installé dans /userdata/system/configs/ultrastar/ (= ~/.ultrastardx) :
- themes/Neon.ini          : thème (BaseTheme=Modern) — copie de référence = theme/themes/Neon.ini
- themes/Neon/Nuit.ini     : skin (textures ; entrées ajoutées NeonVideoFrame, NeonPanelTop/Bottom, NeonR1, NeonLogo)
- themes/Neon/*.png|jpg    : textures
- fonts/fonts.ini + fonts/Inter/ : police Inter (1re police = interface), Stretch=0.75 partout
- config.ini : Theme=Neon, Skin=Nuit, Color=Violet, LyricsFont=Inter

Règles apprises :
- UltraStar dessine en 800x600 étiré en 16/9 : dessiner chaque texture à l'aspect ÉCRAN
  (largeur x2,4 / hauteur x1,8 par unité virtuelle) puis la redimensionner à la taille de la texture.
- Pochettes/avatars/cadres : W = 0,75 × H.
- Type=Colorized ne change que la teinte (saturation/luminosité gardées) ; Type=Transparent multiplie.
- Ne pas retirer FadeTex de [DefaultFadeButton] (plantage 217). Type=Transparent sur [SongListSelectSong] plante.
- Relancer trop vite après un kill peut planter à l'init OpenGL : attendre quelques secondes.

Outils de ce dossier :
- build-release.sh : fabrique l'archive du thème et la version autonome du service (dossier dist/).
- make_bg.py : fonds 1920x1080 (dégradé nuit, halos néon, vignette, grain). Usage : python3 make_bg.py <dossier>.
- make_tex.py : premières textures (boutons, barres). Plusieurs ont été redessinées ensuite à l'aspect écran :
  les fichiers de theme/themes/Neon/ font foi.
