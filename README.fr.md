<p align="center"><img src="screenshots/logo.png" alt="UltraStar Karaoké" width="560"></p>

# UltraStar Deluxe pour Batocera — système « Karaoké », téléchargement de chansons et thème Neon

Un service Batocera qui installe [UltraStar Deluxe](https://github.com/UltraStar-Deluxe/USDX) comme un vrai système
**Karaoké** dans EmulationStation, avec ses options réglables depuis le menu du jeu, la manette prise en charge,
**Neon**, un thème moderne pensé pour les écrans 16/9, et, si vous l'activez,
[USDB Syncer](https://github.com/bohning/usdb_syncer) pour télécharger des chansons directement depuis la télé.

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
   copie les polices de secours depuis l'AppImage, et vérifie s'il existe une **nouvelle release** de ce dépôt ;
7. en arrière-plan, **seulement si vous l'avez activé** : installe ou met à jour **USDB Syncer** et son entrée
   « USDB Syncer — Add songs » (voir [Avec USDB Syncer](#avec-usdb-syncer-facultatif)).

Le service ne supprime et n'écrase jamais rien d'autre que les fichiers qu'il génère lui-même.
Avant de modifier `config.ini`, il en garde une copie (`config.ini.before-service`, puis `config.ini.bak`).

## Installation

La machine Batocera doit avoir internet. Trois étapes, sans taper de commande :

**1. Copiez le fichier du service.** Sur un autre ordinateur, téléchargez [ce fichier](https://raw.githubusercontent.com/zognic/ultrastar-batocera/main/service/ultrastar)
(clic droit → *Enregistrer le lien sous*). Il doit s'appeler exactement **`ultrastar`**, sans extension : si le
navigateur enregistre `ultrastar.txt`, renommez-le (affichez les extensions de fichiers pour vérifier). Ouvrez le
partage réseau de Batocera (`\\BATOCERA\share` sous Windows, `smb://batocera/share` sous macOS et Linux) et
copiez le fichier dans **`system/services/`** (créez le dossier `services` s'il n'existe pas).

**2. Activez-le.** Dans EmulationStation : **Menu principal → Paramètres système → Services → ULTRASTAR → On**
(en anglais : *Main menu → System settings → Services*).

**3. Redémarrez Batocera** (Menu principal → Quitter → Redémarrer), puis patientez quelques minutes : le
service télécharge UltraStar (~60 Mo) et le thème en arrière-plan. Le système **Karaoké** apparaît ensuite dans
EmulationStation (sinon : Menu principal → Paramètres des jeux → Mettre à jour les listes de jeux).

C'est tout. Ensuite, si vous voulez : [ajouter des chansons](#ajouter-des-chansons) et
[activer USDB Syncer](#avec-usdb-syncer-facultatif).

**Ou en SSH** (même résultat) :

```bash
curl -fsSL -o /userdata/system/services/ultrastar https://raw.githubusercontent.com/zognic/ultrastar-batocera/main/service/ultrastar
chmod +x /userdata/system/services/ultrastar
batocera-services enable ultrastar     # à chaque démarrage
batocera-services start ultrastar      # tout de suite
```

Le journal du service est dans `/userdata/system/configs/ultrastar/service.log`.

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

## Ajouter des chansons

Chaque chanson est un dossier dans `/userdata/roms/karaoke`, avec son fichier `.txt`, l'audio, et si possible
la vidéo et la pochette. UltraStar retrouve les nouvelles chansons à son prochain lancement (ou R3 dans la liste).

### Chanson d'exemple

Pour qu'une nouvelle machine ait tout de suite quelque chose à chanter, le service installe **une chanson
d'exemple** lors d'une première installation dont le dossier des chansons est encore vide :
**Systemabsturz – Verdächtig** (allemand, 2019), tirée du
[dépôt officiel de chansons d'UltraStar Deluxe](https://github.com/UltraStar-Deluxe/songs/tree/master/Creative%20Commons/Systemabsturz%20-%20Verd%C3%A4chtig).

Elle est là **uniquement à titre d'exemple**, et elle est libre : ses paroles, son audio et son image de fond sont
dans le **domaine public (Creative Commons Zero, [CC0](https://creativecommons.org/publicdomain/zero/1.0/deed.fr))**.
On peut donc l'utiliser, la copier et la partager sans aucune condition (détails dans le `license.txt` de la
chanson ; la pochette n'y est pas mentionnée). Les fichiers sont téléchargés depuis une version figée de ce dépôt et
vérifiés un par un (SHA-256) ; ce dépôt-ci ne les redistribue pas.

Supprimez son dossier si vous n'en voulez pas : elle n'est pas réinstallée. Un dossier qui contient déjà des
chansons ne la reçoit jamais. Pour l'installer à la main : `/userdata/system/services/ultrastar example`.

### Avec USDB Syncer (facultatif)

[USDB Syncer](https://github.com/bohning/usdb_syncer) est un programme tiers qui télécharge des chansons : les
paroles depuis [usdb.animux.de](https://usdb.animux.de) (compte gratuit nécessaire), l'audio et la vidéo depuis
YouTube. **Il est désactivé par défaut**, car ces chansons sont pour la plupart protégées par le droit d'auteur
(voir [Mentions légales](#mentions-légales)).

**Pour l'activer :**
1. Dans EmulationStation : **Menu principal → Paramètres des jeux → Configuration avancée par système → Karaoké →
   SONG DOWNLOADER → USDB SYNCER (SONG DOWNLOADER) → On**. La description de l'option dit exactement ce qu'elle fait.
2. **Redémarrez Batocera** et patientez quelques minutes (internet nécessaire, ~270 Mo) : le service télécharge
   USDB Syncer et deno, et ajoute **« USDB Syncer — Add songs »** au système Karaoké, réglé pour télécharger dans
   `roms/karaoke`. Il le tient ensuite à jour.

En SSH, c'est `karaoke.syncer=1` dans `/userdata/system/batocera.conf`, puis
`/userdata/system/services/ultrastar syncer` pour l'installer tout de suite.
Désactivé à nouveau, USDB Syncer n'est plus mis à jour (rien n'est supprimé : effacez `/userdata/system/usdb_syncer`
et les deux fichiers `USDB Syncer.sh*` pour le désinstaller). Une machine qui l'avait déjà (v1.3.0 à v1.5.0) le
garde activé.

- **Commandes :** le plus simple est une souris et un clavier (un clavier est nécessaire pour se connecter et
  chercher). À la manette, le stick gauche déplace la souris, **A** clique, **B** fait un clic droit,
  Start = Entrée, Select = Échap, X = Tab.
- **Connexion :** *USDB → USDB Login*. Batocera n'a pas de trousseau système : le mot de passe est **gardé en
  mémoire seulement**, jamais écrit sur le disque. Il faut le retaper à chaque redémarrage d'USDB Syncer.
- **Vos chansons sont protégées :** la mise à jour automatique et la suppression des chansons retirées d'USDB
  sont toujours désactivées, quels que soient les réglages. USDB Syncer ne télécharge que ce que vous choisissez.
- **YouTube limite les téléchargements :** après beaucoup de téléchargements d'affilée, il répond
  *« Sign in to confirm you're not a bot »* et l'audio manque. Ce projet ne cherche pas à contourner cette limite :
  téléchargez quelques chansons à la fois, et réessayez plus tard.
Tout USDB Syncer est dans **`/userdata/system/usdb_syncer/`** : le programme, deno, ses réglages (`config/`), sa
base, son journal et ses add-ons (`data/usdb_syncer/`) et son cache (`cache/`). Pour le sauvegarder ou le supprimer,
il n'y a que ce dossier. Les réglages et la base d'une installation précédente (`~/.config/bohning`,
`~/.local/share/usdb_syncer`) y sont déplacés une fois.

Comment ça marche sur Batocera : trois petits add-ons (dans `data/usdb_syncer/addons/`, venant de
[`syncer/addons`](syncer/addons)) apportent le trousseau en mémoire, la fenêtre adaptée à la télé et la protection
des chansons. La fenêtre s'ouvre agrandie, dans la police Inter des thèmes UltraStar, avec des lignes plus hautes. Au
premier lancement, USDB Syncer prend aussi son propre thème sombre, dans la couleur du thème UltraStar, avec une
colonne ID étroite ; ce qui est changé ensuite dans **View** est gardé. La version Linux d'USDB Syncer n'inclut pas **deno**, le moteur JavaScript dont
yt-dlp a besoin pour YouTube : le service installe la version avec laquelle USDB Syncer est construit dans
`/userdata/system/usdb_syncer/bin/`.

### Depuis un autre ordinateur

USDB Syncer fonctionne aussi sous Windows, macOS et Linux : réglez son dossier des chansons sur `roms/karaoke` du
partage réseau de Batocera (`\\BATOCERA\share\roms\karaoke`).

## Les chansons dans la liste (facultatif)

Par défaut, le système Karaoké a une entrée, UltraStar Deluxe, avec sa propre liste de chansons. Depuis la v1.11.0, vos
chansons peuvent être les jeux du système : on choisit une chanson dans EmulationStation, on choisit qui chante, on
chante, et on est de retour dans la liste.

À activer dans **Options des jeux → Options avancées par système → Karaoké → Songs → Songs in the list**, ou avec
`/userdata/system/services/ultrastar songs on`, puis redémarrez Batocera. La première fois, le service doit télécharger
une version d'UltraStar (internet nécessaire) après le premier redémarrage : **redémarrez une seconde fois**.

- UltraStar Deluxe et USDB Syncer passent dans un dossier **Outils** du système.
- Avant chaque chanson : qui chante. **A** lance, **B** revient, **gauche / droite sur le prénom** choisit un chanteur
  sans clavier. Si vous définissez des prénoms modèles dans UltraStar, seuls ceux-là sont proposés. L'option
  *Ask who sings* permet de sauter cet écran.
- Options par système ou par chanson : nombre de chanteurs, un micro par joueur.
- Les chansons sans fichier audio sont masquées, et réapparaissent quand l'audio est là. Les chansons ajoutées ensuite
  apparaissent après un redémarrage.
- Pour avoir les chansons directement dans la liste plutôt qu'un dossier par chanson : **Select → Options d'affichage →
  Afficher les dossiers → seulement s'il y a plusieurs jeux**.

UltraStar Deluxe n'a pas d'option pour lancer une chanson donnée : ceci utilise une
[version non officielle de la v2026.12.0](https://github.com/zognic/USDX/releases), installée à côté de l'officielle et
utilisée uniquement pour les chansons lancées depuis la liste. Testé sur Batocera 45 (x86_64).

Désactivez l'option (ou `ultrastar songs off`) et tout revient comme avant.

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

## Matériel

### Microphones

**Conseillé : les micros SingStar avec leur adaptateur USB.** Les micros SingStar filaires (PS2 / PS3) sont
livrés avec un petit adaptateur USB qui accueille **deux micros**. On les trouve à bas prix d'occasion, ils sont
faits pour les jeux de chant et ne demandent aucun pilote : Batocera voit l'adaptateur comme une seule carte son
USB, avec un canal par micro. La [FAQ d'Open Music Games](https://open-music-games.org/faq/) confirme que les
micros SingStar USB fonctionnent avec UltraStar Deluxe (ainsi que Vocaluxe, Performous, Tune Perfect et Melody
Mania ; pas avec UltraStar Play pour le moment).

Réglage dans UltraStar, une seule fois : **Options → Micros**, choisissez l'adaptateur SingStar, puis donnez son
premier canal au joueur 1 et son second canal au joueur 2. UltraStar le retient dans `config.ini`.

Autres choix cités par la même FAQ :

| Joueurs | Micros |
|---|---|
| 2 | micros SingStar sans fil, ou micros filaires de *Let's Sing* |
| 3 et plus | un micro USB sans fil par joueur, via un hub USB (par exemple des micros USB Lioncast à la maison, des Phenyx Pro PTU-5000A pour les grandes soirées) |
| tous | « Any USB mic for karaoke on PC should work » : c'est surtout une question de budget et de type de soirée |

Un micro USB seul (par exemple le *Logitech USB Microphone* vendu avec Rock Band / Guitar Hero) fonctionne aussi,
pour un joueur : c'est avec lui que ce projet a été testé.

### Conseils

- **Branchez les micros directement sur la machine**, sans longue rallonge ni hub non alimenté. Un micro USB qui
  perd le contact disparaît un instant puis revient sous un nouveau nom (« … (2) »), et UltraStar peut ne plus
  l'attribuer au bon joueur. Si ça arrive, vérifiez le câble et le port, puis le réglage des micros.
- **Évitez le Bluetooth** pour les micros comme pour le son : le décalage fausse les scores. Mettez la télé en
  mode **Jeu**, et ajustez *SINGING → MIC DELAY* dans les options d'EmulationStation si les notes semblent
  encore en retard.
- Dans une pièce bruyante, montez *SINGING → MIC THRESHOLD* pour que le bruit de fond ne compte pas comme du chant.
- Les micros intégrés (portable, webcam, télécommande) captent aussi la musique : utilisez un micro tenu en main.

### Manette, clavier, souris

UltraStar se joue avec toute manette reconnue par Batocera (dispositions Xbox et Nintendo, voir [Manette](#manette)).
Un **clavier et une souris** sont utiles pour USDB Syncer (connexion, recherche de chansons) et pour saisir les
noms des joueurs.

### Paroles sur un DMD

<p align="center"><img src="screenshots/dmd-lyrics.gif" alt="Paroles de karaoké qui défilent sur un DMD 128x32" width="640"></p>

Avec un **DMD** (afficheur matriciel 128x32, par exemple un ZeDMD), les paroles de la chanson chantée peuvent y
défiler : la partie chantée s'allume en couleur et la ligne suivante s'affiche dessous ; en duo, chaque chanteur a sa
ligne. Pendant l'intro, le titre et l'artiste s'affichent, et l'image d'avant (le logo du jeu) revient à la fin
de la chanson.

1. Activer le serveur DMD : *Menu principal → Paramètres système → Services → DMD_REAL* (ou *DMD_SIMULATOR* pour
   essayer sans DMD).
2. Activer *AFFICHAGE → DMD LYRICS* dans les options du système Karaoké (désactivé par défaut).
3. *AFFICHAGE → DMD LYRICS SYNC* est sur *Auto* : les paroles suivent le son lui-même. Si elles semblent encore un
   peu en avance à cause du retard du son de la télé, régler *AFFICHAGE → DMD LYRICS DELAY* (pas de 0,1 s).

UltraStar ne dit pas aux autres programmes ce qu'il joue : `dmd-lyrics.py` le surveille. Il trouve la chanson grâce
au fichier audio qu'UltraStar a ouvert, et le début du chant quand UltraStar relit le `.TXT` de la chanson. Ensuite,
il écoute le son envoyé à la télé (jamais enregistré) et le compare au fichier audio de la chanson environ chaque
seconde : les paroles restent calées à un centième de seconde près, y compris après une pause ou un saut avec
L2 / R2. *Timing only* se passe de l'écoute (début de la chanson et horloge). Ce qu'il détecte est écrit dans
`configs/ultrastar/logs/dmd-lyrics.log`.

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

Dans les deux thèmes, les boutons sélectionnés, la chanson sélectionnée et la barre du bas suivent la **couleur du
thème** : *DISPLAY → THEME COLOR* dans les options du système, ou *Options → Thèmes → Couleur* dans UltraStar
(bleu, vert, rose, rouge, violet, orange, jaune, marron, noir). Neon la garde vive, Carbon profonde, avec des
boutons gris quand ils ne sont pas sélectionnés. Il est généré à partir de Neon par
`tools/make_carbon.py` : rien n'est repris du thème d'EmulationStation, la trame et les fonds sont dessinés par le
script.

Ce que les thèmes ne peuvent pas changer (c'est dans le code d'UltraStar) : couleurs des équipes, reflets du carrousel
des joueurs, indicateur de début de ligne des paroles (cyan en solo), descriptions des modes Fête (en anglais).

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

L'AppImage d'UltraStar et USDB Syncer (s'il est activé) sont des programmes d'autres projets : le service installe leur dernière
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

## Mentions légales

Ce projet n'installe que des logiciels : UltraStar Deluxe et, si vous l'activez, USDB Syncer, tous deux libres et
téléchargés depuis leurs releases officielles. **Il n'héberge, ne fournit et ne distribue aucune chanson**, à part la
[chanson d'exemple](#chanson-dexemple) du domaine public, téléchargée depuis le dépôt officiel d'UltraStar Deluxe.

La plupart des chansons sont protégées par le droit d'auteur, et les conditions d'utilisation de YouTube
encadrent le téléchargement. **Vous seul êtes responsable** de ce que vous téléchargez et du respect du droit
d'auteur et de ces conditions dans votre pays. Des sources libres existent : les
[chansons Creative Commons](https://github.com/UltraStar-Deluxe/songs) du projet UltraStar Deluxe, ou vos propres
fichiers musicaux transformés en chansons UltraStar.

## Compatibilité

Testé sur Batocera 45 (x86_64) avec UltraStar Deluxe v2026.12.0 (AppImage Linux officielle) et USDB Syncer v0.27.0.
USDB Syncer n'existe sous Linux qu'en x86_64.

## Développement

- [`service/ultrastar`](service/ultrastar) : le service installateur.
- [`batocera/`](batocera) : fichiers installés pour Batocera — `es_systems_ultrastar.cfg`, `es_features_ultrastar.cfg`
  (options), `launch.sh` et `apply-options.py` (options → `config.ini`, disposition de la manette), l'entrée
  `UltraStar Deluxe.sh`, son fichier pad2key `.keys` et `gamelist.xml`.
- [`syncer/`](syncer) : intégration d'USDB Syncer — `launch.sh`, l'entrée `USDB Syncer.sh` et son fichier `.keys`,
  `gamelist-entry.xml` (ajouté à un `gamelist.xml` existant) et les `addons/`.
- [`theme/`](theme) : le thème tel qu'il est installé (`themes/Neon.ini`, `themes/Neon/`, `themes/Carbon.ini`, `themes/Carbon/`, `fonts/`, `media/`).
- [`tools/build-release.sh`](tools/build-release.sh) `vX.Y.Z` : fabrique les fichiers de release dans `dist/`
  (`ultrastar-batocera.tar.gz`, `ultrastar-standalone`, et `ultrastar-neon-theme.tar.gz` pour les services v1.0.x).
  `SERVICE_VERSION` dans le service doit correspondre.
- [`pacman/`](pacman) et [`tools/build-pacman.py`](tools/build-pacman.py) : le paquet `ultrastar-deluxe` (le service
  + un fichier batoexec qui l'active / le désactive) et la base du dépôt, fabriqués dans `dist/pacman/` ;
  [`tools/publish-pacman.sh`](tools/publish-pacman.sh) les publie sur la branche `gh-pages`. Après chaque release :
  `python3 tools/build-pacman.py && tools/publish-pacman.sh`.
- [`tools/NOTES-theme.md`](tools/NOTES-theme.md) : règles apprises en construisant le thème (16/9, types de textures,
  pièges qui font planter UltraStar).
- `tools/make_bg.py`, `tools/make_tex.py` : génération des fonds et des premières textures (Python + Pillow).
- `tools/make_icons.py` : redessine les icônes dans un même style au trait (touches de la barre d'aide, badges des
  chansons, pochette et avatar par défaut, écran de pause, trophée du mode fête). Usage :
  `python3 tools/make_icons.py theme/themes/Neon`.

## Licences

- `tools/make_carbon.py` : génère le thème Carbon à partir de Neon (à relancer après toute modification de Neon ;
  la construction de la release refuse un Carbon pas à jour).
- `tools/make_dmd_gif.py` : dessine `screenshots/dmd-lyrics.gif`, une chanson de démonstration (paroles inventées)
  sur un DMD 128x32, avec le rendu de `dmd-lyrics.py` lui-même.
- Service, thème et outils : **GPL-2.0**, comme UltraStar Deluxe. Les thèmes Neon et Carbon sont dérivés du thème *Modern*
  d'UltraStar Deluxe (voir [LICENSE](LICENSE)).
- Police Inter : SIL Open Font License 1.1 (`theme/fonts/Inter/LICENSE.txt`).
- Add-ons d'USDB Syncer (`syncer/addons`) : GPL-3.0-or-later, comme USDB Syncer qu'ils complètent. USDB Syncer et
  deno ne sont pas redistribués ici : le service les télécharge depuis leurs releases GitHub officielles.
- UltraStar Deluxe n'est pas inclus : le service télécharge l'AppImage officielle depuis
  [UltraStar-Deluxe/USDX](https://github.com/UltraStar-Deluxe/USDX/releases).
