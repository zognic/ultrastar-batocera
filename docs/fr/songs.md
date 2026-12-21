[← Retour au README](../../README.fr.md)

# Chanson d'exemple et ajout de chansons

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

### Ajouter des chansons

Le service ne télécharge aucune chanson. Mettez les vôtres dans **`/userdata/roms/karaoke`**, un dossier par
chanson (le fichier `.txt` avec son audio, sa vidéo et sa pochette), puis relancez EmulationStation ou appuyez sur
**R3** (F5) dans UltraStar pour les recharger. Depuis un autre ordinateur, ce dossier est sur le partage réseau de
Batocera (`\\BATOCERA\share\roms\karaoke`). Des chansons libres : les
[chansons Creative Commons](https://github.com/UltraStar-Deluxe/songs) du projet UltraStar Deluxe, ou vos propres
fichiers musicaux transformés en chansons UltraStar.

Dans la liste des jeux, tout ce qui concerne une chanson vient de son fichier `.txt` : artiste, titre, genre, année, et les fichiers
que nomment `#COVER` (pochette), `#BACKGROUND` (fanart) et `#VIDEO` (vidéo), s'ils sont dans le dossier de la chanson. Les chansons
déjà dans la liste reçoivent aussi une pochette ou un fanart manquant ; ce qui est déjà renseigné est conservé. Sans `#COVER` utilisable, une image PNG ou JPEG
du dossier de la chanson (jamais celle de `#BACKGROUND`) sert de pochette. Uniquement avec l'option CHANSONS DANS LA LISTE activée.

### À titre d'information : USDB Syncer

[USDB Syncer](https://github.com/bohning/usdb_syncer) est un programme tiers, **qui ne fait pas partie de ce projet
et que le service n'installe ni ne met plus à jour** (jusqu'à la v1.12.x, il le pouvait). Il télécharge des
chansons : les paroles depuis [usdb.animux.de](https://usdb.animux.de) (compte gratuit nécessaire), l'audio et la
vidéo depuis YouTube. Il fonctionne sous Windows, macOS et Linux : si vous l'utilisez, lancez-le sur votre
ordinateur et réglez son dossier des chansons sur `roms/karaoke` du partage réseau de Batocera. Ces chansons sont
pour la plupart protégées par le droit d'auteur (voir [Mentions légales](../../README.fr.md#mentions-légales)), et
YouTube limite les téléchargements d'affilée (*« Sign in to confirm you're not a bot »*) : ce projet ne cherche pas
à contourner cette limite et ne prend pas USDB Syncer en charge.

**Si vous l'aviez installé sur Batocera** (v1.3.0 à v1.12.x), le service ne retire plus que ce qu'il avait généré :
l'entrée `USDB Syncer.sh` et ses touches, son entrée dans la liste des jeux, les add-ons qu'il avait installés et
`karaoke.syncer`. Le programme et ses données dans `/userdata/system/usdb_syncer/` (réglages, base, cache) et vos
chansons restent en place : supprimez ce dossier si vous n'en avez plus besoin.
