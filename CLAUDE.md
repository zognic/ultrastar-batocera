# ultrastar-batocera — instructions pour Claude

Projet de Julien (GitHub `zognic`) : un service Batocera qui ajoute un système **Karaoké** à EmulationStation
(UltraStar Deluxe + USDB Syncer optionnel) et fournit les thèmes **Neon**, **Carbon** et **Noël** en 16:9.
Dépôt : https://github.com/zognic/ultrastar-batocera (branche `main`, releases `vX.Y.Z`, version actuelle v1.12.1).
Fork du jeu lui-même : https://github.com/zognic/USDX (Pascal ; build « non officiel » utilisé par l'option
*Songs in the list*). PR ouverte upstream : UltraStar-Deluxe/USDX#1535 (choix du nom sans clavier).

## Règles de travail
- Répondre en français avec l'utilisateur. **Le service, ses messages de log, les options ES, les docs `docs/en`
  et le README sont en anglais** ; `README.fr.md` et `docs/fr/` sont la version française : toute modification d'une
  doc se fait dans les deux langues.
- Ne jamais commiter, pousser, publier une release ni `publish-pacman.sh` sans demande explicite de l'utilisateur.
- Tester sur la vraie machine avant toute release : `ssh n100` (banc d'essai habituel) ou `ssh aoostar`
  (AOOSTAR, voir la mémoire `aoostar-batocera`). Sauvegarder avant de modifier un fichier sur la machine ;
  ne jamais écraser chansons, scores ni `config.ini` existants.
- Quitter UltraStar avant de lancer le service ; attendre quelques secondes entre un kill et un relancement
  (crash possible à l'init OpenGL).
- Le service ne supprime et n'écrase que les fichiers qu'il génère lui-même : garder ce principe.
- Pas de secrets dans le dépôt (identifiants USDB saisis par l'utilisateur lui-même).

## Carte du dépôt
| Chemin | Rôle |
|---|---|
| `service/ultrastar` | le service (bash, ~1000 lignes) ; `SERVICE_VERSION=` en tête, `SHIPPED_KEYS` / `SYNCER_SHIPPED_KEYS` = md5 des `.keys` livrés |
| `batocera/` | fichiers installés : `es_systems_ultrastar.cfg`, `es_features_ultrastar*.cfg` (options ES), `launch.sh`, `apply-options.py` (options → `config.ini`, manette), `songs.py` (chansons dans la liste), `mics.py`, `dmd-lyrics.py`, entrée `UltraStar Deluxe.sh` + `.keys` (pad2key), `gamelist.xml`, `batocera-launch/` |
| `syncer/` | intégration USDB Syncer : `launch.sh`, entrée `.sh` + `.keys`, `gamelist-entry.xml`, `addons/*.py` |
| `theme/` | thèmes tels qu'installés : `themes/{Neon,Carbon,Noel}.ini` + dossiers de textures, `fonts/`, `media/` |
| `tools/` | générateurs (Python + Pillow, ffmpeg pour Noël) et scripts de build/publication |
| `pacman/` | paquet `ultrastar-deluxe` (service + batoexec) pour le content downloader |
| `docs/{en,fr}/` | guides (options, hardware, themes, songs, advanced) ; `screenshots/` |

## Thèmes : règle d'or
- **Neon est la source.** Carbon et Noël sont **générés** depuis Neon : après toute modification de Neon, relancer
  `python3 tools/make_carbon.py` et `python3 tools/make_noel.py` ; `build-release.sh` refuse un Carbon/Noël périmé.
  Ne pas retoucher à la main les fichiers de Carbon/Noël (ils seraient écrasés).
- Textures et icônes : `tools/make_bg.py`, `make_tex.py`, `make_icons.py <dossier>` (ex. `theme/themes/Neon`) ;
  les fichiers de `theme/themes/Neon/` font référence.
- **Lire `tools/NOTES-theme.md` avant de toucher à un thème** : 800x600 étiré en 16:9 (textures à l'aspect écran),
  une section d'un thème remplace entièrement celle de Modern, `FadeTex` à ne pas retirer de `[DefaultFadeButton]`,
  `Type=Transparent` sur `[SongListSelectSong]` plante, `fonts.ini` commun à tous les thèmes, `NoAvatar_P*` en gris, etc.
- Les `.ini` de thème ne se vérifient vraiment qu'en lançant le jeu (capture d'écran sur la machine de test).

## Build et release (depuis la racine du dépôt)
1. Incrémenter `SERVICE_VERSION=vX.Y.Z` dans `service/ultrastar` (et la mention de version dans l'en-tête du fichier).
2. Si un fichier `.keys` change : mettre à jour son md5 dans `SHIPPED_KEYS` / `SYNCER_SHIPPED_KEYS` (le build le vérifie).
3. `tools/build-release.sh vX.Y.Z` → `dist/` (`ultrastar-batocera.tar.gz`, `ultrastar-standalone`, `ultrastar-neon-theme.tar.gz`).
   Il vérifie aussi la syntaxe bash/Python/XML/JSON.
4. Après publication de la release GitHub (sur demande) : `python3 tools/build-pacman.py && tools/publish-pacman.sh`.
- Les messages de commit suivent le style existant : phrase courte en anglais (`Songs in the list: …`, `v1.12.1`).
- Le service n'installe jamais une release en silence : `upgrade` manuel ou `karaoke.autoupdate=1`.

## Installation sur la machine de test (sans release)
Copier les fichiers modifiés à la main (`scp`) vers leurs chemins installés (voir `docs/en/advanced.md`, « Installed files »),
puis `batocera-services start ultrastar` ou `/userdata/system/services/ultrastar theme`. Avec un tar depuis le Mac :
`COPYFILE_DISABLE=1 tar` (sinon fichiers AppleDouble `._*`). Sur la machine, `pgrep -f` sans ancrage tue la session SSH.

## Modifier l'application (le jeu)
Le jeu est UltraStar Deluxe (Pascal/Free Pascal). Les changements du jeu se font dans le fork `zognic/USDX`,
cloné dans `~/Documents/USDX` (remotes : `origin` = fork, `upstream` = UltraStar-Deluxe/USDX ; branche par fonctionnalité,
PR upstream quand c'est pertinent ; la branche `batocera` du fork a les ajouts `-song` / `-askplayers`, voir aussi
`player-names-without-keyboard` = PR n° 1535 ; lire `COMPILING.md` et `DEVELOPMENT.md` du fork), pas dans ce dépôt : ici on ne règle que le service,
les options, le lanceur et les thèmes. Les sources du thème dans USDX (`UThemes.pas`, `UScreenName.pas`…) servent de référence.
