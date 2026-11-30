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
