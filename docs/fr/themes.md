[← Retour au README](../../README.fr.md)

# Les thèmes

## Le thème Neon

Thème basé sur *Modern* (le thème par défaut d'UltraStar), skin **Nuit** :

- fonds sombres violet/rose avec halos néon, panneaux arrondis et boutons plats ;
- police **[Inter](https://rsms.me/inter/)** pour l'interface et les paroles ;
- liste de 8 chansons par écran, aperçu vidéo encadré, logo « UltraStar Karaoké » ;
- notes, jauges, compteur de points et colonne de score redessinés ;
- médailles de niveau à la place des animaux sur l'écran des scores ;
- icônes de manette dans les aides en bas de l'écran ;
- **compensation du 16/9** : UltraStar dessine en 800×600 puis étire l'image. Les textures sont dessinées aux
  proportions de l'écran, les cadres carrés sont resserrés, et `fonts.ini` règle toutes les polices avec
  `Stretch=0.75`. Ce réglage de `fonts.ini` s'applique à tous les thèmes : en 4/3, remettez `Stretch` à 1.

Couleur conseillée pour le joueur 1 : **Violet** (écran « Mode chanter »), pour accorder notes et jauges au thème.

### Le thème Carbon

Même disposition que Neon, dans l'esprit du thème **Carbon** d'EmulationStation : fonds en fibre de carbone
sombre, accent rouge profond, texte gris clair, logo argenté. Choisissez-le dans les options du système Karaoké :
**DISPLAY → THEME → Carbon** (skin **Fibre**, couleur **Rouge**).

### Le thème Noël

![Le thème Noël](../../screenshots/theme-noel.jpg)

Même disposition, en version hiver : nuit vert sapin, neige qui tombe, sapins et chalet en pixels fins, et de temps en
temps le traîneau du père Noël dans le ciel. Le fond des menus est une vidéo en boucle, qu'UltraStar lit tout seul.
Choisissez-le dans les options du système Karaoké : **DISPLAY → THEME → Noël** (skin **Sapin**, couleur **Rouge**).
Il est généré à partir de Neon par `tools/make_noel.py` (Pillow + ffmpeg).

Dans les deux thèmes, les boutons sélectionnés, la chanson sélectionnée et la barre du bas suivent la **couleur du
thème** : *DISPLAY → THEME COLOR* dans les options du système, ou *Options → Thèmes → Couleur* dans UltraStar
(bleu, vert, rose, rouge, violet, orange, jaune, marron, noir). Neon la garde vive, Carbon profonde, avec des
boutons gris quand ils ne sont pas sélectionnés. Il est généré à partir de Neon par
`tools/make_carbon.py` : rien n'est repris du thème d'EmulationStation, la trame et les fonds sont dessinés par le
script.

Ce que les thèmes ne peuvent pas changer (c'est dans le code d'UltraStar) : couleurs des équipes, reflets du carrousel
des joueurs, indicateur de début de ligne des paroles (cyan en solo), descriptions des modes Fête (en anglais).
