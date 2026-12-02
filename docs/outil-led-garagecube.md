# Outil « LED by garageCube » — cahier des charges (30.11.2026)

Demande de Benjamin : un outil À PART pour ce matériel, « un peu comme l'outil de structures : on pose les barres, on les dessine comme on veut », en 2D et en 3D, avec l'option diffuseur. garageCube sont des amis, bien implantés à Genève : il faut pouvoir leur présenter quelque chose d'intéressant pour eux. « On va passer du temps là-dessus. »
La 4.74.1 (barres posées comme de simples projecteurs) ne convient pas.

## Le matériel (lu dans les manuels fournis par Benjamin, `docs/garagecube/`, et sur shop.garagecube.com)

- Barre sfx-01 : profilé aluminium 2,5 × 1,5 cm ; longueurs 1 m (400 g), 50 cm (225 g), 25 cm (160 g) ; 12 V ; pas des LED 16,5 mm ; IP60, intérieur seulement.
- RVB : LED 5050 pilotées par groupes de trois → 20 pixels RVB par mètre (60 adresses pour 1 m, 30 pour 50 cm, 15 pour 25 cm) ; 15,3 W max pour 1 m, 7,6 W pour 50 cm.
- Blanc pur : LED 3528, chaque LED pilotée seule → 60 adresses par mètre (30 pour 50 cm) ; 12 W max pour 1 m.
- Chaque barre : câble d'ENTRÉE à un bout, câble de SORTIE à l'autre ; un seul câble porte courant et signal ; auto-adressage dans l'ordre de branchement.
- Par barre : 2 pièces de montage (une à chaque bout, vis M4), 1 diffuseur blanc, 1 capot transparent, 2 embouts « Caps-01 », 2 « Caps-02 ».
- Kit 1 m : 8 barres ; kit 50 cm : 16 barres. Dans la boîte : alimentation P1 (100-260 V), câble en T courant + signal T1, câble en T courant T2, 2 câbles de 5 m, 2 de 2 m, 8 de 1 m, bouchons mâle et femelle, contrôleur USB → DMX C1 (en option).
- Câblages du manuel : (1) une ligne, 4 m au plus ; (2) deux lignes de 4 m depuis T1, soit 8 m ; (3) une ligne de 8 m avec réinjection de courant par T2 au milieu.
- Limites : 8 m de barres par circuit ; 8 m par alimentation « 1 univers » (150 W), 32 m par alimentation « 4 univers » (350 W) ; 5 m de câble au plus entre l'alimentation et la première barre ; ne rien suspendre aux barres ; élingue de sécurité en hauteur.
- Contrôleurs vendus : USB → DMX 1 univers (8 m) ; Art-Net → DMX 8 univers (8 sorties XLR 3, 64 m, 48 × 50 × 240 mm, 2,25 kg) ; Art-Net → DMX 16 univers (128 m).
- Formes : connecteurs à imprimer en 3D pour les solides de Platon — tétraèdre 6 barres / 12 connecteurs, cube 12 / 24, octaèdre 12 / 24, dodécaèdre 30 / 60, icosaèdre 30 / 60.

## Réponses de Benjamin au questionnaire

1. But : prévisualisation ET préparation complète (câblage, matériel, plans). Pas le pilotage en premier.
2. Quantité de matériel : sans limite, pas un sujet.
3. Pose : ligne brisée découpée en barres ; formes toutes faites ; solides de Platon.
4. Angles : aimantés sur les angles courants, débrayable (« pour l'instant »).
5. Barres bout à bout ET libres : les barres proches s'aimantent, mais on peut les laisser libres.
6. Dessin sur le plan, sur la vue de face, en 3D sur un plan quelconque, et sur une structure existante.
7. Diffuseur : par barre (sur la sélection).
8. L'orientation de la face lumineuse compte : options d'orientation par barre, « être malin », et des INSTANCES (un motif dessiné une fois, répété).
9. (sans réponse) supports et connecteurs dessinés et comptés : à trancher.
10. Blanc pur : oui.
11. Câblage tracé de barre en barre avec alertes : oui.
12. Contrôleurs : ceux de leur boutique (ci-dessus).
13. Image : les deux (StageFactory calcule depuis une vidéo ou le NDI ; ou MadMapper pilote et StageFactory montre l'Art-Net reçu).
14. Export vers MadMapper : pas pour l'instant.

## Lots proposés (à valider)

1. Le modèle et le dessin : objet « installation LED » fait de barres (longueur, type RVB ou blanc, diffuseur, orientation), outil de tracé sur le plan et en 3D (ligne brisée découpée en 100 / 50 / 25 cm, angles aimantés, bouts aimantés), sélection et réglages par barre, rendu 3D fidèle (profilé, diffuseur blanc / transparent / nu).
2. Les formes et les instances : formes 2D paramétrables, solides de Platon, motifs répétés (instances), pose sur une structure.
3. Le câblage et le matériel : ordre de branchement tracé, circuits de 8 m, T1 / T2, alimentations, contrôleurs, adresses automatiques, alertes, liste de matériel (barres, câbles par longueur, supports, connecteurs à imprimer), plan à imprimer.
4. L'image : pixel mapping depuis une vidéo ou le NDI, réception Art-Net de MadMapper, sortie Art-Net.

## Effets lumineux (4.80.0 — demande de Benjamin du 1.12.2026)

« Le contenu d'effet sur les barres me plaît, j'aimerais faire plein d'effets différents, changer les couleurs et envoyer en Art-Net. » Puis : « j'ai particulièrement apprécié le chenillard sur du tunnel car il va de face au lointain ; une option reverse et glitch pourrait être sympa ».

Onglet **Image** du panneau, « Les barres montrent : Des effets lumineux ». Le calcul est dans `gcfx.js` (sans affichage, essayé avec Node), les réglages dans `gcled.js`.

- **Un réglage** (« look ») = un effet de **fond**, un effet **par-dessus** facultatif, un taux de **glitch**. Il vit dans `S.ext.gc.look`.
- **25 effets**, en quatre familles. Couleurs : plein feu, dégradé, arc-en-ciel, respiration, éteint. Mouvements : vague, balayage, aller-retour, chenillard, comète, remplissage, rideau, pointillés qui courent, plasma. Hasard : scintillement, étincelles, pluie, feu, barres au hasard, neige, éclairs, stroboscope. Musique : niveau sonore, spectre, battement (ils suivent la musique jouée dans StageFactory ; sans musique, un faux tempo, pour se voir).
- **La direction** change tout : de jardin à cour, de bas en haut, **de la face au lointain**, du centre vers les bords, en tournant, barre après barre (ordre du tracé), le long du câblage, le long de chaque circuit, le long de chaque barre.
- **Sens** : « inversé » (le reverse demandé), « du milieu » (symétrique), « par barre » (chaque barre réagit d'un bloc : les barres au même endroit forment une marche, chaque marche dure autant — les cadres d'un tunnel s'allument un par un).
- **Curseurs** : vitesse (0 à 3), taille (0,1 à 5), netteté (0 à 1). Leur sens exact est dit sous chaque effet.
- **Couleurs** : une palette de 1 à 5 couleurs, 14 palettes toutes faites, et la répartition : selon la place, selon l'effet, une seule, qui tourne dans le temps, une par barre.
- **Par-dessus** : le second effet a les mêmes réglages, un mélange (ajouter, le plus fort, par-dessus, masque) et un niveau.
- **Glitch** : par instants (un dixième de seconde), des barres décrochent — noir, éclat blanc, couleurs permutées, image décalée.
- **Tout fait** : 16 réglages prêts (Tunnel qui file, Radar, Pluie sur fond de nuit, Orage, Enseigne…), comme points de départ.
- **Mémoires** : « + Mémoire » garde le réglage dans le projet (`S.ext.gc.mems`, 60 au plus) ; un clic la rappelle, en **fondu** (`S.ext.gc.fade`, en secondes ; 0 = d'un coup). On la nomme, on la remplace, on la supprime. Le fichier du projet garde les mémoires même s'il n'y a plus de barre.
- **Sortie** : ce que montrent les barres part en Art-Net (un univers par circuit), comme avant.
- **Projets d'avant** : `fx` et `speed` deviennent un réglage au premier chargement (`gcLegacy`) ; le chenillard d'avant garde exactement son allure. `fx` reste écrit, pour une version plus ancienne.
- **Assistant et connecteur** : l'outil `led_garagecube`, action `image`, règle tout cela (`contenu`, `couleurs`, `direction`, `inverse`, `milieu`, `par_barre`, `vitesse`, `taille`, `nettete`, `couleur_prise`, `dessus`, `glitch`, `tout_fait`, `memoire`, `garder`, `oublier_memoire`, `fondu`).

Ajouter un effet : une ligne dans `GC_FX` (identifiant, nom, famille, direction, répartition et palette par défaut, aide) et un `case` dans `gcLayerAt` qui rend une intensité de 0 à 1 (et, s'il le faut, une place dans la palette). Les neuf identifiants d'avant la 4.80 ne changent plus. Essais : `tools/t190.py`.

### Depuis la 4.81.0 (les trois idées ci-dessus, validées par Benjamin le 2.12.2026)

- **Groupes de barres** (`S.ext.gc.zones = [{ id, n, ids, look }]`) : « + Groupe » avec la sélection ; le groupe joue son réglage, les barres hors groupe jouent `S.ext.gc.look`. Chaque réglage s'étale sur ses propres barres (`fxPrepSet` prépare un jeu de points par groupe). Une barre n'est que dans un groupe ; barres supprimées ou détachées suivies comme pour les circuits à la main. 24 groupes au plus.
- **Mémoires** : elles gardent `look` et, s'il y a des groupes, `z` (le réglage de chaque groupe, par identifiant). `applyFx(m, fondu)` les rappelle ; un groupe absent de la mémoire garde son réglage.
- **Clavier** : Maj + 1 à 9 rappelle les mémoires 1 à 9, dans tous les onglets, hors saisie (les chiffres seuls restent aux vues, Alt + chiffre aux panneaux).
- **Enchaînement** (`S.ext.gc.seq = { on, by: 's' | 'beat', n, order: 'suite' | 'hasard' }`) : `seqTick(dt)`, appelé à chaque image. Les temps sont ceux de la musique jouée dans StageFactory ; sans musique, 120 à la minute. Pas de pas d'annulation : c'est de la restitution.
- **Conduite** (`S.ext.gc.cue`, vrai par défaut) : deux prises nouvelles pour les modules, `cueRec(cue)` (appelée par « Enregistrer l'état » : le module écrit dans `cue.ext.<clé>`) et `cueGo(cue, o)` (appelée quand la mémoire est lancée). Le module y range l'état complet des effets et le rappelle avec le fondu de la mémoire.
- **Assistant** : `groupe` (régler l'effet d'un groupe par son nom), `enchainer`, `enchainer_toutes_les`, `enchainer_unite` ; « lire » rend les groupes.

Essais : `tools/t194.py`. Pas fait : créer un groupe depuis l'assistant ; une touche par groupe ; l'enchaînement piloté par la conduite.
