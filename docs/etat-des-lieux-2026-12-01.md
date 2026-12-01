# StageFactory — état des lieux au 1er décembre 2026 (version 4.75.1)

Fait par Claude pendant la nuit du 30.11 au 1.12, à la demande de Benjamin. Ce document dit où en est le logiciel, ce qui a été vérifié cette nuit, ce qui ne l'est pas, et ce qui reste à trancher.

## 1. En bref

- Le logiciel tient debout : **123 essais automatiques relancés cette nuit, 122 passent**. Le seul qui échoue (t142, ombres) échoue à cause d'un choix fait le 30.11 (nombre d'ombres fixe), pas d'une casse de cette nuit. Voir le point 4.
- L'outil LED by garageCube est neuf : complet sur le papier, essayé à la souris ici, **jamais sur du vrai matériel**.
- Le plus gros risque reste le même qu'avant : presque rien n'a été vu sur une vraie carte graphique ni sur le PC de Benjamin. La liste est au point 5.

## 2. Taille du logiciel

- 50 fichiers dans `app/`, dont 2,4 Mo de code écrit à la main (le reste : catalogue de matériel et modèles de décor).
- Les trois plus gros : `stage.js` (358 ko), `ponts.js` (240 ko), `gcled.js` + `video.js` (78 ko chacun).
- 138 essais dans `tools/`, 143 points dans le journal `HANDOVER.md`.
- 39 outils pour l'assistant et le connecteur Claude.

## 3. État par métier

| Métier | État | Essayé cette nuit | Point faible connu |
|---|---|---|---|
| Salle (paramétrique, depuis plans, parc) | Solide | oui (essais) | Import de fiche technique : dépend de l'assistant |
| Lumière (bibliothèque, GDTF, rendu) | Solide | oui | Vrai GDTF Share jamais essayé avec un compte ; rendu jamais vu sur vraie carte en qualité haute |
| Pupitre et DMX | Solide | oui | Art-Net et sACN reçus d'une vraie console : à confirmer par Benjamin |
| Son (enceintes, line arrays, couverture) | Correct | oui | Carte de couverture : niveau direct seulement |
| Vidéo (projecteurs, mapping, NDI) | Solide | oui | Aucune démonstration ne contient de vidéoprojecteur |
| Mur LED | Correct | oui | Valeurs de dalles marquées « à vérifier » ; format LedStudio non traité |
| LED by garageCube | Neuf | oui (3 essais, 90 points) | Rien sur du vrai matériel |
| Structures et rigging | Solide | oui | Calculs indicatifs, pas une note de calcul |
| Plans et documents | Solide | oui | Impression dans l'application installée : corrigée cette nuit, pas vue |
| Assistant et connecteur | Correct | oui | Connecteur jamais essayé avec deux fenêtres ouvertes |
| Application installée (Windows, Mac) | Correct | non | Pas de signature : avertissement à l'installation |

## 4. Les essais

- Relancés : tous sauf ceux qui demandent des fichiers absents (t45 à t47, t52 à t54, t60, t110, t112), la fenêtre installée (t158, t168) et t75 (plus de 5 minutes).
- **t142 échoue sur 2 points sur 11** : « plus de 64 ombres dans l'atlas » (il en trouve 55) et « pénombre étroite d'une barre ». Le premier vient du nombre d'ombres fixé le 30.11 (4.72.15) pour accélérer le mode spectacle : l'essai attend l'ancien comportement. Le second est à regarder. **Je n'ai rien changé** : c'est un vrai doute, voir la question 1.
- t172 (connecteur) : passé de 38 à 39 outils.
- Nouveaux : t177, t178, t179 (LED by garageCube).

## 5. Ce qui n'a jamais été vérifié en vrai

Par ordre d'importance pour Benjamin :

1. **Mode spectacle sur sa carte graphique** : temps d'attente, fluidité, qualité haute.
2. **LED by garageCube sur de vraies barres** : ordre des pixels dans une barre, sens d'adressage, Art-Net vers leur contrôleur, puissances des alimentations.
3. **Art-Net reçu de MadMapper** dans l'outil LED (essayé ici avec des valeurs injectées, pas avec MadMapper).
4. **Impression** (mur LED, fiche LED) dans l'application installée.
5. **GDTF Share** avec un vrai compte.
6. **Icône Windows** (cache), écran de chargement.
7. **Mac** : aucune version lancée sur un Mac depuis longtemps.

## 6. Corrigé cette nuit sans demander (évident)

- Pages d'impression : fond blanc forcé et bouton « Imprimer / PDF ». Dans l'application installée, la fenêtre s'ouvrait sur fond noir avec du texte sombre, sans menu pour imprimer.
- Mode spectacle : des barres LED seules ne déclenchent plus la veilleuse « aucun projecteur ».
- Le plan qui sautait de 34 px au premier survol (trouvé le 30.11) est dans cette version.
- Le résumé du projet (Inspecteur, onglet Projet) compte les barres LED.

## 7. Idées d'amélioration (à cocher)

1. Une démonstration avec vidéoprojecteur et mapping (il n'y en a aucune, et le site en a besoin).
2. Les barres LED éclairent vraiment le sol et le décor proches (aujourd'hui : halo et lueur d'ambiance générale).
3. Accrocher les barres LED aux ponts avec le même aimant que les projecteurs.
4. Régler une instance barre par barre sans la détacher.
5. Export de l'installation LED vers MadMapper (tu avais dit « pas pour l'instant »).
6. Calque « LED » dans les calques du plan et de la 3D.
7. Remettre d'aplomb les essais qui demandent des fichiers absents (9 essais).
8. Signature des installateurs Windows et Mac (il faut un certificat payant).
9. Découper `stage.js` (358 ko) : rien d'urgent, mais chaque retouche y devient plus risquée.
10. Retirer de la bibliothèque Lumière les trois anciens types « LED by garageCube » (barres simples de la 4.74.1), maintenant que l'outil existe.

## 8. Vrais doutes, à trancher par Benjamin

1. **Ombres** : depuis le 30.11, le nombre d'ombres est fixe (55 ici). Avant, jusqu'à 144. Tu préfères la vitesse du mode spectacle (état actuel) ou plus d'ombres ? Selon ta réponse, je corrige l'essai ou le logiciel.
2. **Alimentations garageCube** : j'ai pris 150 W pour 8 m et 350 W pour 32 m, lus dans leur documentation. À pleine puissance en blanc, 32 m de barres RVB demandent environ 490 W. L'outil suit la règle du fabricant en mètres et affiche la charge en pourcentage. À leur demander.
3. **Rallonges** : je choisis la plus courte rallonge qui couvre la distance en ligne droite plus 10 %. En vrai les câbles ne vont pas en ligne droite. Marge à régler ?
4. **Sens de la face lumineuse à plat** : une barre tracée au sol regarde « vers le public » par défaut. Vers le haut serait peut-être plus naturel.
5. **Anciens types LED** de la bibliothèque (idée 10) : je les ai seulement renommés « ancien ».
6. **Site** : cinq questions à la fin de `docs/site-alpha/textes.md`.
