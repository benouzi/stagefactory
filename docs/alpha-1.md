# StageFactory — Alpha 1 (version 4.79.1, 1er décembre 2026)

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
installeur Mac, DMX d'une console. Le double-clic sous Windows et le lien « Écrire le message » ont été essayés ici dans la fenêtre du logiciel
pour Linux, pas sous Windows.
