[← Retour au README](../../README.fr.md)

# Installation avancée et technique

### Ou depuis le téléchargement de contenu de Batocera (pacman)

Ce projet a son propre dépôt pacman : UltraStar s'installe alors comme n'importe quel paquet.

1. Via le partage réseau, ouvrez **`system/pacman/pacman.conf`** et ajoutez à la fin :
   ```ini
   [ultrastar-batocera]
   Server = https://zognic.github.io/ultrastar-batocera/pacman
   ```
2. Dans EmulationStation : **Menu principal → Mises à jour et téléchargements → Téléchargement de contenu →
   Autre → ultrastar-deluxe → Installer**. Le paquet ne contient que le service : il l'active et le démarre, et le
   service fait le reste (comptez quelques minutes, comme ci-dessus).
3. Les nouvelles versions apparaissent dans le même menu (*Mettre à jour*). Supprimer le paquet arrête le service,
   le désactive et le retire ; les chansons, les scores, les réglages et le système Karaoké sont conservés (voir
   [Désinstaller](#désinstaller) pour les retirer aussi).

Ce dépôt est publié sur les GitHub Pages de ce projet ; ce n'est pas le store officiel de Batocera.

**Sans internet sur la Batocera** : prenez `ultrastar-standalone` dans la
[dernière release](https://github.com/zognic/ultrastar-batocera/releases/latest). C'est le même service, avec
toute la release intégrée. Renommez-le en `ultrastar` dans `system/services/`. Il ne se remplace pas lui-même lors
d'un `upgrade` : téléchargez le nouveau `ultrastar-standalone` pour le mettre à jour. L'AppImage, elle, doit alors être déposée à
la main dans `/userdata/system/configs/ultrastar/` (puis lien `UltraStarDeluxe.AppImage` vers ce fichier).
USDB Syncer, s'il est activé, a de toute façon besoin d'internet.

Quittez UltraStar avant de lancer le service : il ne touche ni au thème ni à `config.ini` pendant que le jeu tourne.

### Vous utilisiez déjà UltraStar dans Ports ?

- Vos données (`~/.ultrastardx`) sont **déplacées** automatiquement dans `configs/ultrastar` : scores, avatars,
  réglages et thèmes sont conservés. Si `configs/ultrastar/config.ini` existe déjà, rien n'est déplacé
  (le journal l'indique, fusion à faire à la main).
- Vos chansons ne sont **pas** déplacées : mettez-les dans `/userdata/roms/karaoke` (un simple `mv` si elles
  sont sur le même disque).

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
   copie les polices de secours depuis l'AppImage, et vérifie s'il existe une **nouvelle release** de ce dépôt ;
7. en arrière-plan, **seulement si vous l'avez activé** : installe ou met à jour **USDB Syncer** et son entrée
   « USDB Syncer — Add songs » (voir [Avec USDB Syncer](songs.md#avec-usdb-syncer-facultatif)).

Le service ne supprime et n'écrase jamais rien d'autre que les fichiers qu'il génère lui-même.
Avant de modifier `config.ini`, il en garde une copie (`config.ini.before-service`, puis `config.ini.bak`).

## Mises à jour

Une nouvelle release n'est **jamais installée en douce**. Au démarrage, le service écrit seulement dans son journal
qu'une release plus récente existe. Pour l'installer :

```bash
/userdata/system/services/ultrastar upgrade
```

Le service, les fichiers EmulationStation, le lanceur et le thème viennent alors de la même release : ils vont
toujours ensemble. L'ancien thème est sauvegardé dans `configs/ultrastar/backups/` (seulement s'il change), l'ancien service en
`configs/ultrastar/backups/ultrastar.service.bak`. Votre `config.ini`, `UltraStar Deluxe.sh.keys` et `gamelist.xml` sont conservés (dans `gamelist.xml`, seule une
description d'UltraStar Deluxe livrée par une version précédente est mise à jour, après sauvegarde ; la vôtre reste).

L'AppImage d'UltraStar (construite depuis le fork [zognic/USDX](https://github.com/zognic/USDX), qui fusionne chaque release officielle) et USDB Syncer (s'il est activé) sont des programmes d'autres projets : le service installe leur dernière
version au démarrage (la précédente est gardée), et jamais pendant qu'ils tournent. Le lanceur, les add-ons et les
touches d'USDB Syncer ne sont remplacés par une nouvelle release que si vous ne les avez pas modifiés ; un fichier
modifié est conservé (le journal l'indique).

Pour installer les nouvelles releases automatiquement au démarrage, ajoutez `karaoke.autoupdate=1` dans
`/userdata/system/batocera.conf`. Seules les releases publiées sont utilisées, jamais la branche `main`.

## Commandes du service

| Commande | Effet |
|---|---|
| `batocera-services start ultrastar` | installation / vérification (comme au démarrage) |
| `/userdata/system/services/ultrastar status` | versions installées et disponibles |
| `/userdata/system/services/ultrastar upgrade` | installe la dernière release |
| `/userdata/system/services/ultrastar update` | cherche une nouvelle AppImage d'UltraStar et un nouvel USDB Syncer tout de suite |
| `/userdata/system/services/ultrastar example` | installe la chanson d'exemple (domaine public) |
| `/userdata/system/services/ultrastar syncer` | installe / répare USDB Syncer tout de suite, s'il est activé (programme, deno, entrée, add-ons) |
| `/userdata/system/services/ultrastar theme` | réinstalle les thèmes Neon et Carbon (les actuels sont sauvegardés s'ils diffèrent) |

## Fichiers installés

| Chemin | Contenu |
|---|---|
| `/userdata/system/services/ultrastar` | le service |
| `/userdata/system/configs/emulationstation/es_systems_ultrastar.cfg` | système Karaoké |
| `/userdata/system/configs/emulationstation/es_features_ultrastar.cfg` | options dans ES |
| `/userdata/system/configs/ultrastar/` | AppImage, `config.ini`, thèmes, polices, scores, avatars, `launch.sh`, `apply-options.py`, `dmd-lyrics.py`, journaux |
| `/userdata/system/.ultrastardx` | lien vers le dossier ci-dessus |
| `/userdata/roms/karaoke/` | chansons, `UltraStar Deluxe.sh` et `USDB Syncer.sh` (+ `.keys`), `gamelist.xml` |
| `/userdata/system/usdb_syncer/` | tout USDB Syncer : programme, `launch.sh`, `bin/deno`, `config/` (réglages), `data/usdb_syncer/` (base, journal, `addons/`), `cache/` — seulement si activé |
| `/userdata/system/batocera.conf` | `karaoke.emulator=sh`, `karaoke.core=sh`, `karaoke.bezel=none`, options choisies |

## Désinstaller

```bash
batocera-services disable ultrastar
rm /userdata/system/services/ultrastar
rm /userdata/system/configs/emulationstation/es_systems_ultrastar.cfg \
   /userdata/system/configs/emulationstation/es_features_ultrastar.cfg
sed -i '/^karaoke\./d' /userdata/system/batocera.conf
# USDB Syncer, avec ses réglages et sa base
rm -r /userdata/system/usdb_syncer "/userdata/roms/karaoke/USDB Syncer.sh" "/userdata/roms/karaoke/USDB Syncer.sh.keys"
```

Les chansons (`roms/karaoke`) et les données (`configs/ultrastar`) restent en place.

## Développement

- [`service/ultrastar`](../../service/ultrastar) : le service installateur.
- [`batocera/`](../../batocera) : fichiers installés pour Batocera — `es_systems_ultrastar.cfg`, `es_features_ultrastar.cfg`
  (options), `launch.sh` et `apply-options.py` (options → `config.ini`, disposition de la manette), l'entrée
  `UltraStar Deluxe.sh`, son fichier pad2key `.keys` et `gamelist.xml`.
- [`syncer/`](../../syncer) : intégration d'USDB Syncer — `launch.sh`, l'entrée `USDB Syncer.sh` et son fichier `.keys`,
  `gamelist-entry.xml` (ajouté à un `gamelist.xml` existant) et les `addons/`.
- [`theme/`](../../theme) : le thème tel qu'il est installé (`themes/Neon.ini`, `themes/Neon/`, `themes/Carbon.ini`, `themes/Carbon/`, `fonts/`, `media/`).
- [`tools/build-release.sh`](../../tools/build-release.sh) `vX.Y.Z` : fabrique les fichiers de release dans `dist/`
  (`ultrastar-batocera.tar.gz`, `ultrastar-standalone`, et `ultrastar-neon-theme.tar.gz` pour les services v1.0.x).
  `SERVICE_VERSION` dans le service doit correspondre.
- [`pacman/`](../../pacman) et [`tools/build-pacman.py`](../../tools/build-pacman.py) : le paquet `ultrastar-deluxe` (le service
  + un fichier batoexec qui l'active / le désactive) et la base du dépôt, fabriqués dans `dist/pacman/` ;
  [`tools/publish-pacman.sh`](../../tools/publish-pacman.sh) les publie sur la branche `gh-pages`. Après chaque release :
  `python3 tools/build-pacman.py && tools/publish-pacman.sh`.
- [`tools/NOTES-theme.md`](../../tools/NOTES-theme.md) : règles apprises en construisant le thème (16/9, types de textures,
  pièges qui font planter UltraStar).
- `tools/make_bg.py`, `tools/make_tex.py` : génération des fonds et des premières textures (Python + Pillow).
- `tools/make_icons.py` : redessine les icônes dans un même style au trait (touches de la barre d'aide, badges des
  chansons, pochette et avatar par défaut, écran de pause, trophée du mode fête). Usage :
  `python3 tools/make_icons.py theme/themes/Neon`.
- `tools/make_carbon.py` : génère le thème Carbon à partir de Neon (à relancer après toute modification de Neon ;
  la construction de la release refuse un Carbon pas à jour).
- `tools/make_dmd_gif.py` : dessine `screenshots/dmd-lyrics.gif`, une chanson de démonstration (paroles inventées)
  sur un DMD 128x32, avec le rendu de `dmd-lyrics.py` lui-même.
