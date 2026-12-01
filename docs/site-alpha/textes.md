# Site de l'alpha — textes et captures proposés (1.12.2026, version 4.75)

Proposition à relire par Benjamin. Les textes décrivent ce que le logiciel fait aujourd'hui, pas ce qu'il fera. Chaque bloc a sa capture dans `captures/` (toutes faites depuis le logiciel, sans retouche).

## Structure proposée de la page

1. **Tête de page** — logo, phrase d'accroche, un bouton « Demander l'accès à l'alpha », une grande capture (concert en mode spectacle).
2. **Trois promesses** en une ligne chacune.
3. **Les outils**, un bloc par métier : un titre, deux ou trois phrases, une capture. Alterner image à gauche / à droite.
4. **Fait par un régisseur** — qui, pourquoi, où (Genève).
5. **Où en est l'alpha** — ce qui marche, ce qui reste à vérifier, comment participer.
6. **Pied de page** — contact, mentions.

## 1. Tête de page

**Titre** : Prépare ton spectacle en 3D. Vois-le avant d'arriver dans la salle.

**Sous-titre** : StageFactory réunit la salle, la lumière, le son, la vidéo, les LED et les structures dans une seule fenêtre. Tu branches ta console, et la prévisualisation suit.

**Bouton** : Demander l'accès à l'alpha

Capture : `01-concert-3.jpg` (refrain) ou `01-concert-1.jpg` (couplet), image seule sans interface

## 2. Trois promesses

- **Tous les métiers du plateau, un seul fichier.** Lumière, son, vidéo, LED, rigging : chacun son onglet, le même projet.
- **Du plan au rendu.** Le même dessin donne le plan technique, la liste de matériel et l'image éclairée.
- **Ta console pilote.** Art-Net et sACN en entrée : ce que tu programmes se voit tout de suite.

## 3. Les outils

### La salle
Monte ta salle en quelques réglages, ou pars de ses plans : PDF, DWG, DXF ou image, calés à l'échelle. La salle se garde à part des projets, avec ses perches, son parc de matériel et ce qui y est installé à demeure.

Capture : `02-salle-plan.jpg`

### La lumière
Une bibliothèque de projecteurs génériques et de références de fabricants, les fiches GDTF avec leurs vrais modes, gobos et roues. Le rendu montre les faisceaux dans la fumée, les ombres, l'iris, les couteaux, le prisme. Un bouton fait passer de la vue de travail au mode spectacle.

Capture : `03-lumiere-1.jpg` ou `03-lumiere-2.jpg` (à refaire de plus près : le plateau est petit dans l'image)

### Le pupitre et le DMX
Un pupitre intégré pour les mémoires, les groupes et les effets. Ou ta vraie console : StageFactory reçoit l'Art-Net et le sACN, et vérifie le patch (adresses, chevauchements, univers reçus).

Capture : `04-pupitre.jpg`

### Le son
Enceintes, line arrays avec leurs angles et leur poids, micros, backline. Une carte de couverture montre le niveau direct dans le public.

Capture : `05-son.jpg`

### La vidéo
Des vidéoprojecteurs réels avec leurs optiques : distance, décalage, quatre coins. Jusqu'à seize projecteurs en même temps, raccord avec fondu de bord, mapping sur des volumes. Les sources arrivent en direct : fichier, caméra, écran, NDI.

Capture : à faire (aucune des démonstrations ne contient de vidéoprojecteur : il faut un projet d'exemple)

### Le mur LED
Choisis la dalle du fabricant, donne la taille du mur : StageFactory compte les dalles, trace le câblage du signal et de l'alimentation, sort la liste de matériel et les plans à imprimer.

Captures : `07-mur-led.jpg` (dalles), `07-mur-led-signal.jpg` (câblage du signal)

### Les barres LED by garageCube
Un outil à part pour les barres sfx-01. Tu traces une ligne, elle se découpe en barres de 1 m, 50 cm et 25 cm. Formes toutes faites, solides, motifs répétés. L'outil câble les circuits, compte le matériel et allume les barres : contenu d'essai, vidéo, ou l'Art-Net de MadMapper.

Captures : `08-led-scene-1.jpg` (barres sur le plateau du concert, image seule), `08-led-garagecube.jpg` (l'outil et ses formes), `09-led-cablage.jpg` (circuits en couleur sur la vue de face)

### Les structures et le rigging
Ponts découpés en éléments du fabricant, points d'accroche, moteurs. Les charges se calculent par perche et par point, avec des alertes quand on dépasse.

Capture : à faire

### Les plans et les documents
Plan, coupe et vue de face à l'échelle, cotes, cartouche. Publication en PDF, listes de matériel, patch, export MVR pour les autres logiciels.

Capture : `11-plan.jpg`

### L'assistant
Décris ce que tu veux, l'assistant le pose : « un plan de feu de face en découpes », « un tunnel de huit cadres LED ». StageFactory se branche aussi à Claude par un connecteur.

### Chez toi, hors ligne
StageFactory s'installe sur Windows et sur Mac. Tes projets restent sur ton ordinateur.

## 4. Fait par un régisseur

StageFactory est construit par Benjamin Ducrot, régisseur général audiovisuel à Genève. Plus de quinze ans de plateau, en vidéo, en son, en lumière et en réseaux. L'outil sert d'abord à son propre travail : préparer une date sans avoir la salle, vérifier un plan de feu, montrer une intention à une compagnie.

## 5. Où en est l'alpha

**Ce qui marche aujourd'hui** : tout ce qui est décrit sur cette page tourne dans la version 4.75.

**Ce qui reste à éprouver** : le logiciel est jeune. Il aide à préparer et à vérifier ; il ne remplace ni une note de calcul ni le contrôle sur place. Plusieurs fonctions n'ont pas encore été essayées sur du vrai matériel (sortie Art-Net vers les barres LED, par exemple).

**Participer** : l'alpha est ouverte à quelques régisseurs et techniciens. On te demande d'essayer sur un vrai projet et de dire ce qui cloche.

## Questions pour Benjamin (à trancher avant de publier)

1. Le nom « LED by garageCube » et leur logo sur le site : à demander à garageCube avant de les afficher.
2. Les noms de fabricants (dalles LED, projecteurs, MadMapper, Avolites) : les citer en toutes lettres, ou rester générique ?
3. L'assistant : dire « Claude » sur la page, ou seulement « un assistant » ?
4. Accès à l'alpha : formulaire, courriel, ou téléchargement libre ?
5. Une vidéo courte en tête de page plutôt qu'une image fixe ?

## Captures « l'outil en action » (ajoutées le 1.12 à 4 h, demandées par Benjamin)

Faites dans un projet vide, pas dans la démonstration : on voit l'outil, son panneau et ce qu'il produit.

- `05-son-line-array.jpg` : deux line arrays posés d'un clic ; à droite la coupe, avec la ligne de profil en gros plan et ses angles ; l'inspecteur donne le poids et le niveau à 10 et 20 m.
- `10-structures.jpg` : un gril sur quatre tours posé d'un coup ; le plan le cote, l'inspecteur liste les pièces du fabricant.
- `08-led-outil.jpg` : l'onglet LED — étoile, hexagone, cadre et icosaèdre, les circuits en couleur sur la vue de face, le tableau des univers.
- `06-video.jpg` : un vidéoprojecteur et son écran ; le gabarit de projection sur le plan, la taille d'image et la luminosité dans l'inspecteur.
- `03-lumiere-outil.jpg` : cinq lyres avec gobos et couleurs dans la fumée, en mode spectacle.

À refaire de plus près si on veut de vraies images de promotion : chaque capture montre toute la fenêtre ; un recadrage sur l'outil serait plus parlant sur le site.
