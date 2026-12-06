# StageFactory — Alpha 1 (version 4.109.0, 6 décembre 2026)

Première version figée pour des testeurs. Elle se donne sur invitation.

## Ce que le testeur trouve

- **Carte de départ** au lancement, sur un projet vide : commencer, reprendre, découvrir. Un clic à côté la ferme.
- **Aide → Parcours d'essai** : huit missions (scène, pont, projecteurs, patch et mode spectacle, son, vidéo, plan PDF, enregistrer et rouvrir).
  Chacune se note Réussi, Difficile ou Bloqué, avec un mot.
- **Aide → Signaler un problème** : le logiciel prépare un fichier `retour-stagefactory-….zip` (rapport lisible, projet, image de la vue).
  Le testeur l'envoie lui-même à alpha@stagefactory.app. Rien ne part tout seul.
- **Barre du bas** : « Pas encore enregistré », « Enregistré à 14:32 », « Modifié depuis 14:32 ».
- **Version installée** : un double-clic sur un projet `.sfproj` ouvre StageFactory (Windows) ; un avis s'affiche quand une version plus récente existe.
- **Sans carte graphique utilisable** : un message clair, au lieu d'une page vide.

## 4.109.0 (6 décembre) : fiches GDTF — un faisceau par sortie dans la fumée

Retour de Benjamin sur sa Photon Sunstrip : dix disques allumés mais un seul cône étroit au milieu.

- **Un faisceau par sortie** : chaque sortie de faisceau décrite par la fiche a son faisceau dans la fumée, à sa position et dans sa direction, avec son niveau et sa couleur. Une barre donne des faisceaux en ligne ; une tête à lentilles, des pinceaux parallèles qui se recouvrent quand le zoom s'ouvre. Un groupe éteint éteint ses faisceaux.
- **La fiche à la lettre** : une sortie écrite retournée dans la fiche éclaire à l'envers, comme dans grandMA3 (vérifié sur sa capture du B-EYE 12).
- **Angle de champ** : dans la fumée aussi, le cône d'un appareil sans zoom va jusqu'à l'angle de champ. Corrigé : sur un appareil à zoom (B-EYE K10), les angles de faisceau et de champ de la fiche étaient pris pour un champ quinze fois plus large que le faisceau ; c'est maintenant le canal Zoom qui donne l'angle.
- Au-delà de 48 sorties sur un appareil, un seul faisceau d'ensemble, comme avant.

Pas encore : la lumière au sol reste une seule source au milieu de l'appareil ; les intensités ne sont pas calibrées.

## 4.108.0 (6 décembre) : fiches GDTF, lot B — le moteur de canaux : intensité par lampe ou par groupe, plus aucun canal perdu

Deuxième lot de la lecture selon la norme GDTF : le moteur de canaux.

- **Intensité par lampe ou par groupe** : quand un mode donne un gradateur à chaque lampe ou à chaque groupe de lampes (Photon Sunstrip : 2, 5 ou 10 canaux), chaque lampe suit le sien. En DMX reçu, c'est direct. Sans DMX : curseurs « Lampe 1, 2… » dans l'inspecteur, et au pupitre la ligne de commande « Fixture 1.3 At 50 » ou « Fixture 1.1 Thru 1.5 At 0 Thru 100 », comme les sous-appareils de grandMA3. Les valeurs entrent dans le programmeur, les mémoires et leurs fondus.
- **Gradateur général et lampes** : un gradateur posé plus haut dans l'appareil vaut pour toutes les lampes qu'il porte et se multiplie avec le leur.
- **Couleur par lampe en DMX** : une barre à pixels rouge, vert, bleu reçus par lampe montre la couleur de chaque lampe sur ses disques.
- **Plus aucun canal perdu** : chaque canal d'un mode est à chacune de ses adresses, avec son nom, dans le patch et le moniteur DMX — y compris ceux que StageFactory ne dessine pas encore (frost, macros, reset…), et tous les canaux logiques d'un canal.
- **Fonctions qui dépendent d'un autre canal** : une fonction n'est active que si le canal dont elle dépend est dans la plage prévue par la fiche.
- **Courbes et valeurs par défaut** : la courbe de gradation de la fiche est appliquée ; le zoom d'un appareil posé part de la valeur par défaut de la fiche ; l'octet fin des canaux 16 bits affine la valeur.
- **Lien grandMA3** : les lampes réglées séparément partent comme sous-appareils (« Fixture 5.3 At 40 »). Pas encore essayé sur une vraie console.

Pas encore : un faisceau par lampe dans la fumée et les vraies couleurs des sources (lot C) ; roues d'animation, frost, macros (lot D).

## 4.107.0 (6 décembre) : fiches GDTF, lot A — le socle : lecture selon la norme

Demande de Benjamin : la norme GDTF respectée en entier, quelle que soit la fiche, sans passer les fiches en revue une à une. Premier lot de la nouvelle méthode : le socle.

- **Un lecteur qui garde tout** : la fiche est lue en entier selon la norme GDTF 1.2 (chaque élément, chaque attribut). Plus rien n'est jeté à la lecture.
- **Les lampes et leurs adresses** : une géométrie décrite une fois et répétée (pixels d'une barre, lentilles d'une tête) est dépliée, et chaque lampe reçoit ses vraies adresses DMX.
- **Nombre de canaux juste** : un mode compte ses canaux jusqu'à sa plus haute adresse réelle. Avant, une barre de 96 canaux pouvait en annoncer 8. Les fiches déjà importées sont relues à l'ouverture.
- **Rapport de conformité** : dans la bibliothèque, la fiche d'un appareil GDTF a un bouton « Rapport de conformité GDTF » : ses modes, ses lampes, ce qui est piloté et dessiné, ce qui est lu sans être encore piloté, les anomalies de la fiche.
- **Contrôle de toute la bibliothèque** : dans l'onglet GDTF Share, « Contrôler les fiches (norme GDTF) » lit toutes les fiches téléchargées sur ce poste et donne le bilan ; le détail, une ligne par fiche, est écrit dans controle-gdtf.csv.

Ce lot ne change presque rien à l'image : il prépare le moteur de canaux (lot B), qui pilotera chaque lampe et tous les attributs.

## 4.106.0 (6 décembre) : fiches GDTF, lot 1 — lues comme sur une console

Demande de Benjamin : « quand j'ouvre un GDTF, il doit agir comme si je l'ouvrais depuis grandMA3 ». Premier lot, vérifié sur sa fiche Photon Sunstrip.

- **Toutes les lampes sont allumées** : une fiche à plusieurs sorties de faisceau (barre à dix lampes, tête à plusieurs lentilles) montre un disque allumé par lampe, et la lumière part du milieu des lampes. Avant : une seule lampe, au bout.
- **Bonne puissance** : le flux et la consommation sont ceux d'une lampe multipliés par le nombre de lampes (Sunstrip : 10 × 5203 lm, 10 × 20 W).
- **Bon type de faisceau** : le type annoncé par la fiche (Wash, Spot, Fresnel, PC) est lu ; il n'est deviné que si la fiche ne dit rien. L'angle de champ est lu aussi : le bord de la tache est doux comme la fiche le décrit.
- **Un seul dessin de l'appareil** : seul l'arbre de géométrie du mode DMX choisi est construit (la Sunstrip en décrit deux ; ils étaient superposés). Changer de mode dans l'inspecteur redessine l'appareil.
- **La barre s'incline** : sur une fiche dont l'axe n'est pas piloté en DMX (barre ou projecteur dans sa lyre), régler le tilt incline l'appareil dans sa lyre, le pan le fait tourner sur son accroche ; les lampes pointent là où va la lumière.
- Les fiches déjà importées sont relues à l'ouverture du projet : rien à réimporter.

Pas encore (lots suivants) : l'intensité lampe par lampe ou par groupe selon le mode, un faisceau par lampe dans la fumée, roues, couteaux, filtres, lasers.

## 4.105.0 (6 décembre) : toute la bibliothèque GDTF Share sur ton ordinateur

- **Nouveau, onglet GDTF Share** (Bibliothèques de projecteurs) : un bloc « Bibliothèque locale » dit combien de fiches GDTF Share propose (la dernière révision de chacune) et leur poids, puis **« Tout télécharger »** les range dans `Documents\StageFactory\gdtf-share`, un dossier par fabricant. Une confirmation rappelle le nombre, le poids et l'espace libre avant de lancer.
- Une fiche à la fois, pour ménager GDTF Share. **Pause** et **Reprendre** ; si le logiciel est fermé en route, il repart où il en était. Session expirée : on se reconnecte, puis « Reprendre ».
- **« vérifier les nouveautés »** ne prend que ce qui est nouveau ou modifié, et retire la révision remplacée. La fiche d'un fabricant et la copie qu'un utilisateur a déposée du même appareil sont gardées toutes les deux.
- **Sans connexion**, l'onglet cherche dans les fiches déjà sur l'ordinateur, et « Ajouter » les lit sur le disque. Une fiche déjà téléchargée n'est jamais redemandée à GDTF Share.
- Pas vérifié sur le vrai GDTF Share (essais sur un faux serveur) : le nombre de fiches et le poids total, que l'onglet affichera avant de lancer.

## 4.104.1 (6 décembre) : un effet ne reste plus, touche Reset

- **Corrigé** : un effet restait dans les appareils quand on supprimait la mémoire qui le portait, quand on revenait à une mémoire d'avant, ou après un Off suivi d'un Clear. Ni Off ni Clear ne l'enlevaient.
- Supprimer une mémoire éteint aussi ce qu'elle seule allumait.
- Un effet resté seul (projet rouvert pendant qu'il tournait) s'enlève de trois façons : « Effect Off » (définitif), Clear quand le programmeur est vide (la touche s'appelle alors « Clear effets »), Off sur une séquence déjà coupée.
- **Touche Reset** du pupitre (deux appuis) et commande `Reset` : toutes les séquences coupées, programmeur vidé, tous les effets arrêtés. Ctrl + Z pour revenir.

## 4.104.0 (6 décembre) : le retour de grandMA3

- **Lien grandMA3 → Écouter grandMA3** : StageFactory écoute l'OSC que la console envoie (deuxième ligne OSC, « Send Command » et « Send » sur Yes) et exécute ici ses commandes : sélection, valeurs, Store, Go+, Off, ClearAll…
- Le pan et le tilt reçus sont ramenés dans le repère de StageFactory. Le master d'une séquence bougé sur la console arrive ici.
- **Pas de boucle** : ce qui vient de la console ne lui est pas renvoyé ; nos propres commandes qui reviennent sont ignorées. Pendant l'envoi du show, rien de ce qui revient n'est exécuté ici.
- **Journal** : chaque message reçu y est écrit, avec ce qu'il a donné ici.
- Jamais essayé avec une vraie console : ce que grandMA3 envoie exactement n'est pas connu. Une valeur tournée à la roue dans grandMA3 ne revient pas tant qu'elle n'est pas enregistrée.
- Corrigé : la note « 2 éléments choisis » de l'inspecteur s'écrivait dans les fenêtres quand plusieurs appareils étaient sélectionnés.

## 4.103.0 (6 décembre) : un seul show, envoyé à grandMA3

- **Lien grandMA3 → Envoyer le show** : les groupes, les presets (Dimmer, Position, Color, Focus), les séquences et leurs mémoires sont reconstruits dans grandMA3, aux mêmes numéros. Une valeur liée à un preset part comme référence au preset.
- **Restitution en miroir** : un Go, un Off ou un master d'ici part vers la séquence de même numéro.
- **Banc d'essai** : cinq lignes de plus pour ces commandes, sur des numéros 999.
- Pas encore essayé sur une vraie console. Ce qui porte déjà ces numéros dans le show de la console est écrasé : le sauvegarder avant.

## 4.102.0 (6 décembre) : effets façon phasers

- **Effets par paramètre** : intensité, pan, tilt, zoom, iris, couleur. Forme (sinus, triangle, rampes, carré, impulsion, aléatoire), vitesse en BPM, deux bornes, largeur.
- **Phase répartie sur la sélection**, dans son ordre : vague, chenillard. Blocs, ailes, sens inverse, mélange.
- **Pool « Effets »** : dix-huit recettes prêtes (Vague, Chenillard, Cercle, Huit, Arc-en-ciel, Feu…), et les tiennes, enregistrées dans le projet.
- **Tempo général** avec Tap ; un effet peut le suivre.
- Un effet s'enregistre dans les mémoires et les presets comme une valeur. Commandes : Effect 2, At Speed 90, At Phase 0 Thru 360, At Width 30, Effect Off.
- Les dix anciens effets restent (onglet « Anciens »).

## 4.101.0 (6 décembre) : nouveau pupitre, sur le modèle de grandMA3

- **Feuille des appareils** : une ligne par appareil, ses valeurs ; en rouge celles du programmeur, en bleu celles qui viennent d'un preset.
- **Pools numérotés** : groupes (un appareil peut être dans plusieurs) et presets par famille (Dimmer, Position, Gobo, Color, Beam, Focus, Shapers, All). Une mémoire qui se sert d'un preset le suit quand on le modifie.
- **Barre d'encodeurs** par famille, avec « Répartir » : éventail de pan, dégradé d'intensité sur la sélection.
- **Touches Store, Label, Delete** : on arme la touche, puis on clique une case ou une cue.
- **Ligne de commande** à la syntaxe de grandMA3 : At 10 Thru 100, At + 10, Attribute "Pan" At 20, Preset 4.3, Store Preset, Store Group, Copy, Move, Go+ Sequence 2, Top, Pause… L'ancienne syntaxe marche toujours.
- **Mémoires** : délai, déclenchement Go, Follow ou Time. **Exécuteurs** : fader Master ou Temp, trois touches au choix.
- Changement : les anciens presets de zoom (« Faisceaux », 5.x) sont maintenant dans le pool 6 Focus, comme sur la console.

## 4.100.0 (6 décembre) : le programmeur pilote grandMA3

- **Fichier → grandMA3… : lien en direct du programmeur (OSC)** : ce qui est réglé à la main dans StageFactory (intensité, couleur, pan, tilt, zoom) part dans le programmeur de grandMA3 ; Clear le vide aussi ; la sélection suit.
- **Banc d'essai** dans la même fenêtre : une commande à la fois, avec ce que la console doit montrer, et une commande libre.
- **Export MVR** : une lyre part base droite (avant, tournée vers son point visé). Dans la console, sa tête pointe vers le bas jusqu'à l'envoi des valeurs.
- Pas encore essayé sur une vraie console : le canal OSC est validé, ces commandes-ci non. Le sens du pan et du tilt se cale dans la fenêtre.

## 4.99.1 (5 décembre) : suivi OSC, une commande par axe

- grandMA3 2.5.1 n'applique qu'une propriété par commande : la position part maintenant en trois commandes (Pos X, Pos Y, Pos Z). Avant, l'axe jardin-cour restait en place.
- Pendant un geste, seuls les axes qui changent partent ; la position finale repart deux fois une fois l'appareil immobile. Plus de quatre appareils déplacés ensemble : la position part à la fin du geste.
- Essayé avec grandMA3 onPC 2.5.1 sur une scène d'un pont et d'un projecteur.

## 4.99.0 (5 décembre) : OSC, un bouton « Tester »

- Dans le bloc « Suivi en direct des positions (OSC) » : **Tester** dit quel programme écoute sur le port choisi de ce poste, et à quelle adresse, puis envoie un message d'essai que grandMA3 écrit dans son System Monitor (Echo Input sur Yes).
- MVR-xchange est essayé avec grandMA3 onPC 2.5.1. La commande de position est bonne tapée à la main ; sa réception par OSC ne marche pas encore chez Benjamin.

## 4.98.0 (5 décembre) : le mur LED dans le calque « Vidéo »

- Un mur LED se range d'office dans le calque « Vidéo », et plus dans « Structure et scène » : il reste sur le plan quand on masque la scène et les praticables. Les anciens projets suivent. Un mur rangé à la main dans un calque à soi n'en bouge pas.
- Dessiné au-dessus des ponts, il reste lisible quand un pont passe au-dessus de lui.

## 4.97.4 (5 décembre) : MVR-xchange, annonce réduite à la forme exacte de grandMA3

- L'annonce destinée à grandMA3 ne contient plus que ses quatre lignes, dans son ordre. Le journal écrit le paquet brut de la console. À confirmer par un nouvel essai.

## 4.97.3 (5 décembre) : MVR-xchange, l'annonce réseau à la façon de grandMA3

- Le journal de la 4.97.2 a montré sous quelle forme grandMA3 s'annonce et cherche les autres postes. StageFactory s'annonce maintenant de la même façon. À confirmer par un nouvel essai.

## 4.97.2 (5 décembre) : MVR-xchange, après le premier essai contre grandMA3

- grandMA3 recevait l'annonce du fichier mais ne listait pas StageFactory dans ses postes, et son bouton Request restait grisé. Deux corrections de la découverte réseau, à confirmer par un nouvel essai.
- Le journal montre ce que la console annonce et ce qu'elle demande sur le réseau.
- L'import dans grandMA3 2.4 et plus : Menu → Show Creator → Partial Show Read (et non plus Patch → Import MVR).

## 4.97.1 (5 décembre) : « À propos » affiche le vrai numéro de version

- La fenêtre Aide → À propos affichait « 4.79.0 » quelle que soit la version installée. Elle lit maintenant le numéro réel.

## 4.97.0 (5 décembre) : les déplacements suivis en direct dans grandMA3 (OSC)

- Dans la même fenêtre (Fichier → « grandMA3… : envoyer par le réseau… »), en bas : **« Suivre les déplacements »**. Tant que le suivi est en marche, chaque appareil que tu déplaces
  dans StageFactory est déplacé dans grandMA3, par son numéro d'appareil. « Tout envoyer » envoie la position de tous les appareils numérotés, d'un coup.
- Dans grandMA3 : Menu → In & Out → OSC, « Enable Input » allumé, une ligne avec le port (8000 d'origine) et **« Receive Command » sur Yes**.
- Il faut les mêmes numéros d'appareils des deux côtés : envoie d'abord le projet en MVR. Un appareil sans numéro n'est pas suivi.
- Seule la position part (pas l'orientation, pas l'adresse). L'OSC ne renvoie rien : StageFactory sait qu'une commande est partie, pas qu'elle a été acceptée.
- **La commande vient du forum de MA Lighting, pas du manuel, et n'a jamais été essayée sur un vrai grandMA3.** Sauvegarde ton show avant.

## 4.96.0 (5 décembre) : envoyer le projet à grandMA3 par le réseau (MVR-xchange)

Benjamin : « StageFactory pourrait commander grandMA3 onPC, je place mes fixtures et ça les place en même temps ? »

- **Fichier → « grandMA3… : envoyer par le réseau (MVR-xchange)… »** (version installée). Le projet part en MVR vers les logiciels du réseau qui parlent MVR-xchange
  (grandMA3 2.0 et plus, Vectorworks, Capture, BlenderDMX…), sans clé USB ni dossier à retrouver.
- Marche à suivre : 1. dans la fenêtre, « Mettre en marche » (groupe « Default », comme grandMA3) ; 2. dans grandMA3, Menu → In & Out → MVR : choisir l'Interface, le même Group, allumer Enable ;
  3. la console apparaît dans la liste, « relié » ; 4. « Envoyer le projet » ; 5. dans grandMA3, onglet Files : choisir le fichier, Request. La fenêtre passe au vert quand la console l'a pris.
- Rien n'écoute sur le réseau tant que tu n'as pas cliqué « Mettre en marche ». Windows peut demander d'autoriser StageFactory dans le pare-feu.
- Les appareils gardent le même identifiant d'un envoi à l'autre (et d'un export MVR à l'autre) : le logiciel qui reçoit peut les reconnaître.
- **Écrit d'après la norme (DIN SPEC 15801), essayé contre un autre logiciel de découverte réseau, jamais contre un vrai grandMA3.** Le journal de la fenêtre se copie d'un clic.

## 4.95.0 (5 décembre) : GDTF Share se souvient de toi

Benjamin : « il faudrait pouvoir se rappeler du mot de passe et identifiant GDTF Share car je dois le retaper à chaque fois ».

- La connexion à GDTF Share a une case **« Se souvenir de moi sur cet ordinateur »**. Cochée, l'identifiant et le mot de passe sont gardés, et tu n'as plus rien à taper : la liste s'ouvre toute seule au lancement suivant.
- Si GDTF Share ferme la session en cours de route, le logiciel se reconnecte tout seul (pour la liste comme pour un téléchargement).
- « Chercher sur GDTF Share » depuis une fiche ou depuis l'export MVR en profite aussi, sans ouvrir la fenêtre des bibliothèques.
- Si tu changes ton mot de passe sur gdtf-share.com, le logiciel te le dit et te redemande le nouveau, identifiant prérempli.
- **« oublier mes identifiants »** les efface de l'ordinateur.
- **Où c'est gardé** : dans les réglages de StageFactory de ton compte Windows ou macOS, au même endroit que la clé de l'assistant, **sans chiffrement**. Ne coche pas la case sur un ordinateur partagé. Le mot de passe n'est envoyé qu'à GDTF Share.
- Version installée seulement (la version en ligne n'a pas accès à GDTF Share).

## Correction de la 4.94.0 (5 décembre) : les angles des structures dans le MVR

Benjamin, après son premier import dans grandMA3 onPC : « tu sais pourquoi les angles des structures ne passent pas en MVR ? »

- Les pièces de jonction (angles, tés, croix, départs de tour) sont dessinées à part des ponts. L'export MVR ne parcourait que les ponts : elles manquaient.
- **Maintenant** : chaque pièce de jonction part dans le MVR comme une structure, avec son volume, nommée (« Gril · angle », « … · té »), à sa place.

**À savoir** : avec un T1, l'API web de Titan n'existe pas (ni Titan One, ni clé d'édition) : l'envoi du patch à Titan demande un T2 ou plus, ou une console. À essayer sur une vraie console.

## 4.93.0 (5 décembre) : envoi à Titan par l'API propre de Titan Go (port 4431)

Deuxième essai réel de Benjamin (Titan Go 19.2) : Titan tourne, le réglage `pre19Compatibility` est à `true`, et le service web du port 4430 répond toujours « Titan is unavailable ».

- Titan Go porte aussi **sa propre API, sur le port 4431**, désactivée d'origine. Elle tourne dans Titan lui-même, sans passer par le service du port 4430.
- La fenêtre a maintenant un champ **Port** (4430 d'origine, 4431 pour l'API de Titan Go).
- Le constat sur le poste lit aussi le réglage de Titan Go (`Titan Go.dll.config`). Si son API est désactivée, il donne le fichier et les cinq étapes pour l'activer. Le logiciel ne modifie toujours rien dans Titan.
- Quand le port choisi ne répond pas, les autres ports connus sont essayés tout seuls, en lecture. Si l'un répond, un bouton « Utiliser le port … » le propose.

**Pas vérifié** : que l'API du port 4431 accepte les appels de patch sur un vrai Titan Go 19.2. Un utilisateur rapporte y lire la version et les poignées ; le patch reste à essayer.

## Corrections de la 4.92.0 (5 décembre) : sur le plan, le clic prend l'objet du calque du dessus ; Titan, après le premier essai

Benjamin, 0 h 05 : « toujours ce problème de sélection, le calque lumière est en haut et c'est pourtant la structure que je sélectionne en cliquant ».

- **Cause 1.** Entre deux objets sous le clic, le plan prenait le plus proche. Un praticable compte comme « à distance zéro » sur toute sa surface : il passait devant le projecteur posé ou accroché au-dessus de lui. Et comme le pont est au-dessus du praticable dans les calques, c'est le pont qui prenait le clic.
- **Cause 2.** Quand un pont ou une structure est déjà choisi, ses poignées du plan (deux flèches, un anneau) prenaient le clic avant le projecteur placé dessous.
- **Maintenant** : c'est le calque du dessus qui gagne, dans l'ordre du panneau « Calques ». À calque égal, le plus proche. Un projecteur cliqué sur son symbole passe aussi devant les poignées d'un pont ; juste à côté, la poignée se prend comme avant.
- Ce qui est dessous reste cliquable à côté : le pont entre deux projecteurs, le praticable à côté d'un projecteur.
- Si tu descends le calque Lumière sous « Ponts et structures », le même clic prend le pont : l'ordre des calques décide.

**Envoi à Titan : après le premier essai réel** (Titan Go 19.2)

- Quand la console répond « Titan is unavailable », le logiciel le dit clairement : le service web d'Avolites tourne, mais Titan lui-même n'est pas joignable. Il faut lancer Titan Go et attendre la fin de son démarrage.
- La fenêtre affiche alors un **constat sur le poste** : Titan est-il lancé, et comment le service web d'Avolites est réglé. Si le réglage `webapi.pre19Compatibility` ne vaut pas `true`, elle donne le fichier à modifier et la marche à suivre. Le logiciel ne modifie rien dans Titan.
- Une adresse IP mal tapée est expliquée (quel nombre est trop grand).

## Nouveautés et correction de la 4.91.0 (4 décembre) : patch envoyé à Titan, MVR complet, travée qui suit

**1. Envoyer le patch à Avolites Titan** (Fichier → « Avolites Titan : envoyer le patch… », version installée)

Benjamin : « possible d'exporter directement un fichier que Titan Avolites peut lire ? » Titan ne lit ni MVR ni fichier de patch. Mais il se laisse patcher par son API web : StageFactory s'en sert.

- La fenêtre liste les modèles du projet et, pour chacun, la **personnalité Titan** (fabricant / nom / mode) avec laquelle la console patchera. Un appareil importé de la bibliothèque Titan (.d4) a déjà la sienne. Pour un modèle du catalogue ou générique, « Désigner… » cherche dans la bibliothèque Titan de l'ordinateur : rien n'est choisi à ta place.
- « Tester la connexion » affiche la version de Titan qui répond. Console sur le même ordinateur : `127.0.0.1`.
- « Essayer sur le premier appareil », puis « Envoyer… ». Chaque appareil part avec sa personnalité, son mode, son adresse (univers.canal) et son numéro.
- Le logiciel compte les appareils dans Titan avant et après, et dit si le compte est bon. Un journal complet peut être copié.
- Pas envoyé : les noms, les positions dans le visualiseur, les groupes ; un appareil sans adresse ou sans personnalité désignée.
- **Écrit d'après la documentation d'Avolites, jamais essayé sur une vraie console.** Sauvegarde ton show Titan avant, et commence par un seul appareil.

**2. Export MVR : les fiches GDTF qui manquent**

- Avant d'exporter, une fenêtre dit quels modèles partiraient sans fiche GDTF (donc sans type dans l'autre logiciel).
- Pour une référence du catalogue : « Chercher sur GDTF Share » (version installée, compte GDTF Share) ou « Fichier .gdtf… ». Une fois la fiche attachée, le modèle quitte la liste.
- « Exporter tel quel » reste possible.

**3. Export MVR : les volumes**

- Chaque décor, enceinte, écran et pont part avec son volume (un fichier `.glb` dans le MVR). Les ponts et les tours partent comme des structures (`Truss`).
- Deux objets identiques partagent le même fichier. Les personnages ne sont pas exportés. La salle elle-même non plus.

**4. « En tirant pour agrandir la structure, la travée n'a pas suivi »** (Benjamin, 21 h 07)

- Quand on tire un pont de côté par sa flèche, les ponts boulonnés à ses bouts s'allongent. La travée intermédiaire, elle, arrive en T au milieu de ce pont : ce cas était oublié, elle gardait sa longueur et se retrouvait décrochée.
- **Maintenant** : tout ce qui arrive d'équerre sur le pont tiré s'allonge ou raccourcit avec lui, en pièces de la gamme. Vaut dans les deux sens de travées.

**Pas vérifié** : l'envoi à un vrai Titan (essai : une fausse console écrite d'après la documentation) ; l'ouverture du MVR et de ses volumes dans Vectorworks, Capture, grandMA3 ou Depence ; la recherche GDTF Share depuis la fenêtre d'export avec un vrai compte.

## Corrections de la 4.90.0 (4 décembre) : ombre des barres LED, vitres, travées, pupitre, modèle de l'assistant, export MVR

Six remarques de Benjamin, le 4 décembre entre 15 h 57 et 19 h 31.

**1. « Ce genre d'ombre, c'est un peu dommage »** (une demi-lune sombre et nette au sol, sous une barre LED allumée)

- Aucun objet ne faisait cette ombre. En lumière rasante, le calcul de la pénombre prenait le sol lui-même pour un obstacle : la tache était coupée net, puis assombrie en demi-lune.
- **Maintenant** : le calcul tient compte de la pente de la surface éclairée. La tache d'une barre inclinée est continue. Les vraies ombres (pendrillons, décors, ponts) ne changent pas.

**2. « Les vitres de tous les appareils sont noires… je préférerais que ce soit transparent »**

- Avant : la lentille d'un appareil éteint était un disque noir.
- **Maintenant** : la vitre est transparente et on voit l'intérieur : anneaux d'une lentille Fresnel, réflecteur et lampe d'un PAR, lentille profonde d'une découpe ou d'une lyre, diodes d'un appareil LED. Allumé, l'appareil garde sa couleur de faisceau sur la lentille. L'objectif du vidéoprojecteur aussi.
- Ce sont des intérieurs dessinés par genre d'appareil, pas l'optique exacte du fabricant.

**3. « Pont à plusieurs travées… il faut que ça reste réaliste »**

- Avant : on pouvait demander autant de travées qu'on voulait, et les pièces de jonction se chevauchaient.
- **Maintenant** : le nombre de travées est limité par les pièces. Entre deux jonctions il faut soit zéro, soit au moins le plus petit élément droit de la gamme. La fenêtre écrit « Travées (2 à N) », ramène la valeur au maximum et dit pourquoi. Si même deux travées ne tiennent pas, « Poser » est grisé. L'assistant suit la même règle et dit quand il a réduit le nombre.

**4. « Le design de la fenêtre du pupitre ne va plus avec le reste »**

- Le pupitre gardait l'ancien habillage violet et turquoise. Il reprend les couleurs du reste du logiciel : fond sombre neutre, accent orange, vert pour un exécuteur en marche.

**5. « Pourquoi je ne peux pas choisir le modèle pour l'assistant IA ? »**

- Le réglage existait, derrière ⚙. Mais ⚙ était dans l'en-tête de la fenêtre, que l'interface à fenêtres masque : il était devenu inatteignable.
- **Maintenant** : sous la zone de saisie de l'assistant, une ligne « Modèle » avec la liste des modèles que ta clé peut utiliser (demandée à Anthropic). Choisir un modèle l'enregistre aussitôt. « Autre… » permet de saisir un identifiant à la main. « ⚙ Clé » ouvre les réglages de la clé.
- Version installée seulement : dans la version en ligne, c'est Claude qui choisit le modèle.

**6. « L'export MVR n'a pas l'air de marcher, ça me fait un zip avec un xml dedans »**

- Le fichier s'appelait `projet.mvr.zip` : l'ordinateur l'ouvrait comme un zip, et aucun logiciel ne le reconnaissait. Un MVR est bien un zip qui contient un fichier `GeneralSceneDescription.xml` et les fiches GDTF, mais il doit porter l'extension `.mvr`.
- **Maintenant** : le fichier s'appelle `projet.mvr`. Son contenu a été repris sur la norme MVR 1.6 (champs obligatoires qui manquaient). Un message dit combien d'appareils sont exportés.
- **À savoir** : seuls les appareils importés d'une fiche GDTF partent avec leur fiche. Un appareil générique ou du catalogue arrive avec sa position, son orientation, son nom, son numéro et son adresse, mais sans type : il faut lui en donner un dans l'autre logiciel. Les décors et les ponts arrivent comme des repères nommés, sans leur volume.

**Pas vérifié** : l'ouverture du MVR dans Vectorworks, Capture ou grandMA3 (aucun ici) ; la liste des modèles et la correction de l'erreur de l'IA (4.89) contre le vrai service d'Anthropic ; une vraie carte graphique ; la demi-lune exacte de la capture (le défaut est reproduit autrement et supprimé) ; les installeurs, fabriqués mais pas lancés.

## Corrections de la 4.89.0 (4 décembre) : le bouton « Ancrer », le sol d'un projet vide, l'erreur de l'IA sur les plans

Trois remarques de Benjamin, le 4 décembre entre 14 h 54 et 15 h 37.

**1. « Certaines fenêtres ne s'ancrent pas… du coup le bouton Ancrer ne sert à rien, exemple la bibliothèque GDTF. »**

- « ⇲ Ancrer » remet un panneau à sa place d'ORIGINE. Les fenêtres d'outils n'en ont pas : elles s'ouvrent en fenêtre flottante. Le bouton les fermait et les rouvrait au même endroit.
- Fenêtres concernées : Bibliothèques Titan / GDTF, Assistant, Musique, Mur LED, Aide de navigation, Position.
- **Maintenant** : sur ces fenêtres, le faux bouton a disparu. À sa place, « ⇲ Ancrer ▾ » propose En bas · À gauche · À droite, et là elles s'ancrent vraiment. Même choix au clic droit sur l'onglet.
- Les panneaux qui ont une place d'origine (plan, inspecteur, listes, patch, pupitre…) gardent « ⇲ Ancrer ».
- Corrigé au passage : le pupitre détaché ne revenait pas en bas avec « ⇲ Ancrer » (il retournait à sa dernière place flottante). Il y revient.

**2. « La grille sur un projet vide est un sol alors que ça devrait être transparent, si on veut un sol on le crée. »**

- **Avant** : un espace vide avait un grand sol nu sous la grille, qui recevait la lumière et les ombres.
- **Maintenant** : plus de sol. La grille n'est qu'un repère, on voit à travers, et la lumière ne se voit que sur ce qu'on pose (scène en praticables, décor, structures).
- On pose et on déplace toujours les objets au niveau 0, comme avant.
- **Pour avoir un sol** : panneau Environnement, case « Sol nu (reçoit la lumière et les ombres) ». Le réglage est enregistré avec le projet. L'assistant peut le demander (`sol: true` avec le plein air).
- La salle de démonstration et les salles sur mesure ne changent pas.
- **Tes projets en espace vide** déjà enregistrés s'ouvrent sans sol : coche « Sol nu » si tu le veux.

**3. « Invalid signature in thinking block… The block is bound to a different conversation »** (fenêtre « Améliorer l'environnement », 15 h 37)

- **Cause** : pour ne pas dépasser les limites, le logiciel retire les vieilles images de plans de l'échange avec l'IA. Les modèles récents lient leur réflexion à tout ce qui précède : dès qu'un ancien message change, Anthropic refusait tout l'échange.
- **Maintenant** : le logiciel demande à Anthropic d'écarter lui-même les réflexions qui ne correspondent plus (réglage prévu pour ça dans leur documentation). L'échange continue.
- Vaut aussi pour l'assistant (touche I).
- **Ta salle du Grütli** : relance « Améliorer avec l'IA » ; si la fenêtre a été fermée entre-temps, « Repartir de zéro ».
- **Non vérifié contre la vraie API** : je n'ai pas de clé ici. C'est essayé contre une copie qui applique la même règle. Si l'erreur revient, envoie-moi le message exact.

## Correction de la 4.88.0 (4 décembre) : les pendrillons arrêtent la lumière

Signalé par Benjamin, capture d'un gril habillé à l'appui : « les pendrillons sont censés bloquer la lumière ».

Quatre défauts se cumulaient. Tous corrigés.

- **Un projecteur accroché au pont qui porte le rideau le traversait entièrement.** Le rideau pendait dans l'axe du pont, donc en plein dans le projecteur, et les ombres ignorent ce qui est à moins de 35 cm de la lentille.
  - Le rideau s'attache maintenant sur un CÔTÉ du pont. Réglage « Côté du pont », dans la fenêtre « Habiller ce pont » et dans l'inspecteur du rideau : Automatique · Dans l'axe du pont · Côté … · Côté … (les côtés sont nommés : cour, jardin, face, lointain).
  - « Automatique » : le côté EXTÉRIEUR quand le pont borde une structure d'au moins trois ponts (les projecteurs du gril sont alors derrière le tissu) ; dans l'axe pour un pont seul ou un pont intermédiaire.
  - Un rideau tout contre la lentille arrête maintenant le faisceau et la lumière.
- **La fumée éclairée se voyait à travers le tissu**, de l'autre côté du rideau. Corrigé pour un rideau droit et fermé.
- **Loin derrière le rideau, la lumière retombait au sol** (au-delà de la portée de la carte d'ombre). Corrigé, pour tous les obstacles.
- **Une tranche de fumée de 10 à 40 cm restait éclairée derrière un obstacle mince.** Le faisceau s'arrête maintenant juste avant l'obstacle. Corrigé, pour tous les obstacles.
- Aussi : « habiller un pont » par l'assistant sans donner de hauteur posait un rideau de 30 cm ; il descend maintenant jusqu'au sol.
- **Tes projets** : un rideau déjà posé sous un pont de bord de structure passe tout seul du côté extérieur (17 cm de l'axe pour du H30V). L'accroche et les charges ne changent pas.
- **Limites** : un trait de lumière de quelques centimètres peut rester au pied du rideau, côté extérieur ; la fumée derrière un rideau en ARC ou un rideau OUVERT sur sa patience n'est pas masquée ;
  un rideau et un projecteur sur la même PERCHE de la salle restent dans le même axe (pas de côté pour les perches).

## Nouveauté de la 4.87.0 (4 décembre) : le sens des travées d'un gril

Demande de Benjamin, sur la fenêtre « Gril à plusieurs travées » : « choix de travée horizontal ou vertical ».

- **Avant** : les ponts intermédiaires d'un gril à travées allaient toujours de la face au lointain (verticaux sur le plan).
- **Maintenant** : la fenêtre a un choix « Ponts intermédiaires », sous « Travées (2 à 8) » :
  - « Face-lointain (verticaux) » : comme avant, les travées sont côte à côte de jardin à cour ;
  - « Jardin-cour (horizontaux) » : les travées sont l'une derrière l'autre, de la face au lointain. Les ponts intermédiaires s'appuient alors sur les ponts de jardin et de cour.
- Le choix se garde avec la structure : « Modifier la structure… » rouvre avec, et permet de le changer sur place (les ponts restent les mêmes, avec leurs charges saisies).
- L'assistant et le connecteur Claude le connaissent aussi (`sens_travees` : `face_lointain` ou `jardin_cour`).
- Un gril posé avant cette version ne change pas.
- **Limite** : un seul sens par gril (pas de quadrillage dans les deux sens à la fois).

## Nouveauté de la 4.86.0 (3 décembre) : les barres LED éclairent la salle

Demande de Benjamin : « les barres LED pour générer de la vraie lumière ? réflexion et ombre ? », puis « fais au mieux sans que ça soit trop gourmand ».

- **Ce qui change** : en mode spectacle, les barres LED éclairent le sol, les murs, le décor et les personnages, à la couleur et au niveau de ce qu'elles jouent (effet, vidéo, console).
  Avant, elles brillaient mais n'éclairaient rien, à part une lueur générale.
- **Comment c'est fait, pour rester léger** : les barres ne sont pas une lampe chacune. Elles sont regroupées en quelques ZONES (barres voisines qui regardent du même côté) ;
  chaque zone éclaire à la couleur moyenne de ses barres. Les ombres ne sont calculées que pour la ou les zones les plus longues.
- **Réglages** (module LED, onglet Image) :
  - « Lumière dans la salle » : Coupée · Légère (4 zones, sans ombre) · Normale (6 zones, 1 ombre, réglage de départ) · Belle (8 zones, 2 ombres). C'est un réglage du POSTE, pas du projet : un poste lent peut rester sur « Légère ».
  - « Force » : de 0 à 2. C'est un réglage à l'œil : le fabricant ne publie pas le flux lumineux de ses barres, le logiciel ne l'invente pas.
  - « Reflets au sol » : 0 = sol mat ; plus haut = sol satiné ou brillant, où chaque barre se reflète en une traînée qui suit le point de vue.
    Le reflet n'est dessiné que là où il y a vraiment un sol (rien dans le vide devant le nez de scène). Force et Reflets sont enregistrés avec le projet.
- **Les projecteurs gardent leurs ombres** : le nombre d'ombres possibles en même temps est limité par la carte graphique ; les barres en prennent 1 ou 2, les projecteurs gardent le reste (au moins 1).
- **Limites** : ce n'est pas un calcul photométrique (pas de lux) ; les reflets sont dessinés sur le sol seulement (pas sur les murs ni sur un plancher incliné) et ne sont pas cachés par un objet posé devant ;
  une zone éclaire depuis le milieu de ses barres : une très longue ligne de barres éclaire comme quelques sources larges, pas comme un trait continu.

### Correction de la 4.86.0 : les barres LED dans les calques du plan

Signalé par Benjamin le 3 décembre à 22 h 23 : « les barres LED ne sont pas dans les calques du plan 2D ».

- **Avant** : les barres étaient tracées sur le plan par-dessus tout le reste, hors des calques : impossible de les masquer, de les verrouiller ou de leur donner une couleur.
- **Maintenant** : le panneau Calques du plan a un calque « Barres LED », avec le nombre de barres. Il se règle comme les autres :
  - 👁 visible partout : éteint, les barres disparaissent du plan, de la vue de face, de la vue 3D, et elles n'éclairent plus la salle ;
  - ▦ visible sur le plan : éteint, elles restent dans la vue 3D mais quittent le plan et la vue de face ;
  - verrou : on ne peut plus les choisir ni les déplacer (un message le dit) ;
  - couleur : les barres la prennent sur le plan ; quand le câblage est affiché, la couleur de chaque circuit garde la priorité ;
  - ▲ ▼ : son rang parmi les calques (au départ : au-dessus de « Lumière », sous « Cotes »).
- **Limite** : les barres vont toutes dans ce calque ; on ne peut pas en ranger une partie dans un calque à soi.

## Nouveauté de la 4.85.0 (2 décembre) : la vue 3D sur un autre écran

Demande de Benjamin : « il faut pouvoir l'enlever et la mettre sur un 2e écran ».

- **Comment** : bouton « ⇱ Autre écran » à droite de la barre de la vue 3D, ou menu Affichage → « Vue 3D sur un autre écran ». Une fenêtre s'ouvre : on la glisse sur l'autre écran, puis « Plein écran » (ou F11).
- **Ce qui change** : la vue 3D QUITTE la fenêtre principale. Le plan, les listes, le patch, l'inspecteur prennent toute la place ; la barre de la vue (point de vue, Rendu, Étiquettes, Grille) reste en haut.
  Avant la 4.85, c'était l'inverse : la 3D restait en grand dans la fenêtre principale, l'autre fenêtre n'en était qu'une copie, et les panneaux étaient cachés.
- **Sur l'autre écran** : l'image en direct, à la taille exacte de la fenêtre (nette, sans bandes noires). La souris, la molette, le clic, le double-clic et le clavier y marchent
  (tourner, zoomer, sélectionner, déplacer, Suppr, Ctrl + Z…). Les étiquettes y sont affichées.
- **Revenir** : « ⇲ Ramener la 3D ici » (barre de la vue, ou milieu de la fenêtre principale), « Ramener » dans l'autre fenêtre, ou simplement la fermer. La disposition d'avant revient ;
  un panneau ouvert ou fermé entre-temps le reste. La disposition enregistrée garde la 3D : au lancement suivant, tout est normal.
- **Limites** : les menus qui s'ouvrent au clic droit dans la 3D et les bulles d'aide s'affichent dans la fenêtre principale, pas sur l'autre écran ; si la fenêtre principale est réduite
  dans la barre des tâches, l'image de l'autre écran se fige (le navigateur met alors le logiciel en veille) ; un seul autre écran à la fois.

## Nouveautés et corrections de la 4.84.0 (2 décembre) : rideaux, pendrillons, frises

- **Corrigé : un rideau accroché pend.** Accroché sur une perche ou sur un pont, un rideau, une frise ou un cyclo était dessiné AU-DESSUS de son accroche (de 6 à 12 m pour un rideau de 6 m).
  Son haut est maintenant au point d'accroche. Posé au sol, rien ne change. La coupe et la face étaient déjà justes.
- **Tissu** (inspecteur du rideau) : sept velours du catalogue Gerriets, avec leur laize et leur grammage (ASCONA 400 et 570, CLIVIA 450 et 600, ALICANTE, BARCELONA R-TEX, TOLEDO),
  ou « Autre » : laize et grammage à saisir. Sans tissu choisi : ni lés, ni métrage, et le poids reste celui saisi.
- **Ampleur** : à plat, 50 % ou 100 %. Les plis se voient en 3D.
- **Lés, métrage, poids** : nombre de lés (largeur développée ÷ laize, arrondi au lé entier), métrage (lés × hauteur, hors ourlets, têtes et raccords), poids du tissu seul.
  Le poids calculé devient celui de l'objet : c'est lui que portent le pont, la perche ou le cercle dans les charges. Au matériel : une ligne par rideau, avec tissu, lés et métrage.
- **Habiller un pont** : bouton « Habiller d'un rideau… » dans l'inspecteur du pont. Un rideau sur toute sa longueur, à la hauteur voulue (jusqu'au sol d'office), accroché à lui : il le suit.
- **Habiller un cercle** : bouton dans la fenêtre du cercle. Un rideau en rond sous le cercle, sur tout le tour ou une partie (« De » et « À », en degrés) ; il suit le cercle, et son poids
  compte dans « Accroché au cercle ».
- **Patience** : ouverture centrale, vers jardin ou vers cour ; ouverture de 0 à 100 % ; place des paquets repliés à régler (15 % d'office, à ajuster d'après le rideau réel).
  Au plan : les paquets en trait plein, le passage en pointillé.
- **Conduite** : « Enregistrer l'état » d'une mémoire garde l'ouverture des rideaux sur patience ; lancer la mémoire les ouvre ou les ferme dans son temps de fondu.
- **Assistant** : il peut régler l'ouverture d'un rideau sur patience.
- **Connecteur Claude** : juste après le lancement de StageFactory, une demande attend la fenêtre jusqu'à 25 secondes au lieu de 10 avant de répondre « StageFactory n'est pas ouvert ».
- **Limites** : la patience elle-même (rail, chariots) n'est ni choisie dans un catalogue ni comptée au matériel ; les tissus relevés sont des velours (pas de molleton, de tulle ni de toile de cyclo) ;
  un rideau en rond n'a pas de patience ; un objet posé à la main sur l'anneau d'un cercle ne suit toujours pas le cercle (seul le rideau qui l'habille le suit).

## Nouveautés et corrections de la 4.83.0 (2 décembre) : structures toutes faites, assistant

### L'assistant (version installée) : il ne dit plus « C'est fait. » sans l'avoir fait

Signalé par Benjamin sur une capture : trois demandes (« une scène extérieure pour un festival rock… »), trois « C'est fait. », rien de posé.

- **Cause principale** : la réponse du modèle était limitée à 2 000 jetons. Une commande qui pose beaucoup d'objets était coupée en route, donc jamais exécutée, et le logiciel
  affichait « C'est fait. » par défaut. La limite passe à 16 000 ; une réponse coupée n'est plus exécutée à moitié : le modèle est prévenu et reprend en plus petit.
- **Plus de « C'est fait. » par défaut** : sans texte du modèle, la réponse est le relevé de ce que les outils ont réellement fait (« objets posés : 9 »), ou « Je n'ai rien fait ».
  Les échecs (type inconnu, pont inconnu, cercle hors catalogue) sont dits.
- **Plein air** : « nouveau projet » sait créer un espace de plein air (avant : seulement des salles fermées, d'où les rideaux).
- **Scène** : nouvel outil qui pose une scène en praticables (largeur, profondeur, hauteur, jupe, garde-corps).
- **Structures** : nouvel outil qui pose une structure toute faite ou un cercle du catalogue en une phrase (voir plus bas).
- **Accrocher sur un pont** : un projecteur se pose sous un pont, par le nom du pont (avant : seulement sur une perche — et en plein air il n'y en a pas).
- **Questions** : « où sont les lumières ? » reçoit une réponse (nouvel outil qui lit les ponts et ce qui y est accroché), au lieu d'une action.
- Le modèle reçoit le lieu (plein air ou salle) et la liste des ponts posés ; il a droit à 30 étapes au lieu de 10.

### Structures toutes faites (Rigging → « Structure toute faite… »)

- **Cinq structures en plus** : gril à plusieurs travées (2 à 8, sur quatre tours ou suspendu), pont en U, pont en carré (suspendu), pont en croix (suspendu ou sur cinq tours),
  ponts en série (2 à 8 ponts parallèles, **chacun à sa hauteur**, suspendus ou en portiques). Avec les deux cercles du catalogue de la 4.82.
- **Réglages en plus** : travées (ponts intermédiaires), accroche sur tours ou sur moteurs, porte-à-faux d'un portique, hauteur par pont d'une série.
- **Une structure posée reste modifiable** : « Modifier la structure… » dans son inspecteur rouvre la fenêtre avec ses cotes. On change une cote, les ponts suivent sur place :
  ils gardent leur identité, leur charge admissible saisie, la capacité de leurs moteurs, et ce qui y est accroché (à la même proportion du pont).
  Si la structure a été glissée, tournée ou copiée depuis, elle est modifiée là où elle est.
- **Répéter…** : des copies en ligne (nombre, pas vers cour, pas vers le lointain) ou en cercle (nombre, centre, angle). **Miroir…** : cour / jardin ou lointain / face, autour d'un axe.
  Sur la structure entière ou sur un pont. Chaque copie est une structure à part ; les appareils accrochés ne sont pas recopiés.
- **Limites dites dans la fenêtre** : les ponts intermédiaires d'un gril sur tours s'appuient sur les ponts de face et du lointain par des tés ; le calcul ne reporte pas leur charge
  (à vérifier à la main). Une croix suspendue reçoit deux moteurs par bras, à ajuster. Rien n'est inventé sur les charges admissibles.
- Un projet d'avant s'ouvre comme avant ; ses structures n'ont pas « Modifier la structure… » (leurs cotes n'étaient pas gardées), mais se répètent et se copient en miroir.

## Nouveautés de la 4.82.0 (2 décembre) : le cercle de pont

Règle posée par Benjamin : on n'invente pas d'objet qui n'existe pas. Un cercle n'est proposé que tel qu'un catalogue de fabricant le donne.

- **Où le trouver** : bibliothèque, rayon Structure, « Cercle de pont (catalogue) » ; ou Rigging → « Structure toute faite… » → « Cercle suspendu » ou « Cercle sur tours ».
- **Ce qui se règle** (fenêtre « Cercle de pont », rouverte par « Régler le cercle… » dans l'inspecteur) : la gamme, le cercle du catalogue, la découpe,
  l'accroche (moteurs ou tours), le nombre de points, la hauteur. Rien d'autre : pas de diamètre libre, pas de point d'accroche placé à la main.
- **Catalogues relevés** : Prolyte H30V (cercle standard Ø 4 m en quatre éléments H30V-R200-4, et cercles à la découpe de 4 à 14 m), Prolyte H30D, H30L, X30V, X30D
  (cercle standard Ø 4 m), Global Truss F34 (neuf références d'éléments courbes, Ø 2 à 10 m).
- **Cercle à la découpe** : fabriqué à la commande. La règle Prolyte est affichée dès qu'on le choisit : aucun segment de plus de 5 m, 3 à 4 m conseillés, nombre pair de segments.
  Seules les découpes qui respectent la règle sont proposées ; la conseillée est prise d'office.
- **Points d'accroche** : 3, 4, 6, 8 ou 10, régulièrement espacés (3 à 8 pour Global Truss). C'est la condition du tableau des charges.
- **Charges** : celles du tableau du fabricant, jamais calculées. Relevées pour le Prolyte H30V (charge répartie et charge ponctuelle admissibles, par diamètre et par nombre de points).
  Pour les autres cercles : « inconnues ».
- **Poids** : « inconnu » quand le catalogue relevé ne le donne pas (c'est le cas de tous les cercles pour l'instant) : dans la fenêtre, l'inspecteur et la liste du matériel. Il compte alors pour 0 kg dans les totaux.
- **Ce qui est accroché au cercle** : la fenêtre compte les objets posés sur l'anneau (à 15 cm près, à la hauteur du cercle ou jusqu'à 1,5 m dessous), leur poids, et le compare aux valeurs du catalogue.
- **3D, plan, matériel** : membrures, barreaux, plaques aux coupes, moteurs sur chaînes ou tours ; au plan, l'anneau, les coupes et les points ; au matériel, une ligne par référence.
- **Limites** : les tours sont dessinées mais pas comptées au matériel (à composer en éléments droits) ; un objet posé sur l'anneau ne suit pas le cercle quand on le monte ;
  le cercle n'entre pas dans le calcul des charges des ponts droits.

### Correction de la 4.82.0 : coller sur Mac

- **Cmd + V ne collait rien dans un champ de saisie** (signalé par Benjamin sur la clé API de l'assistant). Cause : sur Mac, copier, couper, coller et tout sélectionner dans un champ
  passent par un menu « Édition », que la version installée n'avait pas. Il est ajouté (Annuler, Rétablir, Couper, Copier, Coller, Tout sélectionner).
  Hors d'un champ, rien ne change : Cmd + C / V copient et collent toujours les objets, Cmd + Z annule dans le projet. Windows et la version web n'étaient pas touchés.

## Nouveautés et corrections de la 4.81.0 (2 décembre)

- **Barres LED, un effet par groupe** : sélectionner des barres, « + Groupe » dans l'onglet Image ; le groupe joue son propre réglage, étalé sur ses barres à lui.
  Les mémoires d'effets gardent le réglage général et celui de chaque groupe.
- **Mémoires d'effets au clavier** : Maj + 1 à 9, dans tous les onglets.
- **Enchaînement** : les mémoires d'effets se suivent toutes seules, toutes les n secondes ou tous les n temps de la musique, à la suite ou au hasard.
- **Conduite** : « Enregistrer l'état » d'une mémoire de la conduite garde aussi les effets des barres ; lancer la mémoire les rappelle, avec son temps de fondu.
  Une case de l'onglet Image permet de s'en passer.
- **Murs LED de même nom** : dans les listes, leur numéro d'objet les distingue.
- **Connecteur Claude avec deux fenêtres StageFactory** : la commande attend la fenêtre utilisée en dernier quand elle est occupée
  (avant : après 4 secondes sans nouvelles, elle partait dans l'autre fenêtre).

## Nouveautés et corrections de la 4.80.0 (1er décembre, suite des essais de Benjamin)

- **Barres LED, effets lumineux** : les « contenus d'essai » sont devenus un outil. 25 effets (couleurs, mouvements, hasard, musique), la direction de l'effet
  (de la face au lointain, en tournant, le long du câblage…), « inversé », « du milieu », « par barre », vitesse, taille, netteté, une palette de 1 à 5 couleurs,
  un second effet par-dessus, du glitch, 16 réglages tout faits, et des mémoires gardées dans le projet, rappelées d'un clic, en fondu.
  Tout part en Art-Net vers les vraies barres, comme avant.
- **Mur LED** : il prend les mêmes sources en direct que le vidéoprojecteur — NDI reçu directement, caméra ou carte d'acquisition, écran ou fenêtre.
  L'état du signal s'affiche et se met à jour tout seul ; la source se retrouve à la réouverture du projet.
- **Barres LED, onglet Image** : la source, son contenu (NDI compris) et l'état du signal se règlent au même endroit ; une source invisible se crée toute seule
  quand il n'y en a pas, et se supprime d'un bouton. Le panneau d'une source invisible ne montre plus que ce qui la concerne.
- **sACN** : l'abonnement au réseau est refait dès que le réseau change et toutes les 30 secondes (avant : une seule fois, au lancement) ; les univers du projet
  et ceux qu'annoncent les émetteurs sont écoutés tout seuls ; la fenêtre DMX dit ce qui arrive vraiment, et pourquoi le sACN peut manquer quand l'Art-Net passe
  (le multicast n'est souvent pas relayé entre le Wi-Fi et le câble).
- **Corrections trouvées en relisant le module LED et le mur LED** : annuler le premier tracé de barres remettait les réglages du module à zéro ;
  un circuit à la main gardait les barres d'une copie supprimée et perdait celles d'une copie détachée ; deux murs LED pouvaient porter le même nom ;
  Ctrl+Z ne rendait rien pour un curseur, une couleur ou un texte du mur LED.

## Corrections de la 4.79.1 (1er décembre, premiers essais de Benjamin)

- **Barres LED, source invisible** : elle restait dessinée dans la salle, même supprimée. Elle est maintenant vraiment invisible : ni dans la vue 3D,
  ni sur le plan, ni dans le poids, la puissance, la liste de matériel, la légende, le DXF et le MVR. Elle reste dans la liste des objets :
  c'est là qu'on la choisit et qu'on la supprime.
- **Plan 2D** : dès qu'un mur LED était dans le projet, plus rien ne se choisissait au clic sur le plan. Corrigé.
- **Liste des objets** : la section d'un module (« Module · LED by garageCube ») se replie comme les autres groupes.
- **Bibliothèque** : modifier un modèle à soi laissait l'ancienne forme de ses objets dans la salle, en double, jusqu'à la réouverture du projet. Corrigé.

## Les trois formes

| Forme | Fichier | Pour qui |
| --- | --- | --- |
| Version web | dossier `stagefactory-web` à déposer sur https://stagefactory.app/web/ | tout le monde, sans installation |
| Windows | `StageFactory-Installation-Windows.exe` | testeurs invités |
| Mac | `StageFactory-Mac-Apple-Silicon.zip` (puce Apple), `StageFactory-Mac-Intel.zip` (Intel) | testeurs invités |

La version web n'a ni DMX reçu d'une console, ni NDI, ni sortie Art-Net, ni dossier de données, ni connecteur Claude.

## Limites connues

- Les calculs de charge, de puissance et de niveau sonore sont indicatifs.
- Installeurs non signés : Windows affiche un avertissement au premier lancement ; le Mac demande une commande dans le Terminal (voir LISEZMOI).
- Le double-clic sur un `.sfproj` n'existe pas encore sur Mac.
- Les médias (vidéos, images des écrans) ne sont pas dans le fichier `.sfproj`.
- Tout est en français.

## Ce qui n'a pas été vérifié sur du vrai matériel

Voir « Étape 3 » du document de Benjamin : MVR dans grandMA3, DXF et MVR dans Vectorworks, GDTF Share avec un compte, barres LED by garageCube,
installeur Mac, DMX d'une console. Pour la 4.80.0 : le NDI d'un vrai émetteur sur un mur LED, le sACN entre deux postes d'un vrai réseau
(ici : de vraies trames, sur un seul poste), les effets sur de vraies barres. Le double-clic sous Windows et le lien « Écrire le message » ont été essayés ici dans la fenêtre du logiciel
pour Linux, pas sous Windows.
