# StageFactory — Alpha 1 (version 4.81.0, 2 décembre 2026)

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
