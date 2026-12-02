# LED by garageCube — module d'exemple

Ce dossier est un module de StageFactory. Il montre tout ce qu'un module peut ajouter : un onglet, des outils, un panneau, un dessin dans la vue 3D et sur le plan, des données dans le projet, un outil pour l'assistant.

- `plugin.json` : la carte d'identité du module.
- `index.js` : le point d'entrée. Lis-le en premier : chaque prise utilisée y est commentée.
- `gcled.js` : l'outil lui-même (modèle, 3D, tracé, panneau).
- `gccalc.js` : les calculs sans affichage (découpe en barres, formes, câblage, matériel).
- `gcfx.js` : les effets lumineux, sans affichage non plus (25 effets, directions, palettes, second effet par-dessus, glitch, musique). Il s'essaie avec Node.

Le guide : `docs/modules.md` du dépôt StageFactory.
