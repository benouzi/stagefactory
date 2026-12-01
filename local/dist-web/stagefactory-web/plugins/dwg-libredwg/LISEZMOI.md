# Lecteur DWG (LibreDWG) — module de StageFactory

Ce module lit les plans **DWG**. Il sert à « Créer un environnement depuis des plans » et aux fonds de plan.
Il est livré avec StageFactory et se charge tout seul au premier plan DWG ouvert : il n'y a rien à installer.

## Pourquoi un dossier à part

Le lecteur repose sur LibreDWG, une bibliothèque libre sous **licence publique générale GNU, version 3** (fichier `COPYING`).
Ce module et la bibliothèque qu'il contient (dossiers `dist` et `wasm`, ajoutés à la fabrication) sont distribués sous cette licence :
tu peux les redistribuer et les modifier selon ses termes. Ils sont fournis sans aucune garantie.

- LibreDWG : https://www.gnu.org/software/libredwg/
- Sa version WebAssembly : https://github.com/mlightcad/libredwg-web
- Le code du module est le fichier `index.js`, lisible tel quel.

Le reste de StageFactory ne contient aucun code propre à LibreDWG. Pour retirer le lecteur DWG, ou le remplacer par un autre,
il suffit de supprimer ou de remplacer ce dossier ; le logiciel lit alors les plans PDF, DXF et les images.
