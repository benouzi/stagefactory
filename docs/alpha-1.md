# StageFactory — Alpha 1 (version 4.85.0, 2 décembre 2026)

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
