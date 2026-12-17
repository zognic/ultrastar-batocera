[← Retour au README](../../README.fr.md)

# Micros et matériel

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

UltraStar se joue avec toute manette reconnue par Batocera (dispositions Xbox et Nintendo, voir [Manette](options.md#manette)).
Un **clavier et une souris** sont utiles pour USDB Syncer (connexion, recherche de chansons) et pour saisir les
noms des joueurs.

### Paroles sur un DMD

<p align="center"><img src="../../screenshots/dmd-lyrics.gif" alt="Paroles de karaoké qui défilent sur un DMD 128x32" width="640"></p>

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
