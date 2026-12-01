# Chantier « site de l'alpha StageFactory » — note de lancement

Écrite le 1er décembre 2026 pour démarrer le chantier dans une nouvelle conversation. Tout ce qu'il faut est dans ce dossier ; rien d'autre n'est à relire pour commencer.

## Comment démarrer la nouvelle conversation

Joins le fichier `dossier-site-alpha.zip` et écris par exemple :

> Voici le dossier du site de l'alpha de StageFactory. Lis `LISEZMOI-chantier-site.md`, pose-moi les questions de la partie 6, puis propose-moi une première maquette de la page.

## 1. Le but

Une page publique qui présente StageFactory et permet de demander l'accès à l'alpha. Une seule page pour commencer. Public visé : régisseurs, directeurs techniques, éclairagistes, scénographes, écoles — en Suisse romande d'abord, en français.

Deuxième usage : pouvoir la montrer à garageCube (Genève) pour l'outil consacré à leurs barres LED.

## 2. Le produit, en bref

StageFactory est un logiciel de préparation de spectacle : la salle, la lumière, le son, la vidéo, les LED et les structures en 3D dans une seule fenêtre ; la console lumière réelle le pilote en Art-Net ou sACN ; on voit le résultat avant le montage.

- Auteur : Benjamin Ducrot, régisseur général audiovisuel à Genève, plus de 15 ans de métier.
- Version actuelle : 4.75.1, en alpha. S'installe sur Windows et Mac ; les projets restent sur l'ordinateur.
- Description détaillée, métier par métier : `presentation-stagefactory.md` (écrite le 29.11 pour la version 4.72.5 ; le mur LED et l'outil LED by garageCube sont venus après, ils sont décrits dans `textes.md`).
- État réel, limites, ce qui n'est pas vérifié : `etat-des-lieux-2026-12-01.md`.

## 3. Ce qui est déjà prêt

| Fichier | Contenu |
|---|---|
| `textes.md` | Structure de la page en six parties et textes proposés pour chaque bloc. À relire par Benjamin : rien n'est validé. |
| `captures/` | 14 captures faites depuis le logiciel, sans retouche. Le numéro du nom renvoie au bloc de `textes.md`. |
| `marque/logo.png`, `marque/icon.png` | Logo et icône de Benjamin. |
| `presentation-stagefactory.md` | Dossier de présentation complet du logiciel. |
| `etat-des-lieux-2026-12-01.md` | Où en est le logiciel, ce qui n'a jamais été essayé en vrai. |

### Les captures

- `01-concert-1`, `01-concert-3` : concert en mode spectacle, image seule. Pour la tête de page.
- `02-salle-plan` : 3D et plan côte à côte. `11-plan` : le plan seul.
- `03-lumiere-1`, `03-lumiere-2` : spectacle de danse. Plateau trop petit dans l'image : à refaire de plus près.
- `04-pupitre` : le pupitre intégré.
- `05-son` : carte de couverture sonore.
- `07-mur-led`, `07-mur-led-signal` : mur LED, dalles et câblage.
- `08-led-scene-1`, `08-led-scene-9` : barres garageCube sur le plateau du concert, image seule.
- `08-led-garagecube` : l'outil et ses formes. `09-led-cablage` : circuits en couleur.

**Manquent** : `06` vidéo (aucune démonstration ne contient de vidéoprojecteur) et `10` structures. Les captures avec interface montrent une carte d'aide « Orbite » qu'il vaudrait mieux fermer avant de refaire.

Les captures se refont depuis le dépôt du logiciel (GitHub `benouzi/stagefactory`), pas depuis la conversation du site. Si de nouvelles images sont nécessaires, les demander dans la conversation StageFactory.

## 4. La marque

- Nom : **StageFactory** — « Stage » en blanc, « Factory » en ambre.
- Ambre : `#f9a023`. Fond sombre de l'icône : `#1a1c22`. Fond du logiciel : `#15171c`, panneaux `#1d2027`, traits `#343945`.
- Police du logiciel : Inter.
- Le logiciel est sombre ; les plans sont sur fond clair. Les deux ambiances existent donc dans les captures.

## 5. Les règles à tenir

- **Rien de promis.** La page décrit ce que le logiciel fait aujourd'hui. Pas de « bientôt », pas de fonction annoncée.
- **Dire que c'est une alpha.** Le logiciel aide à préparer et à vérifier ; il ne remplace ni une note de calcul ni le contrôle sur place.
- **Pas de faux témoignages, pas de chiffres inventés** (nombre d'utilisateurs, salles équipées…).
- **Noms et logos des autres** (garageCube, MadMapper, Avolites, fabricants de dalles et de projecteurs) : ne rien afficher sans la décision de Benjamin, et l'accord de garageCube pour leur nom et leur logo.
- Ton : simple, direct, tutoiement comme dans le logiciel. Phrases courtes.

## 6. Questions à poser à Benjamin avant de construire

1. **Adresse et hébergement** : quel nom de domaine ? Une page sur benjaminducrot.ch, ou un site à part ? Où est-il hébergé ?
2. **Accès à l'alpha** : formulaire, simple courriel, ou téléchargement libre ? Où arrivent les demandes ?
3. **Noms cités** : garageCube, MadMapper, Avolites, les fabricants — en toutes lettres ou générique ?
4. **L'assistant** : dire « Claude » sur la page, ou seulement « un assistant » ?
5. **Tête de page** : image fixe ou courte vidéo ? (Aucune vidéo n'existe encore.)
6. **Langues** : français seul pour commencer, ou anglais aussi ?
7. **Prix** : en parler (gratuit pendant l'alpha ?) ou ne rien dire ?
8. **Mentions légales et données** : qui est l'éditeur, quelle adresse de contact publier ?
9. **Lien avec le portfolio** : le site StageFactory renvoie-t-il vers benjaminducrot.ch, et l'inverse ?

## 7. Ordre de travail proposé

1. Réponses aux questions de la partie 6.
2. Relecture des textes de `textes.md` par Benjamin.
3. Maquette de la page (une version, puis retouches).
4. Captures manquantes (vidéo, structures, danse de plus près) : à demander côté logiciel.
5. Construction de la page, essai sur téléphone.
6. Mise en ligne, puis envoi à garageCube.

## 8. Ce qui n'est pas décidé

Tout ce qui est dans la partie 6. Les textes de `textes.md` sont une proposition de Claude, pas une version validée. Aucun hébergement n'est choisi, aucune page n'existe encore.
