# Écrire un module pour StageFactory

StageFactory couvre les standards du son, de la vidéo, de la lumière et du rigging. Ce qui est propre à un matériel ou à un usage s'ajoute en **module**, au besoin. Le module « LED by garageCube », livré avec le logiciel, sert d'exemple : `app/plugins/led-garagecube/`.

## Où vont les modules

- **Livrés avec le logiciel** : `app/plugins/<id>/`, listés dans `app/plugins/index.json`.
- **Ajoutés par l'utilisateur** : le dossier `plugins` du dossier de données de StageFactory. On y dépose le dossier du module, puis on ouvre le menu Outils → Modules.

Un module n'est chargé que si l'utilisateur le demande : sur la page Modules, ou à l'ouverture d'un projet qui en a besoin.

## Un module, c'est un dossier

```
mon-module/
  plugin.json     sa carte d'identité
  index.js        son fichier d'entrée
  …               ses autres fichiers
```

### plugin.json

```json
{
  "id": "mon-module",
  "name": "Mon module",
  "version": "1.0.0",
  "author": "Moi",
  "description": "Ce qu'il fait, en une phrase.",
  "entry": "index.js",
  "data": "monModule",
  "used": "objets",
  "adds": ["un onglet", "trois outils"]
}
```

- `id` : le nom du dossier, en minuscules, chiffres et tirets.
- `data` : la clé sous laquelle le module range ses données dans le projet.
- `used` : le nom d'une liste dans ces données, ou plusieurs (`["bars", "mems"]`). Non vide, elle veut dire « ce projet a besoin du module », même quand le module n'est pas chargé ; les données d'un module dont toutes ces listes sont vides ne sont pas écrites dans le fichier du projet (elles restent dans les pas d'annulation).
- `adds` : affiché sur la page Modules.

### index.js

```js
export function activate(api){
  api.dock.addIcons({ monIcone: '<path d="M4 12h16"/>' });
  api.dock.addTools({
    monOutil: { ic: 'monIcone', l: 'Mon outil', h: 'Ce qu\'il fait.', run: () => api.toast('Bonjour') }
  });
  api.dock.addDomain({ key: 'mon', label: 'Mon onglet', tools: ['sel', '#Essai', 'monOutil'] });
}
```

## Les prises offertes à un module (`api`)

| Prise | Ce qu'elle fait |
|---|---|
| `api.A`, `api.ST` | L'application (scène 3D, caméra, réglages) et le projet (`api.ST.S`), avec annuler (`pushUndo`), enregistrer (`touch`), messages (`toast`). |
| `api.dock.addIcons({…})` | Des icônes : tracés SVG dans une case de 24 × 24. |
| `api.dock.addTools({…})` | Des outils : `{ ic, l, h, run, on, opts }`. `on` dit si l'outil est allumé ; `opts` rend la liste du menu au clic droit ou à l'appui long. |
| `api.dock.addDomain({…})` | Un onglet de métier et sa barre de gauche : noms d'outils, `'-'` pour un trait, `'#Titre'` pour un titre de section. `boxSel` reçoit le cadre de sélection de la vue 3D. |
| `api.addAiTool({…})` | Un outil pour l'assistant et le connecteur : `{ name, description, inputSchema, execute }`. |
| `api.hook('lit', fn)` | « Il y a de la lumière » : pas de veilleuse en mode spectacle. |
| `api.hook('busy', fn)` | Le module prend les clics de la vue 3D. |
| `api.hook('key', fn)` | Les touches, avant les raccourcis du logiciel. |
| `api.hook('used', fn)` | Le projet a besoin du module. |
| `api.hook('list', fn)` | Des lignes dans la liste des objets : `{ label, sub, head, open }`. La section du module se replie comme les autres groupes ; repliée, son titre garde la ligne `head`. |
| `api.hook('summary', fn)` | Une ligne dans le résumé du projet. |
| `api.hook('planLines', fn)` | Des traits pour l'export DXF du plan : `{ a: [x, z], b: [x, z], layer }`. |
| `api.hook('videoSrc', fn)` | Les sources vidéo dont le module lit l'image. |
| `api.hook('universes', fn)` | Les univers DMX que le module lit (Art-Net ou sACN reçu) : la passerelle les écoute en sACN. |
| `api.hook('cueRec', fn)` | 4.81 — `fn(cue)` : appelée quand l'utilisateur enregistre l'état dans une mémoire de la conduite ; le module range ce qu'il veut garder dans `cue.ext.<sa clé>`. |
| `api.hook('cueGo', fn)` | 4.81 — `fn(cue, o)` : appelée quand cette mémoire est lancée (`o.instant` : sans fondu ; `cue.fade` : son temps de fondu). |
| `api.data(clé)` | Les données du module dans le projet. |
| `api.setDomain(clé)`, `api.toast(texte)` | Ouvrir un onglet, afficher un message. |

Le plan 2D se dessine par `window.PLANX.push(fn)` et ses clics se prennent par `PLAN.P.picker` : voir `gcled.js`.

## Les données dans le projet

Le projet a un sac `ext` : une clé par module. Le logiciel le garde et le réécrit tel quel, que le module soit chargé ou non. Un projet ouvert sans son module ne perd rien ; il le réclame à l'ouverture.

## Ce qui n'existe pas encore

- Retirer un module sans redémarrer le logiciel.
- Des garde-fous : un module est du code, il a accès au projet. N'installer que ceux dont on connaît l'auteur.
- Des prises pour la bibliothèque de matériel, les calques et la publication PDF.
- Une version de l'interface : elle peut encore bouger pendant l'alpha.
