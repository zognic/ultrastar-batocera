<p align="center"><img src="screenshots/logo.png" alt="UltraStar Karaoké" width="560"></p>

# UltraStar Deluxe pour Batocera

Un karaoké sur la télé, à la manette. Ce service ajoute un système **Karaoké** à Batocera : il installe
[UltraStar Deluxe](https://github.com/UltraStar-Deluxe/USDX), le règle, et le tient à jour.

**[📖 Guide illustré](https://zognic.github.io/ultrastar-batocera/guide/fr.html)** · *[English version](README.md)*

![Menu principal du thème Neon](screenshots/menu-principal.png)

- Tout se joue à la manette, les options sont dans les menus d'EmulationStation
- Trois thèmes pour la télé en 16/9 : Neon, Carbon et Noël
- Vos chansons peuvent apparaître directement dans EmulationStation, comme des jeux
- En option : télécharger des chansons depuis la télé, paroles sur un DMD

## Installer

Il faut : Batocera avec internet, un micro USB, et 5 minutes.

1. Téléchargez [le fichier `ultrastar`](https://raw.githubusercontent.com/zognic/ultrastar-batocera/main/service/ultrastar)
   (clic droit → *Enregistrer le lien sous*, **sans extension** `.txt`).
2. Copiez-le dans **`system/services/`** sur le partage réseau de Batocera
   (`\\BATOCERA\share` sous Windows, `smb://batocera/share` sous macOS et Linux). Créez le dossier s'il manque.
3. Activez-le : **Menu principal → Paramètres système → Services → ULTRASTAR → On**.
4. Redémarrez Batocera et patientez quelques minutes : le système **Karaoké** apparaît.

Autres méthodes (SSH, pacman, sans internet) : [installation avancée](docs/fr/advanced.md).

## Ajouter des chansons

Une chanson = un dossier (`.txt` + audio, et si possible vidéo et pochette) dans **`roms/karaoke`**.
Une chanson d'exemple est déjà là pour essayer.

## Afficher les chansons directement dans EmulationStation

On choisit une chanson dans la liste, on choisit qui chante, on chante, et on revient dans la liste.

1. **Options des jeux → Options avancées par système → Karaoké → Songs → Songs in the list → On**
2. Redémarrez Batocera. **La première fois, redémarrez deux fois** (le service télécharge une version d'UltraStar
   entre les deux, internet nécessaire).

Bon à savoir :

- Sur l'écran « qui chante » : **gauche / droite** choisit un prénom, **A** lance, **B** revient.
- UltraStar Deluxe et USDB Syncer sont les deux premières entrées, et les dossiers des chansons ne sont pas affichés.
- Une chanson sans audio est masquée. Une chanson ajoutée apparaît après un redémarrage.
- Cela demande une [version modifiée d'UltraStar](https://github.com/zognic/USDX/releases), installée par le service (voir plus bas).
  Désactivez l'option et tout revient comme avant.

## Télécharger des chansons depuis la télé

[USDB Syncer](https://github.com/bohning/usdb_syncer) est désactivé par défaut.

1. **Menu principal → Paramètres des jeux → Configuration avancée par système → Karaoké → SONG DOWNLOADER → On**
2. Redémarrez Batocera et patientez quelques minutes (~270 Mo).
3. Lancez **USDB Syncer — Add songs**, connectez-vous avec un compte gratuit [usdb.animux.de](https://usdb.animux.de)
   (*USDB → USDB Login*, un clavier est nécessaire), cherchez, téléchargez.

YouTube bloque après beaucoup de téléchargements d'affilée : allez-y par petits lots. [Tous les détails](docs/fr/songs.md#avec-usdb-syncer-facultatif).

## Mettre à jour

```bash
/userdata/system/services/ultrastar upgrade
```

## Aller plus loin

| Je veux… | Page |
|---|---|
| Régler le jeu, les scores, les boutons de la manette | [Options et manette](docs/fr/options.md) |
| Choisir des micros, afficher les paroles sur un DMD | [Micros et matériel](docs/fr/hardware.md) |
| Changer de thème ou de couleur | [Les thèmes](docs/fr/themes.md) |
| Comprendre USDB Syncer, la chanson d'exemple | [Chansons](docs/fr/songs.md) |
| SSH, pacman, commandes, fichiers, désinstaller | [Installation avancée et technique](docs/fr/advanced.md) |

Testé sur Batocera 45 (x86_64) avec UltraStar Deluxe v2026.12.0 et USDB Syncer v0.27.0.

## Mentions légales

Ce projet n'installe que des logiciels : UltraStar Deluxe et, si vous l'activez, USDB Syncer, tous deux libres et
téléchargés depuis leurs releases officielles. **Il n'héberge, ne fournit et ne distribue aucune chanson**, à part la
[chanson d'exemple](docs/fr/songs.md#chanson-dexemple) du domaine public, téléchargée depuis le dépôt officiel d'UltraStar Deluxe.

La plupart des chansons sont protégées par le droit d'auteur, et les conditions d'utilisation de YouTube
encadrent le téléchargement. **Vous seul êtes responsable** de ce que vous téléchargez et du respect du droit
d'auteur et de ces conditions dans votre pays. Des sources libres existent : les
[chansons Creative Commons](https://github.com/UltraStar-Deluxe/songs) du projet UltraStar Deluxe, ou vos propres
fichiers musicaux transformés en chansons UltraStar.

## Licences

- Service, thème et outils : **GPL-2.0**, comme UltraStar Deluxe. Les thèmes Neon et Carbon sont dérivés du thème *Modern*
  d'UltraStar Deluxe (voir [LICENSE](LICENSE)).
- Police Inter : SIL Open Font License 1.1 (`theme/fonts/Inter/LICENSE.txt`).
- Add-ons d'USDB Syncer (`syncer/addons`) : GPL-3.0-or-later, comme USDB Syncer qu'ils complètent. USDB Syncer et
  deno ne sont pas redistribués ici : le service les télécharge depuis leurs releases GitHub officielles.
- UltraStar Deluxe n'est pas inclus : le service télécharge l'AppImage depuis
  [zognic/USDX](https://github.com/zognic/USDX/releases), un fork du jeu officiel. C'est le jeu officiel avec un seul
  objectif : **lancer une chanson seule directement depuis EmulationStation** et **permettre le choix du profil**
  (le nom) à la manette, sans clavier. Rien d'autre n'est modifié. Des pull requests sont ouvertes côté upstream
  ([n° 1534](https://github.com/UltraStar-Deluxe/USDX/pull/1534), [n° 1535](https://github.com/UltraStar-Deluxe/USDX/pull/1535))
  pour qu'une future version officielle le prenne en charge. En attendant, le fork fusionne automatiquement chaque release officielle.
