# Lecteur DWG (LibreDWG) — module pour StageFactory

Ce module lit les plans **DWG**. Il sert à « Créer un environnement depuis des plans » et aux fonds de plan.
Sans lui, StageFactory lit les plans PDF, DXF et les images ; pour un DWG, il demande ce module ou un export DXF.

## Installer

1. Dans StageFactory : **Outils → Modules…** La page affiche le dossier des modules (en général `Documents/StageFactory/plugins`).
2. Déposer ici le dossier `dwg-libredwg` tout entier (avec `plugin.json`, `index.js`, `dist` et `wasm`).
3. Rouvrir la page Modules : « Lecteur DWG (LibreDWG) » apparaît. Il se charge tout seul au premier DWG ouvert.

Le module demande la version installée de StageFactory : la version web ne charge pas de module ajouté.

## Licence

Ce module et la bibliothèque LibreDWG qu'il contient sont distribués sous la **licence publique générale GNU, version 3** (fichier `COPYING`).
Tu peux les redistribuer et les modifier selon cette licence. Ils sont fournis sans aucune garantie.

- LibreDWG : https://www.gnu.org/software/libredwg/
- Sa version WebAssembly (dossiers `dist` et `wasm`) : https://github.com/mlightcad/libredwg-web
- Le code du module lui-même est le fichier `index.js`, lisible tel quel.

StageFactory n'est pas sous cette licence : c'est pour cela que le lecteur DWG est un module à part.
