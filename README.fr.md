<p align="center"><img src="screenshots/logo.png" alt="UltraStar Karaoké" width="560"></p>

# UltraStar Deluxe pour Batocera — système « Karaoké » et thème Neon

Un service Batocera qui installe [UltraStar Deluxe](https://github.com/UltraStar-Deluxe/USDX) comme un vrai système
**Karaoké** dans EmulationStation, avec ses options réglables depuis le menu du jeu, la manette prise en charge,
et **Neon**, un thème moderne pensé pour les écrans 16/9.

*[English version](README.md)*

![Menu principal du thème Neon](screenshots/menu-principal.png)

| Menu Outils | Options |
|---|---|
| ![Menu Outils](screenshots/menu-outils.png) | ![Options](screenshots/options.png) |
| **Options du jeu** | |
| ![Options du jeu](screenshots/options-jeu.png) | |

Médailles de niveau de l'écran des scores (de « Casserole » à « Ultrastar ») :

![Médailles](screenshots/medailles.png)

## Ce que fait le service

Le service est un petit installateur. À son premier démarrage, il télécharge la dernière release de ce dépôt
(fichiers EmulationStation, lanceur, script des options, thème Neon) et l'installe. À chaque démarrage de Batocera, il :

1. vérifie que le système **Karaoké** est installé dans EmulationStation (`es_systems_ultrastar.cfg`) avec ses
   **options** (`es_features_ultrastar.cfg`) ;
2. crée le dossier des chansons **`/userdata/roms/karaoke`** s'il n'existe pas ;
3. range toutes les données d'UltraStar (configuration, thèmes, scores, avatars) dans
   **`/userdata/system/configs/ultrastar`**, et fait de `~/.ultrastardx` un lien vers ce dossier ;
4. ajoute les réglages de base à `config.ini` (manette activée, français, police Inter, thème Neon)
   **sans jamais écraser une valeur existante** ;
5. installe l'entrée « UltraStar Deluxe » du système Karaoké, avec les touches de la manette (pad2key)
   et **sans décoration** (bezel désactivé) ;
6. en arrière-plan : télécharge la **dernière AppImage** d'UltraStar si elle est plus récente,
   copie les polices de secours depuis l'AppImage, et vérifie s'il existe une **nouvelle release** de ce dépôt.

Le service ne supprime et n'écrase jamais rien d'autre que les fichiers qu'il génère lui-même.
Avant de modifier `config.ini`, il en garde une copie (`config.ini.before-service`, puis `config.ini.bak`).

## Installation

Depuis un autre ordinateur, via le partage réseau de Batocera (`\\BATOCERA\share`), copiez
[`service/ultrastar`](service/ultrastar) dans `system/services/`. Ou en SSH :

```bash
curl -fsSL -o /userdata/system/services/ultrastar \
  https://raw.githubusercontent.com/zognic/ultrastar-batocera/main/service/ultrastar
chmod +x /userdata/system/services/ultrastar
batocera-services enable ultrastar     # au démarrage
batocera-services start ultrastar      # tout de suite
```

L'AppImage (~60 Mo) et le thème se téléchargent en arrière-plan : comptez une minute, puis rechargez la liste
des jeux d'EmulationStation (ou redémarrez). Le journal est dans
`/userdata/system/configs/ultrastar/service.log`.

**Sans internet sur la Batocera** : prenez `ultrastar-standalone` dans la
[dernière release](https://github.com/zognic/ultrastar-batocera/releases/latest). C'est le même service, avec
toute la release intégrée. Renommez-le en `ultrastar` dans `system/services/`. Il ne se remplace pas lui-même lors
d'un `upgrade` : téléchargez le nouveau `ultrastar-standalone` pour le mettre à jour. L'AppImage, elle, doit alors être déposée à
la main dans `/userdata/system/configs/ultrastar/` (puis lien `UltraStarDeluxe.AppImage` vers ce fichier).

Quittez UltraStar avant de lancer le service : il ne touche ni au thème ni à `config.ini` pendant que le jeu tourne.

### Vous utilisiez déjà UltraStar dans Ports ?

- Vos données (`~/.ultrastardx`) sont **déplacées** automatiquement dans `configs/ultrastar` : scores, avatars,
  réglages et thèmes sont conservés. Si `configs/ultrastar/config.ini` existe déjà, rien n'est déplacé
  (le journal l'indique, fusion à faire à la main).
- Vos chansons ne sont **pas** déplacées : mettez-les dans `/userdata/roms/karaoke` (un simple `mv` si elles
  sont sur le même disque).

## Ajouter des chansons

Chaque chanson est un dossier dans `/userdata/roms/karaoke`, avec son fichier `.txt`, l'audio, et si possible
la vidéo et la pochette. [USDB Syncer](https://github.com/bohning/usdb_syncer) télécharge des chansons depuis
[usdb.animux.de](https://usdb.animux.de) : réglez son dossier des chansons sur `roms/karaoke` (directement ou via
le partage réseau). UltraStar retrouve les nouvelles chansons à son prochain lancement.

## Options dans EmulationStation

Sur l'entrée « UltraStar Deluxe » : **Start → Options avancées du jeu**, ou les options du système Karaoké.
Les choix sont écrits dans `config.ini` à chaque lancement. Le choix marqué **(default)** correspond au réglage
d'origine d'UltraStar : inutile de le choisir. Une option laissée sur **Auto** n'est pas modifiée : la valeur réglée dans le jeu est conservée.

Les libellés des options sont en anglais (GAME, SINGING, DISPLAY, SOUND, CONTROLS).

| Menu | Options |
|---|---|
| **Jeu** (GAME) | base de scores, langue, difficulté, tri des chansons, présentation de la liste (liste, roulette, échiquier), regroupement par dossiers, affichage des scores, action après le choix d'une chanson, vérification des chansons au démarrage |
| **Chant** (SINGING) | délai du micro, seuil du micro (bruit de fond), amplification, effet des paroles, lignes de notes, bonus de phrase, score pendant le chant, barre de temps |
| **Affichage** (DISPLAY) | résolution (auto = celle de l'écran), plein écran, images par seconde, thème (Neon, Modern, Deluxe), vidéos, aperçu vidéo, taille de la vidéo, visualisation, fondu entre les écrans |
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

Ce que le thème ne peut pas changer (c'est dans le code d'UltraStar) : couleurs des équipes, reflets du carrousel
des joueurs, indicateur de début de ligne des paroles (cyan en solo), descriptions des modes Fête (en anglais).

## Mises à jour

Une nouvelle release n'est **jamais installée en douce**. Au démarrage, le service écrit seulement dans son journal
qu'une release plus récente existe. Pour l'installer :

```bash
/userdata/system/services/ultrastar upgrade
```

Le service, les fichiers EmulationStation, le lanceur et le thème viennent alors de la même release : ils vont
toujours ensemble. L'ancien thème est sauvegardé dans `configs/ultrastar/backups/`, l'ancien service en
`ultrastar.bak`. Votre `config.ini`, `UltraStar Deluxe.sh.keys` et `gamelist.xml` sont conservés.

Pour installer les nouvelles releases automatiquement au démarrage, ajoutez `karaoke.autoupdate=1` dans
`/userdata/system/batocera.conf`. Seules les releases publiées sont utilisées, jamais la branche `main`.

## Commandes du service

| Commande | Effet |
|---|---|
| `batocera-services start ultrastar` | installation / vérification (comme au démarrage) |
| `/userdata/system/services/ultrastar status` | versions installées et disponibles |
| `/userdata/system/services/ultrastar upgrade` | installe la dernière release |
| `/userdata/system/services/ultrastar update` | cherche une nouvelle AppImage d'UltraStar tout de suite |
| `/userdata/system/services/ultrastar theme` | réinstalle le thème Neon (l'actuel est sauvegardé) |

## Fichiers installés

| Chemin | Contenu |
|---|---|
| `/userdata/system/services/ultrastar` | le service |
| `/userdata/system/configs/emulationstation/es_systems_ultrastar.cfg` | système Karaoké |
| `/userdata/system/configs/emulationstation/es_features_ultrastar.cfg` | options dans ES |
| `/userdata/system/configs/ultrastar/` | AppImage, `config.ini`, thèmes, polices, scores, avatars, `launch.sh`, `apply-options.py`, journal |
| `/userdata/system/.ultrastardx` | lien vers le dossier ci-dessus |
| `/userdata/roms/karaoke/` | chansons, `UltraStar Deluxe.sh` (+ `.keys`), `gamelist.xml` |
| `/userdata/system/batocera.conf` | `karaoke.emulator=sh`, `karaoke.core=sh`, `karaoke.bezel=none`, options choisies |

## Désinstaller

```bash
batocera-services disable ultrastar
rm /userdata/system/services/ultrastar
rm /userdata/system/configs/emulationstation/es_systems_ultrastar.cfg \
   /userdata/system/configs/emulationstation/es_features_ultrastar.cfg
sed -i '/^karaoke\./d' /userdata/system/batocera.conf
```

Les chansons (`roms/karaoke`) et les données (`configs/ultrastar`) restent en place.

## Compatibilité

Testé sur Batocera 45 (x86_64) avec UltraStar Deluxe v2026.12.0 (AppImage Linux officielle).

## Développement

- [`service/ultrastar`](service/ultrastar) : le service installateur.
- [`batocera/`](batocera) : fichiers installés pour Batocera — `es_systems_ultrastar.cfg`, `es_features_ultrastar.cfg`
  (options), `launch.sh` et `apply-options.py` (options → `config.ini`, disposition de la manette), l'entrée
  `UltraStar Deluxe.sh`, son fichier pad2key `.keys` et `gamelist.xml`.
- [`theme/`](theme) : le thème tel qu'il est installé (`themes/Neon.ini`, `themes/Neon/`, `fonts/`, `media/`).
- [`tools/build-release.sh`](tools/build-release.sh) `vX.Y.Z` : fabrique les fichiers de release dans `dist/`
  (`ultrastar-batocera.tar.gz`, `ultrastar-standalone`, et `ultrastar-neon-theme.tar.gz` pour les services v1.0.x).
  `SERVICE_VERSION` dans le service doit correspondre.
- [`tools/NOTES-theme.md`](tools/NOTES-theme.md) : règles apprises en construisant le thème (16/9, types de textures,
  pièges qui font planter UltraStar).
- `tools/make_bg.py`, `tools/make_tex.py` : génération des fonds et des premières textures (Python + Pillow).

## Licences

- Service, thème et outils : **GPL-2.0**, comme UltraStar Deluxe. Le thème Neon est dérivé du thème *Modern*
  d'UltraStar Deluxe (voir [LICENSE](LICENSE)).
- Police Inter : SIL Open Font License 1.1 (`theme/fonts/Inter/LICENSE.txt`).
- UltraStar Deluxe n'est pas inclus : le service télécharge l'AppImage officielle depuis
  [UltraStar-Deluxe/USDX](https://github.com/UltraStar-Deluxe/USDX/releases).
