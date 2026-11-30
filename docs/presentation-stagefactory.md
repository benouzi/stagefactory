# StageFactory — dossier de présentation pour le projet marketing

État au 29 novembre 2026, version 4.72.5 (alpha). Ce document décrit le logiciel tel qu'il existe aujourd'hui : ce qu'il fait, pour qui, ce qui le distingue, et ce qui n'est pas encore fini ou pas encore vérifié. Tout ce qui est écrit ici vient du code et du journal de développement ; rien n'est une promesse.

---

## 1. En une phrase

**StageFactory est un logiciel de préparation de spectacle : on y monte la salle, le plan de feu, le son, la vidéo et les structures en 3D, on le pilote en DMX depuis sa console, et on voit le résultat avant le montage.**

Variante plus courte : « Prépare ton spectacle en 3D, branche ta console, vois le résultat avant d'arriver dans la salle. »

## 2. Qui l'a fait, et pourquoi

Benjamin Ducrot, régisseur général audiovisuel à Genève (vidéo, son, lumière, réseaux ; plus de 15 ans de métier, direction technique de salles et de festivals). Il construit StageFactory pour son propre travail : préparer une date sans avoir la salle, vérifier un plan de feu, montrer un rendu à une compagnie.

C'est l'argument central : **un outil fait par un régisseur, pour des régisseurs**, qui couvre tous les métiers du plateau dans une seule fenêtre.

## 3. Pour qui

- Régisseurs généraux, régisseurs lumière, son, vidéo.
- Directeurs techniques de salles, de compagnies et de festivals.
- Éclairagistes et scénographes qui veulent montrer une intention avant le montage.
- Écoles et apprentis (l'outil montre le lien entre plan, patch, DMX et rendu).

Ce n'est pas un outil de bureau d'études : il aide à préparer et à vérifier, il ne remplace ni une note de calcul ni le contrôle sur place.

## 4. Ce que fait le logiciel, métier par métier

### La salle (l'environnement)
- Salle paramétrique : dimensions, plateau, gradin, perches, rideaux, cyclo, frises, pendrillons.
- Salle, chapiteau ou scène de plein air : le vocabulaire s'adapte.
- **Création d'une salle depuis des plans** : PDF, DWG, DXF ou image, calés à l'échelle.
- Une salle se garde à part des projets, avec son **parc de matériel** (quantités, « posés sur stock », alerte quand on dépasse le stock) et son matériel installé à demeure.
- Import d'une fiche technique de salle avec l'aide de l'assistant (salle et perches, parc, matériel fixe).

### La lumière
- Bibliothèque de projecteurs : modèles génériques (PAR, découpes, fresnel, PC, lyres wash / beam / spot, barres LED, blinders, poursuite) et références de fabricants.
- **Fiches GDTF** : import d'un fichier, recherche dans GDTF Share, vrais modes DMX, vrais gobos et roues, modèle 3D de la fiche.
- Import depuis la bibliothèque **Avolites Titan**.
- Patch : univers, adresses, modes, numéros d'appareil, vérification des conflits.
- **Rendu en temps réel** : faisceaux dans la fumée, ombres, iris, couteaux, gobos, roue de couleurs, CTO, prisme, zoom, strobe.
- **Mode spectacle** (un bouton) : on passe de la vue de travail au rendu éclairé.
- Pupitre intégré : mémoires (cues), groupes, encodeurs, effets, réaction à la musique.
- Pose en série à la souris, accroche aimantée sur les perches et les ponts.

### Le DMX et la console
- **Entrée Art-Net et sACN** : la console lumière réelle pilote la prévisualisation.
- La fenêtre continue de tourner quand elle est derrière celle de la console.
- Export **MVR** pour échanger avec d'autres logiciels.

### Le son
- Enceintes, line arrays (boîtes, angles, poids, point d'accroche), micros, backline.
- **Carte de couverture sonore** (niveau direct, sans réverbération).

### La vidéo
- Vidéoprojecteurs réels avec leurs optiques : distance, décalage d'optique, 4 coins.
- Jusqu'à **16 vidéoprojecteurs** qui projettent en même temps ; empilage, raccord avec fondu de bord, grille de projecteurs, portrait.
- **Mapping** sur des volumes et sur des modèles 3D importés.
- Sources en direct : fichier, caméra, carte d'acquisition, écran, **NDI**.
- Murs LED.

### Les structures et le rigging
- Ponts (truss) par fabricant, tracés à la souris ou posés tout faits (grill, portique, pont simple, totem), moteurs, élingues, pieds.
- **Plan de charge** : charge par perche et par pont, reprise par moteur, avertissements.
- Rapport de sécurité.
- Praticables posés en bloc.

### Le décor et les personnages
- Catalogue de décor et d'accessoires, 19 personnages.
- Import de modèles 3D (.obj, .glb, .stl).
- Dessin de formes libres en plan, en coupe et en face.

### Les plans et les documents
- **Plan technique 2D** à côté de la vue 3D : plan, coupe, face.
- Calques, cotes, légende, cartouche.
- Export PDF et image ; liste des objets en tableau (tri, recherche, regroupement).

### L'assistant et le connecteur Claude
- Un assistant intégré qui agit dans le projet (poser, patcher, régler).
- Un **connecteur pour Claude** (38 outils) : Claude peut lire le projet, poser du matériel, créer une salle depuis des documents, vérifier le DMX, calculer une couverture sonore, régler la caméra et rendre une image de la vue (3D, plan, coupe, face).
- Rendu d'image par IA à partir de la vue (service externe).

### Le logiciel lui-même
- **Windows et Mac**, dans sa propre fenêtre (pas besoin de navigateur).
- **Pas de compte, pas de cloud obligatoire** : les projets, réglages, fiches et plans sont dans un dossier de l'ordinateur (Documents → StageFactory).
- Ctrl+S, sauvegardes datées automatiques (les 40 dernières, puis une par jour pendant 60 jours).
- Panneaux ancrables : chacun range son écran, une disposition par métier, export des dispositions d'un poste à l'autre.
- Annuler / rétablir, projet de démonstration fourni (37 objets, 30 projecteurs, 6 mémoires).
- Interface entièrement en français.

## 5. Ce qui le distingue

1. **Tous les métiers dans un seul outil** : lumière, son, vidéo, structures, plans. Les logiciels du marché sont en général spécialisés par métier.
2. **Du plan au rendu sans changer de logiciel** : le même projet donne le plan technique, le patch, le plan de charge et l'image éclairée.
3. **La vraie console pilote la prévisualisation** (Art-Net / sACN).
4. **Fait par quelqu'un du métier**, avec le vocabulaire du plateau (perches, pendrillons, nez de scène, jardin / cour).
5. **Les données restent chez l'utilisateur**, dans un simple dossier.
6. **L'IA comme assistant de régie** : créer une salle depuis une fiche technique, poser et patcher en langage courant.

À ne pas écrire : « remplace Vectorworks / Capture / WYSIWYG ». L'outil n'a pas été comparé point par point à ces logiciels.

## 6. État réel : ce qui marche, ce qui manque

Pour une page d'alpha, cette franchise est un atout.

**Solide (essais automatiques à chaque version)** : pose et patch, rendu lumière, mode spectacle, pupitre et mémoires, plan 2D, panneaux, dossier de données et sauvegardes, fiches GDTF, vidéoprojection et mapping, ponts et plan de charge.

**Fonctionne, mais peu ou pas essayé sur du vrai matériel** :
- le pilotage par une console réelle en Art-Net / sACN ;
- la réception NDI ;
- la fluidité sur des ordinateurs modestes et sur de gros projets ;
- l'import réel d'une fiche technique complète par Claude ;
- l'installation sur Mac (ouverture d'un logiciel non signé).

**Limites connues** :
- les calculs de charge sont une **aide à la préparation, pas une validation** : la contrainte et la flèche d'un pont ne sont pas calculées (tableaux du fabricant) ;
- la couverture sonore est un niveau direct, sans acoustique de salle ;
- plateau rectangulaire, pas de balcon ;
- installeurs non signés : Windows et macOS affichent un avertissement à la première ouverture ;
- pas de travail à plusieurs sur le même projet ;
- interface en français uniquement.

## 7. Ce que l'alpha attend des testeurs

- Installer, ouvrir la démonstration, monter une vraie date.
- Dire ce qui bloque, ce qui manque, ce qui est faux par rapport au métier.
- Brancher une console et dire si la prévisualisation suit.
- Indiquer l'ordinateur utilisé (Mac ou PC, carte graphique) et la fluidité ressentie.

## 8. Ton et vocabulaire

- Parler comme en régie : direct, concret, tutoiement possible.
- Mots à garder : plan de feu, patch, perche, pont, mémoire, mode spectacle, fiche technique, parc.
- Mots à éviter : « révolutionnaire », « tout-en-un ultime », jargon logiciel (Electron, WebGL, MCP).
- Toujours écrire l'avertissement sécurité à côté de tout ce qui parle de charges.

## 9. Matière disponible pour la page

- Le logiciel lui-même (captures et vidéos à faire dans le projet de démonstration).
- Installeurs Windows et Mac (Apple Silicon et Intel).
- Dépôt privé GitHub `benouzi/stagefactory` ; journal complet dans `HANDOVER.md`.
- À produire : une vidéo de 60 à 90 secondes, 4 à 6 captures par métier, un logo et une couleur de marque (l'interface est sombre, accent orange).

## 10. Questions à trancher avant de publier

1. Le nom « StageFactory » est-il libre (marque, nom de domaine) ?
2. Alpha gratuite ? Et ensuite : gratuit, licence, abonnement ?
3. Accès sur demande ou téléchargement libre ?
4. Où vit la page : sur benjaminducrot.ch ou sur un nom à part ?
5. Signature des installeurs avant l'ouverture de l'alpha, ou explication sur la page ?
6. Comment les testeurs envoient leurs retours (adresse, formulaire) ?
7. L'assistant et le connecteur Claude font-ils partie de l'alpha présentée, ou plus tard ?
8. Version anglaise : maintenant ou après les premiers retours ?
