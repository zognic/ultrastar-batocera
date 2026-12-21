[← Retour au README](../../README.fr.md)

# Options et manette

## Options dans EmulationStation

Sur l'entrée « UltraStar Deluxe » : **Start → Options avancées du jeu**, ou les options du système Karaoké.
Les choix sont écrits dans `config.ini` à chaque lancement. Le choix marqué **(default)** correspond au réglage
d'origine d'UltraStar : inutile de le choisir. Une option laissée sur **Auto** n'est pas modifiée : la valeur réglée dans le jeu est conservée.

Les libellés des options sont en anglais (GAME, SINGING, DISPLAY, SOUND, CONTROLS).

| Menu | Options |
|---|---|
| **Chansons** (SONGS) | chansons dans la liste (oui / non) |
| **Jeu** (GAME) | base de scores, langue, difficulté, tri des chansons, présentation de la liste (liste, roulette, échiquier), regroupement par dossiers, affichage des scores, action après le choix d'une chanson, quitter sans confirmation (Q), vérification des chansons au démarrage ; avec les chansons dans la liste : demander qui chante, nombre de chanteurs |
| **Chant** (SINGING) | délai du micro, seuil du micro (bruit de fond), amplification, effet des paroles, lignes de notes, bonus de phrase, score pendant le chant, barre de temps |
| **Micros** (MICROPHONES) | le micro de chaque joueur, de 1 à 4 (avec les chansons dans la liste) |
| **Affichage** (DISPLAY) | résolution (auto = celle de l'écran), plein écran, images par seconde, thème (Neon, Carbon, Modern, Deluxe), couleur du thème, vidéos, aperçu vidéo, taille de la vidéo, visualisation, fondu entre les écrans, paroles sur le DMD, leur synchronisation et leur délai |
| **Son** (SOUND) | musique de fond et son volume, volume de l'aperçu, normalisation (ReplayGain) |
| **Contrôles** (CONTROLS) | disposition de la manette (Xbox / Nintendo), manette dans UltraStar, souris |

### Bases de scores

*GAME → Score database* sépare les meilleurs scores et les statistiques : **Main** (`Ultrastar.db`, par défaut),
**Family**, **Party**, **Friends** ou **Practice** (`configs/ultrastar/scores/<nom>.db`, créée à la première utilisation).
Réglez-la pour tout le système, ou pour un seul jeu via *Start → Options avancées du jeu*. Les avatars et les
pochettes restent communs.

### Chansons dans la liste

*SONGS → Songs in the list* (désactivé par défaut ; ou `/userdata/system/services/ultrastar songs on|off`) fait des chansons de
`roms/karaoke` les jeux du système Karaoké : choisissez-en une et elle démarre directement, avec un nom, une pochette, un fanart
et une vidéo pris dans le fichier de la chanson (voir [Pochettes et images](songs.md#pochettes-et-images-dans-la-liste-des-jeux)).

- Il faut la version modifiée d'UltraStar, que le service installe. Si quelque chose manque, le système reste comme avant.
- **UltraStar Deluxe** devient la première entrée de la liste (favori, une seule fois) et les dossiers des chansons ne sont pas affichés.
- Redémarrez EmulationStation après le changement (la première fois, deux fois : le service télécharge la version entre-temps).
- Les options ci-dessous n'apparaissent qu'avec l'option activée.

### Chanteurs et micros (chansons dans la liste)

- **GAME → Ask who sings** : *Always* (par défaut) affiche l'écran « qui chante » avant la chanson, **gauche / droite** choisit un nom
  à la manette, **A** lance, **B** revient. *Never* chante tout de suite avec les chanteurs de la dernière session.
- **GAME → Singers** : combien de personnes chantent (1, 2, 3, 4 ou 6). Réglable aussi chanson par chanson.
- **MICROPHONES → Player 1 à 4** : *Automatic* (par défaut) donne les micros USB branchés aux joueurs dans l'ordre ; un adaptateur
  SingStar stéréo donne sa voie gauche au joueur 1 et sa voie droite au joueur 2. Choisissez un micro pour l'imposer, ou *None*.
  L'attribution se fait au lancement d'une chanson de la liste. Un micro branché pour la première fois apparaît dans les choix
  après un redémarrage d'EmulationStation.

## Manette

- **La manette dans UltraStar est activée par défaut** : le service met `Joypad=On` dans `config.ini` s'il manque, et le menu affiche
  *Yes (default)*. Une valeur existante n'est jamais écrasée.
- UltraStar gère la manette nativement : croix et stick droit pour naviguer, **A** pour valider, **B** pour revenir,
  **Y** menu de la chanson, **X** chanson au hasard. Le stick gauche déplace un curseur de souris.
- **Disposition Nintendo** (A à droite, B en bas) : choisissez-la dans *Controls → Gamepad layout*.
  A/B et X/Y sont inversés pour UltraStar seulement, et les icônes d'aide en bas de l'écran suivent.
- Touches ajoutées par pad2key (`roms/karaoke/UltraStar Deluxe.sh.keys`) :

  | Bouton | Touche | Rôle |
  |---|---|---|
  | Start | P | pause / reprise pendant le chant |
  | Select | P | choisir une playlist dans la liste des chansons |
  | L1 / R1 | Page préc. / suiv. | lettre précédente / suivante dans la liste |
  | L2 / R2 | Ctrl + ← / Ctrl + → | reculer / avancer de 5 secondes pendant le chant (passer une longue intro) |
  | L3 (clic stick gauche) | Tab | afficher / masquer l'aide de l'écran |
  | R3 (clic stick droit) | F5 | recharger les chansons (après un ajout) |

  Les raccourcis de Batocera (Hotkey + Start pour quitter, etc.) restent actifs. Le service met ce fichier à jour
  avec les nouvelles releases seulement si vous ne l'avez pas modifié ; un fichier modifié est conservé.
