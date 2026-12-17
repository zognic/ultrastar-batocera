[← Retour au README](../../README.fr.md)

# Options et manette

## Options dans EmulationStation

Sur l'entrée « UltraStar Deluxe » : **Start → Options avancées du jeu**, ou les options du système Karaoké.
Les choix sont écrits dans `config.ini` à chaque lancement. Le choix marqué **(default)** correspond au réglage
d'origine d'UltraStar : inutile de le choisir. Une option laissée sur **Auto** n'est pas modifiée : la valeur réglée dans le jeu est conservée.

Les libellés des options sont en anglais (GAME, SINGING, DISPLAY, SOUND, CONTROLS).

| Menu | Options |
|---|---|
| **Jeu** (GAME) | base de scores, langue, difficulté, tri des chansons, présentation de la liste (liste, roulette, échiquier), regroupement par dossiers, affichage des scores, action après le choix d'une chanson, quitter sans confirmation (Q), vérification des chansons au démarrage |
| **Chant** (SINGING) | délai du micro, seuil du micro (bruit de fond), amplification, effet des paroles, lignes de notes, bonus de phrase, score pendant le chant, barre de temps |
| **Affichage** (DISPLAY) | résolution (auto = celle de l'écran), plein écran, images par seconde, thème (Neon, Carbon, Modern, Deluxe), couleur du thème, vidéos, aperçu vidéo, taille de la vidéo, visualisation, fondu entre les écrans, paroles sur le DMD, leur synchronisation et leur délai |
| **Son** (SOUND) | musique de fond et son volume, volume de l'aperçu, normalisation (ReplayGain) |
| **Contrôles** (CONTROLS) | disposition de la manette (Xbox / Nintendo), manette dans UltraStar, souris |

### Bases de scores

*GAME → Score database* sépare les meilleurs scores et les statistiques : **Main** (`Ultrastar.db`, par défaut),
**Family**, **Party**, **Friends** ou **Practice** (`configs/ultrastar/scores/<nom>.db`, créée à la première utilisation).
Réglez-la pour tout le système, ou pour un seul jeu via *Start → Options avancées du jeu*. Les avatars et les
pochettes restent communs.

## Manette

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
  | R3 (clic stick droit) | F5 | recharger les chansons (après un ajout avec USDB Syncer) |

  Les raccourcis de Batocera (Hotkey + Start pour quitter, etc.) restent actifs. Le service met ce fichier à jour
  avec les nouvelles releases seulement si vous ne l'avez pas modifié ; un fichier modifié est conservé.
