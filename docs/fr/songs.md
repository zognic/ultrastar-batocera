[← Retour au README](../../README.fr.md)

# Chanson d'exemple et USDB Syncer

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
(voir [Mentions légales](../../README.fr.md#mentions-légales)).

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
[`syncer/addons`](../../syncer/addons)) apportent le trousseau en mémoire, la fenêtre adaptée à la télé et la protection
des chansons. La fenêtre s'ouvre agrandie, dans la police Inter des thèmes UltraStar, avec des lignes plus hautes. Au
premier lancement, USDB Syncer prend aussi son propre thème sombre, dans la couleur du thème UltraStar, avec une
colonne ID étroite ; ce qui est changé ensuite dans **View** est gardé. La version Linux d'USDB Syncer n'inclut pas **deno**, le moteur JavaScript dont
yt-dlp a besoin pour YouTube : le service installe la version avec laquelle USDB Syncer est construit dans
`/userdata/system/usdb_syncer/bin/`.

### Depuis un autre ordinateur

USDB Syncer fonctionne aussi sous Windows, macOS et Linux : réglez son dossier des chansons sur `roms/karaoke` du
partage réseau de Batocera (`\\BATOCERA\share\roms\karaoke`).
