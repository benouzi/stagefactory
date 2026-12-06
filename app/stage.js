// Atelier de prévisualisation : objets (lumière, vidéo, son, structure), bibliothèque, console, patch, documents.
import * as THREE from 'three';
import { TransformControls } from 'three/addons/controls/TransformControls.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { createLed } from './led.js';
import './gdtfnorm.js';          /* 4.107 (GDTF lot A) : la lecture d'une fiche selon la norme — window.GDTFN */
import { createCercle } from './cercle.js';
import { createRideau } from './rideau.js';
import { initPlugins } from './plugins.js';
import { initFiles } from './files.js';
import { initRetours } from './retours.js';
import { initDepart } from './depart.js';
import { DECOR_LIST } from './decor-list.js';
import { LA_LIB, LA_FREE } from './la-data.js';
import { CATALOG, FAMILIES } from './catalog.js';

let A, $, scene, fmt;
const D2R = Math.PI / 180, R2D = 180 / Math.PI;
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const uid = () => Math.random().toString(36).slice(2, 9);

// ============================================================ bibliothèque intégrée
const CATS = { lum: 'Lumière', vid: 'Vidéo', son: 'Son', str: 'Structure & décor' };
const LIB = [
  { id: 'par-led', cat: 'lum', kind: 'par', name: 'PAR LED RGBW', lumens: 3000, zoom: [24, 24], color: 'rgb', modes: [['RGBW', 7], ['Étendu', 10]], w: 4.5, p: 180 },
  { id: 'par-zoom', cat: 'lum', kind: 'par', name: 'PAR LED zoom', lumens: 4500, zoom: [10, 50], color: 'rgb', modes: [['RGBW + zoom', 9]], w: 6, p: 250 },
  { id: 'decoupe', cat: 'lum', kind: 'prof', name: 'Découpe LED 15-30°', lumens: 8000, zoom: [15, 30], color: 'white', modes: [['Dimmer 16 bits', 2], ['Dimmer', 1]], w: 9, p: 250 },
  { id: 'decoupe-l', cat: 'lum', kind: 'prof', name: 'Découpe LED 25-50°', lumens: 8000, zoom: [25, 50], color: 'white', modes: [['Dimmer 16 bits', 2]], w: 8.5, p: 250 },
  { id: 'fresnel', cat: 'lum', kind: 'fresnel', name: 'Fresnel LED 15-55°', lumens: 9000, zoom: [15, 55], color: 'white', modes: [['Dimmer 16 bits', 2]], w: 8, p: 280 },
  { id: 'pc1k', cat: 'lum', kind: 'fresnel', name: 'PC 1 kW halogène', lumens: 7000, zoom: [10, 60], color: 'gel', modes: [['Gradateur', 1]], w: 7, p: 1000 },
  { id: 'wash', cat: 'lum', kind: 'wash', mover: true, name: 'Lyre wash LED', lumens: 8000, zoom: [6, 50], color: 'rgb', modes: [['Standard', 15], ['Étendu', 21]], w: 8, p: 350 },
  { id: 'beam', cat: 'lum', kind: 'beam', mover: true, name: 'Lyre beam', lumens: 4000, zoom: [2, 6], color: 'rgb', modes: [['Standard', 16], ['Étendu', 20]], w: 17, p: 400 },
  { id: 'spot', cat: 'lum', kind: 'spot', mover: true, name: 'Lyre spot / profile', lumens: 14000, zoom: [5, 45], color: 'rgb', modes: [['Standard', 24], ['Étendu', 32]], w: 23, p: 650 },
  /* 4.74.1 — LED by garageCube : barres fines RVB de 25 cm, 50 cm et 1 m, pilotées pixel par pixel. Sur le site du fabricant : 8 m de barres = 1 univers DMX, alimentation 150 W pour 8 m, seize barres de 50 cm < 4 kg.
     Le nombre de pixels par mètre n'y est PAS écrit : 20 par mètre est déduit (8 m × 20 px × 3 canaux = 480 canaux, sous les 512 d'un univers) — à vérifier sur ses barres. */
  { id: 'gc-led-100', cat: 'lum', kind: 'bar', name: 'LED by garageCube 1 m (barre simple, ancien)', maker: 'garageCube', lumens: 1200, zoom: [110, 110], color: 'rgb', modes: [['Pixels RVB', 60]], w: .5, p: 19, len: 1, pixels: 20 },
  { id: 'gc-led-50', cat: 'lum', kind: 'bar', name: 'LED by garageCube 50 cm', maker: 'garageCube', lumens: 600, zoom: [110, 110], color: 'rgb', modes: [['Pixels RVB', 30]], w: .25, p: 10, len: .5, pixels: 10 },
  { id: 'gc-led-25', cat: 'lum', kind: 'bar', name: 'LED by garageCube 25 cm', maker: 'garageCube', lumens: 300, zoom: [110, 110], color: 'rgb', modes: [['Pixels RVB', 15]], w: .13, p: 5, len: .25, pixels: 5 },
  { id: 'barre', cat: 'lum', kind: 'bar', name: 'Barre LED 1 m', lumens: 5000, zoom: [25, 25], color: 'rgb', modes: [['RGB', 3], ['10 pixels', 30]], w: 5, p: 150 },
  { id: 'blinder', cat: 'lum', kind: 'blinder', name: 'Blinder 2 lampes', lumens: 9000, zoom: [60, 60], color: 'white', modes: [['2 canaux', 2]], w: 4, p: 1300 },
  { id: 'poursuite', cat: 'lum', kind: 'prof', name: 'Poursuite 1200', lumens: 20000, zoom: [7, 14], color: 'white', modes: [['Manuelle', 0]], w: 38, p: 1500 },
  { id: 'vp7', cat: 'vid', name: 'Vidéoprojecteur 7 000 lm', lumens: 7000, throw: [1.4, 2.2], res: [1920, 1200], w: 17, p: 600 },
  { id: 'vp12', cat: 'vid', name: 'Vidéoprojecteur 12 000 lm', lumens: 12000, throw: [1.2, 2.0], res: [1920, 1200], w: 28, p: 1100 },
  { id: 'vp20', cat: 'vid', name: 'Vidéoprojecteur 20 000 lm', lumens: 20000, throw: [0.8, 3.2], res: [1920, 1200], w: 49, p: 2000 },
  { id: 'vp30', cat: 'vid', name: 'Vidéoprojecteur 30 000 lm 4K', lumens: 30000, throw: [0.9, 4.0], res: [3840, 2160], w: 92, p: 3200 },
  { id: 'vpust', cat: 'vid', ust: true, name: 'VP ultra-courte focale', lumens: 6000, throw: [0.35, 0.5], res: [1920, 1200], w: 12, p: 480 },
  { id: 'la8', cat: 'son', kind: 'line', name: 'Line array 8 boîtes', boxes: 8, spl: 139, hd: 100, vd: 40, w: 208, p: 4000 },
  { id: 'la6', cat: 'son', kind: 'line', name: 'Line array 6 boîtes', boxes: 6, spl: 137, hd: 110, vd: 36, w: 150, p: 3000 },
  { id: 'pt12', cat: 'son', kind: 'point', name: 'Enceinte 12" 2 voies', spl: 129, hd: 90, vd: 60, w: 19, p: 500 },
  { id: 'pt15', cat: 'son', kind: 'point', name: 'Enceinte 15" 2 voies', spl: 132, hd: 80, vd: 50, w: 27, p: 700 },
  { id: 'sub18', cat: 'son', kind: 'sub', name: 'Sub 18"', spl: 133, hd: 360, vd: 360, w: 42, p: 1000 },
  { id: 'sub218', cat: 'son', kind: 'sub', name: 'Sub 2 × 18"', spl: 139, hd: 360, vd: 360, w: 78, p: 2000 },
  { id: 'wedge', cat: 'son', kind: 'wedge', name: 'Retour de scène 12"', spl: 127, hd: 60, vd: 40, w: 16, p: 400 },
  { id: 'mur-led', cat: 'str', kind: 'ledwall', name: 'Mur LED (configurable)', w: 400, p: 0 },
  { id: 'cercle-pont', cat: 'str', kind: 'circtruss', name: 'Cercle de pont (catalogue)', w: 0, p: 0 },          /* 4.82 : un cercle n'existe que tel qu'un catalogue le propose (cercle.js, truss-data.js) */
  { id: 'ecran', cat: 'str', kind: 'screen', name: 'Écran de projection', size: [6, 3.375], w: 40, p: 0 },
  { id: 'cyclo', cat: 'str', kind: 'drape', col: '#f2f2f0', name: 'Cyclorama', size: [10, 6], w: 25, p: 0 },
  { id: 'frise', cat: 'str', kind: 'drape', name: 'Frise (velours noir)', size: [12, 1.2], w: 8, p: 0 },
  { id: 'rideau-n', cat: 'str', kind: 'drape', name: 'Rideau ou pendrillon noir', size: [3, 6], w: 12, p: 0 },
  { id: 'boite', cat: 'str', kind: 'riser', name: 'Volume simple (boîte)', size: [.6, .5, .5], w: 10, p: 0 },
  { id: 'prim-plan', cat: 'str', kind: 'prim', shape: 'plane', grp: 'Formes de base', name: 'Plan (surface)', size: [2, 2, 0], w: 0, noW: true, p: 0, noP: true },
  { id: 'prim-cube', cat: 'str', kind: 'prim', shape: 'box', grp: 'Formes de base', name: 'Cube, boîte', size: [1, 1, 1], w: 0, noW: true, p: 0, noP: true },
  { id: 'prim-sphere', cat: 'str', kind: 'prim', shape: 'sphere', grp: 'Formes de base', name: 'Sphère', size: [1, 1, 1], w: 0, noW: true, p: 0, noP: true, round: true },
  { id: 'prim-cyl', cat: 'str', kind: 'prim', shape: 'cyl', grp: 'Formes de base', name: 'Cylindre', size: [1, 1, 1], w: 0, noW: true, p: 0, noP: true, round: true },
  { id: 'prim-cone', cat: 'str', kind: 'prim', shape: 'cone', grp: 'Formes de base', name: 'Cône', size: [1, 1, 1], w: 0, noW: true, p: 0, noP: true, round: true },
  { id: 'prim-pyr', cat: 'str', kind: 'prim', shape: 'pyr', grp: 'Formes de base', name: 'Pyramide', size: [1, 1, 1], w: 0, noW: true, p: 0, noP: true },
  { id: 'prim-dome', cat: 'str', kind: 'prim', shape: 'dome', grp: 'Formes de base', name: 'Dôme (demi-sphère)', size: [2, 2, 1], w: 0, noW: true, p: 0, noP: true, round: true },
  { id: 'prim-coin', cat: 'str', kind: 'prim', shape: 'wedge', grp: 'Formes de base', name: 'Coin, rampe', size: [1, 1, 0.5], w: 0, noW: true, p: 0, noP: true },
  { id: 'prim-tore', cat: 'str', kind: 'prim', shape: 'torus', grp: 'Formes de base', name: 'Tore (anneau)', size: [1, 1, 0.2], w: 0, noW: true, p: 0, noP: true, round: true },
  { id: 'gear', cat: 'str', kind: 'gear', name: 'Appareil (boîtier générique)', box: [.4, .25, .3], fp: [.4, .3], w: 0, noW: true, p: 0, noP: true },
  { id: 'truss', cat: 'str', kind: 'truss', name: 'Pont carré 30', len: 3, w: 15, p: 0 },
  { id: 'prat', cat: 'str', kind: 'riser', name: 'Praticable 2 × 1 m', size: [2, 1, 0.4], w: 35, p: 0 },
  { id: 'prat-1', cat: 'str', kind: 'riser', name: 'Praticable 1 × 1 m', size: [1, 1, 0.4], w: 20, p: 0 },
  { id: 'prat-tri', cat: 'str', kind: 'riser', shape: 'tri', name: 'Praticable triangle 1 × 1 m', size: [1, 1, 0.4], w: 12, p: 0 },
  { id: 'prat-qr', cat: 'str', kind: 'riser', shape: 'quart', name: 'Praticable quart de rond (rayon 1 m)', size: [1, 1, 0.4], w: 17, p: 0 },
  { id: 'escalier', cat: 'str', kind: 'stairs', name: 'Escalier de scène', size: [1, 1, 0.4], w: 25, p: 0 },
  { id: 'garde-corps', cat: 'str', kind: 'rail', name: 'Garde-corps', len: 2, w: 12, p: 0 },
  { id: 'jupe', cat: 'str', kind: 'drape', skirt: true, name: 'Jupe de scène', size: [2, 0.4], w: 1, p: 0 },
  { id: 'perso', cat: 'str', kind: 'person', name: 'Personne debout (homme)', w: 78, p: 0 },
  { id: 'perso-f', cat: 'str', kind: 'person', fem: true, name: 'Personne debout (femme)', w: 64, p: 0 },
  { id: 'chanteur', cat: 'str', kind: 'person', pose: 'micro', name: 'Chanteur·euse au micro', w: 70, p: 0 },
  { id: 'guitariste', cat: 'str', kind: 'person', pose: 'guitare', name: 'Guitariste', w: 76, p: 0 },
  { id: 'assis', cat: 'str', kind: 'person', pose: 'assis', name: 'Personne assise', w: 75, p: 0 },
  { id: 'mic-droit', cat: 'str', kind: 'mic', name: 'Micro sur pied droit', fp: [.3, .3], w: 3, p: 0 },
  { id: 'mic-perche', cat: 'str', kind: 'mic', boom: 1, name: 'Micro sur pied perche', fp: [.5, .7], w: 4, p: 0 },
  { id: 'mic-bas', cat: 'str', kind: 'mic', boom: 2, name: 'Micro sur petit pied (ampli, grosse caisse)', fp: [.3, .5], w: 2, p: 0 },
  { id: 'la-bump', cat: 'son', kind: 'labump', name: 'Cadre de line array (bumper)', box: [.7, .1, .5], spl: 0, hd: 0, vd: 0, p: 0, la: true },
  ...[...LA_LIB, LA_FREE].map(m => ({ id: 'lab-' + m.id, cat: 'son', kind: 'labox', brand: m.maker, name: m.name + (m.id === 'libre' ? ' (boîte de line array)' : ' (boîte)'), box: [m.w / 1000, m.h / 1000, m.d / 1000], spl: m.spl || 130, hd: m.hd, vd: m.vd || 10, w: m.kg ?? undefined, p: 0, la: true })),
  ...DECOR_LIST.map(d => ({ id: 'sf-' + d[0], cat: 'str', kind: 'sprop', key: d[0], name: d[1], grp: d[2], size: [d[3] / 1000, d[4] / 1000, d[5] / 1000], fp: [d[3] / 1000, d[4] / 1000], h: d[5] / 1000, zoff: d[6] / 1000, round: !!d[7], p: 0 })),
  { id: 'batterie', cat: 'str', kind: 'drums', name: 'Batterie 5 fûts', fp: [2, 1.8], w: 45, p: 0 },
  { id: 'ampli-g', cat: 'str', kind: 'amp', name: 'Ampli guitare combo', fp: [.62, .28], w: 22, p: 120 },
  { id: 'ampli-b', cat: 'str', kind: 'amp', stack: true, name: 'Ampli basse (tête + baffle)', fp: [.62, .42], w: 45, p: 500 },
  { id: 'clavier', cat: 'str', kind: 'keys', name: 'Clavier sur stand', fp: [1.32, .36], w: 18, p: 40 },
  { id: 'piano', cat: 'str', kind: 'piano', name: 'Piano à queue', fp: [1.55, 2.3], w: 350, p: 0 },
  { id: 'guitare-st', cat: 'str', kind: 'gstand', name: 'Guitare sur stand', fp: [.4, .4], w: 4, p: 0 },
  { id: 'pupitre', cat: 'str', kind: 'pupitre', name: 'Pupitre', fp: [.5, .4], w: 2, p: 0 },
  { id: 'regie', cat: 'str', kind: 'desk', name: 'Table de régie', size: [2, 0.8, 0.75], w: 30, p: 0 },
];
const SWATCH = ['#ffffff', '#fff0d8', '#ffb347', '#ff6a00', '#ff1e1e', '#ff2bd6', '#8a2bff', '#2a4dff', '#00b7ff', '#00ffc8', '#3dff3d'];
const FXS = { fixe: 'Fixe', balayage: 'Balayage', cercle: 'Cercle', huit: 'Huit (pan / tilt)', vague: 'Vague (dimmer)', chenillard: 'Chenillard', pulse: 'Pulsation', scintille: 'Scintillement', arc: 'Arc-en-ciel', strobe: 'Strobe' };
const LKEYS = ['dim', 'cells', 'color', 'zoom', 'pan', 'tilt', 'fx', 'speed', 'fx2', 'speed2', 'fx3', 'speed3', 'amp', 'iris', 'gobo', 'gobor', 'gobos', 'focus', 'b1', 'b1r', 'b2', 'b2r', 'b3', 'b3r', 'b4', 'b4r', 'cw', 'cto', 'prism', 'prismr', 'prisms', 'phdim', 'phpan', 'phtilt', 'phzoom', 'phiris', 'phcol'];
/* ---- 4.57 — ce qui se place dans le plan image d'un projecteur : IRIS, COUTEAUX, GOBO. Ils découpent le faisceau pour de bon, sur les surfaces ET dans la fumée, avec le même calcul des deux côtés.
   o.iris : part du faisceau laissée ouverte (1 = ouvert, 0,15 = fermé au plus serré) ; o.b1…o.b4 : enfoncement d'un couteau (0 = sorti, 0,5 = au centre, 1 = tout fermé), o.b1r…o.b4r : son angle (° autour de sa position de repos : haut, droite, bas, gauche vus de derrière l'appareil) ;
   o.gobo : numéro du gobo (0 = aucun), o.gobor : son orientation (°), o.gobos : sa rotation continue (tours par seconde, signe = sens) ; o.focus : netteté (0 = net, 1 = très flou).
   Les gobos ci-dessous sont des motifs GÉNÉRIQUES dessinés par le logiciel, pas ceux d'un fabricant : les roues réelles viendront des fiches GDTF. */
const GOBOS = [['', 'Aucun'], ['pts', 'Points en couronne'], ['etoile', 'Étoile'], ['barres', 'Barres'], ['fenetre', 'Fenêtre'], ['feuil', 'Feuillage'], ['spir', 'Spirale'], ['tri', 'Triangles'], ['cerc', 'Cercles'], ['nuit', 'Ciel étoilé'], ['ray', 'Rayons'], ['dam', 'Damier']];
const fxCaps = t => t.fx ? { gobo: !!t.fx.caps.gobo, iris: !!t.fx.caps.iris, blades: !!t.fx.caps.blades, wheel: !!t.fx.caps.wheel, cto: !!t.fx.caps.cto, prism: !!t.fx.caps.prism } : ({ gobo: t.cat === 'lum' && (t.kind === 'spot' || t.kind === 'beam' || t.kind === 'prof'), iris: t.cat === 'lum' && (t.kind === 'spot' || t.kind === 'prof'), blades: t.cat === 'lum' && (t.kind === 'spot' || t.kind === 'prof' || t.kind === 'fresnel'), wheel: t.cat === 'lum' && (t.kind === 'spot' || t.kind === 'beam'), cto: t.cat === 'lum' && (t.kind === 'spot' || t.kind === 'wash'), prism: t.cat === 'lum' && (t.kind === 'spot' || t.kind === 'beam') });
/* ---- 4.58 — couleur et prisme. o.cw : filtre de la roue de couleurs (0 = ouvert) ; o.cto : correcteur de température vers le chaud (0 … 1 = CTO plein) ; ce sont des FILTRES : ils multiplient la lumière, donc ils en retirent.
   o.prism : nombre de facettes (0 = pas de prisme), o.prismr : orientation (°), o.prisms : rotation continue (tours/s). Le prisme recopie l'image du faisceau autour de l'axe ; chaque copie reçoit une part égale du flux.
   Filtres et CTO ci-dessous sont GÉNÉRIQUES (teintes courantes, CTO ≈ 6500 K → 3200 K), pas ceux d'un fabricant. */
const CWHEEL = [['', 'Ouvert'], ['#ff2414', 'Rouge'], ['#ff8600', 'Orange'], ['#ffdf3c', 'Jaune'], ['#2fd048', 'Vert'], ['#1fc6e8', 'Cyan'], ['#2446ff', 'Bleu'], ['#d238ff', 'Magenta'], ['#ff6aa8', 'Rose'], ['#5426ff', 'Congo']].map(([h, n]) => [h, n, h ? new THREE.Color(h) : null]);
const CTOF = new THREE.Color().setRGB(.84, .50, .23), PRISMS = [0, 3, 5, 8], PRISMOFF = .95, _cf = new THREE.Color();
const FXN = 128, FXDATA = new Float32Array(6 * FXN * 4), FXD = new THREE.DataTexture(FXDATA, 6, FXN, THREE.RGBAFormat, THREE.FloatType); FXD.minFilter = FXD.magFilter = THREE.NearestFilter; FXD.needsUpdate = true;
const VPN = 16, VPROW = FXN - VPN, FXFREE = Array.from({ length: VPROW }, (_, i) => VPROW - 1 - i), FXU = { d: { value: FXD }, g: { value: null } };
/* ---- 4.59 — VIDÉOPROJECTEURS : jusqu'à 16 projettent en même temps (avant : 3, chacun prenait deux unités de texture du moteur, son image et son ombre).
   Toutes les images vont dans UNE texture à couches (une couche par projecteur), toutes les ombres dans UN atlas de profondeur 4 × 4 (1024 px par projecteur) ; le numéro du projecteur voyage dans l'exposant d'atténuation de sa lumière,
   comme pour les masques, et sa matrice de projection est dans les 16 dernières lignes de la table FXD. La géométrie est EXACTEMENT celle d'avant (même caméra que le moteur : visée de la lumière, champ = 2 × angle, format carré). */
const VPFREE = Array.from({ length: VPN }, (_, i) => VPN - 1 - i), VPU = { img: { value: null }, sh: { value: null } }, VPT = 1024, VPCAM = new THREE.PerspectiveCamera(40, 1, .3, 80), VPBIAS = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1), VPQ = []; VPCAM.layers.set(1);
let VPARR = null, VPSH = null, VPBLIT = null; const _vpM = new THREE.Matrix4();
function vpFree(r){ if (r.vpI != null){ VPFREE.push(r.vpI); r.vpI = null; } r.vpOK = false; }
/* la texture à couches grandit à la demande (4 couches à la fois, 1024 px, 2048 px dès qu'un projecteur a une image décalée ou déformée) : la mémoire suit le nombre de projecteurs allumés */
function vpEnsure(depth, size){ depth = Math.min(VPN, Math.ceil(depth / 4) * 4); if (VPARR && VPARR.depth >= depth && VPARR.width >= size) return false; depth = Math.max(depth, VPARR ? VPARR.depth : 0); size = Math.max(size, VPARR ? VPARR.width : 0); if (VPARR) VPARR.dispose();
  VPARR = new THREE.WebGLArrayRenderTarget(size, size, depth, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false }); VPARR.texture.colorSpace = THREE.NoColorSpace; VPU.img.value = VPARR.texture; for (const q of RT.values()) if (q.vpI != null) q.vpBl = true; return true; }
/* copie de l'image d'un projecteur (son canevas) dans sa couche. La couche garde l'image codée en sRGB (8 bits bien répartis) ; l'éclairage la décode */
function vpBlit(r){ if (r.vpI == null) return; vpEnsure(r.vpI + 1, r.canvas.width); const R = A.renderer; if (!VPBLIT){ const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const m = new THREE.ShaderMaterial({ uniforms: { t: { value: null } }, vertexShader: 'varying vec2 u; void main(){ u = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }', fragmentShader: 'uniform sampler2D t; varying vec2 u; void main(){ vec3 c = texture2D(t, u).rgb; gl_FragColor = vec4(mix(c * 12.92, 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c)), 1.0); }', depthTest: false, depthWrite: false, toneMapped: false });
    const sc = new THREE.Scene(), me = new THREE.Mesh(g, m); me.frustumCulled = false; sc.add(me); VPBLIT = { sc, m, cam: new THREE.Camera() }; }
  const rt0 = R.getRenderTarget(), xr = R.xr.enabled, ac = R.autoClear; R.xr.enabled = false; R.autoClear = true; VPBLIT.m.uniforms.t.value = r.tex; try { R.setRenderTarget(VPARR, r.vpI); R.render(VPBLIT.sc, VPBLIT.cam); } catch (e){ console.error(e); } R.setRenderTarget(rt0); R.xr.enabled = xr; R.autoClear = ac; r.vpBl = false; }
/* ombres des vidéoprojecteurs : profondeur vue depuis l'objectif, dans la case du projecteur ; et sa matrice (monde → image) dans la table */
/* un gizmo dont l'objet est momentanément hors de la scène (objet en cours de reconstruction) : on ne rend pas la scène à ce moment-là, on attend l'image suivante */
const gizmoLoose = () => A.scene.children.some(c => c.isTransformControlsRoot && c.controls && c.controls.object && c.controls.object.parent === null);
function vpFlush(){ if (!VPQ.length || gizmoLoose()) return; occInit(); const R = A.renderer, sc = A.scene; if (!VPSH){ VPSH = new THREE.WebGLRenderTarget(4 * VPT, 4 * VPT, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); VPSH.scissorTest = true; VPU.sh.value = VPSH.texture; }
  if (performance.now() - occLT > 700){ occLT = performance.now(); sc.traverse(m => { if (m.isMesh){ if (m.castShadow && !m.material?.transparent) m.layers.enable(1); else m.layers.disable(1); } }); }
  const rt0 = R.getRenderTarget(), ov = sc.overrideMaterial, bg = sc.background, ca = R.getClearAlpha(), au = R.shadowMap.autoUpdate, xr = R.xr.enabled; R.getClearColor(_occC); sc.overrideMaterial = OCCMAT; sc.background = null; R.setClearColor(0xffffff, 1); R.shadowMap.autoUpdate = false; R.xr.enabled = false;
  try { for (const r of VPQ.splice(0, 2)){ if (RT.get(r.o.id) !== r || r.vpI == null) continue; const tx = r.vpI % 4, ty = r.vpI / 4 | 0, e = .75 / (4 * VPT);
      VPCAM.position.copy(r.light.position); VPCAM.up.set(0, 1, 0); VPCAM.lookAt(r.light.target.position); VPCAM.fov = 2 * r.light.angle * R2D; VPCAM.updateProjectionMatrix(); VPCAM.updateMatrixWorld(true);
      _vpM.copy(VPBIAS).multiply(VPCAM.projectionMatrix).multiply(VPCAM.matrixWorldInverse); const k = (VPROW + r.vpI) * 24; FXDATA.set(_vpM.elements, k); FXDATA[k + 16] = tx / 4 + e; FXDATA[k + 17] = ty / 4 + e; FXDATA[k + 18] = (tx + 1) / 4 - e; FXDATA[k + 19] = (ty + 1) / 4 - e; FXDATA[k + 20] = r.vpI; FXDATA[k + 21] = VPCAM.near; FXDATA[k + 22] = VPCAM.far; FXDATA[k + 23] = 0; FXD.needsUpdate = true;
      VPSH.viewport.set(tx * VPT, ty * VPT, VPT, VPT); VPSH.scissor.set(tx * VPT, ty * VPT, VPT, VPT); R.setRenderTarget(VPSH); R.clear(); R.render(sc, VPCAM); r.vpOK = true; r.vpT = UI.t; } } catch (e){ console.error(e); }
  VPQ.length = 0; sc.overrideMaterial = ov; sc.background = bg; R.setClearColor(_occC, ca); R.shadowMap.autoUpdate = au; R.xr.enabled = xr; R.setRenderTarget(rt0); }
let GOBCV = null, GNEXT = 12; const GCELL = new Map(), GMED = new Map();
/* gobos, filtres et prismes d'un type : ceux de sa fiche GDTF quand elle les décrit, sinon les listes génériques du logiciel */
function fxLists(t){ if (!t.fx) return { real: false, gobos: GOBOS.map(g => g[1]), cell: i => i, wheel: CWHEEL.map(c => [c[1], c[2]]), prisms: PRISMS, ctoK: null };
  return { real: true, gobos: t.fx.gobo.map((g, i) => g.n + (i && !g.f ? ' (sans image dans la fiche)' : '')), cell: i => { const g = t.fx.gobo[i]; return g && g.f ? GCELL.get(t.id + '|' + g.f) || 0 : 0; },
    wheel: t.fx.cw.map(c => [c.n, c.c ? new THREE.Color().setRGB(c.c[0], c.c[1], c.c[2]) : null]), prisms: t.fx.prism && t.fx.prism.length ? t.fx.prism : [0], ctoK: t.fx.ctoK || null, cct: t.cct || 6000 }; }
/* images de gobo d'une fiche GDTF : lues dans son dossier wheels/, rangées dans l'atlas (luminance : blanc = passe, noir = arrêté). Une fiche importée avant la lecture des roues est d'abord relue. */
function fxMedia(t){ if (!t.gdtf || !t.raw || GMED.has(t.id)) return; GMED.set(t.id, (async () => { try { const z = (await zipLib()).unzipSync(t.raw instanceof Uint8Array ? t.raw : new Uint8Array(t.raw));
    if (t.fxv !== FXV){ const k = Object.keys(z).find(n => /description\.xml$/i.test(n)); if (k){ const n = parseGdtf(new TextDecoder().decode(z[k]), t.gdtf); Object.assign(t, { fx: n.fx, cfn: n.cfn, chs: n.chs, modes: n.modes, lens: n.lens, cct: n.cct, fk: n.fk, ggeo: n.ggeo, cf2: n.cf2, lmp: n.lmp, dpf: n.dpf, zdef: n.zdef, fxv: FXV }); /* 4.106 : une fiche importée avant la lecture des lampes, du type de faisceau et du champ est relue ; une référence du catalogue garde le flux et le type relevés chez le fabricant */ if (!t.gatt && !t.catalog){ const ch = t.kind !== n.kind; t.lumens = n.lumens; t.p = n.p; t.kind = n.kind; if (ch) for (const o of S.objs) if (o.type === t.id && RT.has(o.id)) rebuild(o); } } }
    if (t.fx){ const tx = goboAtlas(), C = 256, g = GOBCV.getContext('2d'); let put = 0;
      for (const q of t.fx.gobo){ if (!q.f || GCELL.has(t.id + '|' + q.f) || GNEXT >= 64) continue; const fk = Object.keys(z).find(n => n.toLowerCase().startsWith('wheels/' + q.f.toLowerCase() + '.')); if (!fk) continue;
        try { const ext = fk.split('.').pop().toLowerCase(), bmp = await createImageBitmap(new Blob([z[fk]], { type: ext === 'svg' ? 'image/svg+xml' : ext === 'jpg' || ext === 'jpeg' ? 'image/jpeg' : 'image/' + ext })), cell = GNEXT++, x = (cell % 8) * C, y = Math.floor(cell / 8) * C;
          g.fillStyle = '#000'; g.fillRect(x, y, C, C); g.drawImage(bmp, x, y, C, C); const im = g.getImageData(x, y, C, C), d = im.data; for (let i = 0; i < d.length; i += 4){ const l = .2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]; d[i] = d[i + 1] = d[i + 2] = l; d[i + 3] = 255; } g.putImageData(im, x, y); GCELL.set(t.id + '|' + q.f, cell); put++; } catch (e){ console.warn('gobo GDTF illisible', q.f, e); } }
      if (put) tx.needsUpdate = true; }
    for (const o of S.objs) if (o.type === t.id){ const r = RT.get(o.id); if (r){ r.fxc = r.fxl = null; r.dirty = true; } } window.dispatchEvent(new Event('sf-fxmedia')); render(); } catch (e){ console.warn('roues GDTF', e); } })()); }
function goboAtlas(){ if (FXU.g.value) return FXU.g.value; const C = 256, cv = document.createElement('canvas'); cv.width = cv.height = C * 8; const g = cv.getContext('2d', { willReadFrequently: true }); g.fillStyle = '#000'; g.fillRect(0, 0, C * 8, C * 8); GOBCV = cv;          /* 8 × 8 cases : les 12 premières pour les motifs génériques, les autres pour les gobos des fiches GDTF */
  let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  GOBOS.forEach(([k], i) => { if (!i) return; const ox = (i % 8) * C + C / 2, oy = Math.floor(i / 8) * C + C / 2, R = C * .46; g.save(); g.translate(ox, oy); g.beginPath(); g.arc(0, 0, R, 0, 7); g.clip(); g.fillStyle = g.strokeStyle = '#fff';
    const dot = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
    if (k === 'pts'){ for (let a = 0; a < 8; a++) dot(Math.cos(a * Math.PI / 4) * R * .62, Math.sin(a * Math.PI / 4) * R * .62, R * .15); dot(0, 0, R * .16); }
    else if (k === 'etoile'){ g.beginPath(); for (let a = 0; a < 10; a++){ const r = a % 2 ? R * .36 : R * .92, t = a * Math.PI / 5 - Math.PI / 2; g.lineTo(Math.cos(t) * r, Math.sin(t) * r); } g.closePath(); g.fill(); }
    else if (k === 'barres'){ for (let x = -4; x <= 4; x += 2) g.fillRect(x * R * .13 - R * .075, -R, R * .15, R * 2); }
    else if (k === 'fenetre'){ for (const x of [-1, 1]) for (const y of [-1, 0, 1]) g.fillRect(x * R * .3 - R * .24, y * R * .42 - R * .18, R * .48, R * .36); }
    else if (k === 'feuil'){ for (let n = 0; n < 46; n++){ const a = rnd() * 7, d = Math.sqrt(rnd()) * R * .9, x = Math.cos(a) * d, y = Math.sin(a) * d; g.save(); g.translate(x, y); g.rotate(rnd() * 7); g.beginPath(); g.ellipse(0, 0, R * (.06 + rnd() * .1), R * (.025 + rnd() * .04), 0, 0, 7); g.fill(); g.restore(); } }
    else if (k === 'spir'){ g.lineWidth = R * .11; g.lineCap = 'round'; for (let arm = 0; arm < 3; arm++){ g.beginPath(); for (let t = 0; t <= 1.001; t += .02){ const a = arm * 2.094 + t * 4.4, r = R * (.08 + t * .84); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.stroke(); } }
    else if (k === 'tri'){ for (let a = 0; a < 6; a++){ g.save(); g.rotate(a * Math.PI / 3); g.beginPath(); g.moveTo(0, -R * .18); g.lineTo(R * .2, -R * .86); g.lineTo(-R * .2, -R * .86); g.closePath(); g.fill(); g.restore(); } }
    else if (k === 'cerc'){ g.lineWidth = R * .1; for (const r of [.24, .52, .8]){ g.beginPath(); g.arc(0, 0, R * r, 0, 7); g.stroke(); } }
    else if (k === 'nuit'){ for (let n = 0; n < 70; n++){ const a = rnd() * 7, d = Math.sqrt(rnd()) * R * .93; dot(Math.cos(a) * d, Math.sin(a) * d, R * (.012 + rnd() * .03)); } }
    else if (k === 'ray'){ for (let a = 0; a < 12; a++){ g.save(); g.rotate(a * Math.PI / 6); g.beginPath(); g.moveTo(0, 0); g.lineTo(R * .11, -R * .95); g.lineTo(-R * .11, -R * .95); g.closePath(); g.fill(); g.restore(); } }
    else if (k === 'dam'){ const q = R * .3; for (let x = -4; x < 4; x++) for (let y = -4; y < 4; y++) if ((x + y) & 1) g.fillRect(x * q, y * q, q, q); }
    g.restore(); });
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.NoColorSpace; tx.generateMipmaps = true; tx.minFilter = THREE.LinearMipmapLinearFilter; tx.magFilter = THREE.LinearFilter; tx.flipY = false; FXU.g.value = tx; return tx; }
/* le même masque pour l'éclairage des surfaces et pour la fumée. p : position dans la section du faisceau (1 = bord du faisceau), dans les axes de l'appareil (x = sa droite, y = son haut) ; un couteau = (nx, ny, d) : éclairé là où p·n < d */
const SFMASK = `float sfBase( vec2 p, vec3 b1, vec3 b2, vec3 b3, vec3 b4, float gi, float gr, float fo, sampler2D gob ){ float s = 0.006 + fo * 0.28, m = 1.0;
  m *= 1.0 - smoothstep( -s, s, dot( p, b1.xy ) - b1.z ); m *= 1.0 - smoothstep( -s, s, dot( p, b2.xy ) - b2.z ); m *= 1.0 - smoothstep( -s, s, dot( p, b3.xy ) - b3.z ); m *= 1.0 - smoothstep( -s, s, dot( p, b4.xy ) - b4.z );
  if ( gi > 0.5 && m > 0.0 ){ float c = cos( gr ), sn = sin( gr ); vec2 q = vec2( c * p.x - sn * p.y, sn * p.x + c * p.y ); if ( dot( q, q ) >= 1.0 ) return 0.0;
    vec2 cell = vec2( mod( gi, 8.0 ), floor( gi / 8.0 ) ); m *= textureLod( gob, ( cell + clamp( q * 0.5 + 0.5, 0.01, 0.99 ) ) * 0.125, fo * 5.0 ).r; }
  return m; }
/* pz : prisme (nombre de facettes, orientation, écart des copies en rayons de faisceau). Sans prisme : le masque simple. Avec : n copies de l'image, chacune avec son bord de disque, chacune 1/n du flux */
float sfMask( vec2 p, vec3 b1, vec3 b2, vec3 b3, vec3 b4, float gi, float gr, float fo, sampler2D gob, vec3 pz ){ if ( pz.x < 1.5 ) return sfBase( p, b1, b2, b3, b4, gi, gr, fo, gob );
  float m = 0.0; for ( int i = 0; i < 8; i ++ ){ if ( float( i ) > pz.x - 0.5 ) break; float a = pz.y + 6.2831853 * float( i ) / pz.x; vec2 q = p - pz.z * vec2( cos( a ), sin( a ) ); float e = 1.0 - smoothstep( 0.95 - fo * 0.3, 1.0, length( q ) ); if ( e > 0.0 ) m += e * sfBase( q, b1, b2, b3, b4, gi, gr, fo, gob ); }
  return m / pz.x; }
`;
function fxFree(r){ if (r.fxI != null){ FXFREE.push(r.fxI); r.fxI = null; } }
const LNUM = ['dim', 'zoom', 'pan', 'tilt', 'speed', 'speed2', 'speed3', 'amp', 'iris', 'gobor', 'gobos', 'focus', 'b1', 'b1r', 'b2', 'b2r', 'b3', 'b3r', 'b4', 'b4r', 'cto', 'prismr', 'prisms'];
const SLOTS = [['fx2', 'speed2', 'fp2'], ['fx3', 'speed3', 'fp3']];          // effets supplémentaires, cumulés avec le premier

// ============================================================ état
const S = { objs: [], lib: [], cues: [], master: 1, haze: .5, black: false, name: 'Démo — concert' };
const RT = new Map();          // id -> objets three
const MEDIA = new Map();       // id d'objet -> { el, kind } (image / vidéo choisie par l'utilisateur) ; en direct : { el, kind: 'video', live: 'cam' | 'ndi' | 'ecran', label, stream ou st }
/* 4.80 : lâcher le média d'un objet, c'est aussi arrêter ce qui tourne derrière (caméra, lecteur NDI, vidéo). Avant, supprimer un vidéoprojecteur laissait sa caméra allumée,
   et ouvrir un autre projet laissait les lecteurs NDI de l'ancien demander des images sans fin. */
function mediaDrop(id){ const m = MEDIA.get(id); if (!m) return; try { if (m.stop) m.stop(); if (m.stream) m.stream.getTracks().forEach(t => t.stop()); else if (m.el && m.el.pause) m.el.pause(); } catch (_){ } MEDIA.delete(id); }
const UI = { tab: 'lib', libCat: 'lum', sel: [], placing: null, serie: 1, serieStep: 0, serieSym: false, blkCols: 2, blkRows: 2, blkH: .4, blkRot: false, aiming: false, labels: false, spl: false, cov: false, gizmo: 'translate', t: 0, fade: null, cue: -1 };
const undoStack = [], redoStack = [];
/* 4.98 (Benjamin, 5.12.2026 : « c'est dans le calque structure et scène, ça devrait être dans le calque vidéo ») : le calque de métier d'un objet n'est plus toujours sa catégorie.
   Le mur LED reste « structure » pour son numéro (901…), son poids et le rigging, mais se range dans le calque Vidéo. Une seule fonction pour le dire, lue par layHid, layers.js et objlist.js. */
const lyAuto = t => t.kind === 'sprop' ? 'dec' : t.kind === 'ledwall' ? 'vid' : t.cat;
const layHid = o => { const L = S.layers; if (!L) return false; const c = L._c; if (o.ly && c && Array.isArray(c.custom) && c.custom.some(x => x.id === o.ly)) return !!(c.vis && c.vis[o.ly] === false);   /* rangé dans un calque à soi (layers.js) */ const t = typeOf(o); return L[lyAuto(t)] === false; };
// ---- catalogue de références réelles (catalog.js) et modèles de l'utilisateur : une référence = un modèle générique + ses valeurs lues sur une fiche
const FAM = new Map(FAMILIES.map(f => [f[0], f])), refKey = (b, m) => (String(b || '') + ' ' + String(m || '')).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '');
function refType(c, user){ const fam = FAM.get(c.fam), b = fam && LIB.find(t => t.id === (c.fam === 'micro' && c.mic === 'grave' ? 'mic-bas' : fam[2])); if (!b) return null;
  const t = { ...JSON.parse(JSON.stringify(b)), ...(c.over || {}), id: (user ? 'm-' : 'c-') + (c.id || refKey(c.brand, c.model)), name: c.model, brand: c.brand, fam: c.fam, base: b.id, w: c.w ?? 0, p: c.p ?? 0, dim: c.dim || null, src: c.src || '', srcKind: c.srcKind || '', spec: c.spec || {}, def: c };
  if (c.mic) t.micShape = c.mic; if (b.kind === 'gear') t.shape = { console: 'console', rack: 'rack', di: 'di', moteur: 'hoist', levage: 'lift', 'dalle-led': 'panel', fumee: 'fog' }[c.fam] || 'box';
  if (user) t.userCat = true; else t.catalog = true; if (c.w == null) t.noW = true; else delete t.noW; if (c.p == null) t.noP = true; else delete t.noP;
  if (b.kind === 'gear'){ const D0 = { console: [.9, .22, .6], rack: [.483, .088, .4], di: [.13, .05, .1], hoist: [.3, .32, .28], lift: [1.2, 1.8, 1.2], panel: [.5, .5, .08], fog: [.25, .25, .47] }[t.shape] || b.box; t.box = c.dim ? c.dim.map(v => v / 1000) : D0; t.fp = [t.box[0], t.box[2]]; if (!c.dim) t.noDim = true; }
  if (b.cat === 'lum'){ t.modes = c.over && c.over.modes ? c.over.modes : [['DMX non décrit', 0]]; t.chs = t.modes.map(() => []); t.noDmx = true; if (t.modes.every(m => m[1] === 1)){ t.chs = t.modes.map(() => ['dim']); delete t.noDmx; t.color = 'gel'; } if (c.noZoom) t.noZoom = true; if (c.noLm) t.noLm = true; }      // nombre de canaux connu, ordre inconnu : pas pilotable (sauf un simple gradateur)
  if (b.cat === 'son' && !(c.over && c.over.spl)) t.noSpl = true; if (b.cat === 'vid' && !(c.over && c.over.throw)) t.noThrow = true;
  if (b.kind === 'riser' && (c.dim || c.plat)){ const q = c.dim ? [c.dim[0], c.dim[2]] : c.plat; t.size = [q[0] / 1000, q[1] / 1000, b.size[2]]; } return t; }
for (const c of CATALOG){ const t = refType(c); if (t) LIB.push(t); }
const refTypes = () => [...LIB, ...S.lib].filter(t => t.catalog || t.userCat).sort((a, b) => (a.brand + ' ' + a.name).localeCompare(b.brand + ' ' + b.name, 'fr', { numeric: true })), refDup = (b, m, not) => [...LIB, ...S.lib].find(t => t.id !== not && t.brand && refKey(t.brand, t.name) === refKey(b, m));
// ---- modèles génériques des appareils en boîtier : la silhouette dit ce que c'est, les cotes sont celles de la fiche (ou un gabarit signalé si elles manquent)
function gearModel(t, r){ const [w, h, d] = t.box, sh = t.shape || 'box', H = r.head, add = (...m) => H.add(...m), rad = Math.min(.012, w / 8, h / 8, d / 8);
  if (sh === 'console'){ const y0 = .74, s2 = new THREE.Shape(); s2.moveTo(-d / 2, 0); s2.lineTo(d / 2, 0); s2.lineTo(d / 2, h * .32); s2.lineTo(-d * .22, h * .78); s2.lineTo(-d / 2, h); s2.closePath();
    const body = new THREE.Mesh(new THREE.ExtrudeGeometry(s2, { depth: w, bevelEnabled: false }), M.body); body.rotation.y = -Math.PI / 2; body.position.set(w / 2, y0, 0); add(body);
    const sl = Math.atan2(h * .46, d * .72), n = Math.max(2, Math.min(8, Math.round(w / .16))); for (let i = 0; i < n; i++){ const st = box(w / n * .78, .004, d * .6, M.steel, -w / 2 + (i + .5) * w / n, y0 + h * .55 + .004, d * .14); st.rotation.x = sl; add(st); }
    const scr = box(w * .34, h * .5, .012, M.glass, 0, y0 + h * 1.02, -d * .42); scr.rotation.x = -.25; add(scr);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(box(.03, y0, .03, M.steel, sx * (w / 2 - .05), y0 / 2, sz * (d / 2 - .05))); add(box(w, .025, d, M.body, 0, y0 - .0125, 0)); return; }
  if (sh === 'rack'){ H.position.y = h / 2; add(rbox(w, h, d, M.body, 0, 0, 0, rad), box(Math.max(w, .483), h * .96, .004, M.steel, 0, 0, d / 2 + .002)); for (const sx of [-1, 1]) add(box(.012, h * .5, .03, M.body, sx * (Math.max(w, .483) / 2 - .02), 0, d / 2 + .018)); const k = Math.max(1, Math.round(h / .044)); for (let i = 0; i < Math.min(k, 6); i++) add(box(w * .5, .003, .002, M.body, 0, -h / 2 + (i + .5) * h / Math.min(k, 6), d / 2 + .005)); return; }
  if (sh === 'di'){ H.position.y = h / 2; add(rbox(w, h, d, M.steel, 0, 0, 0, Math.min(.004, rad)), box(w * .8, h * .5, .002, M.body, 0, 0, d / 2 + .001)); for (const sx of [-1, 1]) add(cylAt(h * .16, h * .16, .008, M.body, 0, 10).rotateX(Math.PI / 2).translateY(d / 2 + .004).translateX(sx * w * .22)); return; }
  if (sh === 'hoist'){ H.position.y = h / 2 + .12; add(rbox(w, h, d, M.body, 0, 0, 0, rad), box(w * .5, h * .5, .004, M.steel, 0, 0, d / 2 + .002), cylAt(.008, .008, 1.1, M.steel, h / 2 + .55, 8), cylAt(.008, .008, .1, M.steel, -h / 2 - .05, 8));
    const hk = new THREE.Mesh(new THREE.TorusGeometry(.03, .008, 6, 14, Math.PI * 1.5), M.steel); hk.position.y = -h / 2 - .12; add(hk); const hk2 = hk.clone(); hk2.position.y = h / 2 + 1.12; hk2.rotation.z = Math.PI; add(hk2); add(rbox(w * .6, h * .5, d * .5, M.cab || M.body, w * .62, -h * .3, 0, rad)); return; }
  if (sh === 'lift'){ const mh = h, mw = Math.min(.14, w * .12); add(box(mw, mh, mw, M.steel, 0, mh / 2 + .05, 0), box(mw * .7, mh * .3, mw * .7, M.body, 0, mh + .05 + mh * .1, 0), box(mw * 2.6, .02, mw * 1.2, M.steel, 0, mh * 1.25 + .05, 0));
    for (const [sx, sz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]){ const L = Math.hypot(w, d) / 2, lg = box(.035, .035, L, M.steel, sx * w / 4, .06, sz * d / 4); lg.rotation.y = Math.atan2(sx * w, sz * d); add(lg); add(cylAt(.03, .03, .05, M.body, .025, 10).translateX(sx * w / 2).translateZ(sz * d / 2)); } return; }
  if (sh === 'panel'){ H.position.y = h / 2; add(box(w, h, d * .35, M.glass, 0, 0, d * .325), box(w * .98, h * .98, d * .3, M.body, 0, 0, 0)); for (const a of [-1, 1]){ const br = box(Math.hypot(w, h) * .9, .02, d * .3, M.steel, 0, 0, -d * .32); br.rotation.z = a * Math.atan2(h, w); add(br); } add(box(w * .3, h * .18, d * .3, M.body, 0, 0, -d * .35)); return; }
  H.position.y = h / 2; add(rbox(w, h, d, M.body, 0, 0, 0, rad), box(w * .7, h * .18, .006, M.steel, 0, h * .2, d / 2 + .003), box(w * .5, .012, .02, M.steel, 0, h / 2 + .02, 0));
  if (sh === 'fog') add(cylAt(Math.min(w, h) * .14, Math.min(w, h) * .14, .04, M.steel, 0, 12).rotateX(Math.PI / 2).translateY(d / 2 + .02)); }
// ---- le modèle 3D d'une fiche GDTF remplace le modèle générique dès qu'il est lu (une lecture par type)
const G3D = new Map(), G3DR = new Map();
// les fichiers GDTF importés sont gardés dans le navigateur (IndexedDB) : sans eux, plus de modèle 3D ni d'aperçu après un rechargement de la page
const rawDb = () => new Promise((ok, ko) => { const r = indexedDB.open('stagefactory-gdtf', 1); r.onupgradeneeded = () => r.result.createObjectStore('f'); r.onsuccess = () => ok(r.result); r.onerror = () => ko(r.error); });
async function rawPut(id, buf, noDisk){ try { const d = await rawDb(); await new Promise((ok, ko) => { const t = d.transaction('f', 'readwrite'); t.objectStore('f').put(buf, id); t.oncomplete = ok; t.onerror = () => ko(t.error); }); d.close(); } catch (_){ } if (!noDisk && window.SF_DISQUE && SF_DISQUE.on) SF_DISQUE.blobPut('gdtf', id, buf); /* 4.72 : aussi dans le dossier de données de l'ordinateur */ }
async function rawGet(id){ try { const d = await rawDb(), v = await new Promise((ok, ko) => { const q = d.transaction('f').objectStore('f').get(id); q.onsuccess = () => ok(q.result); q.onerror = () => ko(q.error); }); d.close(); if (v) return v; } catch (_){ } if (window.SF_DISQUE && SF_DISQUE.on){ const b = await SF_DISQUE.blobGet('gdtf', id); if (b){ rawPut(id, b, true); return b; } } /* absent du navigateur : relu du dossier de données */ return null; }
const b64of = u => { let t = ''; for (let i = 0; i < u.length; i += 0x8000) t += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(t); }, b64to = t => { const b = atob(t), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
function rawRestore(){ for (const t of [...S.lib, ...LIB.filter(q => q.gatt)]){ if (!t.gdtf || t.raw) continue; rawGet(t.id).then(b => { if (!b || t.raw || !(S.lib.includes(t) || LIB.includes(t))) return; t.raw = b instanceof Uint8Array ? b : new Uint8Array(b); delete t.g3d; g3drop(t); window.THUMBS?.drop(t.id); for (const o of S.objs) if (o.type === t.id && RT.has(o.id)) rebuild(o); render(); }); } }
/* fiche GDTF attachée à une référence du catalogue : la référence garde son nom, son poids, ses cotes et son flux (relevés chez le fabricant) et prend de la fiche le maillage, les modes, l'ordre des canaux, les roues. Gardé sur cet ordinateur (réglages + fichier). */
const GATTF = ['gdtf', 'chs', 'modes', 'rng', 'sh', 'fx', 'cfn', 'lens', 'cct', 'fxv', 'zoom', 'gdtfName', 'fk', 'ggeo', 'cf2', 'lmp', 'dpf', 'zdef'];
function gattSave(){ const m = {}; for (const t of LIB) if (t.gatt){ m[t.id] = {}; for (const k of GATTF) if (t[k] !== undefined) m[t.id][k] = t[k]; } A.store.set('gdtfAtt', m); }
function gattApply(t, a){ if (!t.gatt0){ t.gatt0 = { noDmx: !!t.noDmx }; for (const k of GATTF) t.gatt0[k] = t[k]; } for (const k of GATTF) if (a[k] !== undefined) t[k] = a[k]; t.gatt = true; if (Array.isArray(t.chs) && t.chs.some(c => c && c.length)) delete t.noDmx; /* 4.71 : avec l'ordre des canaux de la fiche l'appareil est pilotable — aussi après un redémarrage (la fiche de la référence disait encore « ordre inconnu ») */ }
function gattRefresh(t){ delete t.g3d; g3drop(t); GMED.delete(t.id); window.THUMBS?.drop(t.id); for (const o of S.objs) if (o.type === t.id){ if ((o.mode || 0) >= t.modes.length) o.mode = 0; if (RT.has(o.id)) rebuild(o); } touch(); render(); }
async function gdtfAttach(typeId, buf, fileName){ const t = LIB.find(q => q.id === typeId); if (!t || t.cat !== 'lum') return toast('Une fiche GDTF s\'attache à un projecteur du catalogue.', true); let n; const raw = buf instanceof Uint8Array ? buf : new Uint8Array(buf);
  try { const z = (await zipLib()).unzipSync(raw), k = Object.keys(z).find(q => /description\.xml$/i.test(q)); if (!k) throw new Error('description.xml introuvable'); n = parseGdtf(new TextDecoder().decode(z[k]), fileName); } catch (e){ return toast('Fiche GDTF illisible : ' + e.message, true); }
  const hasZoom = n.chs.some(a => a.includes('zoom')); gattApply(t, { gdtf: fileName, chs: n.chs, modes: n.modes, rng: n.rng, sh: n.sh, fx: n.fx, cfn: n.cfn, lens: n.lens, cct: n.cct, fxv: n.fxv, zoom: hasZoom ? n.zoom : t.zoom, gdtfName: (n.brand ? n.brand + ' ' : '') + n.name }); if (!n.rng.pan) delete t.rng; if (!n.sh) delete t.sh; if (!n.fx) delete t.fx; if (!n.cfn) delete t.cfn;
  t.raw = raw; delete t.noDmx; rawPut(t.id, raw); gattSave(); gattRefresh(t);
  toast(`Fiche GDTF « ${t.gdtfName} » attachée à ${t.brand} ${t.name} : ${n.modes.length} mode(s), ordre des canaux${n.fx ? ', roues' : ''}${n.mover !== !!t.mover ? '. Attention : la fiche décrit ' + (n.mover ? 'une lyre' : 'un appareil fixe') + ', pas la référence — vérifie que c\'est le bon appareil' : ''}.`, n.mover !== !!t.mover); return true; }
/* 4.107 (GDTF lot A) : le rapport de conformité d'une fiche — ce que le logiciel pilote et dessine, ce qu'il lit sans le piloter encore, les anomalies de la fiche. Rien n'est ignoré en silence. */
async function gdtfReport(t){ const close = '<div class="btns"><button class="b" data-a="copy">Copier</button><button class="b" data-a="close">Fermer</button></div>'; let txt;
  try { const z = (await zipLib()).unzipSync(t.raw instanceof Uint8Array ? t.raw : new Uint8Array(t.raw)), k = Object.keys(z).find(n => /^description\.xml$/i.test(n)); if (!k) throw new Error('description.xml introuvable'); txt = window.GDTFN.reportText(window.GDTFN.report(window.GDTFN.read(new TextDecoder().decode(z[k])))); } catch (e){ return `<h1>Rapport de conformité GDTF</h1><div class="info">Fiche illisible : ${esc(e.message)}</div>${close}`; }
  return `<h1>Rapport de conformité GDTF</h1><div class="sub">Lecture selon la norme GDTF 1.2. « Piloté et dessiné » : pris en charge. « Lu, pas encore piloté » : le canal est connu, à son adresse, mais StageFactory ne le commande pas encore.</div><textarea readonly id="gdtfRep" style="min-height:46vh;font-family:var(--mono,monospace);white-space:pre">${esc(txt)}</textarea>${close}`; }
function gdtfDetach(typeId){ const t = LIB.find(q => q.id === typeId); if (!t || !t.gatt) return; for (const k of GATTF){ if (t.gatt0[k] === undefined) delete t[k]; else t[k] = t.gatt0[k]; } if (t.gatt0.noDmx) t.noDmx = true; delete t.gatt; delete t.gatt0; delete t.raw; rawPut(t.id, null); gattSave(); gattRefresh(t); toast('Fiche GDTF retirée : la référence reprend son modèle générique.'); }
/* 4.106 (GDTF lot 1) : le modèle est celui de l'arbre de géométrie du mode. Les modes qui partagent le même arbre partagent le même modèle (clé = identifiant + nom de l'arbre). */
const g3k = (t, mode) => t.id + '|' + ((t.ggeo && t.ggeo[mode || 0]) || '');
function g3drop(t){ for (const k of [...G3D.keys()]) if (k.startsWith(t.id + '|')){ G3D.delete(k); G3DR.delete(k); } }
function gdtfModel(t, mode = 0){ const k = g3k(t, mode); if (!G3D.has(k)) G3D.set(k, (async () => { let g = null; try { const [m, z] = await Promise.all([import('./gdtf3d.js'), zipLib()]); g = await m.buildGdtfModel(t.raw, z.unzipSync, mode); } catch (e){ g = null; } t.g3d = !!g; if (g && !g.fromFiles) t.g3dPrim = true; else delete t.g3dPrim; G3DR.set(k, g); return g; })()); return G3D.get(k); }
const LBMAX = 48;
function gdtfApply(o, r, g, hung){ const inner = g.root.clone(true), wrap = new THREE.Group(); wrap.add(inner); r.gHung = !!hung;
  if (!hung){ inner.rotation.x = Math.PI; inner.updateMatrixWorld(true); inner.position.y -= new THREE.Box3().setFromObject(inner).min.y; }
  for (const c of [...r.root.children]) c.traverse(m => { if (m.isMesh) m.visible = false; }); r.root.add(wrap); r.gdtf = wrap; { const sc = r.root.scale; if (Math.abs(sc.x - 1) > 1e-4 || Math.abs(sc.y - 1) > 1e-4 || Math.abs(sc.z - 1) > 1e-4) wrap.scale.set(1 / sc.x, 1 / sc.y, 1 / sc.z); }          /* le maillage de la fiche est déjà à sa taille : on annule la mise aux cotes du modèle générique */ inner.traverse(n => { if (n.name === 'sf-pan') r.gPan = n; else if (n.name === 'sf-tilt') r.gTilt = n; else if (n.name === 'sf-beam'){ (r.gBeams || (r.gBeams = [])).push(n); if (!r.gBeam) r.gBeam = n; } if (n.isMesh){ n.castShadow = true; n.userData.oid = o.id; } }); r.lr = undefined; { const ty = typeOf(o); const LM = ty.lmp && ty.lmp[o.mode || 0]; if (LM && r.gBeams && r.gBeams.length === LM.n) r.lampMats = [];          /* 4.108 (GDTF lot B) : lampes commandées séparément dans ce mode — chaque disque a sa matière (son niveau, sa couleur) */
    if (r.gBeam && ty.lens && r.lensMat) for (const bn of r.gBeams){ const lm1 = r.lampMats ? lensMatNew() : r.lensMat; if (r.lampMats) r.lampMats.push(lm1); const d = new THREE.Mesh(new THREE.CircleGeometry(ty.lens.r, 32), lm1); d.rotation.x = Math.PI; d.position.z = -.004; d.userData.noAO = true; bn.add(d); }
    /* 4.106 (GDTF lot 1) : plusieurs sorties de faisceau (barre à dix lampes, tête à plusieurs lentilles) — chaque lampe a son disque allumé ; la lumière part du milieu des lampes, dans leur direction, et suit l'axe qui les porte */
    if (r.gBeams && r.gBeams.length > 1){ r.root.updateWorldMatrix(true, true); let A = r.gBeam.parent; const holds = a => r.gBeams.every(b => { for (let q = b.parent; q; q = q.parent) if (q === a) return true; return false; }); while (A && A !== inner && !holds(A)) A = A.parent; A = A || inner;
      const inv = A.matrixWorld.clone().invert(), m = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(), c = new THREE.Group(); c.name = 'sf-beamc'; for (const b of r.gBeams){ m.multiplyMatrices(inv, b.matrixWorld).decompose(p, q, s); c.position.addScaledVector(p, 1 / r.gBeams.length); } m.multiplyMatrices(inv, r.gBeam.matrixWorld).decompose(p, q, s); c.quaternion.copy(q); c.scale.copy(s); A.add(c); r.gBeam = c;
      /* 4.109 (GDTF) : UN FAISCEAU PAR SORTIE dans la fumée. Chaque <Beam> de la fiche a son faisceau, à sa position et dans sa direction (celles de l'arbre de géométrie : il suit donc les axes qui le portent),
         avec l'ouverture, le niveau et la couleur de cette sortie. Rien n'est propre à un appareil : une barre donne des faisceaux en ligne, une tête à lentilles des pinceaux parallèles qui se recouvrent quand le zoom s'ouvre.
         Les faisceaux partagent le shader et les réglages du faisceau d'ensemble (r.bm) ; seuls la couleur et la densité sont à eux. Au-delà de LBMAX sorties : un seul faisceau, comme avant (coût d'affichage). */
      if (r.bm && r.gBeams.length <= LBMAX){ r.lbeams = r.gBeams.map(() => { const U = {}; for (const k in r.bm.uniforms) U[k] = k === 'color' ? { value: new THREE.Color() } : k === 'amount' ? { value: 0 } : r.bm.uniforms[k]; const mt = new THREE.ShaderMaterial({ uniforms: U, vertexShader: r.bm.vertexShader, fragmentShader: r.bm.fragmentShader, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }), mb = new THREE.Mesh(beamGeo, mt); mb.userData.noAO = true; mb.frustumCulled = false; mb.visible = false; scene.add(mb); r.extra.push(mb); return mb; }); } }
    /* la fiche place souvent la sortie de faisceau À L'INTÉRIEUR du maillage de la tête (derrière la lentille dessinée) : sans précaution l'appareil se fait de l'ombre à lui-même (faisceau coupé net, sol noir — Clay Paky Arolla Aqua, 28.11). On mesure jusqu'où la tête dépasse devant la source ; ombres et lancer de rayon ne commencent qu'après. */
    if (r.gBeam && r.gBeam.parent){ r.root.updateWorldMatrix(true, true); const inv = r.gBeam.matrixWorld.clone().invert(), bb = new THREE.Box3(), v = new THREE.Vector3(); let zmin = 0; r.gBeam.parent.traverse(m => { if (!m.isMesh || m.material === r.lensMat || !m.geometry) return; if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); bb.copy(m.geometry.boundingBox).applyMatrix4(v.constructor === THREE.Vector3 ? new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld) : inv); zmin = Math.min(zmin, bb.min.z); });
      r.selfNear = clamp(-zmin * r.gBeam.getWorldScale(v).x + .03, 0, 2.5); const c = r.light && r.light.shadow.camera; if (c){ c.near = Math.max(.15, r.selfNear); c.updateProjectionMatrix(); r.light.shadow.needsUpdate = true; } } }          /* la lentille éclairée, au diamètre de la fiche, là où la fiche place la sortie du faisceau */
  r.dirty = true; }
function gdtfSwap(o, t, r, hung){ const k = g3k(t, o.mode); if (G3DR.has(k)){ const g = G3DR.get(k); if (g) gdtfApply(o, r, g, hung); return; }
  gdtfModel(t, o.mode || 0).then(g => { window.THUMBS?.drop(t.id); if (g && RT.get(o.id) === r) gdtfApply(o, r, g, hung); else if (!g && t.gatt && RT.get(o.id) === r) rebuild(o); render(); }); }          /* fiche attachée sans maillage : on revient au modèle générique mis aux cotes */
/* lyre aux dimensions réelles : tout l'appareil est agrandi d'UN seul facteur (sa hauteur, tête dressée à l'opposé du socle) — une pièce qui tourne ne peut pas être étirée différemment selon les axes sans se déformer en tournant ; seul le socle, fixe, est ensuite ajusté en largeur et en profondeur */
function fitMover(r, dim, hung){ const root = r.root, par = root.parent, pos = root.position.clone(), q = root.quaternion.clone(); if (par) par.remove(root); root.position.set(0, 0, 0); root.quaternion.identity(); root.scale.set(1, 1, 1); r.baseG.scale.set(1, 1, 1); r.yoke.rotation.set(0, 0, 0); r.head.rotation.set(hung ? 0 : Math.PI, 0, 0); root.updateMatrixWorld(true);
  const s = new THREE.Box3().setFromObject(root).getSize(new THREE.Vector3()), k = s.y > 1e-3 ? dim[1] / 1000 / s.y : 1; root.scale.setScalar(k); const b = new THREE.Box3().setFromObject(r.baseG).getSize(new THREE.Vector3());
  if (b.x > 1e-3 && b.z > 1e-3) r.baseG.scale.set(clamp(dim[0] / 1000 / (b.x * k), .6, 1.8), 1, clamp(dim[2] / 1000 / (b.z * k), .6, 1.8)); r.head.rotation.set(0, 0, 0); root.position.copy(pos); root.quaternion.copy(q); if (par) par.add(root); }
function fitDim(obj, dim){ const par = obj.parent, pos = obj.position.clone(), q = obj.quaternion.clone(); if (par) par.remove(obj); obj.position.set(0, 0, 0); obj.quaternion.identity(); obj.scale.set(1, 1, 1); obj.updateMatrixWorld(true);
  const s = new THREE.Box3().setFromObject(obj).getSize(new THREE.Vector3()); if (s.x > 1e-3 && s.y > 1e-3 && s.z > 1e-3) obj.scale.set(dim[0] / 1000 / s.x, dim[1] / 1000 / s.y, dim[2] / 1000 / s.z); obj.position.copy(pos); obj.quaternion.copy(q); if (par) par.add(obj); }
const typeOf = o => S.lib.find(t => t.id === o.type) || LIB.find(t => t.id === o.type) || LIB[0];
const byId = id => S.objs.find(o => o.id === id);
/* 4.79.1 : une « source invisible » (mur LED qui ne sert que de source d'image aux barres et aux projecteurs pilotés en vidéo) n'est pas du matériel de la salle :
   pas dessinée (3D, plan), pas cliquable dans les vues, ni poids ni puissance, absente de la liste de matériel, de la légende et des exports. Elle reste dans la liste des objets, d'où on la choisit et on la supprime. */
const virt = o => !!(o && o.led && o.led.virtual);
const weightOf = o => virt(o) ? 0 : (o.w ?? typeOf(o).w ?? 0);
const powerOf = o => { if (virt(o)) return 0; const t = typeOf(o); return t.kind === 'ledwall' && LEDW ? Math.round(LEDW.info(o).wmax / 3) : t.p || 0; };          // mur LED : puissance moyenne
const selObjs = () => UI.sel.map(byId).filter(Boolean);
const dirOf = (pan, tilt, v = new THREE.Vector3()) => { const p = pan * D2R, t = tilt * D2R; return v.set(Math.sin(t) * Math.sin(p), -Math.cos(t), Math.sin(t) * Math.cos(p)).normalize(); };
const posOf = (o, v = new THREE.Vector3()) => v.set(o.pos[0], o.pos[1] + (o.hang === 'perche' ? A.percheDeltaAt(o.pos[2]) : 0), o.pos[2]);

// ============================================================ matériaux et géométries partagés
const M = {};
function mats(){
  M.body = new THREE.MeshStandardMaterial({ color: '#17171a', roughness: .42, metalness: .6 });
  M.steel = new THREE.MeshStandardMaterial({ color: '#8d9299', roughness: .35, metalness: .9 });
  M.cab = new THREE.MeshStandardMaterial({ color: '#1b1b1d', roughness: .72 });
  const gc = document.createElement('canvas'); gc.width = gc.height = 64; const gx = gc.getContext('2d'); gx.fillStyle = '#9a9a9a'; gx.fillRect(0, 0, 64, 64); gx.fillStyle = '#1c1c1c';
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++){ gx.beginPath(); gx.arc(x * 16 + (y % 2 ? 12 : 4), y * 16 + 8, 4.6, 0, 7); gx.fill(); }
  const gt = new THREE.CanvasTexture(gc); gt.wrapS = gt.wrapT = THREE.RepeatWrapping; gt.repeat.set(14, 10); gt.colorSpace = THREE.SRGBColorSpace; gt.anisotropy = 8;
  M.grille = new THREE.MeshStandardMaterial({ color: '#3a3a3d', roughness: .55, metalness: .5, map: gt, bumpMap: gt, bumpScale: .6 });
  M.brass = new THREE.MeshStandardMaterial({ color: '#c9a03c', roughness: .28, metalness: .95 });
  M.glass = new THREE.MeshStandardMaterial({ color: '#0a0c10', roughness: .08, metalness: .9 });
  M.vp = new THREE.MeshStandardMaterial({ color: '#e9e9ea', roughness: .5 });
  M.screen = new THREE.MeshStandardMaterial({ color: '#f2f2f0', roughness: 1, side: THREE.DoubleSide });
  M.frame = new THREE.MeshStandardMaterial({ color: '#0c0c0d', roughness: .7 }); M.drape = new THREE.MeshStandardMaterial({ color: '#0d0d0f', roughness: 1, side: THREE.DoubleSide });
  M.deck = new THREE.MeshStandardMaterial({ color: '#2a2928', roughness: .7 });
  M.person = new THREE.MeshStandardMaterial({ color: '#7b808c', roughness: .85 });
  M.sel = new THREE.LineBasicMaterial({ color: '#2affd0', depthTest: false });
  M.cov = new THREE.LineBasicMaterial({ color: '#19b6c9', transparent: true, opacity: .8 });
  M.vfr = new THREE.LineBasicMaterial({ color: '#b48cff', transparent: true, opacity: .9 });
}
const PAL = { skin: ['#e6b89a', '#d29a78', '#b9805c', '#8a5a3c', '#f0c8ae'], top: ['#1c1c20', '#2f3a52', '#6d2a2a', '#d9d6cf', '#3d5a45', '#55555c', '#7a6a4a', '#243b4a'], legs: ['#1a1a1d', '#262b38', '#3a3f4a', '#4a3f33', '#15171c'], hair: ['#17120e', '#3a2616', '#6b4a2a', '#9a8a78', '#111113', '#b08a4a'] };
const PM = new Map();
const pmat = (c, rough = .85) => { const k = c + rough; if (!PM.has(k)) PM.set(k, new THREE.MeshStandardMaterial({ color: c, roughness: rough })); return PM.get(k); };
const hstr = s => { let h = 2166136261; for (let i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
// personnage : proportions humaines, vêtements, cheveux, mains et chaussures ; pose debout, micro, guitare ou assis
function human(o, t){
  const g = new THREE.Group(), h = hstr(o.id), pick = (a, sh) => a[(h >>> sh) % a.length], fem = t.fem ?? ((h >>> 20) % 2 === 1 && t.pose !== undefined);
  const skin = pmat(pick(PAL.skin, 0), .7), top = pmat(pick(PAL.top, 3), .9), legs = pmat(pick(PAL.legs, 7), .9), hair = pmat(pick(PAL.hair, 11), .75), shoe = pmat('#0f0f11', .6), dark = pmat('#101012', .5);
  const V = (x, y, z) => new THREE.Vector3(x, y, z), sit = t.pose === 'assis', dy = sit ? -.42 : 0, sw = fem ? .9 : 1, hw = fem ? 1.08 : 1;
  const limb = (a, b, r0, r1, m, seg = 12) => { const d = b.clone().sub(a), L = d.length(), c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, L, seg), m); c.position.copy(a).addScaledVector(d, .5); c.quaternion.setFromUnitVectors(UP, d.normalize()); g.add(c); const j = new THREE.Mesh(new THREE.SphereGeometry(r1, seg, 8), m); j.position.copy(b); g.add(j); };
  const ball = (p, r, m, sx = 1, sy = 1, sz = 1) => { const b = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), m); b.position.copy(p); b.scale.set(sx, sy, sz); g.add(b); return b; };
  // jambes et chaussures
  for (const sx of [-1, 1]){ const x = sx * .092 * hw, hip = V(x, .9 + dy, 0), knee = sit ? V(x * 1.1, .5, .4) : V(x, .5, .012), ank = sit ? V(x * 1.1, .09, .42) : V(x * .95, .09, -.01);
    ball(hip, .088 * hw, legs); limb(hip, knee, .086 * hw, .058, legs); limb(knee, ank, .056, .042, legs);
    const sh = rbox(.095, .075, .27, shoe, ank.x, .038, ank.z + .07, .03); g.add(sh); }
  // bassin et buste (profil de révolution aplati)
  ball(V(0, .915 + dy, 0), .165, legs, .98 * hw, .56, .68); { const belt = cylAt(.146, .15, .035, dark, .965 + dy, 20); belt.scale.set(1.12 * sw, 1, .66); g.add(belt); }
  const pr = fem ? [[.118, .96], [.112, 1.06], [.128, 1.2], [.15, 1.3], [.158, 1.38], [.13, 1.44], [.06, 1.475], [.05, 1.49]] : [[.142, .96], [.138, 1.08], [.158, 1.22], [.175, 1.33], [.178, 1.4], [.14, 1.45], [.065, 1.48], [.055, 1.495]];
  const torso = new THREE.Mesh(new THREE.LatheGeometry(pr.map(([r, y]) => new THREE.Vector2(r, y)), 22), top); torso.scale.set(1.12 * sw, 1, .66); torso.position.y = dy; g.add(torso);
  if (fem) for (const sx of [-1, 1]) ball(V(sx * .064, 1.275 + dy, .058), .058, top, 1.05, .9, .7);
  // cou, tête, visage, cheveux
  limb(V(0, 1.47 + dy, 0), V(0, 1.56 + dy, .008), .05, .046, skin);
  const hy = 1.645 + dy; ball(V(0, hy, .012), .1, skin, .9, 1.16, 1.02); ball(V(0, hy - .048, .024), .083, skin, .88, .92, .97);                       // crâne, mâchoire
  ball(V(0, hy - .012, .108), .016, skin, .8, 1.2, 1); g.add(box(.04, .005, .004, pmat('#7a3f38', .6), 0, hy - .058, .1)); for (const sx of [-1, 1]) g.add(box(.026, .005, .004, hair, sx * .034, hy + .03, .094)); for (const sx of [-1, 1]){ ball(V(sx * .034, hy + .012, .092), .0085, dark); ball(V(sx * .09, hy - .005, .005), .022, skin, .45, 1, .7); }
  const hc = new THREE.Mesh(new THREE.SphereGeometry(.106, 20, 12, 0, Math.PI * 2, 0, Math.PI * .47), hair); hc.position.set(0, hy + .014, .006); hc.scale.set(.94, 1.15, 1.05); hc.rotation.x = -.62; g.add(hc);
  if (fem || (h >>> 15) % 4 === 0) ball(V(0, hy - .07, -.062), .095, hair, .95, 1.5, .62);                                                          // cheveux longs
  // bras : épaule, coude, poignet, main
  const arm = (sx, el, wr, hand) => { const sh = V(sx * .205 * sw, 1.405 + dy, 0); ball(sh, .054, top); limb(sh, el, .05, .042, top); limb(el, wr, .041, .031, (h >>> 17) % 3 ? top : skin); ball(hand, .046, skin, .62, 1.15, .42); };
  const down = sx => arm(sx, V(sx * .235 * sw, 1.11 + dy, -.01), V(sx * .225 * sw, .86 + dy, .05), V(sx * .22 * sw, .78 + dy, .065));
  if (sit){ for (const sx of [-1, 1]) arm(sx, V(sx * .23, 1.12 + dy, .04), V(sx * .15, .98 + dy, .27), V(sx * .13, .96 + dy, .34)); }
  else if (t.pose === 'micro'){ down(-1); arm(1, V(.27, 1.16, .08), V(.12, 1.4, .2), V(.085, 1.46, .215));
    const mic = cyl(.016, .013, .15, dark, 10); mic.position.set(.07, 1.5, .2); mic.rotation.set(.5, 0, .35); const mh = new THREE.Mesh(new THREE.SphereGeometry(.027, 12, 10), M.steel); mh.position.set(.045, 1.565, .165); g.add(mic, mh); }
  else if (t.pose === 'guitare'){ arm(-1, V(-.3, 1.2, .1), V(-.42, 1.13, .26), V(-.47, 1.15, .3)); arm(1, V(.26, 1.15, .1), V(.12, 1.02, .24), V(.07, 1.0, .25));
    const gt = guitar(pick(['#7a2a1c', '#c9a15a', '#1c1c1e', '#2d4a6a'], 13));

    gt.rotation.z = 1.18; gt.position.set(.12, 1.0, .19); g.add(gt); }
  else { down(-1); down(1); }
  if (sit){ g.add(rbox(.42, .04, .42, dark, 0, .47, .0, .015)); for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(cylAt(.014, .014, .46, M.steel, .23, 8)), g.children.at(-1).position.set(sx * .18, .23, sz * .18); }
  const k = .95 + ((h >>> 22) % 9) * .0115 - (fem ? .045 : 0); g.scale.setScalar(k);
  return g;
}
function guitar(col){ const gt = new THREE.Group(), wood = pmat(col, .35), nk = pmat('#2a1c12', .6), b1 = cyl(.185, .185, .05, wood, 28), b2 = cyl(.14, .14, .05, wood, 28), hole = cyl(.04, .04, .004, pmat('#101012', .5), 14);
  b1.rotation.x = b2.rotation.x = hole.rotation.x = Math.PI / 2; b2.position.y = .24; hole.position.set(0, .08, .027);
  gt.add(b1, b2, hole, box(.045, .55, .025, nk, 0, .62, .005), rbox(.065, .16, .025, nk, 0, .96, 0, .01), box(.03, .5, .004, M.steel, 0, .6, .019)); return gt; }
// instruments et micros
function instrument(o, t){
  const g = new THREE.Group(), k = t.kind, h = hstr(o.id), dark = pmat('#101012', .5), blk = pmat('#17171a', .6), white = pmat('#e9e7e0', .6);
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const tube = (a, b, r = .011, m = M.steel) => { const d = new THREE.Vector3().subVectors(b, a), L = d.length(), c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 8), m); c.position.copy(a).addScaledVector(d, .5); c.quaternion.setFromUnitVectors(UP, d.normalize()); g.add(c); };
  const put = (m, x, y, z, rx = 0, rz = 0) => { m.position.set(x, y, z); m.rotation.set(rx, 0, rz); g.add(m); return m; };
  const tripod = (x, z, top, r = .28) => { tube(V(x, .12, z), V(x, top, z), .012); for (let i = 0; i < 3; i++){ const a = i * 2.094 + .5; tube(V(x, .3, z), V(x + Math.cos(a) * r, .01, z + Math.sin(a) * r), .009); } };
  const micro = (p, dir) => { dir = dir.clone().normalize(); const sh = t.micShape || 'boule', D = t.dim ? Math.min(...t.dim) / 1000 : 0, L = t.dim ? Math.max(...t.dim) / 1000 : 0, along = (m, a) => { m.quaternion.setFromUnitVectors(UP, dir); m.position.copy(p).addScaledVector(dir, a); g.add(m); };
    if (sh === 'crayon'){ const r = (D || .021) / 2, l = L || .11; along(cyl(r, r, l * .8, M.steel, 12), l * .4 - .03); along(cyl(r * 1.02, r * 1.02, l * .2, dark, 12), l * .9 - .03); }
    else if (sh === 'large' || sh === 'grave'){ if (sh === 'large') dir.set(0, 1, 0); const r = (D || (sh === 'grave' ? .09 : .056)) / 2, l = L || (sh === 'grave' ? .15 : .2); along(cyl(r, r * .92, l * .55, sh === 'grave' ? dark : M.steel, 16), l * .275 - .02); along(cyl(r * 1.04, r * 1.04, l * .45, M.grille, 16), l * .775 - .02); }
    else { const hd = D || .051, l = L || .162, m = cyl(Math.min(.02, hd * .38), Math.min(.016, hd * .3), l - hd * .8, dark, 10), s = new THREE.Mesh(new THREE.SphereGeometry(hd / 2, 14, 10), M.steel); along(m, (l - hd * .8) / 2 - .05); along(s, l - hd * .5 - .05); } };
  const knobs = (y, z) => { for (let i = 0; i < 6; i++) put(cyl(.012, .012, .014, dark, 10), -.2 + i * .08, y, z, Math.PI / 2); };
  const keysRow = (n, x0, w, y, z, d) => { for (let i = 0; i < n; i++) if ([1, 2, 4, 5, 6].includes(i % 7)) g.add(box(w / n * .55, .014, d, dark, x0 + i * (w / n), y, z)); };
  if (k === 'mic' && t.micShape === 'plat'){ const d = t.dim ? t.dim.map(v => v / 1000) : [.095, .02, .14]; g.add(rbox(d[0], d[1], d[2], dark, 0, d[1] / 2, 0, .004), box(d[0] * .7, .003, d[2] * .5, M.grille, 0, d[1] + .001, 0));
  } else if (k === 'mic'){
    if (!t.boom){ g.add(cylAt(.13, .14, .025, blk, .0125, 24)); tube(V(0, .02, 0), V(0, 1.5, 0), .011); micro(V(0, 1.55, .035), V(0, .55, .8)); }
    else if (t.boom === 1){ tripod(0, 0, 1.25); g.add(cylAt(.022, .022, .05, blk, 1.26, 10)); tube(V(0, 1.2, -.22), V(0, 1.52, .5), .009); micro(V(0, 1.535, .54), V(0, .25, 1)); }
    else { g.add(cylAt(.11, .12, .025, blk, .0125, 20)); tube(V(0, .02, 0), V(0, .32, 0), .011); tube(V(0, .3, -.08), V(0, .42, .34), .009); micro(V(0, .43, .38), V(0, .1, 1)); }
  } else if (k === 'drums'){
    const shell = pmat(['#7a1818', '#16161a', '#1f3a5a', '#b8b4aa', '#5a3418'][h % 5], .28);
    const drum = (x, y, z, r, d, rx = 0, rz = 0, kick) => { const gr = new THREE.Group(); gr.add(cylAt(r, r, d, shell, 0, 28), cylAt(r + .008, r + .008, .018, M.steel, d / 2 - .004, 28), cylAt(r + .008, r + .008, .018, M.steel, -d / 2 + .004, 28), cylAt(r - .006, r - .006, .004, white, d / 2 + .006, 28)); if (kick) gr.add(cylAt(r - .006, r - .006, .004, blk, -d / 2 - .006, 28)); put(gr, x, y, z, rx, rz); };
    const cymb = (x, y, z, r, rx, rz, hat) => { put(cyl(r * .2, r, .022, M.brass, 28), x, y, z, rx, rz); if (hat) put(cyl(r, r * .2, .022, M.brass, 28), x, y - .028, z); tripod(x, z, y - .02, .24); };
    g.add(rbox(2, .012, 1.8, pmat('#2a2326', .95), 0, .006, -.15, .005));
    drum(0, .3, .15, .28, .42, -Math.PI / 2, 0, true); for (const sx of [-1, 1]) tube(V(sx * .2, .14, .36), V(sx * .34, .01, .52), .009);
    drum(-.4, .6, -.3, .178, .14, .08); tripod(-.4, -.3, .52, .2);
    drum(-.17, .82, .08, .13, .2, .45, .12); drum(.17, .84, .08, .15, .23, .45, -.12); tube(V(0, .58, .12), V(0, .78, .1), .014);
    drum(.5, .42, -.28, .2, .38); for (let i = 0; i < 3; i++) tube(V(.5 + Math.cos(i * 2.09) * .2, .5, -.28 + Math.sin(i * 2.09) * .2), V(.5 + Math.cos(i * 2.09) * .25, .01, -.28 + Math.sin(i * 2.09) * .25), .007);
    cymb(-.68, .88, -.2, .175, 0, 0, true); cymb(-.55, 1.3, .32, .22, .28, .2); cymb(.68, 1.12, .22, .26, .25, -.18);
    put(cyl(.16, .16, .07, blk, 20), 0, .5, -.65); tripod(0, -.65, .47, .2);
    g.add(box(.09, .02, .28, M.steel, .08, .012, -.22), box(.09, .02, .28, M.steel, -.6, .012, -.42));
  } else if (k === 'amp'){
    const tolex = pmat(['#141416', '#2b2420', '#1c2630'][h % 3], .85);
    if (t.stack){ g.add(rbox(.62, .8, .42, tolex, 0, .42, 0, .02), box(.56, .72, .012, M.grille, 0, .42, .207), rbox(.6, .22, .3, tolex, 0, .93, 0, .02), box(.54, .07, .008, M.steel, 0, .95, .152), box(.2, .02, .04, dark, 0, 1.05, 0)); knobs(.95, .16); }
    else { g.add(rbox(.62, .5, .28, tolex, 0, .25, 0, .02), box(.56, .34, .012, M.grille, 0, .2, .137), box(.56, .06, .008, M.steel, 0, .43, .138), box(.22, .02, .04, dark, 0, .51, 0)); knobs(.43, .146); }
  } else if (k === 'keys'){
    g.add(rbox(1.3, .09, .32, blk, 0, .9, 0, .015), box(1.22, .012, .13, white, 0, .947, .08), box(.5, .004, .1, M.glass, 0, .947, -.08)); keysRow(36, -.6, 1.22, .956, .05, .08);
    for (const sx of [-1, 1]){ tube(V(sx * .45, .02, -.2), V(sx * .45, .84, .14), .014, blk); tube(V(sx * .45, .02, .14), V(sx * .45, .84, -.2), .014, blk); tube(V(sx * .45, .84, -.2), V(sx * .45, .84, .14), .014, blk); tube(V(sx * .45, .02, -.2), V(sx * .45, .02, .14), .014, blk); }
    tube(V(-.45, .43, -.03), V(.45, .43, -.03), .012, blk);
  } else if (k === 'piano'){
    const lac = pmat('#0b0b0d', .12), sh = new THREE.Shape(); sh.moveTo(-.75, 0); sh.lineTo(.75, 0); sh.lineTo(.75, .55); sh.bezierCurveTo(.75, 1.1, .3, 1.2, .25, 1.6); sh.bezierCurveTo(.2, 2.1, -.2, 2.25, -.5, 2.1); sh.bezierCurveTo(-.75, 1.95, -.75, 1.6, -.75, 1.2); sh.closePath();
    // la forme est tracée vue de dessus : clavier côté public (z+), queue vers le lointain
    const flat = (depth, bevel) => { const ge = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: bevel, bevelSize: .012, bevelThickness: .012, bevelSegments: 2, curveSegments: 20 }); ge.rotateX(-Math.PI / 2); return ge; };
    put(new THREE.Mesh(flat(.3, true), lac), 0, .68, 0);
    const lid = new THREE.Mesh(flat(.02, false), lac), lg = new THREE.Group(); lid.position.x = .75; lg.add(lid); put(lg, -.75, 1.012, 0, 0, .5); tube(V(.32, .98, -1.1), V(.5, 1.62, -1.1), .008, lac);
    g.add(rbox(1.5, .1, .3, lac, 0, .76, .14, .012), box(1.24, .02, .15, white, 0, .815, .19), rbox(1.3, .05, .04, lac, 0, .8, .3, .01)); keysRow(52, -.61, 1.24, .832, .155, .09);
    for (const [x, z] of [[-.62, -.15], [.62, -.15], [-.1, -1.75]]) put(cyl(.045, .03, .68, lac, 12), x, .34, z);
    g.add(box(.3, .02, .1, M.brass, 0, .06, -.02)); tube(V(-.08, .06, -.02), V(-.08, .68, -.1), .012, lac); tube(V(.08, .06, -.02), V(.08, .68, -.1), .012, lac);
    g.add(rbox(.7, .08, .36, pmat('#1a1a1c', .7), 0, .5, .78, .02)); for (const sx of [-1, 1]) for (const sz of [-1, 1]) tube(V(sx * .3, 0, .78 + sz * .14), V(sx * .3, .46, .78 + sz * .14), .018, lac);
  } else if (k === 'gstand'){
    const gt = guitar(['#7a2a1c', '#c9a15a', '#1c1c1e', '#2d4a6a', '#e8e2d0'][h % 5]); put(gt, 0, .27, .02, -.16);
    tube(V(0, .1, -.1), V(0, .95, -.19), .01); for (let i = 0; i < 3; i++){ const a = i * 2.094 + 1.57; tube(V(0, .2, -.11), V(Math.cos(a) * .22, .01, -.1 + Math.sin(a) * .22), .008); } tube(V(-.1, .08, .06), V(.1, .08, .06), .01, dark); tube(V(-.1, .08, .06), V(0, .12, -.1), .008); tube(V(.1, .08, .06), V(0, .12, -.1), .008);
  } else if (k === 'pupitre'){
    tripod(0, 0, 1.1, .22); put(box(.48, .32, .012, blk), 0, 1.2, .03, -.35); g.add(box(.48, .012, .05, blk, 0, 1.06, .1)); put(box(.4, .28, .004, white), 0, 1.21, .04, -.35);
  }
  return g;
}
// faces à LED (PAR, wash, barres) : matrice de sources visibles quand l'appareil est allumé
const LEDT = {};
function ledTex(bar){ const key = bar ? 'bar' : 'round'; if (LEDT[key]) return LEDT[key];
  const c = document.createElement('canvas'); c.width = bar ? 512 : 128; c.height = bar ? 40 : 128; const x = c.getContext('2d'); x.fillStyle = '#2a2a2a'; x.fillRect(0, 0, c.width, c.height);
  const dot = (cx, cy, r) => { const gr = x.createRadialGradient(cx, cy, 0, cx, cy, r); gr.addColorStop(0, '#fff'); gr.addColorStop(.55, '#f4f4f4'); gr.addColorStop(1, '#3a3a3a'); x.fillStyle = gr; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill(); };
  if (bar) for (let i = 0; i < 10; i++) dot(26 + i * 51.2, 20, 17); else { dot(64, 64, 13); for (let i = 0; i < 6; i++) dot(64 + Math.cos(i * 1.047) * 27, 64 + Math.sin(i * 1.047) * 27, 13); for (let i = 0; i < 12; i++) dot(64 + Math.cos(i * .5236 + .26) * 51, 64 + Math.sin(i * .5236 + .26) * 51, 12); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return (LEDT[key] = t); }
/* 4.90 — les vitres (Benjamin, 4.12.2026 : « les vitres de tous les appareils sont noires, je préférerais que ce soit transparent pour plus de réalisme »).
   Éteint, un appareil montrait un disque noir. Il montre maintenant ce qu'il y a derrière sa vitre : lentille de Fresnel à anneaux, réflecteur et lampe d'un PAR ou d'un blinder,
   lentille profonde d'une découpe, d'une lyre ou d'un vidéoprojecteur, platine de LED — avec un reflet de verre par-dessus. Ce sont des matières ÉCLAIRÉES : visibles sous la lumière de travail,
   noires dans le noir. Allumé, le disque lumineux (r.lensMat) repasse devant, comme avant. Trois couches au même endroit, ordonnées par décalage de profondeur : fond, disque lumineux, reflet. */
const OPTT = {}, OPTM = {};
function optTex(kind){ if (OPTT[kind]) return OPTT[kind]; const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), C = 128, G = (r0, r1, stops) => { const g = x.createRadialGradient(C, C, r0, C, C, r1); stops.forEach(([p, col]) => g.addColorStop(p, col)); return g; };
  if (kind === 'fresnel'){ x.fillStyle = G(0, 128, [[0, '#cfc5a8'], [.12, '#a9a79c'], [.5, '#8b9298'], [1, '#5a6168']]); x.fillRect(0, 0, 256, 256); for (let i = 1; i <= 15; i++){ const r = i * 8; x.lineWidth = 2.2; x.strokeStyle = 'rgba(255,255,255,.34)'; x.beginPath(); x.arc(C, C, r, 0, 7); x.stroke(); x.lineWidth = 1.6; x.strokeStyle = 'rgba(20,24,30,.38)'; x.beginPath(); x.arc(C, C, r + 2.4, 0, 7); x.stroke(); } }
  else if (kind === 'refl'){ x.fillStyle = G(0, 128, [[0, '#f1ead6'], [.13, '#e9e3d0'], [.16, '#3a3d42'], [.22, '#8f969c'], [.6, '#c4c9cd'], [1, '#7d848a']]); x.fillRect(0, 0, 256, 256); x.save(); x.translate(C, C); for (let i = 0; i < 36; i++){ x.rotate(Math.PI / 18); x.fillStyle = i % 2 ? 'rgba(255,255,255,.2)' : 'rgba(30,34,40,.2)'; x.beginPath(); x.moveTo(28, 0); x.lineTo(128, -7); x.lineTo(128, 7); x.closePath(); x.fill(); } x.restore(); x.fillStyle = G(0, 22, [[0, '#f7f1de'], [.7, '#e6dfc9'], [1, 'rgba(230,223,201,0)']]); x.beginPath(); x.arc(C, C, 22, 0, 7); x.fill(); }
  else { x.fillStyle = G(0, 128, [[0, '#06080b'], [.45, '#0d1218'], [.8, '#1e2731'], [.93, '#4a5866'], [1, '#2a323b']]); x.fillRect(0, 0, 256, 256); x.lineWidth = 5; x.strokeStyle = 'rgba(120,150,210,.3)'; x.beginPath(); x.arc(C, C, 84, 3.5, 5.2); x.stroke(); x.strokeStyle = 'rgba(190,140,220,.18)'; x.beginPath(); x.arc(C, C, 58, .4, 1.9); x.stroke(); const h = x.createRadialGradient(88, 80, 0, 88, 80, 46); h.addColorStop(0, 'rgba(255,255,255,.5)'); h.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = h; x.beginPath(); x.ellipse(88, 80, 46, 30, -.7, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return (OPTT[kind] = t); }
function optMat(kind){ if (OPTM[kind]) return OPTM[kind]; const m = optMat0(kind); m.name = 'vitre-' + kind; return (OPTM[kind] = m); }
function optMat0(kind){ const off = { polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 };
  if (kind === 'glass') return (new THREE.MeshStandardMaterial({ color: '#dfeaff', transparent: true, opacity: .13, roughness: .04, metalness: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
  if (kind === 'led' || kind === 'ledbar') return (new THREE.MeshStandardMaterial({ map: ledTex(kind === 'ledbar'), color: '#b9bec6', roughness: .5, metalness: .1, ...off }));
  return (new THREE.MeshStandardMaterial({ map: optTex(kind), roughness: kind === 'refl' ? .28 : kind === 'fresnel' ? .4 : .18, metalness: kind === 'refl' ? .55 : .15, ...off })); }
const optKind = (t, k) => (t.color === 'rgb' && (k === 'par' || k === 'wash' || k === 'bar') ? (k === 'bar' ? 'ledbar' : 'led') : k === 'fresnel' ? 'fresnel' : k === 'par' || k === 'blinder' ? 'refl' : 'deep');
const lensMatNew = () => new THREE.MeshBasicMaterial({ color: '#000', transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
/* le fond et le reflet d'une vitre : mêmes formes que le disque lumineux, posés sur lui (ils le suivent partout) */
function optDress(lens, kind){ const add = m => { for (const q of [lens, ...lens.children.filter(c => c.isMesh && c.material === lens.material)]){ const x = new THREE.Mesh(q.geometry, m); x.userData.opt = true; if (lens.userData.noBake) x.userData.noBake = true; q.add(x); } }; add(optMat(kind)); if (kind !== 'led' && kind !== 'ledbar') add(optMat('glass')); }
const beamGeo = new THREE.CylinderGeometry(1, 1, 1, 48, 1, false);          /* volume d'appui : le cône réel (rayon de lentille au départ) est calculé dans le shader */ beamGeo.translate(0, -0.5, 0);
const OLDLIB = new Set(['truss', 'la6', 'la8', 'la-bump']);          // anciens types remplacés par les ponts et l'outil Line array : gardés pour relire les vieux projets, masqués de la bibliothèque
const BEAMT = { value: 0 }, BEAMK = .26;       // BEAMK : réglage d'affichage de la fumée, pas une donnée
// 4.73.2 — fumée : le brouillard des faisceaux est lu dans une petite texture 3D de bruit (32³, répétable, fabriquée une fois) au lieu d'être calculé par pixel.
// Deux lectures par point : de grandes nappes (≈ 2 m) qui dérivent très lentement du lointain vers la salle en montant un peu, et des volutes fines (≈ 50 cm) qui glissent de travers.
// Lu le long du trajet dans le faisceau (un pas sur deux), donc de vraies volutes en volume, avec parallaxe, et non plus une modulation plate du faisceau entier.
const FOGT = { value: null };
function fogTex(){ if (FOGT.value) return FOGT.value; const N = 32, d = new Uint8Array(N * N * N); let sd = 20261130; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const lat = n => { const g = new Float32Array(n * n * n); for (let i = 0; i < g.length; i++) g[i] = rnd(); return (x, y, z) => { x *= n; y *= n; z *= n; const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z), sm = t => t * t * (3 - 2 * t), fx = sm(x - xi), fy = sm(y - yi), fz = sm(z - zi), at = (a, b, c) => g[((a % n + n) % n) + n * (((b % n + n) % n) + n * ((c % n + n) % n))], L = (a, b, t) => a + (b - a) * t;
    return L(L(L(at(xi, yi, zi), at(xi + 1, yi, zi), fx), L(at(xi, yi + 1, zi), at(xi + 1, yi + 1, zi), fx), fy), L(L(at(xi, yi, zi + 1), at(xi + 1, yi, zi + 1), fx), L(at(xi, yi + 1, zi + 1), at(xi + 1, yi + 1, zi + 1), fx), fy), fz); }; }, A = lat(4), B = lat(8), C = lat(16);
  let mn = 1, mx = 0; const f = new Float32Array(d.length); for (let z = 0, k = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++, k++){ const v = A(x / N, y / N, z / N) * .5 + B(x / N, y / N, z / N) * .32 + C(x / N, y / N, z / N) * .18; f[k] = v; if (v < mn) mn = v; if (v > mx) mx = v; }
  for (let k = 0; k < f.length; k++) d[k] = Math.round(255 * (f[k] - mn) / (mx - mn));
  const t = new THREE.Data3DTexture(d, N, N, N); t.format = THREE.RedFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return (FOGT.value = t); }
// Faisceau dans la fumée : un vrai volume. Pour chaque pixel on calcule où le regard entre et sort du cône, puis on additionne la lumière diffusée
// le long de ce trajet : éclairement en 1/surface de la section (donc en 1/d²), bord adouci, diffusion vers l'avant (Henyey-Greenstein), volutes de brouillard.
// Le cône est un volume fermé : la face avant porte la première moitié du trajet, la face arrière la seconde ; un objet dans le faisceau cache donc ce qui est derrière lui.
const beamVS = `varying vec3 vP; varying vec3 vO; varying vec3 vW;
uniform float a0;
void main(){ vec3 pos = position; pos.xz *= mix(a0, 1.0, clamp(-position.y, 0.0, 1.0)); vP = pos; vO = (inverse(modelMatrix) * vec4(cameraPosition, 1.0)).xyz; vec4 w = modelMatrix * vec4(pos, 1.0);          /* le volume d'appui épouse le tronc de cône : sinon, caméra dans le cylindre mais hors du faisceau, seule la moitié arrière était dessinée (coin sombre dans le faisceau, 4.60.0) */ vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const beamFS = `uniform vec3 color; uniform float amount; uniform float time; uniform float soft; uniform float fade; uniform vec2 scl; uniform float a0; uniform float lnH; uniform sampler2D shMap; uniform highp sampler3D fogT; uniform mat4 shMat; uniform float shOn; uniform vec4 shR; uniform float rdOn; uniform vec4 rdP; uniform vec3 rdC; uniform vec4 rdU; uniform vec2 rdY;
uniform float fxOn; uniform vec3 fxO; uniform vec3 fxDir; uniform vec3 fxRt; uniform float fxTan; uniform vec3 fxB1; uniform vec3 fxB2; uniform vec3 fxB3; uniform vec3 fxB4; uniform vec3 fxG; uniform vec3 fxP; uniform sampler2D fxGob;
#include <packing>
${SFMASK}
 varying vec3 vP; varying vec3 vO; varying vec3 vW;
float fog(vec3 w){ float a = texture(fogT, w * vec3(0.125, 0.16, 0.125) + vec3(time * 0.0012, -time * 0.0016, -time * 0.0045)).r, b = texture(fogT, w * 0.5 + vec3(-time * 0.011, time * 0.004, -time * 0.006)).r;          /* nappes : période 8 m, ≈ 3,5 cm/s vers la salle ; volutes : période 2 m, ≈ 2,5 cm/s de travers */
  return 0.38 + 1.24 * smoothstep(0.22, 0.78, a * 0.68 + b * 0.32); }
void main(){ float A0 = a0, B0 = 1.0 - a0; vec3 o = vO, d = vP - vO;                       // repère du cône : sommet en y = 0, base de rayon 1 en y = -1 ; t = 1 au pixel
  float ya = abs(d.y) < 1e-6 ? (o.y > -1.0 && o.y < 0.0 ? -1e9 : 1e9) : (-1.0 - o.y) / d.y, yb = abs(d.y) < 1e-6 ? (o.y > -1.0 && o.y < 0.0 ? 1e9 : -1e9) : -o.y / d.y;
  float t0 = min(ya, yb), t1 = max(ya, yb);
  float k = A0 - B0 * o.y, m = -B0 * d.y, qa = dot(d.xz, d.xz) - m * m, qb = 2.0 * (dot(o.xz, d.xz) - k * m), qc = dot(o.xz, o.xz) - k * k; if (abs(qa) < 1e-7) qa = 1e-7;
  float disc = qb * qb - 4.0 * qa * qc;
  if (disc < 0.0){ if (qa > 0.0) discard; }
  else { float sq = sqrt(disc), r0 = (-qb - sq) / (2.0 * qa), r1 = (-qb + sq) / (2.0 * qa); if (r0 > r1){ float x = r0; r0 = r1; r1 = x; }
    if (qa > 0.0){ t0 = max(t0, r0); t1 = min(t1, r1); }
    else { float a1 = min(t1, r0), b0 = max(t0, r1); if (a1 - t0 > t1 - b0) t1 = a1; else t0 = b0; } }
  bool inside = t0 <= 0.0; t0 = max(t0, 0.0); if (t1 <= t0) discard;
  if (rdOn > 0.5){ vec3 rv = vW - cameraPosition; float den = dot(rdP.xyz, rv); if (abs(den) > 1e-6){ float tc = -(dot(rdP.xyz, cameraPosition) + rdP.w) / den; if (tc > 0.0 && tc < t1){ vec3 Xw = cameraPosition + rv * tc; if (abs(dot(Xw - rdC, rdU.xyz)) < rdU.w && Xw.y > rdY.x && Xw.y < rdY.y){ t1 = tc; if (t1 <= t0) discard; } } } }          /* 4.88 : un rideau que ce faisceau touche cache la fumée qui est derrière lui pour l'œil (avant, on voyait à travers le tissu la partie éclairée du faisceau) */
  float tm = 0.5 * (t0 + t1), ta = inside ? t0 : gl_FrontFacing ? t0 : tm, tb = inside ? t1 : gl_FrontFacing ? tm : t1; if (inside && gl_FrontFacing) discard;
  float jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))), sum = 0.0, dn = 1.0; const int N = 14;
  for (int i = 0; i < N; i++){ float t = mix(ta, tb, (float(i) + jit) / float(N)); vec3 p = o + d * t; float s = clamp(-p.y, 0.0, 1.0), rl = A0 + B0 * s, rc = rl - lnH, rho = length(vec2(max(abs(p.x) - lnH, 0.0), p.z)) / rc, rw = max(sqrt(rc * rc + 1.2732 * lnH * rc) * scl.x, 0.1);          /* source en ligne (barre) : section en stade, de demi-longueur lnH ; rw = rayon du disque de même aire */
   
    if (i - 2 * (i / 2) == 0) dn = fog(mix(cameraPosition, vW, t));          /* densité de la fumée en ce point du trajet, relue un pas sur deux */
    float lit = 1.0; if (shOn > 0.5){ vec4 sc = shMat * vec4(mix(cameraPosition, vW, t), 1.0); vec3 q = sc.xyz / sc.w; if (sc.w > 0.0 && q.x > shR.x && q.x < shR.z && q.y > shR.y && q.y < shR.w && q.z > 0.0 && q.z < 1.0) lit = step(q.z + 0.0004, unpackRGBAToDepth(texture2D(shMap, q.xy))); }      // ombre réelle : ce point de fumée voit-il la source ? 4.88 : la marge est du côté de l'obstacle (le faisceau s'arrête juste AVANT lui). Avant, elle était derrière : une tranche de fumée de 10 à 40 cm restait éclairée derrière un rideau ou un mur mince, et se voyait de l'autre côté.
    if (fxOn > 0.5 && lit > 0.0){ vec3 fl = mix(cameraPosition, vW, t) - fxO; float al = max(dot(fl, fxDir), 1e-4); vec3 pr = fl - al * fxDir; lit *= sfMask(vec2(dot(pr, fxRt), dot(pr, cross(fxDir, fxRt))) / (al * fxTan), fxB1, fxB2, fxB3, fxB4, fxG.x, fxG.y, fxG.z, fxGob, fxP); }      // iris, couteaux, gobo : la fumée est découpée comme les surfaces
    sum += dn * lit * (1.0 - smoothstep(1.0 - soft, 1.0, rho)) * (1.0 - fade * smoothstep(0.82, 1.0, s)) / (rw * rw); }
  float wl = length(d * vec3(scl.x, scl.y, scl.x)) * (tb - ta) / float(N);                     // longueur réelle d'un pas, en mètres
  vec3 pm = o + d * (0.5 * (ta + tb)); vec3 lw = normalize(vec3(pm.x * scl.x, pm.y * scl.y - 0.03 * scl.y, pm.z * scl.x)), vw = -normalize(d * vec3(scl.x, scl.y, scl.x));
  float c = dot(lw, vw), g = 0.3, ph = pow(1.0 + g * g, 1.5) / pow(1.0 + g * g - 2.0 * g * c, 1.5);   // plus lumineux quand on regarde vers la source ; 1 de profil
  gl_FragColor = vec4(color * (amount * sum * wl * ph * 0.3183), 1.0); }`;
let _flareTex = null;
function flareTex(){ if (_flareTex) return _flareTex; const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  let gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.06, 'rgba(255,255,255,.85)'); gr.addColorStop(.2, 'rgba(255,255,255,.22)'); gr.addColorStop(.5, 'rgba(255,255,255,.05)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.globalCompositeOperation = 'lighter'; for (const [w, h, a] of [[256, 5, .5], [5, 150, .22]]){ gr = w > h ? g.createLinearGradient(0, 0, 256, 0) : g.createLinearGradient(0, 53, 0, 203); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(.5, `rgba(255,255,255,${a})`); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(128 - w / 2, 128 - h / 2, w, h); }
  _flareTex = new THREE.CanvasTexture(c); _flareTex.colorSpace = THREE.SRGBColorSpace; return _flareTex; }
const FXHOOK = { mod: null }, _fl = new THREE.Vector3();           // mod : pilotage direct des projecteurs par le mode cinéma
const DOWN = new THREE.Vector3(0, -1, 0), UP = new THREE.Vector3(0, 1, 0);
const _gq = new THREE.Quaternion(), _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _d = new THREE.Vector3(), _c = new THREE.Color(), _c2 = new THREE.Color();
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (r1, r2, h, m, seg = 28) => new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m);
const cylAt = (r1, r2, h, m, y, seg = 28) => { const c = cyl(r1, r2, h, m, seg); c.position.y = y; return c; };
const rbox = (w, h, d, m, x = 0, y = 0, z = 0, r = .02) => { const b = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.2, h / 2.2, d / 2.2)), m); b.position.set(x, y, z); return b; };
const caps = (r, l, m, x, y, z) => { const c = new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 4, 12), m); c.position.set(x, y, z); return c; };
// fusionne les pièces d'un groupe par matériau : plus de détail, moins d'objets à dessiner
function bake(group, stop){
  group.updateMatrixWorld(true); const inv = group.matrixWorld.clone().invert(), by = new Map(), olds = [];
  (function walk(n){ for (const ch of n.children){ if (ch === stop) continue; if (ch.isMesh && !ch.userData.noBake){ let g = ch.geometry.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, ch.matrixWorld)); if (g.index) { const t = g.toNonIndexed(); g.dispose(); g = t; }
        for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'uv') g.deleteAttribute(k);
        if (!by.has(ch.material)) by.set(ch.material, []); by.get(ch.material).push(g); olds.push(ch); } walk(ch); } })(group);
  for (const m of olds){ m.parent.remove(m); m.geometry.dispose(); }
  for (const [mat, list] of by){ const g = list.length > 1 ? mergeGeometries(list, false) : list[0]; if (list.length > 1) list.forEach(x => x.dispose()); group.add(new THREE.Mesh(g, mat)); }
}

// ============================================================ construction des objets 3D
function build(o){
  const t = typeOf(o), r = { o, t, root: new THREE.Group(), head: new THREE.Group(), extra: [] };
  r.root.add(r.head);
  const hung = !!o.hang;
  if (t.cat === 'lum'){
    const k = t.kind; let lensR = .09, len = .3;
    const hook = cyl(.02, .02, .14, M.steel, 10); hook.position.y = hung ? -.07 : .07; if (hung){ r.root.add(hook); const cl = new THREE.Mesh(new THREE.TorusGeometry(.034, .011, 8, 18, Math.PI * 1.5), M.steel); cl.rotation.set(0, Math.PI / 2, -Math.PI / 4); cl.position.y = .03; r.root.add(cl, box(.05, .03, .06, M.steel, 0, -.005, 0)); }
    r.head.position.y = hung ? -.3 : (t.mover ? .42 : .3);
    if (t.mover){
      /* une lyre est articulée comme une vraie : le SOCLE ne bouge pas ; la LYRE (traverse + deux bras) tourne autour de l'axe vertical = pan ; la TÊTE bascule entre les bras, autour de l'axe qui les relie = tilt.
         (Avant, socle et bras étaient fixes et seule la tête s'orientait : elle passait à travers les bras.) */
      r.baseG = new THREE.Group(); r.yoke = new THREE.Group(); r.root.add(r.baseG, r.yoke); r.yoke.add(r.head);
      r.baseG.add(rbox(.36, .14, .3, M.body, 0, hung ? -.09 : .07, 0, .025), box(.16, .06, .004, M.glass, 0, hung ? -.09 : .07, .151));
      r.yoke.add(rbox(.44, .05, .13, M.body, 0, hung ? -.175 : .155, 0, .02), cylAt(.11, .11, .012, M.steel, hung ? -.146 : .134, 24));          // traverse, et la couronne de rotation entre socle et lyre
      const PY = hung ? -.3 : .42; for (const sx of [-1, 1]){ r.yoke.add(rbox(.035, .3, .13, M.body, sx * .205, hung ? -.3 : .28, 0, .015)); const pv = cyl(.034, .034, .01, M.body, 16); pv.rotation.z = Math.PI / 2; pv.position.set(sx * .226, PY, 0); r.yoke.add(pv); }
      lensR = k === 'beam' ? .085 : k === 'spot' ? .08 : .12; len = k === 'spot' ? .46 : k === 'beam' ? .36 : .3;
    } else if (k === 'prof'){ lensR = .075; len = t.id === 'poursuite' ? .95 : t.id === 'decoupe-l' ? .74 : .6; }
    else if (k === 'fresnel'){ lensR = t.id === 'pc1k' ? .085 : .11; len = .3; }
    else if (k === 'par'){ lensR = .1; len = t.id === 'par-zoom' ? .27 : .19; }
    else if (k === 'bar'){ lensR = .04; len = .12; }
    else if (k === 'blinder'){ lensR = .085; len = .16; }
    if (!t.mover){
      /* 4.72.5 (retour de Benjamin, 29.11) : l'ÉTRIER d'un projecteur fixe se comporte comme un vrai. Il est dans son propre groupe (r.arm) qui tourne avec le pan ; le corps bascule entre ses deux molettes (tilt),
         autour de son MILIEU (avant : l'étrier restait face au public quel que soit le pan, et le corps pivotait autour de sa lentille — il dépassait d'un seul côté, l'étrier se retrouvait au bout).
         Sa largeur suit celle du corps mis aux cotes réelles de la référence (avant : une largeur fixe, trop étroite ou trop large selon le modèle). */
      const fit = t.dim && !(t.gatt && t.raw && t.g3d !== false), RX = fit ? Math.max(.06, t.dim[0] / 2000 + .016) : k === 'bar' ? .52 : k === 'blinder' ? .26 : lensR + .085, HY = hung ? .21 : .285, yk = new THREE.Mesh(new THREE.TorusGeometry(1, .012 / RX, 6, 28, Math.PI), M.steel);
      r.arm = new THREE.Group(); r.arm.position.y = hung ? -.3 : .3; r.root.add(r.arm);
      yk.scale.set(RX, HY, Math.min(.045, RX * .32) / (.012 / RX)); if (!hung) yk.rotation.z = Math.PI; r.arm.add(yk);
      for (const sx of [-1, 1]){ const kn = cyl(.022, .022, .03, M.body, 12); kn.rotation.z = Math.PI / 2; kn.position.set(sx * (RX + .018), 0, 0); r.arm.add(kn); }
      if (!hung){ r.arm.add(cylAt(.07, .07, .012, M.steel, -.279, 20)); r.root.add(rbox(.26, .025, .2, M.body, 0, .0125, 0, .01)); } }
    let body;
    if (k === 'bar'){ body = rbox(1, .12, .12, M.body, 0, .04, 0, .015); r.head.add(box(.04, .13, .13, M.steel, -.5, .04, 0), box(.04, .13, .13, M.steel, .5, .04, 0)); }
    else if (k === 'blinder'){ body = rbox(.46, .16, .22, M.body, 0, .06, 0, .02); for (const sx of [-1, 1]) r.head.add(cylAt(.098, .098, .03, M.steel, -.012).translateX(sx * .115)); }          /* deux lampes côte à côte dans un caisson */
    else {
      /* silhouettes génériques par famille (formes courantes du métier, pas un modèle précis d'un fabricant). Axe de la tête : la lentille est en y = −0,03, l'arrière en y = len.
         tube(rayon avant, rayon arrière, y avant, y arrière) */
      const R = lensR + .045, tube = (rf, rb, y0, y1, m = M.body, n = 28) => cylAt(rb, rf, y1 - y0, m, (y0 + y1) / 2, n), fins = (y, h, rr, n = 10) => { for (let a = 0; a < n; a++){ const f = box(.006, h, rr * 2, M.body, 0, y, 0); f.rotation.y = a * Math.PI / n; r.head.add(f); } };
      if (t.mover && k === 'wash'){          /* lyre wash : tête courte et large, grande face de lentilles, dos bombé */
        body = tube(R + .012, R + .012, -.02, len * .5); r.head.add(tube(R + .024, R + .024, -.032, .004), tube(R + .012, R * .62, len * .5, len * .92), tube(R * .62, R * .5, len * .92, len), box(R * .9, .012, R * .9, M.grille, 0, len + .004, 0)); }
      else if (t.mover && k === 'beam'){          /* lyre beam : grosse lentille presque au diamètre de la tête, corps en tonneau */
        body = tube(R * .96, R * 1.16, -.02, len * .45); r.head.add(tube(R + .012, R + .012, -.034, -.004), tube(R * 1.16, R * 1.16, len * .45, len * .62), tube(R * 1.16, R * .8, len * .62, len), box(R, .012, R, M.grille, 0, len + .004, 0)); for (const f of [.5, .56]) r.head.add(tube(R * 1.18, R * 1.18, len * f, len * f + .008)); }
      else if (t.mover){          /* lyre spot / profile : nez conique vers la lentille, corps long à pans, grilles de ventilation à l'arrière */
        body = rbox(R * 2.05, len * .62, R * 2.05, M.body, 0, len * .62, 0, .04); r.head.add(tube(lensR + .022, R * .98, -.02, len * .32), tube(lensR + .034, lensR + .034, -.034, -.006), rbox(R * 1.7, .05, R * 1.7, M.body, 0, len * .95, 0, .02));
        for (const sg of [-1, 1]) r.head.add(box(R * 1.2, len * .28, .008, M.grille, 0, len * .72, sg * (R * 1.03)), box(.008, len * .28, R * 1.2, M.grille, sg * (R * 1.03), len * .72, 0)); }
      else if (k === 'prof'){          /* découpe : tube d'optique étroit devant, bloc des couteaux au milieu, lanterne à ailettes derrière */
        const G = len * .5, RT = R * .8; body = tube(RT, RT, 0, G - .04); r.head.add(rbox(RT * 2 + .03, .014, RT * 2 + .03, M.steel, 0, -.022, 0, .004), tube(RT + .012, RT + .012, -.014, .02), rbox(R * 2 + .05, .09, R * 2 + .05, M.body, 0, G, 0, .012));
        for (const f of [.16, .33]){ const kn = cyl(.014, .014, .03, M.steel, 10); kn.rotation.z = Math.PI / 2; kn.position.set(RT + .014, len * f, 0); r.head.add(kn); }          /* molettes de zoom et de netteté */
        for (const a of [0, 1, 2, 3]){ const h = box(.012, .012, .09, M.steel, 0, G, 0); h.position.set(Math.cos(a * Math.PI / 2 + .78) * (R + .05), G, Math.sin(a * Math.PI / 2 + .78) * (R + .05)); h.rotation.y = -a * Math.PI / 2 - .78 + Math.PI / 2; r.head.add(h); }
        r.head.add(tube(R + .012, R + .012, G + .045, len * .93), tube(R + .012, R * .55, len * .93, len + .03)); for (const f of [.66, .74, .82]) r.head.add(tube(R + .026, R + .026, len * f, len * f + .012));
        if (t.id === 'poursuite'){ r.head.add(rbox(R * 2 + .09, .13, R * 2 + .05, M.body, 0, .1, 0, .015), box(.02, .02, .22, M.steel, 0, len + .12, 0)); for (const sg of [-1, 1]) r.head.add(box(.016, .1, .016, M.steel, 0, len + .07, sg * .1)); } }          /* poursuite : changeur de couleurs devant, poignée de guidage derrière */
      else if (k === 'fresnel'){          /* fresnel / PC : caisson court, grande lentille, ouïes à l'arrière, volets pour le fresnel */
        body = rbox(R * 2.05, len * .82, R * 2.05, M.body, 0, len * .5, 0, .03); r.head.add(tube(R * .98, R * .98, -.028, .1), rbox(R * 2.12, .012, R * 2.12, M.steel, 0, -.02, 0, .004), rbox(R * 1.5, .03, R * 1.5, M.body, 0, len * .94, 0, .01));
        for (const f of [.62, .72, .82]) r.head.add(box(R * 2.09, .012, R * 1.3, M.grille, 0, len * f, 0), box(R * 1.3, .012, R * 2.09, M.grille, 0, len * f, 0)); { const kn = cyl(.016, .016, .03, M.steel, 10); kn.position.y = len * .94 + .03; r.head.add(kn); }
        if (t.id !== 'pc1k') for (const sg of [-1, 1]){ const a = box(.004, .13, R * 1.7, M.body, sg * (R + .05), -.085, 0); a.rotation.z = sg * .42; const b2 = box(R * 1.7, .13, .004, M.body, 0, -.085, sg * (R + .05)); b2.rotation.x = -sg * .42; r.head.add(a, b2); } }
      else {          /* PAR à LED : boîtier plat, dos à ailettes de refroidissement ; le zoom a un fût plus long avec sa bague */
        body = tube(R, R, .0, len * .62); r.head.add(tube(R + .02, R + .02, -.034, .004), tube(R, R * .78, len * .62, len * .72)); fins(len * .84, len * .26, R * .74, 6); r.head.add(tube(R * .5, R * .5, len * .7, len), rbox(.09, .03, .06, M.body, 0, len + .012, 0, .008));
        if (t.id === 'par-zoom') r.head.add(tube(R + .012, R + .012, len * .22, len * .3, M.steel)); }
    }
    r.head.add(body);
    r.lensMat = lensMatNew(); if (t.color === 'rgb' && (k === 'par' || k === 'wash' || k === 'bar')) r.lensMat.map = ledTex(k === 'bar');
    const lens = k === 'bar' ? new THREE.Mesh(new THREE.PlaneGeometry(.96, .08), r.lensMat) : new THREE.Mesh(new THREE.CircleGeometry(lensR, 32).translate(k === 'blinder' ? -.115 : 0, 0, 0), r.lensMat); if (k === 'blinder') lens.add(new THREE.Mesh(new THREE.CircleGeometry(lensR, 32).translate(.115, 0, 0), r.lensMat));
    r.lr0 = k === 'bar' ? 0 : lensR; r.lineH0 = k === 'bar' ? .48 : k === 'blinder' ? .115 : 0; r.lensPost = () => { if (t.mover && r.yoke && k !== 'bar'){ const off = len * .4; for (const c of r.head.children) c.position.y -= off; r.bOff = off; } else if (r.arm){ r.head.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(r.head), off = bb.isEmpty() ? 0 : bb.getCenter(new THREE.Vector3()).applyMatrix4(r.head.matrixWorld.clone().invert()).y; if (Math.abs(off) > 1e-3){ for (const c of r.head.children) c.position.y -= off; r.bOff = off; } } };          /* lyre : la tête bascule autour de son milieu (avant : autour de la lentille), la lumière part toujours de la lentille (r.bNode) */          /* source étalée : demi-longueur de la ligne de lampes, le long de la droite de l'appareil */ lens.rotation.x = Math.PI / 2; lens.position.y = -.03; optDress(lens, optKind(t, k)); r.head.add(lens); r.lensPost();
    r.light = new THREE.SpotLight('#fff', 0, 0, .3, k === 'beam' ? .15 : k === 'prof' || k === 'spot' ? .25 : k === 'fresnel' ? .75 : .5, 2);
    /* 4.90 (Benjamin, 4.12.2026, capture d'une barre LED : « ce genre d'ombre c'est un peu dommage ») : une barre ou un blinder est une source ÉTALÉE, mais le calcul la traite comme un point au milieu de la vitre.
       Sa propre lyre et son socle, à quelques centimètres, lui faisaient une grande ombre dure au sol — qu'une vraie rampe d'un mètre ne fait pas. Ce qui est plus près que sa demi-longueur ne lui fait plus d'ombre. */
    if (k === 'bar' || k === 'blinder') r.selfNear = (k === 'bar' ? .52 * Math.max(.25, +t.len || 1) : .26) + .1;
    { const sh = r.light.shadow; sh.autoUpdate = false; sh.mapSize.set(512, 512); sh.camera.near = Math.max(.15, r.selfNear || 0); sh.camera.far = 40; sh.bias = -.0008; sh.normalBias = .02; sh.radius = 2; }
    occInit();          // le morceau de shader des ombres et des masques doit être en place avant la première compilation d'un matériau éclairé
    r.bm = new THREE.ShaderMaterial({ uniforms: { color: { value: new THREE.Color() }, amount: { value: 0 }, time: BEAMT, fogT: { value: fogTex() }, soft: { value: k === 'prof' ? .08 : k === 'beam' || k === 'spot' ? .16 : k === 'fresnel' ? .75 : .5 }, lnH: { value: 0 }, fade: { value: 1 }, rdOn: { value: 0 }, rdP: { value: new THREE.Vector4() }, rdC: { value: new THREE.Vector3() }, rdU: { value: new THREE.Vector4() }, rdY: { value: new THREE.Vector2() }, shMap: { value: null }, shMat: { value: new THREE.Matrix4() }, shOn: { value: 0 }, shR: { value: new THREE.Vector4(0, 0, 1, 1) }, scl: { value: new THREE.Vector2(1, 1) }, a0: { value: .03 }, fxOn: { value: 0 }, fxO: { value: new THREE.Vector3() }, fxDir: { value: new THREE.Vector3(0, -1, 0) }, fxRt: { value: new THREE.Vector3(1, 0, 0) }, fxTan: { value: 1 }, fxB1: { value: new THREE.Vector3(1, 0, 9) }, fxB2: { value: new THREE.Vector3(1, 0, 9) }, fxB3: { value: new THREE.Vector3(1, 0, 9) }, fxB4: { value: new THREE.Vector3(1, 0, 9) }, fxG: { value: new THREE.Vector3() }, fxP: { value: new THREE.Vector3() }, fxGob: { value: goboAtlas() } }, vertexShader: beamVS, fragmentShader: beamFS,
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
    r.beam = new THREE.Mesh(beamGeo, r.bm); r.beam.userData.noAO = true; r.beam.frustumCulled = false;
    r.flare = new THREE.Sprite(new THREE.SpriteMaterial({ map: flareTex(), color: 0x000000, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); r.flare.userData.noAO = true; r.flare.visible = false; r.flare.renderOrder = 5;
    r.extra.push(r.light, r.light.target, r.beam, r.flare);
  } else if (t.cat === 'vid'){
    r.head.position.y = hung ? -.32 : .16;
    if (hung){ for (const sx of [-1, 1]) r.root.add(box(.03, .2, .03, M.steel, sx * .2, -.1, 0)); }
    r.head.add(rbox(.55, .2, .6, M.vp, 0, 0, 0, .03), box(.2, .1, .006, M.grille, -.15, 0, .301), box(.5, .012, .5, M.frame, 0, -.104, 0));
    const l = cyl(.07, .08, .12, M.body); l.rotation.x = Math.PI / 2; l.position.z = .34; const l2 = cyl(.088, .088, .03, M.steel); l2.rotation.x = Math.PI / 2; l2.position.z = .385; r.vpLensG = new THREE.Group(); l.userData.noBake = l2.userData.noBake = true; r.vpLensG.add(l, l2); r.head.add(r.vpLensG);          /* 4.72.6 : l'optique est un groupe à part, elle glisse devant le corps quand on la décale */
    r.lensMat = lensMatNew();
    const gl = new THREE.Mesh(new THREE.CircleGeometry(.06, 20), r.lensMat); gl.position.z = .401; gl.userData.noBake = true; optDress(gl, 'deep'); r.vpLensG.add(gl);
    r.light = new THREE.SpotLight('#fff', 0, 0, .3, 0, 2);
    r.light.shadow.mapSize.set(1024, 1024); r.light.shadow.camera.near = .3; r.light.shadow.camera.far = 45; r.light.shadow.bias = -.0006; r.light.shadow.focus = 1;
    r.canvas = document.createElement('canvas'); r.canvas.width = r.canvas.height = 1024;
    r.tex = new THREE.CanvasTexture(r.canvas); r.tex.colorSpace = THREE.SRGBColorSpace;
    r.frust = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(48), 3)), M.vfr); r.frust.frustumCulled = false;
    r.extra.push(r.light, r.light.target, r.frust);
  } else if (t.cat === 'son'){
    const k = t.kind;
    if (k === 'line'){
      const n = t.boxes || 6; r.head.position.y = hung ? -.12 : n * .29 + .05;
      if (hung) r.root.add(box(.5, .06, .5, M.steel, 0, -.06, 0));
      for (let i = 0; i < n; i++){
        const g = new THREE.Group(); const a = (i - (n - 1) / 2) * 3 * D2R + 0; g.position.set(0, -.14 - i * .29, -Math.pow(i / n, 2) * .35); g.rotation.x = i * 2.2 * D2R;
        g.add(rbox(.72, .27, .42, M.cab, 0, 0, 0, .015)); g.add(box(.68, .23, .012, M.grille, 0, 0, .212)); g.add(box(.012, .2, .3, M.steel, -.364, 0, -.02), box(.012, .2, .3, M.steel, .364, 0, -.02)); r.head.add(g);
      }
    } else if (k === 'labump'){ const [w, h, d] = o.size || t.box; r.head.add(box(w, h * .5, d, M.steel, 0, 0, 0)); for (const sz of [-1, 1]) r.head.add(box(w * .9, h, .04, M.steel, 0, 0, sz * (d / 2 - .02))); r.head.add(box(.05, h * 1.6, d * .9, M.steel, 0, h * .3, 0));
    } else if (k === 'labox'){ const [w, h, d] = o.size || t.box; r.head.add(rbox(w, h, d, M.cab, 0, 0, 0, .012)); r.head.add(box(w - .04, h - .03, .012, M.grille, 0, 0, d / 2 + .002)); for (const sx of [-1, 1]) r.head.add(box(.012, h * .8, d * .7, M.steel, sx * (w / 2 + .004), 0, -.02)); }
    else if (k === 'sub'){ const two = t.id === 'sub218'; r.head.position.y = .28; r.head.add(rbox(two ? 1.1 : .6, .56, .72, M.cab, 0, 0, 0, .02)); r.head.add(box(two ? 1.04 : .54, .5, .012, M.grille, 0, 0, .362)); for (const sx of [-1, 1]) r.head.add(box(.008, .1, .16, M.frame, sx * (two ? .551 : .301), .08, 0)); }
    else if (t.fam === 'line'){ const [w, h, d] = (t.dim || [700, 300, 450]).map(v => v / 1000); r.head.position.y = h / 2; r.head.add(rbox(w, h, d, M.cab, 0, 0, 0, .012), box(w - .04, h - .03, .012, M.grille, 0, 0, d / 2 + .002)); for (const sx of [-1, 1]) r.head.add(box(.012, h * .8, d * .7, M.steel, sx * (w / 2 + .004), 0, -.02)); }
    else if (k === 'wedge'){ r.head.position.y = .2; r.head.add(rbox(.55, .34, .42, M.cab, 0, 0, 0, .02)); r.head.add(box(.5, .3, .012, M.grille, 0, 0, .212)); }
    else { const big = t.id === 'pt15'; r.head.position.y = hung ? -.42 : 1.6;
      if (hung) r.root.add(box(.04, .12, .04, M.steel, 0, -.06, 0)); else { const st = cyl(.02, .02, 1.3, M.steel, 8); st.position.y = .65; r.root.add(st); for (let i = 0; i < 3; i++){ const leg = cyl(.012, .012, .7, M.steel, 6); leg.position.set(Math.cos(i * 2.09) * .25, .25, Math.sin(i * 2.09) * .25); leg.rotation.z = Math.cos(i * 2.09) * .7; leg.rotation.x = -Math.sin(i * 2.09) * .7; r.root.add(leg); } }
      { const w = big ? .46 : .4, hh = big ? .72 : .62, d = .38, sh = new THREE.Shape(); const wS = w - .03, dS = d - .03; sh.moveTo(-wS / 2, -dS / 2); sh.lineTo(wS / 2, -dS / 2); sh.lineTo(wS * .3, dS / 2); sh.lineTo(-wS * .3, dS / 2); sh.closePath();
        const cg = new THREE.ExtrudeGeometry(sh, { depth: hh - .03, bevelEnabled: true, bevelSize: .015, bevelThickness: .015, bevelSegments: 2 }); cg.rotateX(-Math.PI / 2); cg.translate(0, -hh / 2 + .015, 0); r.head.add(new THREE.Mesh(cg, M.cab), cylAt(.03, .03, .05, M.steel, -hh / 2 - .02, 12)); } r.head.add(box(big ? .42 : .36, big ? .68 : .58, .012, M.grille, 0, 0, .192)); for (const sx of [-1, 1]) r.head.add(box(.008, .12, .1, M.frame, sx * (big ? .231 : .201), .05, 0)); }
    r.cov = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(48), 3)), M.cov); r.cov.frustumCulled = false;
    r.extra.push(r.cov);
  } else {
    const k = t.kind;
    if (k === 'prim'){ const [w, d, h0] = o.size || t.size, h = Math.max(h0, .001), sp = t.shape, mat = matFor(o.mat || 'peint', o.pcol, { side: sp === 'plane' ? THREE.DoubleSide : THREE.FrontSide }); let g;          // formes de base : géométrie unité mise aux cotes, posée sur sa base
      if (sp === 'plane'){ g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2); g.scale(w, 1, d); g.translate(0, .002, 0); }
      else if (sp === 'sphere'){ g = new THREE.SphereGeometry(.5, 40, 24); g.scale(w, h, d); g.translate(0, h / 2, 0); }
      else if (sp === 'dome'){ g = new THREE.SphereGeometry(.5, 40, 14, 0, Math.PI * 2, 0, Math.PI / 2); g.scale(w, h * 2, d); }
      else if (sp === 'cyl' || sp === 'cone' || sp === 'pyr'){ g = new THREE.CylinderGeometry(sp === 'cyl' ? .5 : 0, sp === 'pyr' ? Math.SQRT1_2 : .5, 1, sp === 'pyr' ? 4 : 40); if (sp === 'pyr') g.rotateY(Math.PI / 4); g.scale(w, h, d); g.translate(0, h / 2, 0); }
      else if (sp === 'torus'){ const mn = Math.max(.02, Math.min(w, d)), tr = Math.min(h / 2, mn / 4); g = new THREE.TorusGeometry(mn / 2 - tr, tr, 18, 56); g.rotateX(Math.PI / 2); g.scale(w / mn, 1, d / mn); g.translate(0, tr, 0); }
      else if (sp === 'wedge'){ const s2 = new THREE.Shape(); s2.moveTo(-.5, 0); s2.lineTo(.5, 0); s2.lineTo(.5, 1); s2.closePath(); g = new THREE.ExtrudeGeometry(s2, { depth: 1, bevelEnabled: false }); g.translate(0, 0, -.5); g.rotateY(Math.PI / 2); g.scale(w, h, d); }
      else { g = new THREE.BoxGeometry(w, h, d); g.translate(0, h / 2, 0); }
      if (matTile(o.mat)) g = boxUV(g, matTile(o.mat));
      const m = new THREE.Mesh(g, mat), piv = new THREE.Group(); m.castShadow = m.receiveShadow = true; m.userData.noBake = true; piv.rotation.set((o.rx || 0) * D2R, 0, (o.rz || 0) * D2R); piv.add(m); r.head.add(piv); }
    else if (k === 'sprop'){ const [w, d, h] = o.size || t.size, g = window.DECOR && DECOR.ready ? DECOR.build(t.key, w, h, d, o.tint) : null; if (g){ g.traverse(m => { if (m.isMesh) m.userData.noBake = true; }); r.head.add(g); }          // jamais fusionné : un personnage est un maillage articulé, le fusionner le remet en pose neutre et perd des morceaux
    else { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: 0x6e7787, wireframe: true })); m.position.y = h / 2; r.head.add(m); window.DECOR?.load(); } }
    else if (k === 'mesh3d'){ if (window.IMPORT3D) r.head.add(IMPORT3D.mesh(t, o)); }          // modèle importé (import3d.js) ; reconstruit quand le module est prêt
    else if (k === 'screen'){ const [w, h] = o.size || t.size; const pl = new THREE.Mesh(new THREE.PlaneGeometry(w, h), M.screen); pl.position.y = h / 2; r.head.add(pl);
      r.head.add(box(w + .12, .06, .05, M.frame, 0, h + .03, -.03), box(w + .12, .06, .05, M.frame, 0, -.03, -.03), box(.06, h + .12, .05, M.frame, -w / 2 - .03, h / 2, -.03), box(.06, h + .12, .05, M.frame, w / 2 + .03, h / 2, -.03)); }
    else if (k === 'gear'){ gearModel(t, r); }
    else if (k === 'drape' && !t.skirt && RID) RID.build(r, o, t.col ? M.screen : M.drape, M.frame);          /* 4.84 : plis, ouverture, arc de cercle ; accroché, le rideau pend (rideau.js) */
    else if (k === 'drape'){ const [w, h] = o.size || t.size; const pl = new THREE.Mesh(new THREE.PlaneGeometry(w, h), t.col ? M.screen : M.drape); pl.position.y = h / 2; pl.castShadow = pl.receiveShadow = true; r.head.add(pl); if (t.skirt) pl.material = M.drape; else r.head.add(box(w, .04, .04, M.frame, 0, h + .02, 0)); }
    else if (k === 'truss'){ const L = o.len || t.len; for (const [x, y] of [[-.13, -.13], [.13, -.13], [-.13, .13], [.13, .13]]){ const c = cyl(.025, .025, L, M.steel, 8); c.rotation.z = Math.PI / 2; c.position.set(0, y - .15, x); r.head.add(c); }
      const n = Math.max(1, Math.round(L / .5)); for (let i = 0; i <= n; i++){ const x = -L / 2 + i * L / n; r.head.add(box(.02, .28, .02, M.steel, x, -.15, -.13), box(.02, .28, .02, M.steel, x, -.15, .13), box(.02, .02, .28, M.steel, x, -.02, 0), box(.02, .02, .28, M.steel, x, -.28, 0)); if (i < n) for (const z of [-.13, .13]){ const dg = box(.018, Math.hypot(L / n, .26), .018, M.steel, x + L / n / 2, -.15, z); dg.rotation.z = (i % 2 ? 1 : -1) * Math.atan2(L / n, .26); r.head.add(dg); } } }
    else if (k === 'riser' && t.shape){ const [w, d, h] = o.size || t.size, sh = new THREE.Shape();          // triangle ou quart de rond : l'angle droit est au coin jardin-lointain du module
      sh.moveTo(-w / 2, -d / 2); if (t.shape === 'tri'){ sh.lineTo(w / 2, -d / 2); sh.lineTo(-w / 2, d / 2); } else { sh.lineTo(w / 2, -d / 2); sh.absarc(-w / 2, -d / 2, w, 0, Math.PI / 2, false); } sh.closePath();
      const g = new THREE.ExtrudeGeometry(sh, { depth: .05, bevelEnabled: false }); g.rotateX(Math.PI / 2); const dk = new THREE.Mesh(g, M.deck); dk.position.y = h; dk.castShadow = dk.receiveShadow = true; r.head.add(dk);
      for (const [x, z] of t.shape === 'tri' ? [[-w / 2 + .05, -d / 2 + .05], [w / 2 - .14, -d / 2 + .05], [-w / 2 + .05, d / 2 - .14]] : [[-w / 2 + .05, -d / 2 + .05], [w / 2 - .06, -d / 2 + .05], [-w / 2 + .05, d / 2 - .06], [-w / 2 + w * .68, -d / 2 + d * .68]]) r.head.add(box(.05, h - .05, .05, M.steel, x, (h - .05) / 2, z)); }
    else if (k === 'rail'){ const L = o.len || t.len, n = Math.max(1, Math.ceil(L / 1.01)); r.head.add(box(L, .04, .04, M.steel, 0, 1.08, 0)); r.head.add(box(L, .03, .03, M.steel, 0, .55, 0)); r.head.add(box(L, .1, .015, M.steel, 0, .05, 0)); for (let i = 0; i <= n; i++) r.head.add(box(.04, 1.1, .04, M.steel, -L / 2 + .02 + (L - .04) * i / n, .55, 0)); }
    else if (k === 'stairs'){ const [w, , h] = o.size || t.size, n = Math.max(1, Math.round(h / .2)), rise = h / n, go = .28;          // le haut touche le bord de la scène (z local = 0), l'escalier descend vers z local positif
      for (let i = 1; i < n; i++){ const y = h - i * rise; r.head.add(box(w, .04, go, M.deck, 0, y - .02, (i - .5) * go)); r.head.add(box(w, y - .04, .02, M.steel, 0, (y - .04) / 2, i * go - .01)); }
      for (const sx of [-1, 1]) r.head.add(box(.03, h, .03, M.steel, sx * (w / 2 - .015), h / 2, .015)); if (n < 2) r.head.add(box(w, .02, .1, M.deck, 0, .01, .05)); }
    else if (k === 'riser' || k === 'desk'){ const [w, d, h] = o.size || t.size; r.head.add(box(w, .05, d, M.deck, 0, h - .025, 0)); for (const sx of [-1, 1]) for (const sz of [-1, 1]) r.head.add(box(.05, h - .05, .05, M.steel, sx * (w / 2 - .05), (h - .05) / 2, sz * (d / 2 - .05))); if (k === 'desk'){ const cm = A.consoleModel('son', Math.min(1.1, w - .5)); cm.position.set(-.2, h, 0); r.head.add(cm); r.head.add(rbox(.34, .015, .24, M.steel, w / 2 - .3, h + .008, 0, .006)); const ls = box(.33, .21, .008, M.glass, w / 2 - .3, h + .12, -.125); ls.rotation.x = -.2; r.head.add(ls); } }
    else if (k === 'ledwall') LEDW.build(r, o);
    else if (k === 'circtruss') CERC.build(r, o);
    else if (['mic', 'drums', 'amp', 'keys', 'piano', 'gstand', 'pupitre'].includes(k)) r.head.add(instrument(o, t));
    else if (k === 'person'){ const hd = new THREE.Mesh(new THREE.SphereGeometry(.105, 18, 14), M.person); hd.position.y = 1.645; hd.scale.set(.92, 1.1, 1); const to = caps(.15, .36, M.person, 0, 1.2, 0); to.scale.set(1.15, 1, .72); const hp = caps(.14, .1, M.person, 0, .9, 0); hp.scale.set(1.1, 1, .75);
      r.head.add(human(o, t)); if (0) r.head.add(hd, to, hp, cylAt(.045, .055, .09, M.person, 1.5, 12));  }
  }
  bake(r.head); if (r.bOff){ r.bNode = new THREE.Object3D(); r.bNode.position.y = -r.bOff; r.head.add(r.bNode); } if (r.yoke){ bake(r.yoke, r.head); bake(r.baseG); r.root.remove(r.yoke, r.baseG); bake(r.root); r.root.add(r.baseG, r.yoke); } else if (r.arm){ bake(r.arm); r.root.remove(r.arm); bake(r.root, r.head); r.root.add(r.arm); } else bake(r.root, r.head);
  if (t.raw && t.gdtf) fxMedia(t);
  if (t.raw && t.gdtf && t.g3d !== false) gdtfSwap(o, t, r, hung);
  if (t.dim && !(t.gatt && t.raw && t.g3d !== false) && t.kind !== 'gear' && t.kind !== 'mic' && t.kind !== 'ledwall' && t.kind !== 'riser' && t.fam !== 'line') (t.mover && r.yoke ? fitMover(r, t.dim, hung) : fitDim(t.mover ? r.root : r.head, t.dim));          // le modèle générique est mis aux dimensions réelles de la référence
  r.root.traverse(m => { if (m.isMesh){ m.castShadow = m.receiveShadow = !m.userData.noShadow; m.userData.oid = o.id; if (m.castShadow && !m.material?.transparent) m.layers.enable(1); } });          // calque 1 : ce qui arrête un faisceau (voir occFlush)
  scene.add(r.root); r.extra.forEach(e => scene.add(e));
  r.boxh = new THREE.BoxHelper(r.root, '#2affd0'); r.boxh.material = M.sel; r.boxh.visible = false; r.boxh.renderOrder = 8; scene.add(r.boxh);
  if (t.len && t.kind === 'bar'){ r.root.scale.set(t.len, .32, .32); }          /* barre fine de longueur donnée (LED by garageCube) : le modèle de la barre d'un mètre, étiré et aminci */
  RT.set(o.id, r); r.dirty = true;
  return r;
}
function unbuild(id){
  if (id && typeof id === 'object') id = id.id;          /* 4.79.1 : appelé avec l'objet au lieu de son identifiant, unbuild ne retirait rien et l'ancien rendu restait dans la salle, en double (la source invisible des barres LED restait visible, même supprimée) */
  const r = RT.get(id); if (!r) return; if (r.led) LEDW.dispose(id); occFree(r); fxFree(r); vpFree(r);
  scene.remove(r.root, r.boxh, ...r.extra);
  r.root.traverse(m => { if (m.isMesh) m.geometry.dispose(); });
  r.tex?.dispose(); r.light?.dispose?.(); r.bm?.dispose(); r.boxh.geometry.dispose();
  RT.delete(id);
}
function rebuild(o){ unbuild(o.id); build(o); }

// ============================================================ photométrie / acoustique
const coneSr = deg => 2 * Math.PI * (1 - Math.cos(deg * D2R / 2));
const candela = (lm, deg) => lm / coneSr(Math.max(1, deg));
const dispI = cd => 6 * Math.pow(Math.max(1, cd), .45);     // intensité d'affichage (compression perceptive)
const rc = new THREE.Raycaster();
/* 4.88 — un rideau arrête la lumière même de tout près (Benjamin, 4.12.2026 : « les pendrillons sont censés bloquer la lumière »). Les ombres et le rayon d'axe ignorent les 30 à 35 premiers
   centimètres devant la lentille (pour que l'appareil ne se fasse pas d'ombre) : un projecteur accroché au pont qui porte le rideau le traversait donc entièrement. Deux contrôles, sur les seuls rideaux :
   1. la tête elle-même traverse le tissu (de l'accroche à la lentille) → la lumière ne sort pas ;  2. l'axe du faisceau touche le tissu dans cette zone proche → il s'arrête là.
   Rend la distance d'arrêt depuis la lentille (0 dans le premier cas), ou null. */
let RIDL = null, RIDLF = -1; const _rcR = new THREE.Raycaster(), _rvR = new THREE.Vector3(), _rsR = new THREE.Vector3();
const isRid = m => { const o = m && byId(m.userData.oid), t = o && typeOf(o); return !!(t && t.kind === 'drape' && !t.skirt); };
function ridMeshes(){ if (RIDLF !== UI.t){ RIDLF = UI.t; RIDL = []; for (const r of RT.values()) if (r.t.kind === 'drape' && !r.t.skirt && r.root.visible && !r.o.hidden) r.head.traverse(m => { if (m.isMesh && m.visible) RIDL.push(m); }); } return RIDL; }
const _rmR = new THREE.Matrix4(), _rnR = new THREE.Vector3(), _ruR = new THREE.Vector3(), _rcC = new THREE.Vector3();
/* Le rideau droit et fermé que l'axe du faisceau touche (dans sa portée) : son plan et son rectangle, pour le shader de fumée. null : aucun, ou rideau en arc, ou ouvert sur sa patience. */
function ridRect(r, v, d, far, ang){ const L = ridMeshes(); if (!L.length) return null; _rcR.set(v, d); _rcR.near = 0; _rcR.far = far; let h = _rcR.intersectObjects(L, false);
  if (!h.length && ang > .01){ _ruR.set(Math.abs(d.y) > .9 ? 1 : 0, Math.abs(d.y) > .9 ? 0 : 1, 0).cross(d).normalize(); _rnR.crossVectors(d, _ruR); const t = Math.tan(Math.min(ang, 1.2));          /* l'axe passe à côté du rideau mais le bord du cône le touche : quatre rayons sur le bord */
    for (let i = 0; i < 4 && !h.length; i++){ _rsR.copy(d).addScaledVector(i < 2 ? _ruR : _rnR, i % 2 ? t : -t).normalize(); _rcR.set(v, _rsR); h = _rcR.intersectObjects(L, false); } }
  if (!h.length) return null;
  const o = byId(h[0].object.userData.oid), q = o && RT.get(o.id); if (!q || !RID || RID.isArc(o) || ((o.dr || {}).pat && (o.dr.op || 0) > 0)) return null; const [w, hh] = o.size || q.t.size, off = (q.rid && q.rid.off) || 0;
  q.head.updateMatrixWorld(); _rmR.copy(q.head.matrixWorld); _ruR.setFromMatrixColumn(_rmR, 0).normalize(); _rnR.setFromMatrixColumn(_rmR, 2).normalize(); _rcC.setFromMatrixPosition(_rmR).addScaledVector(_rnR, off); const yT = _rcC.y + (o.hang ? 0 : hh), yB = yT - hh;
  return { P: [_rnR.x, _rnR.y, _rnR.z, -_rnR.dot(_rcC)], C: [_rcC.x, _rcC.y, _rcC.z], U: [_ruR.x, _ruR.y, _ruR.z, w / 2 + .02], Y: [yB - .05, yT + .1] }; }
function ridBlock(r, v, d, near){ const L = ridMeshes(); if (!L.length) return null;
  r.root.getWorldPosition(_rvR); _rsR.copy(v).sub(_rvR); const sl = _rsR.length(); if (sl > .05){ _rcR.set(_rvR, _rsR.divideScalar(sl)); _rcR.near = 0; _rcR.far = sl; if (_rcR.intersectObjects(L, false).length) return 0; }
  _rcR.set(v, d); _rcR.near = 0; _rcR.far = near + .03; const h = _rcR.intersectObjects(L, false); return h.length ? h[0].distance : null; }
function hitAlong(origin, dir, far = 60, near = .3){
  rc.set(origin, dir); rc.far = far; rc.near = near;
  const list = A.pickMeshes.filter(m => m.visible && !m.userData.ghost && m.userData.gid !== 'gril' && m.userData.gid !== 'perches' && m.userData.gid !== 'ponts');          /* 4.89 : le sol invisible d'un espace vide n'arrête pas la lumière (il sert seulement à poser les objets) */
  for (const r of RT.values()) if (r.t.cat === 'str' && !String(r.o?.id || '').startsWith('__th')) r.root.traverse(m => { if (m.isMesh && m.visible) list.push(m); });
  const h = rc.intersectObjects(list, false); return h.length ? h[0] : null;
}
function splAt(P, list){
  let e = 0;
  for (const { o, t, src, d } of list){
    _v.copy(P).sub(src); const r = Math.max(1, _v.length()); _v.normalize();
    let loss = 0;
    if (t.kind !== 'sub'){
      const ax = d, right = _v2.crossVectors(ax, UP).normalize(); const up2 = new THREE.Vector3().crossVectors(right, ax);
      const f = _v.dot(ax), h = Math.atan2(_v.dot(right), f) * R2D, v = Math.atan2(_v.dot(up2), Math.hypot(f, _v.dot(right))) * R2D;
      loss = Math.min(24, 6 * (Math.pow(h / (t.hd / 2), 2) + Math.pow(v / (t.vd / 2), 2)));
    }
    e += Math.pow(10, (t.spl + (o.gain || 0) - 20 * Math.log10(r) - loss) / 10);
  }
  return e > 0 ? 10 * Math.log10(e) : 0;
}
const speakers = noSub => S.objs.filter(o => typeOf(o).cat === 'son' && typeOf(o).kind !== 'labump' && o.on !== false && !(noSub && typeOf(o).kind === 'sub')).map(o => { const r = RT.get(o.id); return { o, t: typeOf(o), src: r.head.getWorldPosition(new THREE.Vector3()), d: dirOf(o.pan, o.tilt, new THREE.Vector3()) }; });
let splMesh = null, splTimer = 0;
function splMap(){
  if (splMesh){ scene.remove(splMesh); splMesh.geometry.dispose(); splMesh = null; }
  if (!UI.spl) return;
  const list = speakers(true); if (!list.length) return;
  const st = .6, pos = [], col = [], P = new THREE.Vector3(), cells = [];
  const B = A.venueBounds(), prm = A.venue.type === 'param', xa = prm ? -B.hw + .1 : -8.4, xb = prm ? B.hw - .1 : 8.4, zb = prm ? B.z1 - .1 : 21.6, y0 = prm ? B.h - .3 : 5.8;
  for (let x = xa; x < xb; x += st) for (let z = .3; z < zb; z += st){
    const f = A.floorAt(x + st / 2, y0, z + st / 2, 0); if (f === null) continue;
    P.set(x + st / 2, f + 1.2, z + st / 2); cells.push([x, f + .12, z, splAt(P, list)]);
  }
  if (!cells.length) return;
  const vs = cells.map(c => c[3]).sort((a, b) => a - b), hi = Math.ceil(vs[vs.length - 1]), lo = hi - 18; UI.splRange = [lo, hi, vs[Math.floor(vs.length / 2)]];
  const stops = ['#2b3bd1', '#19b6c9', '#3fc24a', '#f0d234', '#e2574c'];
  for (const [x, y, z, v] of cells){
    const k = clamp((v - lo) / (hi - lo), 0, 1), i = Math.min(3, Math.floor(k * 4)), c = _c.set(stops[i]).lerp(_c2.set(stops[i + 1]), k * 4 - i);
    pos.push(x, y, z, x + st, y, z, x + st, y, z + st, x, y, z, x + st, y, z + st, x, y, z + st);
    for (let q = 0; q < 6; q++) col.push(c.r, c.g, c.b);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  splMesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: .62, side: THREE.DoubleSide, depthWrite: false, toneMapped: false }));
  splMesh.userData.noAO = true; splMesh.renderOrder = 5; scene.add(splMesh);
}

// ============================================================ contenu vidéo
// L'image est d'abord tracée telle quelle dans r.src (au format de la matrice), puis posée dans la carte du faisceau (r.canvas) :
// décalée si l'optique est décalée, déformée si les 4 coins ont été réglés. Hors de l'image, le projecteur n'éclaire pas.
function quadMap(p){ const [x0, y0] = p[0], [x1, y1] = p[1], [x2, y2] = p[2], [x3, y3] = p[3], dx1 = x1 - x2, dx2 = x3 - x2, sx = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, sy = y0 - y1 + y2 - y3, den = dx1 * dy2 - dx2 * dy1 || 1e-9, g = (sx * dy2 - dx2 * sy) / den, h = (dx1 * sy - sx * dy1) / den, a = x1 - x0 + g * x1, b = x3 - x0 + h * x3, d = y1 - y0 + g * y1, e = y3 - y0 + h * y3; return (u, v) => { const w = g * u + h * v + 1; return [(a * u + b * v + x0) / w, (d * u + e * v + y0) / w]; }; }
function triDraw(g, img, s0, s1, s2, d0, d1, d2){ const u1x = s1[0] - s0[0], u1y = s1[1] - s0[1], u2x = s2[0] - s0[0], u2y = s2[1] - s0[1], det = u1x * u2y - u2x * u1y; if (Math.abs(det) < 1e-9) return;
  const v1x = d1[0] - d0[0], v1y = d1[1] - d0[1], v2x = d2[0] - d0[0], v2y = d2[1] - d0[1], a = (v1x * u2y - v2x * u1y) / det, c = (v2x * u1x - v1x * u2x) / det, b = (v1y * u2y - v2y * u1y) / det, d = (v2y * u1x - v1y * u2x) / det;
  const cx = (d0[0] + d1[0] + d2[0]) / 3, cy = (d0[1] + d1[1] + d2[1]) / 3, ex = q => { const x = q[0] - cx, y = q[1] - cy, l = Math.hypot(x, y) || 1; return [q[0] + x / l * .8, q[1] + y / l * .8]; }, e0 = ex(d0), e1 = ex(d1), e2 = ex(d2);
  g.save(); g.beginPath(); g.moveTo(e0[0], e0[1]); g.lineTo(e1[0], e1[1]); g.lineTo(e2[0], e2[1]); g.closePath(); g.clip(); g.setTransform(a, b, c, d, d0[0] - a * s0[0] - c * s0[1], d0[1] - b * s0[0] - d * s0[1]); g.drawImage(img, 0, 0); g.restore(); }
function drawContent(r){
  const o = r.o, t = r.t, ar = t.res[0] / t.res[1], op = r.geom?.op || vpOptics(o, t);
  if (!r.src){ r.src = document.createElement('canvas'); r.src.width = 1024; } const sh = Math.round(1024 / ar); if (r.src.height !== sh) r.src.height = sh;
  const md = MEDIA.get(o.id), kind = o.content || 'mire';
  { const g = r.src.getContext('2d'), w = 1024, h = sh; g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
    if ((kind === 'image' || kind === 'video' || kind === 'cam' || kind === 'ecran' || kind === 'ndi') && md?.el){ try { const el = md.el, sw = el.videoWidth || el.naturalWidth || el.width || 0, shh = el.videoHeight || el.naturalHeight || el.height || 0; if (md.live && sw && shh){ const k = Math.min(w / sw, h / shh), dw = sw * k, dh = shh * k; g.drawImage(el, (w - dw) / 2, (h - dh) / 2, dw, dh); } else g.drawImage(el, 0, 0, w, h); } catch (_){} }          // une source en direct garde son format (bandes noires), comme sur un vrai projecteur
    else if (kind === 'cam' || kind === 'ecran' || kind === 'ndi'){ g.fillStyle = '#0a1a3a'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = `600 ${Math.round(h * .09)}px Inter, sans-serif`; g.fillText('Pas de signal', w / 2, h * .48); g.font = `${Math.round(h * .045)}px Inter, sans-serif`; g.fillText('choisis la source dans la fiche du projecteur', w / 2, h * .58); }
    else if (kind === 'blanc'){ g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); }
    else if (kind === 'degrade'){ const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#ff2bd6'); gr.addColorStop(.5, '#2a4dff'); gr.addColorStop(1, '#00ffc8'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }
    else {
      g.fillStyle = '#1b1b1b'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = 2;
      const n = 16; for (let i = 0; i <= n; i++){ g.beginPath(); g.moveTo(i * w / n, 0); g.lineTo(i * w / n, h); g.stroke(); }
      const m = Math.round(n / ar); for (let i = 0; i <= m; i++){ g.beginPath(); g.moveTo(0, i * h / m); g.lineTo(w, i * h / m); g.stroke(); }
      const bars = ['#fff', '#ff0', '#0ff', '#0f0', '#f0f', '#f00', '#00f', '#000']; bars.forEach((b, i) => { g.fillStyle = b; g.fillRect(w * .2 + i * w * .6 / 8, h * .62, w * .6 / 8 + 1, h * .16); });
      g.beginPath(); g.arc(w / 2, h / 2, h * .42, 0, 6.3); g.lineWidth = 4; g.stroke(); g.strokeRect(3, 3, w - 6, h - 6);
      g.fillStyle = '#fff'; g.font = `600 ${Math.round(h * .1)}px Inter, sans-serif`; g.textAlign = 'center'; g.fillText(`${t.res[0]} × ${t.res[1]}`, w / 2, h * .36);
      g.font = `${Math.round(h * .06)}px Inter, sans-serif`; g.fillText(o.name || t.name, w / 2, h * .48);
    }
    // part du contenu montrée par ce projecteur (raccord : chacun montre sa moitié, plus le recouvrement) : crop = [u0, v0, u1, v1], v vers le haut
    const cr = Array.isArray(o.crop) && o.crop.length === 4 ? o.crop : null; if (cr){ const tmp = r.tmp || (r.tmp = document.createElement('canvas')); tmp.width = w; tmp.height = h; tmp.getContext('2d').drawImage(r.src, 0, 0); g.drawImage(tmp, cr[0] * w, (1 - cr[3]) * h, (cr[2] - cr[0]) * w, (cr[3] - cr[1]) * h, 0, 0, w, h); }
    // fondu de bord : la lumière monte de 0 à 100 % sur la largeur du recouvrement (bll, blr, blt, blb en % de l'image). Deux fondus qui se
    // croisent font 100 % partout : la rampe est écrite en lumière réelle, d'où la correction de gamma de la carte (sRGB).
    const band = (x0, y0, x1, y1, rx, ry, rw, rh) => { const gr = g.createLinearGradient(x0, y0, x1, y1); for (let i = 0; i <= 16; i++){ const k = i / 16; gr.addColorStop(k, `rgba(0,0,0,${(1 - Math.pow(k, 1 / 2.2)).toFixed(4)})`); } g.fillStyle = gr; g.fillRect(rx, ry, rw, rh); }, pc = v => Math.max(0, Math.min(90, +v || 0)) / 100;
    const L = pc(o.bll), R = pc(o.blr), T = pc(o.blt), B = pc(o.blb); if (L) band(0, 0, w * L, 0, 0, 0, w * L, h); if (R) band(w, 0, w - w * R, 0, w - w * R, 0, w * R, h); if (T) band(0, 0, 0, h * T, 0, 0, w, h * T); if (B) band(0, h, 0, h - h * B, 0, h - h * B, w, h * B); }
  // la carte du faisceau : plus fine quand l'optique est très décalée (l'image n'occupe alors qu'un coin du cône)
  const want = op.T / Math.hypot(op.a, op.b) > 1.25 && kind !== 'video' ? 2048 : 1024;
  if (r.canvas.width !== want){ r.canvas = document.createElement('canvas'); r.canvas.width = r.canvas.height = want; r.tex.dispose(); r.tex = new THREE.CanvasTexture(r.canvas); r.tex.colorSpace = THREE.SRGBColorSpace; }
  const c = r.canvas, g = c.getContext('2d'), Sz = c.width, px = ([tx, ty]) => [Sz / 2 * (1 + tx / op.T), Sz / 2 * (1 - ty / op.T)];
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#000'; g.fillRect(0, 0, Sz, Sz);
  if (o.map && window.VIDEO && r.geom && VIDEO.mapDraw(r, g, px, op, sh)){ r.tex.needsUpdate = true; return; }          // mapping sur un volume (video.js)
  const q = op.quad.map(px), TL = q[3], TR = q[2], BR = q[1], BL = q[0];
  if (!op.warp && !o.portrait) g.drawImage(r.src, TL[0], TL[1], BR[0] - TL[0], BR[1] - TL[1]);
  else { const f = quadMap([TL, TR, BR, BL]), N = 16, w = 1024, h = sh; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++){ const u0 = i / N, u1 = (i + 1) / N, v0 = j / N, v1 = (j + 1) / N, a = f(u0, v0), b = f(u1, v0), cc = f(u1, v1), d = f(u0, v1), sa = [u0 * w, v0 * h], sb = [u1 * w, v0 * h], sc = [u1 * w, v1 * h], sd = [u0 * w, v1 * h]; triDraw(g, r.src, sa, sb, sc, a, b, cc); triDraw(g, r.src, sa, sc, sd, a, cc, d); } }
  r.tex.needsUpdate = true;
}

// ============================================================ mise à jour par image
// Optique d'un vidéoprojecteur, dans le plan à 1 m de l'objectif (x vers la droite du projecteur, y vers le haut) :
// rapport de projection, décalage d'optique (lsh / lsv, en % de la largeur / hauteur d'image), 4 coins (warp, en fractions de la matrice).
const VPC = [[0, 0], [1, 0], [1, 1], [0, 1]];
// l'optique montée (appareils du catalogue qui ont leur liste d'optiques), son rapport de projection et sa plage de décalage.
// vpShift rend { v: [bas, haut], h: [gauche, droite] } en % de l'image entière, ou null si la plage n'est pas connue (rien n'est alors limité).
// o.lens = '__c' : optique saisie à la main (rapport mini o.lcA, maxi o.lcB lus par l'utilisateur sur la fiche de son optique) — possible sur tout appareil.
const vpLens = (o, t) => { if (o.lens === '__c' && +o.lcA > 0){ const a = +o.lcA, b = +o.lcB > 0 ? +o.lcB : a; return { id: '__c', name: 'optique saisie', throw: [Math.min(a, b), Math.max(a, b)], shift: null, custom: true }; } return t.lenses ? t.lenses.find(l => l.id === o.lens) || t.lenses.find(l => l.id === t.lens) || t.lenses[0] : null; }, vpThrow = (o, t) => vpLens(o, t)?.throw || t.throw;
/* 4.72.6 — décalage réaliste (demande de Benjamin, 29.11). Plus aucun appareil sans limite : quand la plage n'est pas relevée chez le fabricant, une plage TYPE est appliquée et annoncée comme telle.
   Les deux axes ne sont pas indépendants : plus l'optique est décalée dans un sens, moins il reste de marge dans l'autre (l'image doit rester dans le cercle image de l'optique). Les notices
   dessinent cette zone ; faute de l'avoir relevée appareil par appareil, on applique la forme prudente que publient les fabricants qui la chiffrent (Sony : VS = VSmax − k × HS) : un LOSANGE,
   |h| / Hmax + |v| / Vmax ≤ 1, autour de la position de repos. zone: 'rect' sur une plage = les deux axes sont indépendants (à n'écrire que si la notice le dit). */
const SHTYP = { v: [-50, 50], h: [-20, 20], typ: true }, SHUST = { v: [0, 0], h: [0, 0], typ: true, none: true };
function vpShift(o, t){ const l = vpLens(o, t); let s = l ? (l.shift === undefined ? t.shift : l.shift) : t.shift; if (s === null || s === undefined) s = t.ust ? SHUST : SHTYP; if (s === 0) return { v: [0, 0], h: [0, 0], none: true };
  if (!l && !s.typ) s = { ...s }; return o.hang ? { ...s, v: [-s.v[1], -s.v[0]], hung: true } : s; }          // suspendu, le projecteur est tête en bas : la plage verticale se retourne
/* ramène un décalage demandé dans la zone permise. moved = 'h' ou 'v' : l'axe que l'utilisateur est en train de bouger s'arrête (comme le moteur du vrai projecteur), l'autre ne bouge pas ;
   sans moved, le point est ramené vers la position de repos. Rend [h, v, coupé]. */
function shiftFit(SH, h, v, moved){ if (!SH) return [h, v, false]; const c0 = r => clamp(0, r[0], r[1]), ch = c0(SH.h), cv = c0(SH.v); let H = clamp(h, SH.h[0], SH.h[1]), V = clamp(v, SH.v[0], SH.v[1]);
  if (SH.zone !== 'rect'){ const Eh = (H >= ch ? SH.h[1] : SH.h[0]) - ch, Ev = (V >= cv ? SH.v[1] : SH.v[0]) - cv, dh = H - ch, dv = V - cv, qh = Math.abs(Eh) > 1e-6 ? Math.abs(dh / Eh) : (Math.abs(dh) > 1e-6 ? 9 : 0), qv = Math.abs(Ev) > 1e-6 ? Math.abs(dv / Ev) : (Math.abs(dv) > 1e-6 ? 9 : 0);
    if (qh + qv > 1 + 1e-9){ if (moved === 'h') H = ch + dh * Math.max(0, 1 - qv) / (qh || 1); else if (moved === 'v') V = cv + dv * Math.max(0, 1 - qh) / (qv || 1); else { const k = 1 / (qh + qv); H = ch + dh * k; V = cv + dv * k; } } }
  H = Math.round(H * 10) / 10; V = Math.round(V * 10) / 10; return [H, V, Math.abs(H - h) > .05 || Math.abs(V - v) > .05]; }
/* les sommets de la zone permise, en % (pour le schéma de l'Inspecteur et le plan) */
function shiftZone(SH){ const c0 = r => clamp(0, r[0], r[1]), ch = c0(SH.h), cv = c0(SH.v); return SH.zone === 'rect' ? [[SH.h[0], SH.v[0]], [SH.h[1], SH.v[0]], [SH.h[1], SH.v[1]], [SH.h[0], SH.v[1]]] : [[SH.h[0], cv], [ch, SH.v[1]], [SH.h[1], cv], [ch, SH.v[0]]]; }          // suspendu, le projecteur est tête en bas : la plage verticale se retourne          // bas-gauche, bas-droite, haut-droite, haut-gauche
function vpOptics(o, t){
  const TR = vpThrow(o, t), SH = vpShift(o, t), th = clamp(o.throw ?? TR[0], TR[0], TR[1]), a = .5 / th, b = a * t.res[1] / t.res[0], [lsh, lsv] = shiftFit(SH, o.lsh || 0, o.lsv || 0), cx = lsh / 100 * 2 * a, cy = lsv / 100 * 2 * b;
  const P = !!o.portrait, at = P ? ([u, v]) => [-cy - (v - .5) * 2 * b, cx + (u - .5) * 2 * a] : ([u, v]) => [cx + (u - .5) * 2 * a, cy + (v - .5) * 2 * b], warp =          /* portrait : l'appareil est couché sur le côté, la matrice (et le décalage d'optique avec elle) tourne d'un quart de tour */
  Array.isArray(o.warp) && o.warp.length === 4 && o.warp.some((c, i) => Math.abs(c[0] - VPC[i][0]) > 1e-4 || Math.abs(c[1] - VPC[i][1]) > 1e-4);
  const pan = VPC.map(at), quad = warp ? o.warp.map(c => at([clamp(c[0], 0, 1), clamp(c[1], 0, 1)])) : pan;
  let used = 1; if (warp){ const w = o.warp; used = 0; for (let i = 0; i < 4; i++){ const p = w[i], q = w[(i + 1) % 4]; used += p[0] * q[1] - q[0] * p[1]; } used = Math.abs(used) / 2; }
  return { th, a, b, cx, cy, lsh, lsv, pan, quad, warp, used, T: Math.max(...pan.map(p => Math.hypot(p[0], p[1]))) };
}
function vpGeom(o, t, r){
  const src = r.head.getWorldPosition(new THREE.Vector3()), d = dirOf(o.pan, o.tilt, new THREE.Vector3()), op = vpOptics(o, t);
  const rt = new THREE.Vector3().crossVectors(d, UP); if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize(); const up = new THREE.Vector3().crossVectors(rt, d);
  const dir = ([tx, ty]) => d.clone().addScaledVector(rt, tx).addScaledVector(up, ty), ch = hitAlong(src, dir([op.cx, op.cy]).normalize());
  const D = ch ? ch.point.clone().sub(src).dot(d) : 10;          // distance mesurée dans l'axe de l'objectif, jusqu'à la surface au centre de l'image
  const cast = p => { const v = dir(p), h = hitAlong(src, v.clone().normalize()); return h ? h.point.clone() : src.clone().addScaledVector(v, D); };
  const cn = op.quad.map(cast), ctr = ch ? ch.point.clone() : src.clone().addScaledVector(dir([op.cx, op.cy]), D);
  // la surface visée : le plan de ce que touche le centre de l'image. L'image y est mesurée (taille, trapèze, lux) ; cn garde les points
  // réellement éclairés, qui s'en écartent quand l'image déborde de la surface (un coin part sur le mur du fond, par exemple).
  const n = ch && ch.face ? ch.face.normal.clone().transformDirection(ch.object.matrixWorld) : d.clone().negate(); if (n.dot(d) > 0) n.negate();
  const k0 = ctr.clone().sub(src).dot(n), onPl = p => { const v = dir(p), den = v.dot(n), tt = Math.abs(den) > 1e-5 ? k0 / den : -1; return src.clone().addScaledVector(v, tt > 0 ? tt : D); }, pl = op.quad.map(onPl);
  const wB = pl[0].distanceTo(pl[1]), wT = pl[3].distanceTo(pl[2]), hL = pl[0].distanceTo(pl[3]), hR = pl[1].distanceTo(pl[2]), W = (wB + wT) / 2, H = (hL + hR) / 2;
  const tri = (p, q, s) => new THREE.Vector3().crossVectors(q.clone().sub(p), s.clone().sub(p)).length() / 2, area = Math.max(1e-6, tri(pl[0], pl[1], pl[2]) + tri(pl[0], pl[2], pl[3]));
  /* taille du pixel sur la surface : largeur d'image ÷ nombre de pixels de la matrice réellement utilisés sur cette largeur (calé sur 4 coins, l'image n'occupe qu'une partie de la matrice) */
  const wq = op.warp ? o.warp : VPC, eLen = (i, j) => Math.hypot((wq[j][0] - wq[i][0]) * t.res[0], (wq[j][1] - wq[i][1]) * t.res[1]), pxSpan = Math.max(1, (eLen(0, 1) + eLen(3, 2)) / 2);
  return { src, d, rt, up, op, D, W, H, th: op.th, cn, pl, n, ctr, wB, wT, hL, hR, area, hit: ch, spill: Math.max(...cn.map((p, i) => p.distanceTo(pl[i]))) > .05, kx: Math.max(wB, wT) / Math.max(1e-6, Math.min(wB, wT)) - 1, ky: Math.max(hL, hR) / Math.max(1e-6, Math.min(hL, hR)) - 1,
    lux: t.lumens * (o.bright ?? 1) * op.used / area, px: W / pxSpan * 1000 };
}
const FA = {}, FB = {}, FC = {};
function fxOut(fx, p, sp, ph, o){ o.dp = 0; o.dt = 0; o.dm = 1; o.h = -1;
  if (fx === 'balayage') o.dp = Math.sin(p * 2.2 + ph * 2.4) * 38;
  else if (fx === 'cercle'){ o.dp = Math.cos(p * 2.4 + ph * 6.28) * 25; o.dt = Math.sin(p * 2.4 + ph * 6.28) * 18; }
  else if (fx === 'vague') o.dm = .15 + .85 * Math.pow(.5 + .5 * Math.sin(p * 4 - ph * 5), 2);
  else if (fx === 'huit'){ o.dp = Math.sin(p * 2.4 + ph * 3.14) * 30; o.dt = Math.sin(p * 4.8 + ph * 6.28) * 12; }
  else if (fx === 'chenillard'){ const w = (((p * 1.2 - ph * .86) % 1) + 1) % 1; o.dm = w < .16 ? 1 : w < .26 ? 1 - (w - .16) * 9 : .06; }
  else if (fx === 'pulse') o.dm = .25 + .75 * Math.pow(.5 + .5 * Math.sin(p * 5), 1.5);
  else if (fx === 'scintille'){ const k = Math.floor(p * 9), a = Math.sin((k + ph * 37.7) * 127.1) * 43758.5453, b = Math.sin((k + 1 + ph * 37.7) * 127.1) * 43758.5453, f = p * 9 - k; o.dm = .2 + .8 * ((a - Math.floor(a)) * (1 - f) + (b - Math.floor(b)) * f); }
  else if (fx === 'arc') o.h = (((p * .25 + ph * .5) % 1) + 1) % 1;
  else if (fx === 'strobe') o.dm = (sp % 1) < .18 ? 1 : 0; }
const AUD = { on: false, mod: () => null };              // rempli par audio.js : réaction des groupes à la musique
let LEDW = null, CERC = null, RID = null;
const HIL = new Set(), FLS = new Set();                 // remplis par le pupitre : Highlight et Flash
const DMXIN = { on: false, read: () => null };          // rempli par dmx.js : valeurs reçues des consoles
const PHZ = { run: null, tick: null };          // rempli par phaser.js (4.102) : les effets par paramètre, façon phasers de grandMA3
// ---- ombres réelles : les projecteurs allumés les plus puissants portent une ombre (limite du nombre de cartes d'ombre que la carte graphique accepte à la fois)
let liveSeen = false, SHK = 6, shT = -1;          // nombre de vraies ombres : fixé d'après la carte graphique dans shadowPick
// ---------------------------------------------------------------- matières de base : chacune réagit à la lumière selon sa nature (mat, satiné, brillant, métal, velours, verre)
// r : rugosité (1 = mat, 0 = miroir) · m : métal · cc : vernis · sheen : duvet du velours · op : opacité · env : reflète la salle · tex/tile : motif et sa taille réelle en mètres
const MATS = [['peint', 'Peinture mate', { col: '#8a93a6', r: .88 }], ['satin', 'Peinture satinée', { col: '#8a93a6', r: .45 }], ['laque', 'Laqué brillant', { col: '#16161a', r: .1, cc: 1, env: 1 }],
  ['noir-mat', 'Noir mat (scène)', { col: '#0d0d0e', r: .96 }], ['tapis-n', 'Tapis de danse noir', { col: '#0e0e10', r: .36, env: 1 }], ['tapis-b', 'Tapis de danse blanc', { col: '#e6e6e2', r: .42 }],
  ['bois', 'Plancher bois clair', { col: '#ffffff', r: .6, tex: 'pin', tile: 1.92, n: .9 }], ['chene', 'Parquet chêne', { col: '#ffffff', r: .5, tex: 'chene', tile: 1.44, n: .6 }], ['plancher-n', 'Plancher de scène noir', { col: '#ffffff', r: .58, tex: 'noir', tile: 1.92, n: 1 }],
  ['bois-brut', 'Bois brut (planches)', { col: '#ffffff', r: .85, tex: 'brut', tile: 2.4, n: 1.4 }], ['cp', 'Contreplaqué', { col: '#ffffff', r: .72, tex: 'ply', tile: 2.5, n: .35 }], ['osb', 'Panneau OSB', { col: '#ffffff', r: .8, tex: 'osb', tile: 1.25, n: .5 }],
  ['brique', 'Brique', { col: '#ffffff', r: .9, tex: 'brick', tile: 1.76, n: 1.6 }], ['carrelage', 'Carrelage', { col: '#ffffff', r: .3, tex: 'tile', tile: 1.2, n: .8, env: 1 }], ['beton', 'Béton', { col: '#ffffff', r: .88, tex: 'beton', tile: 3, n: .5 }],
  ['moquette', 'Moquette', { col: '#5b5f68', r: 1, tex: 'noise', tile: .4, n: .5 }], ['velours', 'Velours noir', { col: '#09090b', r: 1, sheen: 1 }], ['tissu', 'Toile, coton blanc', { col: '#eeeae0', r: .96, tex: 'weave', tile: .16, n: .5 }],
  ['metal', 'Métal brossé', { col: '#b9bcc2', r: .34, m: 1, tex: 'brush', tile: .5, env: 1 }], ['alu', 'Alu poli, chrome', { col: '#d9dbe0', r: .07, m: 1, env: 1 }], ['miroir', 'Miroir', { col: '#ffffff', r: 0, m: 1, env: 1 }], ['verre', 'Verre, plexi', { col: '#dfeef2', r: .04, op: .22, env: 1 }]];
const MATBY = new Map(MATS.map(m => [m[0], m[2]])), MTEX = new Map();
// Motifs fabriqués ici (aucun fichier externe), raccordables bord à bord : une image de couleur et une image de relief, d'où l'on tire la carte de normales qui accroche la lumière rasante (joints de plancher, mortier, veinage).
function matTex(k){ if (MTEX.has(k)) return MTEX.get(k); const N = 1024, cv = document.createElement('canvas'), hv = document.createElement('canvas'); cv.width = cv.height = hv.width = hv.height = N; const c = cv.getContext('2d'), h = hv.getContext('2d'); let sd = 7 + [...k].reduce((a, ch) => a * 31 + ch.charCodeAt(0), 11) % 100000; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const col = (b, t, a = 1) => `rgba(${Math.min(255, b[0] * t) | 0},${Math.min(255, b[1] * t) | 0},${Math.min(255, b[2] * t) | 0},${a})`; h.fillStyle = '#fff'; h.fillRect(0, 0, N, N);
  // plancher : rangées de lames aux joints décalés ; chaque lame a sa teinte, son veinage, parfois un nœud
  const planks = (rows, len, base, vary, gapA, grain, knotP, scuff) => { const pw = N / rows; for (let i = 0; i < rows; i++){ const y0 = i * pw; let a = rnd() * N; const end = a + N; while (a < end - 1){ const L = Math.min(end - a, len * (.7 + rnd() * .6)), s0 = sd;
        for (const dx of a + L > N ? [0, -N] : [0]){ sd = s0; const x0 = a + dx, t = 1 + (rnd() - .5) * vary; c.save(); c.beginPath(); c.rect(x0, y0, L, pw); c.clip(); c.fillStyle = col(base, t); c.fillRect(x0, y0, L, pw);
          for (let j = 0; j < grain; j++){ const y = y0 + rnd() * pw, al = .04 + rnd() * .1, am = rnd() * 2.2, f = .004 + rnd() * .012, ph = rnd() * 7; c.strokeStyle = rnd() > .45 ? col(base, .45, al) : col(base, 1.35, al * .8); c.lineWidth = .6 + rnd() * 1.7; c.beginPath(); for (let x = 0; x <= L; x += 24) c[x ? 'lineTo' : 'moveTo'](x0 + x, y + Math.sin(x * f + ph) * am); c.stroke(); }
          if (rnd() < knotP){ const kx = x0 + L * (.15 + rnd() * .7), ky = y0 + pw * (.25 + rnd() * .5), kr = pw * (.07 + rnd() * .1); for (let q = 4; q >= 0; q--){ c.strokeStyle = col(base, .42, .16); c.lineWidth = 1; c.beginPath(); c.ellipse(kx, ky, kr * (1 + q * .7) * 1.9, kr * (1 + q * .5), 0, 0, 7); c.stroke(); } c.fillStyle = col(base, .36, .8); c.beginPath(); c.ellipse(kx, ky, kr * 1.5, kr, 0, 0, 7); c.fill(); }
          if (scuff) for (let j = 0; j < scuff; j++){ c.strokeStyle = `rgba(${150 + rnd() * 60 | 0},${140 + rnd() * 50 | 0},${120 + rnd() * 40 | 0},${.03 + rnd() * .07})`; c.lineWidth = 1 + rnd() * 3; const sx = x0 + rnd() * L, sy = y0 + rnd() * pw; c.beginPath(); c.moveTo(sx, sy); c.lineTo(sx + (rnd() - .5) * 140, sy + (rnd() - .5) * 30); c.stroke(); }
          c.restore(); c.fillStyle = `rgba(8,5,2,${gapA})`; c.fillRect(x0, y0, L, 1.6); c.fillRect(x0, y0, 1.6, pw); h.fillStyle = `rgb(${(232 + (t - 1) * 60) | 0},0,0)`; h.fillRect(x0, y0, L, pw); h.fillStyle = '#000'; h.fillRect(x0, y0 - 1, L, 2.6); h.fillRect(x0 - 1, y0, 2.6, pw); } a += L; } } };
  const blobs = (n, r0, r1, f) => { for (let j = 0; j < n; j++){ const x = rnd() * N, y = rnd() * N, r = r0 + rnd() * (r1 - r0), s0 = sd; for (const dx of [0, x < r ? N : x > N - r ? -N : null]) for (const dy of [0, y < r ? N : y > N - r ? -N : null]){ if (dx == null || dy == null) continue; sd = s0; f(x + dx, y + dy, r); } } };
  if (k === 'pin') planks(16, 620, [214, 170, 112], .2, .5, 26, .22);
  else if (k === 'chene') planks(16, 430, [168, 122, 74], .24, .55, 34, .06);
  else if (k === 'noir') planks(16, 700, [26, 25, 24], .3, .85, 10, 0, 5);
  else if (k === 'brut') planks(12, 900, [176, 148, 108], .3, .8, 44, .5);
  else if (k === 'ply'){ c.fillStyle = 'rgb(214,186,140)'; c.fillRect(0, 0, N, N); for (let j = 0; j < 520; j++){ const y = rnd() * N, al = .03 + rnd() * .07, am = 3 + rnd() * 16, q = 1 + (rnd() * 3 | 0), ph = rnd() * 7; c.strokeStyle = rnd() > .5 ? `rgba(120,80,30,${al})` : `rgba(255,238,205,${al})`; c.lineWidth = .7 + rnd() * 2.6; c.beginPath(); for (let x = 0; x <= N; x += 16) c[x ? 'lineTo' : 'moveTo'](x, y + Math.sin(x / N * Math.PI * 2 * q + ph) * am); c.stroke(); }
    c.fillStyle = 'rgba(40,25,10,.55)'; h.fillStyle = '#000'; for (const y of [0, N / 2]){ c.fillRect(0, y, N, 1.6); h.fillRect(0, y - 1, N, 2.6); } c.fillRect(0, 0, 1.6, N); h.fillRect(0, 0, 2.6, N); }
  else if (k === 'osb'){ c.fillStyle = 'rgb(176,140,84)'; c.fillRect(0, 0, N, N); blobs(2600, 26, 60, (x, y, r) => { const t = .7 + rnd() * .65, an = rnd() * Math.PI; c.save(); c.translate(x, y); c.rotate(an); c.fillStyle = col([196, 158, 98], t, .88); c.fillRect(-r, -r * .2, r * 2, r * .4); c.strokeStyle = 'rgba(60,38,14,.25)'; c.lineWidth = .8; c.strokeRect(-r, -r * .2, r * 2, r * .4); c.restore(); h.save(); h.translate(x, y); h.rotate(an); h.fillStyle = `rgb(${200 + rnd() * 55 | 0},0,0)`; h.fillRect(-r, -r * .2, r * 2, r * .4); h.restore(); }); }
  else if (k === 'brick'){ const bw = N / 8, bh = N / 24, mo = 5; c.fillStyle = 'rgb(186,180,168)'; c.fillRect(0, 0, N, N); h.fillStyle = '#000'; h.fillRect(0, 0, N, N); for (let i = 0; i < 24; i++) for (let j = -1; j < 8; j++){ const x = j * bw + (i % 2 ? bw / 2 : 0), y = i * bh, t = .78 + rnd() * .4, s0 = sd; for (const dx of x < 0 ? [0, N] : [0]){ sd = s0; c.fillStyle = col([150 + rnd() * 26, 74 + rnd() * 16, 56], t); c.fillRect(x + dx + mo / 2, y + mo / 2, bw - mo, bh - mo); for (let q = 0; q < 26; q++){ c.fillStyle = `rgba(${rnd() > .5 ? 255 : 40},${rnd() > .5 ? 220 : 30},${rnd() > .5 ? 200 : 20},${.03 + rnd() * .06})`; c.fillRect(x + dx + mo + rnd() * (bw - 2 * mo), y + mo + rnd() * (bh - 2 * mo), 1 + rnd() * 5, 1 + rnd() * 3); } h.fillStyle = `rgb(${215 + rnd() * 40 | 0},0,0)`; h.fillRect(x + dx + mo / 2, y + mo / 2, bw - mo, bh - mo); } } }
  else if (k === 'tile'){ const g = N / 4, jo = 5; c.fillStyle = 'rgb(120,118,112)'; c.fillRect(0, 0, N, N); h.fillStyle = '#000'; h.fillRect(0, 0, N, N); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++){ const t = .93 + rnd() * .12; c.fillStyle = col([206, 202, 192], t); c.fillRect(j * g + jo / 2, i * g + jo / 2, g - jo, g - jo); for (let q = 0; q < 60; q++){ c.fillStyle = `rgba(${rnd() > .5 ? 255 : 90},${rnd() > .5 ? 255 : 90},${rnd() > .5 ? 250 : 80},${.02 + rnd() * .04})`; c.beginPath(); c.arc(j * g + jo + rnd() * (g - 2 * jo), i * g + jo + rnd() * (g - 2 * jo), 2 + rnd() * 14, 0, 7); c.fill(); } h.fillStyle = '#fff'; h.fillRect(j * g + jo / 2 + 1, i * g + jo / 2 + 1, g - jo - 2, g - jo - 2); } }
  else if (k === 'beton'){ c.fillStyle = 'rgb(150,150,146)'; c.fillRect(0, 0, N, N); blobs(170, 40, 190, (x, y, r) => { const v = rnd() > .5 ? 255 : 60, g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${v},${v},${v},${.05 + rnd() * .06})`); g.addColorStop(1, `rgba(${v},${v},${v},0)`); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); });
    for (let j = 0; j < 30000; j++){ const v = 110 + rnd() * 110; c.fillStyle = `rgba(${v},${v},${v},${.12 + rnd() * .3})`; c.fillRect(rnd() * N, rnd() * N, 1 + rnd() * 1.6, 1 + rnd() * 1.6); } blobs(240, 1.2, 4.5, (x, y, r) => { c.fillStyle = 'rgba(40,40,40,.55)'; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); h.fillStyle = '#000'; h.beginPath(); h.arc(x, y, r, 0, 7); h.fill(); }); c.fillStyle = 'rgba(40,40,40,.3)'; h.fillStyle = 'rgb(120,0,0)'; c.fillRect(0, 0, N, 1.5); h.fillRect(0, 0, N, 2.5); }
  else if (k === 'noise'){ c.fillStyle = '#d2d2d2'; c.fillRect(0, 0, N, N); for (let j = 0; j < 90000; j++){ const v = 150 + rnd() * 105, x = rnd() * N, y = rnd() * N; c.fillStyle = `rgba(${v},${v},${v},${.25 + rnd() * .5})`; c.fillRect(x, y, 1 + rnd() * 2, 1 + rnd() * 2); h.fillStyle = `rgb(${v | 0},0,0)`; h.fillRect(x, y, 2, 2); } }
  else if (k === 'weave'){ c.fillStyle = '#e9e9e9'; c.fillRect(0, 0, N, N); const n = 64, st = N / n; for (let i = 0; i < n; i++){ c.fillStyle = `rgba(0,0,0,${.06 + rnd() * .1})`; c.fillRect(0, i * st, N, st * .34); c.fillRect(i * st, 0, st * .34, N); c.fillStyle = `rgba(255,255,255,${.1 + rnd() * .12})`; c.fillRect(0, i * st + st * .5, N, st * .3); h.fillStyle = '#000'; h.fillRect(0, i * st, N, st * .34); h.fillRect(i * st, 0, st * .34, N); } }
  else { c.fillStyle = '#dcdcdc'; c.fillRect(0, 0, N, N); for (let j = 0; j < 5200; j++){ const v = rnd() > .5 ? 255 : 110; c.strokeStyle = `rgba(${v},${v},${v},${.04 + rnd() * .1})`; c.lineWidth = .4 + rnd(); const y = rnd() * N; c.beginPath(); c.moveTo(0, y); c.lineTo(N, y); c.stroke(); } }
  const mk = (cvs, srgb) => { const t = new THREE.CanvasTexture(cvs); t.wrapS = t.wrapT = THREE.RepeatWrapping; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }, out = { map: mk(cv, true), nrm: null };
  if (k !== 'brush'){ const H = h.getImageData(0, 0, N, N).data, nv = document.createElement('canvas'); nv.width = nv.height = N; const nc = nv.getContext('2d'), im = nc.createImageData(N, N), D = im.data, at = (x, y) => H[(((y + N) % N) * N + ((x + N) % N)) * 4] / 255;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++){ const dx = (at(x + 1, y) - at(x - 1, y)) * 2.2, dy = (at(x, y + 1) - at(x, y - 1)) * 2.2, l = 1 / Math.hypot(dx, dy, 1), i = (y * N + x) * 4; D[i] = (-dx * l * .5 + .5) * 255; D[i + 1] = (dy * l * .5 + .5) * 255; D[i + 2] = (l * .5 + .5) * 255; D[i + 3] = 255; } nc.putImageData(im, 0, 0); out.nrm = mk(nv, false); }
  MTEX.set(k, out); return out; }
// reflet de la salle pour les matières brillantes : une sonde cubique rendue depuis le milieu des objets concernés, rafraîchie toutes les 1,5 s
let envRT = null, envCam = null, envT = -9;
const envTex = () => { if (!envRT){ envRT = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType }); envCam = new THREE.CubeCamera(.15, 90, envRT); } return envRT.texture; };
function envTick(){ if (!envRT || (UI.t - envT < 1.5 && UI.t >= envT)) return; let n = 0, x = 0, y = 0, z = 0; for (const o of S.objs){ if (o.mat && MATBY.get(o.mat)?.env && !o.hidden){ n++; x += o.pos[0]; y += o.pos[1] + ((o.size && o.size[2]) || 1) / 2; z += o.pos[2]; } }
  for (const s of S.shapes || []){ if (s.mat && MATBY.get(s.mat)?.env){ const p = s.k === 'poly' ? s.p[0] : s.c; n++; x += p[0]; y += (s.y || 0) + (s.h || 0) / 2; z += p[1]; } } if (!n) return; envT = UI.t; envCam.position.set(x / n, Math.max(.3, y / n), z / n);
  const gv = gizmo && gizmo.visible, hv = gizmoHelper && gizmoHelper.visible; if (gizmoHelper) gizmoHelper.visible = false; try { envCam.update(A.renderer, A.scene); } catch (e){ } if (gizmoHelper) gizmoHelper.visible = hv; }
function matFor(id, col, o = {}){ const d = MATBY.get(id) || MATBY.get('peint'), phys = d.cc || d.sheen, P = { color: col || d.col, roughness: d.r, metalness: d.m || 0, side: o.side ?? THREE.FrontSide };
  if (d.tex){ const T = matTex(d.tex); P.map = T.map; if (T.nrm && d.n){ P.normalMap = T.nrm; P.normalScale = new THREE.Vector2(d.n, d.n); } } if (d.op){ P.transparent = true; P.opacity = d.op; P.depthWrite = false; P.side = THREE.DoubleSide; } if (d.cc){ P.clearcoat = d.cc; P.clearcoatRoughness = .06; } if (d.sheen){ P.sheen = d.sheen; P.sheenRoughness = .45; P.sheenColor = new THREE.Color('#3a3a44'); }
  const m = phys ? new THREE.MeshPhysicalMaterial(P) : new THREE.MeshStandardMaterial(P); if (d.env){ m.envMap = envTex(); m.envMapIntensity = 1; envT = -9; } return m; }
// coordonnées de texture par projection sur les trois plans, en mètres réels : le motif garde sa taille quelle que soit la forme
function boxUV(g, tile = 1){ if (g.index) g = g.toNonIndexed(); const p = g.attributes.position, uv = new Float32Array(p.count * 2), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  for (let i = 0; i < p.count; i += 3){ a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2); n.subVectors(b, a).cross(c.clone().sub(a)); const ax = Math.abs(n.x), ay = Math.abs(n.y), az = Math.abs(n.z), k = ay >= ax && ay >= az ? 1 : ax >= az ? 0 : 2;
    [a, b, c].forEach((v, j) => { uv[(i + j) * 2] = (k === 0 ? v.z : v.x) / tile; uv[(i + j) * 2 + 1] = (k === 1 ? v.z : v.y) / tile; }); } g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g; }
const matTile = id => MATBY.get(id)?.tex ? MATBY.get(id).tile : 0;
// ---------------------------------------------------------------- ombres de tous les projecteurs : un atlas de cartes de profondeur, une case par projecteur
// Le moteur ne sait donner une vraie carte d'ombre qu'à quelques spots (une unité de texture chacun, voir shadowPick). Tous les autres projecteurs allumés reçoivent ici une case 256 px dans UN atlas (une seule unité de texture),
// vue depuis leur lentille. Cet atlas sert deux fois : au faisceau dans la fumée (beamFS) et à l'éclairage des surfaces (morceau de shader ajouté à l'éclairage des spots, ci-dessous). Le numéro de case voyage dans
// l'exposant d'atténuation du spot (decay = 2 + numéro × 1e-5, sans effet visible sur la lumière) : pas besoin de connaître l'ordre dans lequel le moteur range ses spots.
const OCCN = 12; let OCCT = 256; const OCCQ = [],          /* 144 cases d'ombre ; 256 px par case, 340 en qualité haute (choisi à la première lumière) */
      OCCCAM = new THREE.PerspectiveCamera(40, 1, .35, 20), OCCMAT = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), OCCBIAS = new THREE.Matrix4(), OCCFREE = Array.from({ length: OCCN * OCCN }, (_, i) => i).reverse(); OCCCAM.layers.set(1); let occLT = -1e9, OCCA = null; const _occC = new THREE.Color();
const OCCDATA = new Float32Array(7 * OCCN * OCCN * 4), OCCD = new THREE.DataTexture(OCCDATA, 7, OCCN * OCCN, THREE.RGBAFormat, THREE.FloatType); OCCD.minFilter = OCCD.magFilter = THREE.NearestFilter; OCCD.needsUpdate = true;
const OCCU = { a: { value: null }, d: { value: OCCD } };
function occInit(){ if (OCCA) return; OCCT = A.quality === 'haute' ? 340 : 256; OCCA = new THREE.WebGLRenderTarget(OCCN * OCCT, OCCN * OCCT, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); OCCA.scissorTest = true; OCCU.a.value = OCCA.texture;
  // tous les matériaux éclairés reçoivent l'atlas et sa table ; le morceau de shader est ajouté une fois pour toutes à l'éclairage des spots
  goboAtlas(); THREE.Material.prototype.onBeforeCompile = function (sh){ sh.uniforms.sfOccA = OCCU.a; sh.uniforms.sfOccD = OCCU.d; sh.uniforms.sfFxD = FXU.d; sh.uniforms.sfGob = FXU.g; sh.uniforms.sfVpImg = VPU.img; sh.uniforms.sfVpSh = VPU.sh; };
  const C = THREE.ShaderChunk; if (!C.lights_pars_begin.includes('sfOccA')){ C.lights_pars_begin += '\nuniform sampler2D sfOccA;\nuniform highp sampler2D sfOccD;\nuniform highp sampler2D sfFxD;\nuniform sampler2D sfGob;\nuniform mediump sampler2DArray sfVpImg;\nuniform sampler2D sfVpSh;\n' + SFMASK + `/* source en ligne (barre de LED, blinder) : 7 lampes réparties sur la longueur, chacune avec son cône et son 1/d² ; l'incidence est prise depuis le centre */
float sfLine( vec3 sfL, vec3 sfRt, vec3 sfDr, float sfH, float sfTn ) { float sfSum = 0.0;
	for ( int sfK = 0; sfK < 7; sfK ++ ) { vec3 sfLi = sfL - sfRt * ( sfH * ( float( sfK ) / 3.0 - 1.0 ) ); float sfAi = dot( sfLi, sfDr ); if ( sfAi > 1e-3 ) sfSum += ( 1.0 - smoothstep( 0.5, 1.0, length( sfLi - sfAi * sfDr ) / ( sfAi * sfTn ) ) ) / max( dot( sfLi, sfLi ), 0.01 ); }
	return sfSum / 7.0; }
float sfShadow( int sfI, vec3 geometryPosition, vec3 geometryNormal ) { float sfOut = 1.0;
				mat4 sfM = mat4( texelFetch( sfOccD, ivec2( 0, sfI ), 0 ), texelFetch( sfOccD, ivec2( 1, sfI ), 0 ), texelFetch( sfOccD, ivec2( 2, sfI ), 0 ), texelFetch( sfOccD, ivec2( 3, sfI ), 0 ) );
				vec4 sfR = texelFetch( sfOccD, ivec2( 4, sfI ), 0 ), sfNF = texelFetch( sfOccD, ivec2( 5, sfI ), 0 ); mat3 sfV = transpose( mat3( viewMatrix ) );
				vec4 sfC = sfM * vec4( sfV * ( geometryPosition - viewMatrix[ 3 ].xyz ) + sfV * geometryNormal * 0.035, 1.0 ); vec3 sfQ = sfC.xyz / sfC.w;
				/* 4.90 (Benjamin, 4.12.2026, capture d'une barre LED au sol : « ce genre d'ombre c'est un peu dommage ») : une surface éclairée en lumière RASANTE se faisait de l'ombre à elle-même.
				   La recherche d'obstacle regarde autour du point, jusqu'à 16 cases de la carte pour une source large : sur un sol vu de biais, les cases voisines côté source sont plus PROCHES que le point,
				   et passaient pour des obstacles — d'où une coupure droite en travers de la tache, puis une demi-lune sombre. On compare maintenant chaque case à la profondeur que la surface
				   elle-même aurait à cet endroit (sa pente, lue sur l'écran), et non à la profondeur du seul point. */
				float sfZq = sfNF.x * sfNF.y / ( sfNF.y - clamp( sfQ.z, 0.0, 0.99999 ) * ( sfNF.y - sfNF.x ) ); vec2 sfUx = dFdx( sfQ.xy ), sfUy = dFdy( sfQ.xy ); float sfDet = sfUx.x * sfUy.y - sfUx.y * sfUy.x, sfZx = dFdx( sfZq ), sfZy = dFdy( sfZq );
				vec2 sfG = abs( sfDet ) > 1e-12 ? vec2( sfUy.y * sfZx - sfUx.y * sfZy, sfUx.x * sfZy - sfUy.x * sfZx ) / sfDet : vec2( 0.0 ); float sfGm = 0.4 * sfZq;
				if ( sfC.w > 0.0 && sfQ.x > sfR.x && sfQ.x < sfR.z && sfQ.y > sfR.y && sfQ.y < sfR.w && sfQ.z > 0.0 ) { sfQ.z = min( sfQ.z, 0.99999 );          /* 4.88 : au-delà de la portée de la carte d'ombre, un point reste à l'ombre de ce qui le cache (avant : il était éclairé, la lumière « traversait » un rideau pour tomber loin derrière) */
					float sfZ = sfNF.x * sfNF.y / ( sfNF.y - sfQ.z * ( sfNF.y - sfNF.x ) ) - 0.05, sfL = 0.0, sfTx = 1.0 / ${OCCN * OCCT}.0;
					if ( sfNF.z > 0.0 ) {          /* pénombre selon la taille de la source (sfNF.z = son rayon) : on cherche d'abord ce qui fait obstacle dans le disque que la source « voit », puis on adoucit le bord de (rayon source) × (distance obstacle → surface) / (distance source → obstacle) */
						float sfAn = 6.2831853 * fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ), sfCell = 1.0 / ( 2.0 * sfZ * sfNF.w * ${OCCN}.0 ), sfRs = clamp( sfNF.z * sfCell, 1.2 * sfTx, 16.0 * sfTx ), sfBl = 0.0, sfNb = 0.0; vec4 sfLn = texelFetch( sfOccD, ivec2( 6, sfI ), 0 ); vec2 sfAx = vec2( 0.0 ); float sfSt = 0.0;          /* source en ligne : la pénombre s'étire dans le sens de la ligne seulement */
						if ( sfLn.w > 0.0 ) { sfAx = ( sfM * vec4( sfLn.xyz, 0.0 ) ).xy; sfAx = sfAx / max( length( sfAx ), 1e-6 ); sfSt = min( sfLn.w / sfNF.z, 16.0 * sfTx / sfRs - 1.0 ); }
						for ( int sfK = 0; sfK < 6; sfK ++ ) { float sfA2 = sfAn + 2.3999632 * float( sfK ), sfR2 = sfRs * sqrt( ( float( sfK ) + 0.5 ) / 6.0 ); vec2 sfOf = sfR2 * ( vec2( cos( sfA2 ), sin( sfA2 ) ) + sfAx * ( sfSt * dot( vec2( cos( sfA2 ), sin( sfA2 ) ), sfAx ) ) ); float sfD = unpackRGBAToDepth( texture2D( sfOccA, clamp( sfQ.xy + sfOf, sfR.xy, sfR.zw ) ) ); float sfDl = sfNF.x * sfNF.y / ( sfNF.y - sfD * ( sfNF.y - sfNF.x ) ); if ( sfDl < sfZ + clamp( dot( sfG, sfOf ), - sfGm, sfGm ) ) { sfBl += sfDl; sfNb += 1.0; } }
						if ( sfNb < 0.5 ) sfL = 1.0; else { sfBl /= sfNb; float sfW = clamp( sfNF.z * ( sfZ - sfBl ) / max( sfBl, 0.05 ) * sfCell, 0.7 * sfTx, 16.0 * sfTx );
							for ( int sfK = 0; sfK < 12; sfK ++ ) { float sfA2 = sfAn + 1.0 + 2.3999632 * float( sfK ), sfR2 = sfW * sqrt( ( float( sfK ) + 0.5 ) / 12.0 ); vec2 sfOf = sfR2 * ( vec2( cos( sfA2 ), sin( sfA2 ) ) + sfAx * ( sfSt * dot( vec2( cos( sfA2 ), sin( sfA2 ) ), sfAx ) ) ); float sfD = unpackRGBAToDepth( texture2D( sfOccA, clamp( sfQ.xy + sfOf, sfR.xy, sfR.zw ) ) ); sfL += step( sfZ + clamp( dot( sfG, sfOf ), - sfGm, sfGm ), sfNF.x * sfNF.y / ( sfNF.y - sfD * ( sfNF.y - sfNF.x ) ) ); } sfL /= 12.0; } }
					else { for ( int sfK = 0; sfK < 4; sfK ++ ) { vec2 sfO = vec2( sfK == 0 || sfK == 3 ? -0.35 : 0.35, sfK < 2 ? -0.35 : 0.35 ) * sfTx; float sfD = unpackRGBAToDepth( texture2D( sfOccA, clamp( sfQ.xy + sfO, sfR.xy, sfR.zw ) ) ); sfL += step( sfZ + clamp( dot( sfG, sfO ), - sfGm, sfGm ), sfNF.x * sfNF.y / ( sfNF.y - sfD * ( sfNF.y - sfNF.x ) ) ); } sfL *= 0.25; }
					sfOut = sfL; }
	return sfOut; }
`;          /* en fonctions : écrit une seule fois dans le shader, quel que soit le nombre de projecteurs */
    const key = 'spotLight = spotLights[ i ];', i0 = C.lights_fragment_begin.indexOf(key), i1 = C.lights_fragment_begin.indexOf('RE_Direct(', i0);
    /* 4.72.13 — ce bloc (≈ 4 000 caractères) était recopié une fois PAR PROJECTEUR dans chaque programme d'éclairage : 30 projecteurs → 125 000 caractères, des programmes de 200 000 caractères,
       une minute de préparation en OpenGL chez Benjamin et des minutes en Direct3D. Il est maintenant écrit UNE fois, en fonction, et appelé pour chaque projecteur. Même calcul, même image. */
    if (!C.lights_pars_begin.includes('void sfSpot(')) C.lights_pars_begin += `
#if NUM_SPOT_LIGHTS > 0
void sfSpot( in SpotLight spotLight, in vec3 geometryPosition, in vec3 geometryNormal, inout IncidentLight directLight ) { int sfT = int( floor( ( spotLight.decay - 2.0 ) * 100000.0 + 0.5 ) ), sfS = sfT / 1000, sfI = sfT - sfS * 1000;          // deux numéros voyagent dans l'exposant d'atténuation : la case d'ombre (1 à 64) et la ligne du masque iris / couteaux / gobo (× 100)
			if ( sfT > 0 && directLight.visible ) directLight.color *= pow( max( length( spotLight.position - geometryPosition ), 0.1 ), spotLight.decay - 2.0 );          // on rend à l'atténuation son exposant exact (2)
			if ( sfS > ${VPROW} && sfS <= ${FXN} && directLight.visible ) { sfS -= 1;          // vidéoprojecteur : son image (couche de la texture) et son ombre (case de l'atlas), par la même matrice
				mat4 sfM = mat4( texelFetch( sfFxD, ivec2( 0, sfS ), 0 ), texelFetch( sfFxD, ivec2( 1, sfS ), 0 ), texelFetch( sfFxD, ivec2( 2, sfS ), 0 ), texelFetch( sfFxD, ivec2( 3, sfS ), 0 ) ); vec4 sfR = texelFetch( sfFxD, ivec2( 4, sfS ), 0 ), sfNF = texelFetch( sfFxD, ivec2( 5, sfS ), 0 ); mat3 sfV = transpose( mat3( viewMatrix ) );
				vec3 sfW = sfV * ( geometryPosition - viewMatrix[ 3 ].xyz ); vec4 sfC = sfM * vec4( sfW, 1.0 ); vec3 sfQ = sfC.xyz / sfC.w;
				if ( sfC.w > 0.0 && sfQ.x > 0.0 && sfQ.x < 1.0 && sfQ.y > 0.0 && sfQ.y < 1.0 && sfQ.z > 0.0 && sfQ.z < 1.0 ) { vec3 sfE = texture( sfVpImg, vec3( sfQ.xy, sfNF.x ) ).rgb; sfE = mix( sfE / 12.92, pow( ( sfE + 0.055 ) / 1.055, vec3( 2.4 ) ), step( vec3( 0.04045 ), sfE ) );
					vec4 sfC2 = sfM * vec4( sfW + sfV * geometryNormal * 0.02, 1.0 ); vec3 sfQ2 = sfC2.xyz / sfC2.w; float sfZ = sfNF.y * sfNF.z / ( sfNF.z - sfQ2.z * ( sfNF.z - sfNF.y ) ) - 0.03, sfL = 0.0;
					for ( int sfK = 0; sfK < 4; sfK ++ ) { vec2 sfO = vec2( sfK == 0 || sfK == 3 ? -0.35 : 0.35, sfK < 2 ? -0.35 : 0.35 ) / ${4 * VPT}.0; float sfD = unpackRGBAToDepth( texture2D( sfVpSh, clamp( mix( sfR.xy, sfR.zw, sfQ2.xy ) + sfO, sfR.xy, sfR.zw ) ) ); sfL += step( sfZ, sfNF.y * sfNF.z / ( sfNF.z - sfD * ( sfNF.z - sfNF.y ) ) ); }
					directLight.color *= sfE * ( sfL * 0.25 ); } else directLight.color = vec3( 0.0 ); }
			else if ( sfS > 0 && sfS <= ${VPROW} && directLight.visible ) { sfS -= 1; vec4 sfA = texelFetch( sfFxD, ivec2( 0, sfS ), 0 ), sfB1 = texelFetch( sfFxD, ivec2( 1, sfS ), 0 ), sfB2 = texelFetch( sfFxD, ivec2( 2, sfS ), 0 ), sfB3 = texelFetch( sfFxD, ivec2( 3, sfS ), 0 ), sfB4 = texelFetch( sfFxD, ivec2( 4, sfS ), 0 );
				vec3 sfDr = - spotLight.direction, sfRt = mat3( viewMatrix ) * sfA.xyz, sfL = geometryPosition - spotLight.position; float sfAl = max( dot( sfL, sfDr ), 1e-4 ); vec3 sfPr = sfL - sfAl * sfDr;
				vec4 sfPz = texelFetch( sfFxD, ivec2( 5, sfS ), 0 );
				if ( sfPz.w > 0.0 ) directLight.color = spotLight.color * sfLine( sfL, sfRt, sfDr, sfPz.w, sfA.w );
				else directLight.color *= sfMask( vec2( dot( sfPr, sfRt ), dot( sfPr, cross( sfDr, sfRt ) ) ) / ( sfAl * sfA.w ), sfB1.xyz, sfB2.xyz, sfB3.xyz, sfB4.xyz, sfB1.w, sfB2.w, sfB3.w, sfGob, sfPz.xyz ); }
			if ( sfI > 0 && sfI <= ${OCCN * OCCN} && directLight.visible ) directLight.color *= sfShadow( sfI - 1, geometryPosition, geometryNormal ); }
#endif
`;
    if (i0 > 0 && i1 > i0 && !C.lights_fragment_begin.includes('sfSpot(')) C.lights_fragment_begin = C.lights_fragment_begin.slice(0, i1) + 'sfSpot( spotLight, geometryPosition, geometryNormal, directLight );\n\t\t' + C.lights_fragment_begin.slice(i1); }
  /* 4.72.13 — et la boucle des projecteurs devient une VRAIE boucle. La bibliothèque 3D la « déroule » : elle recopie son corps une fois par projecteur, ce qui fait grossir le programme (et le temps de
     préparation) avec le nombre de projecteurs. Elle le fait pour ses propres ombres et images de projecteur, que StageFactory n'utilise pas (les siennes passent par sfSpot). Quand le programme n'en a
     aucune, on garde donc une boucle simple ; sinon, le code d'origine. La taille du programme ne dépend plus du nombre de projecteurs. */
  { const L = C.lights_fragment_begin, a0 = L.indexOf('#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )'), b0 = L.indexOf('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )');
    if (a0 >= 0 && b0 > a0 && !L.includes('SF_BOUCLE')){ const orig = L.slice(a0, b0), re = (orig.match(/RE_Direct\([^;]*;/) || [])[0], sh = (orig.match(/directLight\.color \*= \( directLight\.visible && receiveShadow \) \? getShadow\([^;]*;/) || [])[0];
      /* 4.72.15 : les projecteurs qui portent une vraie ombre (les premiers de la liste, 12 au plus) gardent le code déroulé — une texture d'ombre ne se choisit pas par un numéro calculé ; tous les autres passent
         dans une vraie boucle. Le programme ne grossit donc plus avec le nombre de projecteurs, avec ou sans ombres. Les « images de projecteur » de three (inutilisées ici) renvoient au code d'origine. */
      if (re && sh && orig.includes('sfSpot(')) C.lights_fragment_begin = L.slice(0, a0) + '#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct ) && ( NUM_SPOT_LIGHT_MAPS == 0 )\n\t/* SF_BOUCLE */ SpotLight spotLight;\n\t#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0\n\tSpotLightShadow spotLightShadow;\n\t#endif\n\t#pragma unroll_loop_start\n\tfor ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {\n\t\tspotLight = spotLights[ i ];\n\t\tgetSpotLightInfo( spotLight, geometryPosition, directLight );\n\t\t#if defined( USE_SHADOWMAP )\n\t\tspotLightShadow = spotLightShadows[ i ];\n\t\t' + sh + '\n\t\t#endif\n\t\tsfSpot( spotLight, geometryPosition, geometryNormal, directLight );\n\t\t' + re + '\n\t}\n\t#pragma unroll_loop_end\n\tfor ( int sfJ = NUM_SPOT_LIGHT_SHADOWS; sfJ < NUM_SPOT_LIGHTS; sfJ ++ ) { spotLight = spotLights[ sfJ ]; getSpotLightInfo( spotLight, geometryPosition, directLight ); sfSpot( spotLight, geometryPosition, geometryNormal, directLight ); ' + re + ' }\n#else\n' + orig + '#endif\n' + L.slice(b0); } }
  A.scene.traverse(m => { const mm = m.material; if (mm) for (const q of Array.isArray(mm) ? mm : [mm]) q.needsUpdate = true; }); }
function occFree(r){ if (r.occI != null){ OCCFREE.push(r.occI); r.occI = null; } r.occOK = false; }
let occPT = 0, occMs = 16;
function occFlush(){ { const n = performance.now(); occMs = occMs * .8 + Math.min(200, n - occPT) * .2; occPT = n; } if (!OCCQ.length || gizmoLoose()) return; occInit(); OCCQ.sort((a, b) => a[0] - b[0]); const R = A.renderer, sc = A.scene;
  if (performance.now() - occLT > 700){ occLT = performance.now(); sc.traverse(m => { if (m.isMesh){ if (m.castShadow && !m.material?.transparent) m.layers.enable(1); else m.layers.disable(1); } }); }
  const rt0 = R.getRenderTarget(), ov = sc.overrideMaterial, bg = sc.background, ca = R.getClearAlpha(), au = R.shadowMap.autoUpdate, xr = R.xr.enabled; R.getClearColor(_occC); sc.overrideMaterial = OCCMAT; sc.background = null; R.setClearColor(0xffffff, 1); R.shadowMap.autoUpdate = false; R.xr.enabled = false; let ch = false;
  try { for (const [, r, v, d, ang, L0] of OCCQ.splice(0, occMs > 70 ? 1 : occMs > 40 || A.quality === 'basse' ? 2 : 4)){ if (RT.get(r.o.id) !== r) continue; if (r.occI == null){ if (!OCCFREE.length) continue; r.occI = OCCFREE.pop(); r.occM = new THREE.Matrix4(); r.occR = new THREE.Vector4(); }
      const tx = r.occI % OCCN, ty = r.occI / OCCN | 0, k = 1 / OCCN, e = .75 / (OCCN * OCCT);
      OCCCAM.position.copy(v); OCCCAM.up.set(0, Math.abs(d.y) > .98 ? 0 : 1, Math.abs(d.y) > .98 ? 1 : 0); OCCCAM.lookAt(v.x + d.x, v.y + d.y, v.z + d.z); OCCCAM.fov = Math.min(160, ang * 2 * R2D * 1.12 + 2); OCCCAM.near = Math.max(.35, r.selfNear || 0); OCCCAM.far = Math.max(2, L0 + 1); OCCCAM.updateProjectionMatrix(); OCCCAM.updateMatrixWorld(true);
      OCCBIAS.set(.5 * k, 0, 0, (.5 + tx) * k, 0, .5 * k, 0, (.5 + ty) * k, 0, 0, .5, .5, 0, 0, 0, 1); r.occM.copy(OCCBIAS).multiply(OCCCAM.projectionMatrix).multiply(OCCCAM.matrixWorldInverse); r.occR.set(tx * k + e, ty * k + e, (tx + 1) * k - e, (ty + 1) * k - e);
      OCCA.viewport.set(tx * OCCT, ty * OCCT, OCCT, OCCT); OCCA.scissor.set(tx * OCCT, ty * OCCT, OCCT, OCCT); R.setRenderTarget(OCCA); R.clear(); R.render(sc, OCCCAM);
      const o = r.occI * 28; OCCDATA.set(r.occM.elements, o); { const u = r.bm.uniforms.fxRt.value; OCCDATA[o + 24] = u.x; OCCDATA[o + 25] = u.y; OCCDATA[o + 26] = u.z; OCCDATA[o + 27] = r.lh || 0; } OCCDATA[o + 16] = r.occR.x; OCCDATA[o + 17] = r.occR.y; OCCDATA[o + 18] = r.occR.z; OCCDATA[o + 19] = r.occR.w; OCCDATA[o + 20] = OCCCAM.near; OCCDATA[o + 21] = OCCCAM.far; OCCDATA[o + 22] = A.quality === 'basse' && !window.SF_SOFT ? 0 : Math.max((r.srcR || 0) - (r.lh || 0), .02); OCCDATA[o + 23] = Math.tan(OCCCAM.fov * D2R / 2); ch = true; r.occOK = true; r.occT2 = UI.t; } } catch (e){ }
  if (ch) OCCD.needsUpdate = true; OCCQ.length = 0; sc.overrideMaterial = ov; sc.background = bg; R.setClearColor(_occC, ca); R.shadowMap.autoUpdate = au; R.xr.enabled = xr; R.setRenderTarget(rt0); }
function shadowPick(){ const c = []; for (const [id, r] of RT){ if (!r.light || r.t.cat !== 'lum' || !r.light.visible || String(id).startsWith('__th')) continue; const d = r.cdim ?? r.o.dim ?? 0; if (d > .02) c.push([d * (r.t.lumens || 8000) * (r.light.castShadow ? 1.25 : 1), r]); }
  { const ex = A.extraShadows || 0, mn = Math.max(1, 3 - ex); SHK = Math.max(mn, clamp((A.renderer.capabilities.maxTextures || 16) - 12 - ex, mn, 12)); }          /* 4.86 : les ombres des barres LED (A.extraShadows) prennent leur part des unités de texture */          // chaque ombre prend une unité de texture ; on en garde 8 pour les matières
  c.sort((a, b) => b[0] - a[0]); const keep = new Set(c.slice(0, SHK).map(x => x[1]));
  /* 4.72.15 — nombre de vraies ombres FIXE. Le nombre de projecteurs à ombre est inscrit dans chaque programme d'éclairage : quand il changeait (0 à l'entrée en mode spectacle, puis 1, 2… selon les mémoires),
     la carte refabriquait TOUS les programmes des matières éclairées — le gel après le panneau d'attente. On garde donc toujours le même nombre de projecteurs « à ombre » : les plus forts d'abord, puis, pour
     compléter, des projecteurs éteints (leur ombre n'est calculée qu'une fois, et ne se voit pas puisqu'ils n'éclairent pas). */
  if (keep.size < SHK) for (const [id, r] of RT){ if (keep.size >= SHK) break; if (!r.light || r.t.cat !== 'lum' || !r.light.visible || String(id).startsWith('__th') || keep.has(r)) continue; keep.add(r); } for (const r of RT.values()) if (r.light && r.t.cat === 'lum' && r.light.castShadow !== keep.has(r)){ r.light.castShadow = keep.has(r); if (r.light.castShadow) r.light.shadow.needsUpdate = true; } }
function update(dt){
  UI.t += dt; BEAMT.value = UI.t; if (PHZ.tick) PHZ.tick(dt); occFlush(); vpFlush(); envTick(); if (LEDW) LEDW.update(dt); if (CERC) CERC.update(); if (RID) RID.update(dt);
  if (UI.auto && S.cues.length && window.ENG){ const r0 = ENG.rt(0); if (!(r0.on && r0.k < 1)){ UI.autoT = (UI.autoT || 0) + dt; const c = S.cues[UI.cue]; if (!c || UI.autoT >= (c.hold ?? 6)){ UI.autoT = 0; goCue((UI.cue + 1) % S.cues.length, { keepProg: true }); render(); } } }
  const live = A.live, master = S.black ? 0 : S.master, t = UI.t; if (live !== liveSeen){ liveSeen = live; if (live){ for (const r of RT.values()) if (r.light && r.t.cat === 'lum') r.light.visible = true; shT = -1; } }          /* 4.72.15 : dès la première image du mode spectacle, le bon nombre d'ombres (sinon les programmes d'éclairage sont fabriqués deux fois) */
  if (UI.t - shT > .3 || UI.t < shT){ shT = UI.t; shadowPick(); }
  let nvp = 0; const grpCount = {}, grpIdx = {};
  for (const o of S.objs) if (o.grp) grpCount[o.grp] = (grpCount[o.grp] || 0) + 1;
  for (const o of S.objs){
    const r = RT.get(o.id); if (!r) continue; const ty = r.t;
    if (o.hidden || layHid(o)){ if (!r.hid){ r.hid = true; r.root.visible = false; r.extra.forEach(e => e.visible = false); if (r.light) r.light.visible = false; } continue; } else if (r.hid){ r.hid = false; r.root.visible = true; r.dirty = true; }
    posOf(o, r.root.position);
    if (ty.cat === 'lum'){
      const n = grpCount[o.grp] || 1, i = grpIdx[o.grp] = (grpIdx[o.grp] ?? -1) + 1, ph = n > 1 ? i / (n - 1) : 0, s = o.speed ?? .5;
      let dim = o.dim ?? 0, pan = o.pan, tilt = o.tilt; _c.set(o.color || '#fff');
      const dx = DMXIN.on ? DMXIN.read(o, ty, _c) : null; if (dx){ dim = dx.dim; if (dx.pan !== undefined){ pan = dx.pan; tilt = dx.tilt; } }
      /* 4.108 (GDTF lot B) : lampes commandées séparément. r.lrel = niveau relatif de chaque lampe, r.lmean = leur moyenne ; la lumière émise suit la moyenne. En DMX les niveaux viennent des canaux ; sinon de o.cells (une valeur par cellule, 1 par défaut), multipliée par l'intensité. */
      if (r.lampMats){ const LM = ty.lmp[o.mode || 0]; if (dx && dx.lamps){ r.lrel = dx.lamps; r.lmean = dx.lmean; } else { const n = LM.n, cs = o.cells, L = r.lown && r.lown.length === n ? r.lown : (r.lown = new Float32Array(n)); let s = 0; for (let l = 0; l < n; l++){ const ci = LM.of[l], v = ci >= 0 && cs && cs[ci] !== undefined ? clamp(+cs[ci] || 0, 0, 1) : 1; L[l] = v; s += v; } r.lrel = L; r.lmean = s / n; dim *= r.lmean; } }
      const au = dx ? null : FXHOOK.mod ? FXHOOK.mod(o, ph, i, n) : AUD.on ? AUD.mod(o, ph, i, n) : null, sp = au ? s * au.rate : s; if (au && au.col) _c.copy(au.col);
      r.fp = (r.fp ?? t * s) + dt * sp; r.sp = (r.sp ?? 0) + dt * (3 + s * 12);
      fxOut(dx ? 'fixe' : o.fx, r.fp, r.sp, ph, FA);
      if (dx){ if (dx.strobe){ r.dsp = (r.dsp || 0) + dt * dx.strobe; FA.dm = (r.dsp % 1) < .3 ? 1 : 0; } }
      else if (r.fxFrom != null && r.fxMix < 1){ fxOut(r.fxFrom, r.fp, r.sp, ph, FB); const m = r.fxMix; FA.dp = FB.dp + (FA.dp - FB.dp) * m; FA.dt = FB.dt + (FA.dt - FB.dt) * m; FA.dm = FB.dm + (FA.dm - FB.dm) * m;
        const ca = FB.h >= 0 ? _c2.setHSL(FB.h, 1, .55) : _c2.copy(_c); if (FA.h >= 0) _c.setHSL(FA.h, 1, .55); _c.copy(ca.lerp(_c, m)); }
      else if (FA.h >= 0) _c.setHSL(FA.h, 1, .55);
      if (!dx){ const amp = o.amp ?? 1, dep = d => amp < 1 ? 1 - amp * (1 - d) : d; FA.dp *= amp; FA.dt *= amp; FA.dm = dep(FA.dm);
        for (const [fk, sk, pk] of SLOTS){ const f = o[fk]; if (!f || f === 'fixe') continue; r[pk] = (r[pk] ?? t * s) + dt * (o[sk] ?? s) * (au ? au.rate : 1); fxOut(f, r[pk], r.sp, ph, FC); FA.dp += FC.dp * amp; FA.dt += FC.dt * amp; FA.dm *= dep(FC.dm); if (FC.h >= 0) _c.setHSL(FC.h, 1, .55); } }
      pan += FA.dp; tilt += FA.dt; dim *= FA.dm; if (au){ dim *= au.dim; if (au.flash) _c.lerp(_c2.set('#ffffff'), au.flash * .6); }
      const pz = !dx && PHZ.run ? PHZ.run(o) : null; if (pz){ if (pz.dim !== undefined) dim *= pz.dim; if (pz.pan !== undefined) pan += pz.pan; if (pz.tilt !== undefined) tilt += pz.tilt; if (pz.col) _c.copy(pz.col); }          /* 4.102 : effets par paramètre (phaser.js) */
      if (HIL.has(o.id)){ dim = 1; _c.set('#ffffff'); } else if (FLS.has(o.id)) dim = 1;
      const hard = dx ? !!dx.strobe : o.fx === 'strobe' || o.fx2 === 'strobe' || o.fx3 === 'strobe' || r.fxFrom === 'strobe' || (au && au.hard) || !!(pz && pz.hard);
      if (ty.mover){ const a = r.cpan === undefined ? 1 : 1 - Math.exp(-dt * 6.5); r.cpan = (r.cpan ?? pan) + (pan - (r.cpan ?? pan)) * a; r.ctilt = (r.ctilt ?? tilt) + (tilt - (r.ctilt ?? tilt)) * a; pan = r.cpan; tilt = r.ctilt; }
      { const a = hard || r.cdim === undefined ? 1 : 1 - Math.exp(-dt * (ty.color === 'gel' ? 7 : 16)); r.cdim = (r.cdim ?? dim) + (dim - (r.cdim ?? dim)) * a; dim = r.cdim; }
      dim *= master;
      dirOf(pan, tilt, _d); if (r.yoke){ r.yoke.rotation.y = pan * D2R; r.head.rotation.set(-tilt * D2R, 0, 0); } else if (r.arm){ r.arm.rotation.y = pan * D2R; r.head.rotation.set(-tilt * D2R, pan * D2R, 0, 'YXZ'); } else r.head.quaternion.setFromUnitVectors(DOWN, _d); if (r.gPan || r.gTilt){ /* 4.67.4 : la tête de la fiche GDTF vise exactement là où va la lumière. On ramène la direction dans le repère de la fiche (Z vers le haut, faisceau au repos vers -Z), puis pan autour de Z et tilt autour de X ; des deux solutions on garde celle dont le pan est le plus proche du pan demandé (pas de demi-tour des bras). */ const pv = r.gPan || r.gTilt, hg = r.gHung !== false, aN = (hg ? pan : -pan) * D2R, dl = _v2.copy(_d).applyQuaternion(pv.parent.getWorldQuaternion(_gq).invert()), b1 = Math.acos(clamp(-dl.z, -1, 1)); let ga = aN, gb = b1; if (Math.sin(b1) > 1e-4){ const a1 = Math.atan2(-dl.x, dl.y), w = x => Math.abs(Math.atan2(Math.sin(x), Math.cos(x))); if (w(a1 - aN) <= w(a1 + Math.PI - aN)) ga = a1; else { ga = a1 + Math.PI; gb = -b1; } } if (r.gPan) r.gPan.rotation.z = ga; if (r.gTilt) r.gTilt.rotation.x = gb; }
      const vis = live; r.light.visible = vis; r.beam.visible = vis && dim > .002 && S.haze > .01 && A.camera.isPerspectiveCamera;
      if (vis){
        const zoom = clamp((dx && dx.zoom !== undefined ? dx.zoom : pz && pz.zoom !== undefined ? pz.zoom : o.zoom) ?? ty.zoom[0], ty.zoom[0], ty.zoom[1]), FC = r.fxc || (r.fxc = fxCaps(ty)), FL = r.fxl || (r.fxl = fxLists(ty)), fv = (k, def) => { const v = dx && dx[k] !== undefined ? dx[k] : pz && k === 'iris' && pz.iris !== undefined ? pz.iris : o[k]; return v === undefined || v === null || v !== v ? def : +v; };
        const iris = FC.iris ? clamp(fv('iris', 1), .15, 1) : 1, prism = FC.prism ? (FL.prisms.includes(Math.round(fv('prism', 0))) ? Math.round(fv('prism', 0)) : 0) : 0, tA = Math.tan(zoom * D2R / 2) * iris, bN = r.gBeam || r.bNode || r.head, lr = r.lr !== undefined ? r.lr : (r.lr = (ty.lens && r.gBeam ? ty.lens.r : r.lr0 || 0) * bN.getWorldScale(new THREE.Vector3()).x), lh = r.lh !== undefined ? r.lh : (r.lh = (r.gBeam ? 0 : r.lineH0 || 0) * r.head.getWorldScale(new THREE.Vector3()).x), kE = lr + lh > 0 ? (lr + lh) / Math.max(r.hitD || 6, .5) : 0, ang0 = Math.atan(tA + kE), ang = prism ? Math.atan(Math.tan(ang0) * (1 + PRISMOFF)) : ang0, tT = prism ? tA * (1 + PRISMOFF) : tA;
        /* le faisceau sort de la lentille à son diamètre (lr), puis s'ouvre : rayon = lr + distance × tan. La fumée suit exactement ce tronc de cône. La source qui éclaire les surfaces reste un point posé sur la lentille : son angle est élargi (kE) et son intensité réduite pour que la tache ait le bon diamètre et le bon éclairement à la distance où l'axe du faisceau touche le décor (r.hitD) — exact là, approché ailleurs */          // avec un prisme le cône s'élargit pour contenir les copies
        if (o.pix && o.pix.src && LEDW){ if (!LEDW.pixel(o, r, _c, ty.pixels || (ty.kind === 'bar' ? 10 : 1))) LEDW.unpixel(r); } else if (r.pixTex) LEDW.unpixel(r);          /* 4.74.0 : pixel mapping — la couleur vient de l'image d'un mur LED */
        if (!HIL.has(o.id)){ const cw = FC.wheel ? FL.wheel[clamp(Math.round(fv('cw', 0)), 0, FL.wheel.length - 1)] : null, cto = FC.cto ? clamp(fv('cto', 0), 0, 1) : 0; if (cw && cw[1]) _c.multiply(cw[1]); if (FL.ctoK){ if (cto > .001 || Math.abs(FL.ctoK[0] - FL.cct) > 50) _c.multiply(ctFilter(FL.ctoK[0] + (FL.ctoK[1] - FL.ctoK[0]) * cto, FL.cct, _cf)); } else if (cto > .001) _c.multiply(_cf.setRGB(1, 1, 1).lerp(CTOF, cto)); }          /* fiche GDTF en kelvins : la teinte suit la température annoncée, par rapport à celle de la source */          // filtres : ils multiplient la lumière          // l'iris resserre le faisceau sans changer son intensité : il coupe du flux, pas de la densité
        const gobo = FC.gobo ? FL.cell(clamp(Math.round(fv('gobo', 0)), 0, FL.gobos.length - 1)) : 0, bl = FC.blades ? [fv('b1', 0), fv('b2', 0), fv('b3', 0), fv('b4', 0)] : null, fxAct = lh > 0 || gobo > 0 || prism > 0 || (bl && (bl[0] > .001 || bl[1] > .001 || bl[2] > .001 || bl[3] > .001));
        if (fxAct && dim > .002){ if (r.fxI == null && FXFREE.length) r.fxI = FXFREE.pop(); } else fxFree(r);
        if (r.fxI != null){ const U = r.bm.uniforms, foc = ty.kind === 'fresnel' ? .4 : clamp(fv('focus', 0), 0, 1), spin = fv('gobos', 0), gr = (fv('gobor', 0) + (spin ? (UI.t || 0) * spin * 360 : 0)) * D2R, k0 = r.fxI * 24, F = FXDATA, tn = Math.tan(ang0), psp = fv('prisms', 0), pr = (fv('prismr', 0) + (psp ? (UI.t || 0) * psp * 360 : 0)) * D2R;
          const rt = _v2.set(1, 0, 0); if (r.yoke) rt.applyAxisAngle(UP, pan * D2R); else rt.applyQuaternion(r.head.quaternion);          // la droite de l'appareil : l'axe de bascule de la tête
          F[k0] = rt.x; F[k0 + 1] = rt.y; F[k0 + 2] = rt.z; F[k0 + 3] = lh > 0 ? tA : tn; U.fxRt.value.copy(rt); U.fxDir.value.copy(_d); U.fxTan.value = Math.max(tA, 1e-4); U.fxG.value.set(gobo, gr, foc); U.fxP.value.set(prism, pr, PRISMOFF); F[k0 + 20] = prism; F[k0 + 21] = pr; F[k0 + 22] = PRISMOFF; F[k0 + 23] = lh;
          for (let i = 0; i < 4; i++){ const ins = bl ? clamp(bl[i], 0, 1) : 0, a = (90 - i * 90 + (bl ? clamp(fv('b' + (i + 1) + 'r', 0), -45, 45) + fv('brot', 0) : 0)) * D2R, nx = Math.cos(a), ny = Math.sin(a), d = ins > .001 ? 1 - 2 * ins : 9, q = k0 + 4 + i * 4;          // couteau 1 en haut, 2 à droite, 3 en bas, 4 à gauche
            F[q] = nx; F[q + 1] = ny; F[q + 2] = d; F[q + 3] = i === 0 ? gobo : i === 1 ? gr : i === 2 ? foc : 0; U['fxB' + (i + 1)].value.set(nx, ny, d); }
          FXD.needsUpdate = true; U.fxOn.value = lh > 0 ? 0 : 1; } else r.bm.uniforms.fxOn.value = 0;
        bN.getWorldPosition(_v); if (r.fxI != null) r.bm.uniforms.fxO.value.copy(_v).addScaledVector(_d, -lr / Math.max(tA, 1e-4)); r.light.position.copy(_v).addScaledVector(_d, .02);
        r.light.target.position.copy(_v).addScaledVector(_d, 10); r.light.target.updateMatrixWorld();
        r.light.color.copy(_c); r.light.angle = Math.min(1.5, ang * 1.05);
        /* 4.106 (GDTF lot 1) : la fiche donne deux angles — BeamAngle (là où l'éclairement tombe à la moitié) et FieldAngle (là où il tombe au dixième). Le cône va jusqu'au champ et s'adoucit de façon à passer par la moitié à l'angle de faisceau. */
        if (ty.fk > 1 && r.fxI == null && !prism){ const aO = Math.min(1.5, Math.atan(Math.tan(Math.min(zoom * ty.fk, 170) * D2R / 2) * iris + kE)), ci = Math.min(1, 2 * Math.cos(Math.min(ang0, aO)) - Math.cos(aO)); r.light.angle = aO; r.light.penumbra = clamp(1 - Math.acos(ci) / aO, 0, 1); } r.light.intensity = dim * dispI(candela(ty.lumens, zoom) * (kE > 0 && !(lh > 0 && r.fxI != null) ? (tA / (tA + kE)) * (tA / (tA + kE)) : 1));          /* source en ligne : l'éclairement est calculé lampe par lampe dans le shader, pas de correction ici */
        // le faisceau s'arrête sur le premier obstacle rencontré dans son axe (décor, praticable, mur, sol) : il ne traverse plus les objets
        const L0 = _d.y < -.05 ? Math.min(18, (_v.y + 1.5) / -_d.y) : 16, ok_ = (_v.x * 50 | 0) + ',' + (_v.y * 50 | 0) + ',' + (_v.z * 50 | 0) + ',' + (_d.x * 400 | 0) + ',' + (_d.y * 400 | 0) + ',' + (_d.z * 400 | 0);
        if (r.occN === undefined) r.occN = Math.random() * 20 | 0; const due = s => { if (!(UI.t - (r.occT || 0) < s + r.occN * .004)){ r.occT = UI.t; return true; } return false; }, moved = r.occK !== ok_ + '|' + (ang * 500 | 0), shd = r.light.castShadow; r.occK = ok_ + '|' + (ang * 500 | 0);
        // ombre réelle (surfaces et fumée) pour les projecteurs qui en portent une : la carte n'est recalculée que si l'appareil bouge, et de temps en temps pour suivre le décor
        if (shd){ if (moved || !r.light.shadow.map || due(.13)) r.light.shadow.needsUpdate = true; r.occD = null; if (r.occI != null) occFree(r); if (lr + lh > 0 && (moved || !(UI.t - r.hitT < .3))){ r.hitT = UI.t; const h = hitAlong(_v, _d, L0, Math.max(.3, r.selfNear || 0)); r.hitD = h ? h.distance : L0; } } else { if (moved || due(.33)){ const h = hitAlong(_v, _d, L0, Math.max(.3, r.selfNear || 0)); r.occD = h ? h.distance : null; r.hitD = h ? h.distance : L0; r.occRid = !!(h && isRid(h.object)); } if (dim > .002 && (moved || !r.occOK || UI.t - (r.occT2 || 0) > .5 + r.occN * .01 || UI.t < (r.occT2 || 0))) OCCQ.push([!r.occOK ? -2 : moved ? -1 : r.occT2, r, _v.clone(), _d.clone(), ang, L0]); }
        const own = !UI.noOcc && !shd && r.occOK && r.occI != null; r.srcR = lr + lh; r.light.decay = 2 + ((r.fxI != null ? (r.fxI + 1) * 1000 : 0) + (own ? r.occI + 1 : 0)) * 1e-5;
        { const u = r.bm.uniforms, mp = shd && r.light.shadow.map; u.shOn.value = mp || own ? 1 : 0; if (mp){ u.shMap.value = mp.texture; u.shMat.value.copy(r.light.shadow.matrix); u.shR.value.set(0, 0, 1, 1); } else if (own){ u.shMap.value = OCCA.texture; u.shMat.value.copy(r.occM); u.shR.value.copy(r.occR); } }
        if (moved || !(UI.t - (r.ridT || 0) < .3) || UI.t < (r.ridT || 0)){ r.ridT = UI.t; r.ridB = ridBlock(r, _v, _d, Math.max(.35, r.selfNear || 0)); r.ridC = S.haze > 0 ? ridRect(r, _v, _d, L0, ang) : null; }          /* 4.88 : un rideau tout contre la lentille */
        const rb = r.ridB != null, cut = !rb && !shd && r.occD != null && r.occD < L0 - .05, L = rb ? r.ridB + .02 : cut && !own ? r.occD + .03 : L0, tH = ty.fk > 1 && r.fxI == null && !prism ? Math.tan(Math.min(zoom * ty.fk, 170) * D2R / 2) * iris : tT /* 4.109 : dans la fumée aussi le cône va jusqu'à l'angle de champ de la fiche (comme la lumière sur les surfaces depuis la 4.106) ; le même flux étalé sur une section plus large : densité réduite d'autant */, R = lr + lh + tH * L; r.bm.uniforms.fade.value = rb || (cut && !own) ? 0 : 1; r.light.distance = rb ? r.ridB + .06 : cut && !own ? (r.occRid ? r.occD + .2 : r.occD * 1.6 + .5) : 0;          /* sans carte d'ombre pour cet appareil : derrière un rideau la lumière s'arrête au rideau (ailleurs elle garde 60 % de marge, l'obstacle pouvant être petit) */ if (rb) r.hitD = r.ridB;
        { const u = r.bm.uniforms, c = UI.noRid ? null : r.ridC; u.rdOn.value = c ? 1 : 0; if (c){ u.rdP.value.fromArray(c.P); u.rdC.value.fromArray(c.C); u.rdU.value.fromArray(c.U); u.rdY.value.fromArray(c.Y); } }
        r.beam.position.copy(_v); r.beam.quaternion.setFromUnitVectors(DOWN, _d); r.beam.scale.set(R, L, R);
        r.bm.uniforms.amount.value = dim * S.haze * BEAMK * clamp(Math.sqrt((ty.lumens || 8000) / 8000), .5, 2.3) * iris * iris * (prism ? (1 + PRISMOFF) * (1 + PRISMOFF) : 1) * (tH > tT ? (tT / tH) * (tT / tH) : 1); /* la fumée suppose le flux étalé sur toute la section du cône : l'iris (qui coupe du flux sans le concentrer) et le prisme (cône élargi) sont compensés pour que la densité reste juste */ r.bm.uniforms.scl.value.set(R, L); r.bm.uniforms.lnH.value = lh / Math.max(R, 1e-4); r.bm.uniforms.a0.value = r.bm.uniforms.lnH.value + Math.max(.03, lr / Math.max(R, 1e-4)); r.bm.uniforms.color.value.copy(_c);
        if (r.lbeams){ const show = r.beam.visible, n = r.lbeams.length, fl = x => clamp(Math.sqrt(x / 8000), .5, 2.3), A1 = r.bm.uniforms.amount.value / fl(ty.lumens || 8000) * fl((ty.lumens || 8000) / n) /* chaque sortie porte sa part du flux */, q = r.lampMats && r.lmean > 1e-4 ? 1 / r.lmean : 0, lc = dx && dx.lcol; r.beam.visible = false;
          for (let l = 0; l < n; l++){ const mb = r.lbeams[l], rel = r.lampMats && r.lrel ? r.lrel[l] * q : 1; mb.visible = show && rel > .002; if (!mb.visible) continue; const nd = r.gBeams[l]; nd.getWorldPosition(mb.position); _v2.set(0, 0, -1).transformDirection(nd.matrixWorld); mb.quaternion.setFromUnitVectors(DOWN, _v2); mb.scale.set(R, L, R);
            const u = mb.material.uniforms; u.amount.value = A1 * rel; if (lc) u.color.value.setRGB(lc[l * 3], lc[l * 3 + 1], lc[l * 3 + 2], THREE.SRGBColorSpace); else u.color.value.copy(_c); } }
        r.lensMat.color.copy(_c).multiplyScalar(dim * 6); r.lensMat.opacity = Math.min(1, dim * 8); if (r.lampMats){ const q = r.lmean > 1e-4 ? dim / r.lmean : 0, lc = dx && dx.lcol; for (let l = 0; l < r.lampMats.length; l++){ const mt = r.lampMats[l], b = q * (r.lrel ? r.lrel[l] : 1); if (lc) mt.color.setRGB(lc[l * 3], lc[l * 3 + 1], lc[l * 3 + 2], THREE.SRGBColorSpace); else mt.color.copy(_c); mt.color.multiplyScalar(b * 6); mt.opacity = Math.min(1, b * 8); } } if (r.pixTex) r.lensMat.color.setScalar(Math.min(3, dim * 4));          /* barre pilotée en vidéo : chaque pixel garde sa couleur */
        // halo de lentille : d'autant plus fort que le projecteur regarde la caméra
        { const cam = A.camera, dist = _fl.copy(cam.position).sub(_v).length(), f = cam.isPerspectiveCamera ? Math.max(0, _fl.normalize().dot(_d)) : 0, k = dim * (.12 + .88 * Math.pow(f, 5)); r.flare.visible = k > .03 && A.quality !== 'basse';
          if (r.flare.visible){ const sz = (.35 + 1.9 * k) * Math.min(3.2, .3 + dist * .085) * (ty.kind === 'blinder' ? 1.5 : 1); r.flare.position.copy(_v).addScaledVector(_d, .06); r.flare.scale.set(sz * 1.5, sz, 1); r.flare.material.color.copy(_c).multiplyScalar(Math.min(1.3, k * 1.25)); } }
      } else { r.lensMat.color.set('#000'); r.lensMat.opacity = 0; r.flare.visible = false; if (r.lampMats) for (const mt of r.lampMats){ mt.color.set('#000'); mt.opacity = 0; } if (r.lbeams) for (const mb of r.lbeams) mb.visible = false; }
    } else if (ty.cat === 'vid'){
      const want = live && o.on !== false; if (want){ if (r.vpI == null && VPFREE.length){ r.vpI = VPFREE.pop(); r.vpBl = true; r.vpOK = false; } nvp++; } else if (r.vpI != null) vpFree(r); const on = want && r.vpI != null;          /* une couche et une case par projecteur allumé, 16 au plus */
      const md = MEDIA.get(o.id);
      if (r.dirty || (on && (o.content === 'video' || o.content === 'cam' || o.content === 'ecran' || o.content === 'ndi') && md?.el && !md.el.paused)){
        dirOf(o.pan, o.tilt, _d); r.head.getWorldPosition(_v); r.head.lookAt(_v2.copy(_v).add(_d)); if (o.portrait) r.head.rotateZ(Math.PI / 2);          /* portrait : l'appareil est couché sur le côté */
        if (r.dirty){
          const G = r.geom = vpGeom(o, ty, r), hd = G.op.T;
          if (r.vpLensG) r.vpLensG.position.set(-G.op.lsh * .0009, G.op.lsv * .0009, 0);          /* l'optique glisse devant le corps (déplacement indicatif : 50 % = 4,5 cm), le corps ne bouge pas */
          r.light.position.copy(G.src).addScaledVector(G.d, .3); r.light.target.position.copy(G.src).addScaledVector(G.d, 10); r.light.target.updateMatrixWorld();
          r.light.angle = Math.atan(hd); const sr = (1 / G.th) * (ty.res[1] / ty.res[0] / G.th);
          r.light.intensity = dispI(ty.lumens / sr) * 1.6 * (o.bright ?? 1);
          // gabarit de projection
          const cn = G.cn;
          const p = r.frust.geometry.attributes.position; let q = 0; const put = (a, b) => { p.setXYZ(q++, a.x, a.y, a.z); p.setXYZ(q++, b.x, b.y, b.z); };
          for (let i = 0; i < 4; i++){ put(G.src, cn[i]); put(cn[i], cn[(i + 1) % 4]); } p.needsUpdate = true;
        }
        const dg = r.dirty; drawContent(r); r.dirty = false; if (on){ r.vpBl = true; if (dg) r.vpOK = false; }
      }
      if (on){ if (r.vpBl || r.tex.version !== r.vpTv){ r.vpTv = r.tex.version; vpBlit(r); } if (!r.vpOK || !(UI.t - (r.vpT || 0) < .4) || UI.t < (r.vpT || 0)){ if (!VPQ.includes(r)) VPQ.push(r); } }
      r.light.visible = on && r.vpOK; r.light.castShadow = false; r.light.map = null; r.light.decay = on ? 2 + (VPROW + r.vpI + 1) * 1000 * 1e-5 : 2;
      r.lensMat.color.set(on ? '#dfe8ff' : '#000'); r.lensMat.opacity = on ? 1 : 0; r.frust.visible = UI.sel.includes(o.id) || (UI.cov && o.on !== false);
    } else if (ty.cat === 'son'){
      if (r.dirty){
        dirOf(o.pan, o.tilt, _d); r.root.updateMatrixWorld(); r.head.getWorldPosition(_v); r.head.lookAt(_v2.copy(_v).add(_d));
        const p = r.cov.geometry.attributes.position, L = 12, hd = Math.min(170, ty.hd) * D2R / 2, vd = Math.min(170, ty.vd) * D2R / 2;
        const rt = new THREE.Vector3().crossVectors(_d, UP); if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize(); const up = new THREE.Vector3().crossVectors(rt, _d);
        const cn = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => _v.clone().addScaledVector(_d, L).addScaledVector(rt, a * Math.tan(hd) * L).addScaledVector(up, b * Math.tan(vd) * L));
        let q = 0; const put = (a, b) => { p.setXYZ(q++, a.x, a.y, a.z); p.setXYZ(q++, b.x, b.y, b.z); };
        for (let i = 0; i < 4; i++){ put(_v, cn[i]); put(cn[i], cn[(i + 1) % 4]); } p.needsUpdate = true; r.dirty = false;
      }
      r.cov.visible = ty.kind !== 'sub' && (UI.cov || UI.sel.includes(o.id));
    } else if (r.dirty){ r.head.rotation.y = (o.yaw || 0) * D2R; r.dirty = false; }
    if (r.boxh.visible) r.boxh.update();
  }
  if (splTimer > 0 && (splTimer -= dt) <= 0){ splMap(); if (UI.tab === 'doc') syncDoc(); }
  if (gizmo.object) gizmo.camera = A.camera;
  drawLabels();
}

// ============================================================ sélection, pose, visée
let gizmo, gizmoHelper, gizmoR = null;
function select(ids, add){ if (ids && ids.length && window.PONTS && PONTS.sel) PONTS.select(null, true);
  if (ids.length) A.selectCurtain?.(-1);
  UI.sel = add ? [...new Set([...UI.sel, ...ids])] : ids;
  for (const [id, r] of RT) r.boxh.visible = UI.sel.includes(id);
  const p = byId(UI.sel[UI.sel.length - 1]);
  if (p && !p.locked && !p.hidden && A.mode !== 'walk'){ gizmo.attach(RT.get(p.id).root); setGizmoMode(); } else gizmo.detach();
  if (UI.sel.length && UI.tab !== 'prop' && UI.tab !== 'con' && UI.tab !== 'list') UI.tab = 'prop';
  render(); window.WS?.status(); if (window.PLAN) PLAN.P.dirty = true;
}
function setGizmoMode(){
  const p = byId(UI.sel[UI.sel.length - 1]); if (!p) return;
  const rot = UI.gizmo === 'rotate';                    // « tourner » : l'anneau seul ; sinon flèches de déplacement + anneau de rotation
  gizmo.setMode('translate'); gizmo.showX = gizmo.showY = gizmo.showZ = !rot; if (gizmoR) gizmoR.setSize(rot ? 1.25 : 1.0);
}
function pickObj(ev){
  const m = new THREE.Vector2((ev.clientX - VX()) / VW() * 2 - 1, -(ev.clientY / VH()) * 2 + 1); rc.setFromCamera(m, A.camera); rc.far = 500; rc.near = 0;
  const list = []; for (const r of RT.values()) if (!r.o.hidden && !layHid(r.o) && !r.o.locked && !virt(r.o) && !(window.LAYERS && LAYERS.locked(r.o))) r.root.traverse(o => { if (o.isMesh) list.push(o); });
  const h = rc.intersectObjects(list, false).filter(x => !A.isClipped(x.point)); pickObj.d = h.length ? h[0].distance : Infinity; return h.length ? h[0].object.userData.oid : null;
}
function pickScene(ev, withObjs){
  const m = new THREE.Vector2((ev.clientX - VX()) / VW() * 2 - 1, -(ev.clientY / VH()) * 2 + 1); rc.setFromCamera(m, A.camera); rc.far = 500; rc.near = 0;
  const list = A.pickMeshes.filter(o => o.visible); if (withObjs) for (const r of RT.values()) if (r.t.cat === 'str' && !virt(r.o)) r.head.traverse(o => { if (o.isMesh) list.push(o); });
  return rc.intersectObjects(list, false).find(x => !A.isClipped(x.point)) || null;
}
function nextNum(cat){ const pre = { lum: 0, vid: 500, son: 600, str: 900 }[cat]; let n = pre + 1; const used = new Set(S.objs.map(o => o.n)); while (used.has(n)) n++; return n; }
function defaults(t){
  const o = { id: uid(), type: t.id, name: t.name, pos: [0, 0, 0], hang: null };
  if (t.cat === 'lum') Object.assign(o, { pan: 180, tilt: 30, dim: .8, color: t.color === 'gel' ? '#ffd9a0' : t.color === 'white' ? '#fff0d8' : '#ffffff', zoom: t.zoom[0] + (t.zoom[1] - t.zoom[0]) * .4, fx: 'fixe', speed: .5, fx2: 'fixe', speed2: .5, fx3: 'fixe', speed3: .5, amp: 1, mode: 0, uni: 1, addr: 0, grp: '' }); if (t.cat === 'lum' && t.zdef !== undefined) o.zoom = clamp(t.zdef, t.zoom[0], t.zoom[1]);          /* 4.108 : le zoom au repos est celui que la fiche GDTF donne par défaut */
  if (t.cat === 'vid') Object.assign(o, { pan: 180, tilt: 85, on: true, content: 'mire', throw: Math.round((vpThrow({}, t)[0] + vpThrow({}, t)[1]) / 2 * 100) / 100, bright: 1, ...(t.lenses ? { lens: vpLens({}, t).id } : {}) });
  if (t.cat === 'son') Object.assign(o, { pan: 0, tilt: t.kind === 'wedge' ? 125 : 88, on: true, gain: 0 });
  if (t.cat === 'str'){ o.yaw = 0; if (t.size) o.size = [...t.size]; if (t.len) o.len = t.len; }
  return o;
}
function place(typeId, hit, quiet, init){
  const t = [...S.lib, ...LIB].find(x => x.id === typeId); if (!t) return;
  { const L = libV(); if (L.rec[0] !== typeId){ L.rec = [typeId, ...L.rec.filter(x => x !== typeId)].slice(0, 16); libVSave(); } }          /* « Utilisés récemment » de la bibliothèque */
  if (!quiet) pushUndo(0, 'Poser ' + t.name);
  const o = Object.assign(defaults(t), init || {}), gid = hit.object.userData.gid, n = hit.face ? hit.face.normal.clone().transformDirection(hit.object.matrixWorld) : UP;
  o.n = nextNum(t.cat);
  if (gid === 'ponts' && window.PONTS && PONTS.hangAt(o, hit.object.userData.sid, hit.point.x, hit.point.z)){}
  else if (gid === 'perches'){ o.hang = 'perche'; o.pos = [hit.point.x, 6.0 - .03, A.PERCHES[hit.object.userData.pi].z]; }
  else if (gid === 'gril' || gid === 'charpente' || n.y < -.5){ o.hang = 'fixe'; o.pos = [hit.point.x, gid === 'gril' ? 6.68 : hit.point.y, hit.point.z]; }
  else o.pos = [hit.point.x, hit.point.y + (n.y > .5 ? 0 : 0), hit.point.z];
  o.pos = o.pos.map(v => Math.round(v * 100) / 100);
  if (t.cat === 'lum'){ o.addr = freeAddr(o.uni, t.modes[0][1]); if (!o.hang) o.tilt = 120; if (o.pos[2] > 0 && t.cat === 'lum') o.pan = 180; else o.pan = 0; if (o.hang && o.pos[2] > 0){ o.pan = 180; o.tilt = 45; } }
  if (t.cat === 'vid' && !o.hang) o.tilt = 90;
  if (t.cat === 'str' && t.kind === 'truss'){ o.hang = o.hang || null; }
  if (t.zoff && !o.hang){ o.pos[1] = Math.round((o.pos[1] + t.zoff) * 100) / 100; o.hang = 'fixe'; }
  if (t.kind === 'circtruss' && CERC){ o.hang = null; delete o.sid; delete o.pi; if (init && init.circ) o.circ = { ...init.circ }; CERC.cfg(o); o.w = CERC.info(o).kg ?? 0; if (!(o.pos[1] > .05)) o.pos[1] = 4; }          /* 4.82 : un cercle arrive tel que le catalogue le propose, à 4 m ; sa fenêtre s'ouvre (la règle de découpe y est dite) */
  S.objs.push(o); build(o);
  /* 4.72.1 (demande de Benjamin) : poser un appareil n'enclenche PLUS le mode spectacle. Il ne s'allume que par son bouton (barre du haut, menu Affichage, pupitre) ou sur demande explicite à l'assistant. */
  if (quiet) return o;
  touch(); select([o.id]); if (t.kind === 'circtruss' && CERC) CERC.open(o.id); return o;
}
// ---------------------------------------------------------------- pose en série : n objets au même écartement le long d'une ligne
// a, b : [x, z]. n objets de a à b compris ; ou, si pas > 0, un objet tous les « pas » mètres en partant de a.
function seriePts(a, b, n = UI.serie, pas = UI.serieStep){
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (pas > 0){ n = Math.min(60, Math.floor(L / pas + 1e-6) + 1); const ux = L ? (b[0] - a[0]) / L : 0, uz = L ? (b[1] - a[1]) / L : 0; return Array.from({ length: n }, (_, i) => [a[0] + ux * pas * i, a[1] + uz * pas * i]); }
  n = Math.max(1, Math.min(60, Math.round(n))); if (n === 1 || L < 1e-6) return [[a[0], a[1]]];
  return Array.from({ length: n }, (_, i) => [a[0] + (b[0] - a[0]) * i / (n - 1), a[1] + (b[1] - a[1]) * i / (n - 1)]);
}
// ---------------------------------------------------------------- aimant : un appareil qu'on amène sur une perche ou un pont s'y accroche (comme dans ScenoFactory)
// R : rayon de l'aimant en mètres. use3d : la hauteur compte aussi (flèches de la vue 3D) ; sinon seul le plan compte (glisser dans le plan technique).
const magnetOk = o => { const t = typeOf(o); return t.cat === 'lum' || t.cat === 'vid' || (t.cat === 'son' && t.kind !== 'sub' && t.kind !== 'wedge'); };
const realY = o => o.pos[1] + (o.hang === 'perche' ? A.percheDeltaAt(o.pos[2]) : 0);
function supportNear(x, y, z, R, use3d){ let best = null, bd = R;
  const pn = window.PONTS && PONTS.nearest ? PONTS.nearest(x, y, z, R, use3d) : null; if (pn){ best = pn; bd = pn.d; }
  A.PERCHES.forEach((P, i) => { if (P.off) return; const hl = A.percheLen(i) / 2, cx = A.percheX(i), px = Math.max(cx - hl, Math.min(cx + hl, x)), dp = Math.hypot(x - px, z - P.z), d = use3d ? Math.hypot(dp, y - (P.y - .03)) : dp; if (d < bd){ bd = d; best = { t: 'perche', pi: i, x: px, z: P.z, d }; } });
  return best; }
// list : [[objet, état d'origine { hang, sid, pi, y }]]. Hors de portée de tout support, l'objet retrouve son état d'origine s'il n'était pas suspendu ; s'il l'était, il devient une accroche fixe à sa hauteur.
function magnet(list, R, off, use3d){ let n = 0; for (const [o, og] of list){ if (!magnetOk(o) || o.locked) continue; const was = o.hang + '|' + (o.sid || '') + '|' + (o.pi ?? '');
    const b = off ? null : supportNear(o.pos[0], realY(o), o.pos[2], R, use3d);
    if (b && b.t === 'pont'){ o.hang = 'pont'; o.sid = b.sid; delete o.pi; o.pos = [b.x, b.y, b.z].map(v => Math.round(v * 1000) / 1000); }
    else if (b){ o.hang = 'perche'; o.pi = b.pi; delete o.sid; o.pos = [Math.round(b.x * 1000) / 1000, 6.0 - .03, b.z]; }
    else if (o.hang === 'pont' || o.hang === 'perche'){ const hung0 = og && (og.hang === 'pont' || og.hang === 'perche'); if (og && !hung0){ o.hang = og.hang || null; o.pos[1] = og.y; } else { o.pos[1] = Math.round(realY(o) * 1000) / 1000; o.hang = 'fixe'; } delete o.sid; delete o.pi; }
    if (was !== o.hang + '|' + (o.sid || '') + '|' + (o.pi ?? '')){ n++; const r = RT.get(o.id); if (r) r.dirty = true; } } return n; }
const magState = o => ({ hang: o.hang, sid: o.sid, pi: o.pi, y: o.pos[1] });
function magSay(list){ const ch = list.filter(([o, og]) => og && (og.hang !== o.hang || og.sid !== o.sid || og.pi !== o.pi)); if (!ch.length) return; const o = ch[0][0], where = o.hang === 'pont' ? 'accroché à ' + (window.PONTS ? PONTS.nameOf(o.sid) : 'un pont') : o.hang === 'perche' ? 'accroché à la perche ' + ((o.pi ?? 0) + 1) : o.hang === 'fixe' ? 'décroché (accroche fixe, hauteur gardée)' : 'posé au sol';
  toast(ch.length > 1 ? `${ch.length} appareils : ${where}.` : `${o.name} : ${where}.`); }
// la perche la plus proche d'un point du plan, si le point tombe dessus (à tol mètres près)
function percheNear(x, z, tol = .35){ let best = -1, bd = tol; A.PERCHES.forEach((P, i) => { if (P.off) return; const d = Math.abs(P.z - z), hl = A.percheLen(i) / 2, cx = A.percheX(i); if (d < bd && x > cx - hl - tol && x < cx + hl + tol){ bd = d; best = i; } }); return best; }
// où l'objet se pose quand on vise un point du plan : sous la perche pi, sinon sur le sol, le plateau ou un gradin
function hitAt(x, z, pi = -1){
  if (pi >= 0) return { point: new THREE.Vector3(x, 0, A.PERCHES[pi].z), object: { userData: { gid: 'perches', pi } }, face: null };
  { const pn = window.PONTS?.near(x, z); if (pn) return { point: new THREE.Vector3(pn.x, pn.y, pn.z), object: { userData: { gid: 'ponts', sid: pn.id } }, face: null }; }
  rc.set(_v.set(x, 60, z), DOWN); rc.far = 200; rc.near = 0; let h = null;
  for (const q of rc.intersectObjects(A.pickMeshes.filter(o => o.visible && !['perches', 'gril', 'charpente'].includes(o.userData.gid)), false)){ if (q.point.y > 3 || !q.face || q.face.normal.clone().transformDirection(q.object.matrixWorld).y < .5) continue; if (!h || q.point.y > h.point.y) h = q; }
  return h || { point: new THREE.Vector3(x, 0, z), object: { userData: {} }, face: null };
}
// ---------------------------------------------------------------- praticables en bloc : un rectangle rempli de modules
const blkType = id => { const t = id && [...S.lib, ...LIB].find(x => x.id === id); return t && t.kind === 'riser' && !t.shape && t.size && t.size[0] >= 1 ? t : null; };
const blkMod = t => UI.blkRot ? [t.size[1], t.size[0]] : [t.size[0], t.size[1]];
// aimant : le coin de départ se colle au bord d'un praticable voisin
function blkSnap(p){ const q = [Math.round(p[0] * 20) / 20, Math.round(p[1] * 20) / 20]; let bx = .25, bz = .25;
  for (const o of S.objs){ const t = typeOf(o); if (t.kind !== 'riser' || !o.size) continue; const r = Math.abs(((o.yaw || 0) % 180 + 180) % 180 - 90) < 1, w = (r ? o.size[1] : o.size[0]) / 2, d = (r ? o.size[0] : o.size[1]) / 2;
    for (const e of [o.pos[0] - w, o.pos[0] + w]) if (Math.abs(e - p[0]) < bx){ bx = Math.abs(e - p[0]); q[0] = e; } for (const e of [o.pos[2] - d, o.pos[2] + d]) if (Math.abs(e - p[1]) < bz){ bz = Math.abs(e - p[1]); q[1] = e; } }
  return q; }
// les modules qui remplissent le rectangle tracé de a vers b (au moins un), ou un bloc colonnes × rangées centré sur a si b est absent
function blkCells(t, a, b){ const [mw, md] = blkMod(t); let nx, nz, sx = 1, sz = 1;
  if (b){ nx = Math.max(1, Math.min(40, Math.round(Math.abs(b[0] - a[0]) / mw))); nz = Math.max(1, Math.min(40, Math.round(Math.abs(b[1] - a[1]) / md))); sx = b[0] < a[0] ? -1 : 1; sz = b[1] < a[1] ? -1 : 1; }
  else { nx = Math.max(1, Math.min(40, Math.round(UI.blkCols))); nz = Math.max(1, Math.min(40, Math.round(UI.blkRows))); a = blkSnap([a[0] - nx * mw / 2, a[1] - nz * md / 2]); }
  const pts = []; for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) pts.push([a[0] + sx * (i + .5) * mw, a[1] + sz * (j + .5) * md]);
  return { pts, nx, nz, w: nx * mw, d: nz * md, mw, md, x0: Math.min(a[0], a[0] + sx * nx * mw), z0: Math.min(a[1], a[1] + sz * nz * md) }; }
function placeBlock(typeId, cells, base){
  const t = blkType(typeId); if (!t || !cells.pts.length) return [];
  pushUndo(0, `Poser ${cells.pts.length} × ${t.name}`); const used = new Set(S.objs.map(o => o.grp)); let k = 1; while (used.has('Scène ' + k)) k++;
  const h = Math.max(.2, Math.min(1.6, +UI.blkH || t.size[2])), out = []; base = base || hitAt(cells.pts[0][0], cells.pts[0][1]);
  for (const [x, z] of cells.pts){ const o = place(typeId, { point: new THREE.Vector3(x, base.point.y, z), object: { userData: {} }, face: null }, true, { size: [t.size[0], t.size[1], h], yaw: UI.blkRot ? 90 : 0, grp: 'Scène ' + k }); if (o) out.push(o); }
  touch(); select(out.map(o => o.id)); toast(`${out.length} praticable${out.length > 1 ? 's' : ''} : ${fmt(cells.w, 1)} × ${fmt(cells.d, 1)} m à ${Math.round(h * 100)} cm (groupe « Scène ${k} »).`); return out;
}
// ---------------------------------------------------------------- habiller une scène : jupe, garde-corps, escalier sur le pourtour d'un groupe de praticables
// rend les tronçons de bord extérieur : { side: 'avant' | 'arriere' | 'jardin' | 'cour', f (coordonnée fixe), a, b, h, y }
function stageEdges(mods){ const U = .5, M2 = new Map(), r2 = v => Math.round(v * 100) / 100;
  for (const o of mods){ const rot = Math.abs(((o.yaw || 0) % 180 + 180) % 180 - 90) < 1, w = rot ? o.size[1] : o.size[0], d = rot ? o.size[0] : o.size[1], x0 = r2(o.pos[0] - w / 2), x1 = r2(o.pos[0] + w / 2), z0 = r2(o.pos[2] - d / 2), z1 = r2(o.pos[2] + d / 2), h = o.size[2], y = o.pos[1];
    const add = (ori, f, a, b, side) => { for (let u = a; u < b - 1e-6; u = r2(u + U)){ const k = ori + '|' + f + '|' + u, e = M2.get(k); if (e) e.n++; else M2.set(k, { n: 1, ori, f, u, side, h, y }); } };
    add('h', z0, x0, x1, 'arriere'); add('h', z1, x0, x1, 'avant'); add('v', x0, z0, z1, 'jardin'); add('v', x1, z0, z1, 'cour'); }
  const es = [...M2.values()].filter(e => e.n === 1).sort((p, q) => p.side.localeCompare(q.side) || p.f - q.f || p.u - q.u), runs = [];
  for (const e of es){ const l = runs[runs.length - 1]; if (l && l.side === e.side && l.f === e.f && Math.abs(l.b - e.u) < 1e-6 && l.h === e.h && l.y === e.y) l.b = r2(e.u + U); else runs.push({ side: e.side, f: e.f, a: e.u, b: r2(e.u + U), h: e.h, y: e.y }); }
  return runs; }
// opt : { jupe: [côtés], rail: [côtés], stair: côté ou '' , keep: garder l'habillage existant }
/* la scène en praticables de 2 × 1 m, centrée sur l'axe : la fenêtre « Scène en praticables » et l'assistant (poser_scene) passent par ici */
function makeScene(W, D, H, zf, dr){ const keep = [UI.blkH, UI.blkRot]; UI.blkH = H; UI.blkRot = false; const t = blkType('prat'), nx = Math.max(1, Math.round(W / t.size[0])), nz = Math.max(1, Math.round(D / t.size[1])), x0 = -nx * t.size[0] / 2, out = placeBlock('prat', blkCells(t, [x0, zf], [x0 + nx * t.size[0], zf - nz * t.size[1]])); [UI.blkH, UI.blkRot] = keep; if (out.length && dr && (dr.jupe.length || dr.rail.length || dr.stair)) dressStage(out[0].grp, dr); return out; }
function dressStage(grp, opt){
  const mods = S.objs.filter(o => { const t = typeOf(o); return t.kind === 'riser' && !t.shape && o.size && (grp ? o.grp === grp : true) && !o.dress; }); if (!mods.length){ toast('Sélectionne d\'abord un praticable de la scène à habiller.', true); return []; }
  pushUndo(0, 'Habiller la scène'); if (!opt.keep){ const old = S.objs.filter(o => o.dress && o.grp === (grp || mods[0].grp)); for (const o of old){ unbuild(o.id); } S.objs = S.objs.filter(o => !old.includes(o)); }
  const runs = stageEdges(mods), g = grp || mods[0].grp || '', out = [], at = (x, y, z) => ({ point: new THREE.Vector3(x, y, z), object: { userData: {} }, face: null }), N = { avant: [0, 1], arriere: [0, -1], jardin: [-1, 0], cour: [1, 0] };
  const put = (id, x, y, z, init) => { const o = place(id, at(x, y, z), true, { grp: g, dress: 1, ...init }); if (o){ o.pos = [x, y, z].map(v => Math.round(v * 1000) / 1000); const r = RT.get(o.id); if (r) r.dirty = true; out.push(o); } return o; };
  const P = (r, u, off) => { const n = N[r.side]; return r.side === 'avant' || r.side === 'arriere' ? [u + n[0] * off, r.f + n[1] * off] : [r.f + n[0] * off, u + n[1] * off]; }, yawE = r => ({ avant: 0, arriere: 180, cour: 90, jardin: -90 })[r.side];
  let hole = null;          // l'ouverture laissée dans le garde-corps devant l'escalier
  if (opt.stair){ const c = runs.filter(r => r.side === opt.stair).sort((p, q) => (q.b - q.a) - (p.b - p.a))[0]; if (c){ const w = Math.min(1, c.b - c.a), m = Math.round((c.a + c.b) / 2 * 2) / 2, [x, z] = P(c, m, 0), n = N[c.side]; put('escalier', x, c.y, z, { size: [w, 1, c.h], yaw: Math.round(Math.atan2(n[0], n[1]) * R2D) }); hole = { r: c, a: m - w / 2, b: m + w / 2 }; } }
  for (const r of runs){
    if (opt.jupe?.includes(r.side)){ const [x, z] = P(r, (r.a + r.b) / 2, .02); put('jupe', x, r.y, z, { size: [r.b - r.a, r.h - .01], yaw: yawE(r) }); }
    if (opt.rail?.includes(r.side)){ const segs = hole && hole.r === r ? [[r.a, hole.a], [hole.b, r.b]] : [[r.a, r.b]]; for (const [a, b] of segs){ let u = a; while (b - u > .49){ const L = Math.min(2, Math.round((b - u) * 2) / 2), [x, z] = P(r, u + L / 2, -.04); put('garde-corps', x, r.y + r.h, z, { len: L, yaw: yawE(r) }); u += L; } } } }
  touch(); select([...mods, ...out].map(o => o.id)); const nb = id => out.filter(o => o.type === id).length;
  toast(`Scène habillée : ${nb('jupe')} jupe(s), ${nb('garde-corps')} garde-corps, ${nb('escalier')} escalier.`); return out;
}
const SIDES = [['avant', 'Avant (public)'], ['jardin', 'Jardin'], ['cour', 'Cour'], ['arriere', 'Arrière']];
const dressForm = (j, r, st) => `<label>Jupe de scène</label><span>${SIDES.map(([k, l]) => `<label style="display:inline-flex;gap:4px;margin-right:10px"><input type="checkbox" data-dj="${k}" ${j.includes(k) ? 'checked' : ''}>${l}</label>`).join('')}</span><label>Garde-corps</label><span>${SIDES.map(([k, l]) => `<label style="display:inline-flex;gap:4px;margin-right:10px"><input type="checkbox" data-dr="${k}" ${r.includes(k) ? 'checked' : ''}>${l}</label>`).join('')}</span><label>Escalier</label><select id="dsSt"><option value="">Aucun</option>${SIDES.map(([k, l]) => `<option value="${k}" ${st === k ? 'selected' : ''}>${l}</option>`).join('')}</select>`;
const dressRead = () => ({ jupe: [...document.querySelectorAll('#modal [data-dj]:checked')].map(e => e.dataset.dj), rail: [...document.querySelectorAll('#modal [data-dr]:checked')].map(e => e.dataset.dr), stair: $('#dsSt')?.value || '' });
const blkTip = c => `${c.nx} × ${c.nz} modules · ${fmt(c.w, 1)} × ${fmt(c.d, 1)} m · ${c.pts.length} praticable${c.pts.length > 1 ? 's' : ''}`;
function placeSeries(typeId, pts, pi = -1, base = null){
  const t = [...S.lib, ...LIB].find(x => x.id === typeId); if (!t || !pts.length) return [];
  pushUndo(0, pts.length > 1 ? `Poser ${pts.length} × ${t.name}` : 'Poser ' + t.name); const out = [];
  for (const [x, z] of pts){ const h = base ? { point: new THREE.Vector3(x, base.point.y, z), object: base.object, face: base.face } : hitAt(x, z, pi); const o = place(typeId, h, true); if (o) out.push(o); }
  snapPerches(); touch(); select(out.map(o => o.id)); if (pts.length > 1) toast(`${out.length} × ${t.name} posés${pts.length > 1 ? ', écart ' + fmt(Math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]), 2) + ' m' : ''}.`); return out;
}
function aimAt(P){
  pushUndo();
  for (const o of selObjs()){ const r = RT.get(o.id); if (o.pan === undefined) continue;
    r.root.updateMatrixWorld(true); r.head.getWorldPosition(_v); _d.copy(P).sub(_v).normalize();
    o.tilt = Math.round(Math.acos(clamp(-_d.y, -1, 1)) * R2D * 10) / 10; o.pan = Math.round(Math.atan2(_d.x, _d.z) * R2D * 10) / 10; r.dirty = true; }
  touch(); refreshProps();
}
function bindCanvas(){
  const cv = A.canvas; let down = null, ser = null;
  // ---- pose en série dans la vue 3D : presser, tirer, relâcher
  const serG = new THREE.Group(), serM = new THREE.MeshBasicMaterial({ color: 0xffd24a, depthTest: false, transparent: true, opacity: .95 }), serGeo = new THREE.SphereGeometry(.09, 12, 8); serG.renderOrder = 999; A.scene.add(serG);
  const tip = document.createElement('div'); tip.id = 'serieTip'; tip.style.cssText = 'position:fixed;z-index:60;pointer-events:none;display:none;background:#1d2027;color:#ffd24a;border:1px solid #ffd24a;border-radius:7px;padding:4px 8px;font:600 12px system-ui,sans-serif;white-space:nowrap'; document.body.appendChild(tip);
  const serOn = () => UI.placing && (UI.serie > 1 || UI.serieStep > 0 || blkType(UI.placing));
  const blkL = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints([0, 1, 2, 3].map(() => new THREE.Vector3())), new THREE.LineBasicMaterial({ color: 0xffd24a, depthTest: false })); blkL.renderOrder = 999; blkL.visible = false; blkL.frustumCulled = false; A.scene.add(blkL);
  const serLine = () => { let a = [ser.h.point.x, ser.h.point.z], b = [ser.end.x, ser.end.z]; if (UI.serieSym){ a = [-b[0], b[1]]; } return [a, b]; };
  const serDraw = e => { if (ser.blk){ const c = blkCells(ser.blk, ser.a, [ser.end.x, ser.end.z]), y = ser.h.point.y + UI.blkH;
      while (serG.children.length < c.pts.length) serG.add(new THREE.Mesh(serGeo, serM)); serG.children.forEach((m, i) => { m.visible = i < c.pts.length; if (m.visible) m.position.set(c.pts[i][0], y, c.pts[i][1]); }); serG.visible = true;
      const pa = blkL.geometry.attributes.position; [[c.x0, c.z0], [c.x0 + c.w, c.z0], [c.x0 + c.w, c.z0 + c.d], [c.x0, c.z0 + c.d]].forEach((p, i) => pa.setXYZ(i, p[0], y, p[1])); pa.needsUpdate = true; blkL.visible = true;
      tip.textContent = blkTip(c); tip.style.display = 'block'; tip.style.left = e.clientX + 16 + 'px'; tip.style.top = e.clientY + 16 + 'px'; return; }
    const [a, b] = serLine(), pts = seriePts(a, b), y = ser.pi >= 0 ? A.PERCHES[ser.pi].y - .12 : ser.h.point.y + .1;
    while (serG.children.length < pts.length) serG.add(new THREE.Mesh(serGeo, serM)); serG.children.forEach((m, i) => { m.visible = i < pts.length; if (m.visible) m.position.set(pts[i][0], y, pts[i][1]); }); serG.visible = true;
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]); tip.textContent = `${pts.length} × · ${pts.length > 1 ? 'écart ' + fmt(Math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]), 2) + ' m · ' : ''}ligne ${fmt(L, 2)} m${UI.serieStep > 0 ? '' : ' · molette : quantité'}`; tip.style.display = 'block'; tip.style.left = e.clientX + 16 + 'px'; tip.style.top = e.clientY + 16 + 'px'; };
  const serEnd = () => { serG.visible = false; blkL.visible = false; tip.style.display = 'none'; if (ser){ A.orbit.enabled = ser.o; A.orthoCtl.enabled = ser.oc; } ser = null; };
  cv.addEventListener('pointerdown', e => { if (e.button !== 0 || !serOn() || A.mode === 'walk' || A.measuring) return; const h = pickScene(e, false); if (!h) return;
    const gid = h.object.userData.gid, blk = blkType(UI.placing); let pi = gid === 'perches' ? h.object.userData.pi : -1; if (blk){ if (pi >= 0 || gid === 'gril' || gid === 'charpente') return; } if (pi >= 0) h.point.z = A.PERCHES[pi].z;
    ser = { h, pi, blk, a: blk ? blkSnap([h.point.x, h.point.z]) : null, x: e.clientX, y: e.clientY, end: h.point.clone(), moved: false, o: A.orbit.enabled, oc: A.orthoCtl.enabled }; A.orbit.enabled = A.orthoCtl.enabled = false; }, true);
  addEventListener('pointermove', e => { if (!ser) return; if (Math.hypot(e.clientX - ser.x, e.clientY - ser.y) > 4) ser.moved = true; if (!ser.moved) return;
    rc.setFromCamera(new THREE.Vector2((e.clientX - VX()) / VW() * 2 - 1, -(e.clientY / VH()) * 2 + 1), A.camera); const O = rc.ray.origin, D = rc.ray.direction;
    if (ser.pi >= 0){ const P = A.PERCHES[ser.pi], hl = A.percheLen(ser.pi) / 2, cx = A.percheX(ser.pi), w = _v.set(O.x, O.y - P.y, O.z - P.z), b = D.x, den = 1 - b * b;          // point de la perche le plus proche du rayon
      const x = den < 1e-6 ? ser.end.x : (w.x - b * D.dot(w)) / den; ser.end.set(Math.max(cx - hl, Math.min(cx + hl, x)), ser.h.point.y, P.z); }
    else if (Math.abs(D.y) > 1e-4){ const k = (ser.h.point.y - O.y) / D.y; if (k > 0) ser.end.set(O.x + D.x * k, ser.h.point.y, O.z + D.z * k); }
    serDraw(e); });
  addEventListener('wheel', e => { if (!ser || !ser.moved || UI.serieStep > 0 || ser.blk) return; e.preventDefault(); e.stopPropagation(); UI.serie = Math.max(2, Math.min(60, UI.serie + (e.deltaY < 0 ? 1 : -1))); serDraw(e); const f = document.querySelector('[data-ser="serie"]'); if (f) f.value = UI.serie; }, { capture: true, passive: false });
  addEventListener('pointerup', e => { if (!ser) return; const s = ser, mv = s.moved;
    if (s.blk){ placeBlock(UI.placing, mv ? blkCells(s.blk, s.a, [s.end.x, s.end.z]) : blkCells(s.blk, [s.h.point.x, s.h.point.z]), s.h); down = null; if (!e.shiftKey) UI.placing = null; render(); serEnd(); return; }
    if (mv){ const [a, b] = serLine(); placeSeries(UI.placing, seriePts(a, b), s.pi, s.pi >= 0 ? null : s.h); if (!e.shiftKey){ UI.placing = null; } render(); } serEnd(); }, true);
  addEventListener('keydown', e => { if (ser && e.code === 'Escape') serEnd(); }, true);
  cv.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, b: e.button }; });
  // double-clic sur un objet : l'Atelier s'ouvre sur tous ses réglages
  cv.addEventListener('dblclick', e => { if (A.mode === 'walk' || A.measuring || UI.placing || UI.aiming) return; const id = pickObj(e), cu = A.pickCurtain ? A.pickCurtain(e) : null; if (cu && cu.d < pickObj.d) return void A.selectCurtain(cu.slot); if (!id) return; UI.tab = 'prop'; select([id]); A.toggleConsole(true); const pn = document.querySelector('#console .body, #console'); if (pn) pn.scrollTop = 0; });
  cv.addEventListener('pointerup', e => {
    if (!down || down.b !== 0 || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 4 || A.mode === 'walk' || A.measuring || gizmo.dragging || gizmoR.dragging || window.PONTS?.tl || window.PLUGINS?.busy() || window.DOCK?.cadre) return;
    if (UI.placing){ const h = pickScene(e, false); if (h){ place(UI.placing, h); if (!e.shiftKey){ UI.placing = null; render(); } } return; }
    if (UI.aiming){ const h = pickScene(e, true); if (h) aimAt(h.point); UI.aiming = false; render(); return; }
    let id = pickObj(e); const cu = A.pickCurtain ? A.pickCurtain(e) : null;          // un rideau devant l'objet visé se sélectionne à sa place
    if (cu && cu.d < pickObj.d){ if (UI.sel.length) select([]); A.selectCurtain(cu.slot); return; } A.selectCurtain?.(-1);
    if (id) select(e.shiftKey || e.ctrlKey || e.metaKey ? (UI.sel.includes(id) ? UI.sel.filter(x => x !== id) : [...UI.sel, id]) : [id]);
    else if (UI.sel.length && !e.shiftKey) select([]);
    if (!id && window.DRAW && DRAW.pick3D(e)){ window.PONTS?.select(null); return; } if (id) window.DRAW?.select(null);
    if (!id && window.PONTS) PONTS.pick3D(e); else if (id && window.PONTS) PONTS.select(null);
  });
  for (const el of [A.canvas, document.querySelector('#plan2d')]) el?.addEventListener('pointerdown', () => { const f = document.activeElement; if (f && f !== document.body && f.blur) f.blur(); }, true);
  A.busy = () => !!(UI.placing || UI.aiming || gizmo.dragging || gizmo.axis || gizmoR.dragging || gizmoR.axis);
  addEventListener('keydown', e => {
    if ((e => { const t = e.target; return t.tagName === 'TEXTAREA' || t.isContentEditable || (t.tagName === 'INPUT' && !/^(range|checkbox|radio|button|color|file)$/.test(t.type)); })(e)) return;
    const ctrl = e.ctrlKey || e.metaKey; const code = /^[a-z]$/i.test(e.key) ? 'Key' + e.key.toUpperCase() : e.code;
    if (ctrl && code === 'KeyZ'){ e.preventDefault(); e.shiftKey ? redo() : undo(); return; }
    if (ctrl && code === 'KeyY'){ e.preventDefault(); redo(); return; }
    if (A.mode === 'walk') return;
    if (code === 'Escape'){ if (UI.placing || UI.aiming){ UI.placing = null; UI.aiming = false; render(); } else select([]); }
    if ((code === 'Delete' || code === 'Backspace') && UI.sel.length){ e.preventDefault(); removeSel(); }
    if (ctrl && code === 'KeyD' && UI.sel.length){ e.preventDefault(); duplicate(1, [.5, 0, 0]); }
    if (ctrl && code === 'KeyA'){ e.preventDefault(); select(S.objs.filter(o => !o.hidden && !o.locked).map(o => o.id)); }
    if (!ctrl && code === 'KeyG'){ UI.gizmo = 'translate'; setGizmoMode(); }
    if (!ctrl && code === 'KeyR'){ UI.gizmo = 'rotate'; setGizmoMode(); }
    if (!ctrl && code === 'KeyV' && UI.sel.length){ UI.aiming = true; render(); }
  });
}
function removeSel(){ if (!UI.sel.length) return; pushUndo(0, 'Supprimer ' + UI.sel.length + ' objet(s)'); for (const id of UI.sel){ unbuild(id); mediaDrop(id); } S.objs = S.objs.filter(o => !UI.sel.includes(o.id)); for (const c of S.cues) for (const id of UI.sel) delete c.s[id]; touch(); select([]); }
function duplicate(count, step){
  pushUndo(0, 'Dupliquer'); const src = selObjs(), made = [];
  for (let k = 1; k <= count; k++) for (const o of src){ const c = JSON.parse(JSON.stringify(o)); c.id = uid(); c.pos = [o.pos[0] + step[0] * k, o.pos[1] + step[1] * k, o.pos[2] + step[2] * k]; c.n = nextNum(typeOf(o).cat);
    S.objs.push(c); if (typeOf(c).cat === 'lum') c.addr = freeAddr(c.uni, modeCh(c)); build(c); made.push(c.id); }
  touch(); select(made);
}

// ============================================================ patch DMX
const modeCh = o => { const t = typeOf(o); return (t.modes?.[o.mode || 0] || t.modes?.[0] || ['', 0])[1]; };
function freeAddr(uni, ch){
  if (!ch) return 0; const used = new Uint8Array(514);
  for (const o of S.objs) if (typeOf(o).cat === 'lum' && o.uni === uni && o.addr) for (let i = 0; i < modeCh(o); i++) used[o.addr + i] = 1;
  for (let a = 1; a + ch - 1 <= 512; a++){ let ok = true; for (let i = 0; i < ch; i++) if (used[a + i]){ ok = false; a += i; break; } if (ok) return a; }
  return 0;
}
function conflicts(){
  const bad = new Set(), map = {};
  for (const o of S.objs){ if (typeOf(o).cat !== 'lum' || !o.addr) continue; const ch = modeCh(o); if (o.addr + ch - 1 > 512) bad.add(o.id);
    for (let i = 0; i < ch; i++){ const k = o.uni + ':' + (o.addr + i); if (map[k] && map[k] !== o.id){ bad.add(o.id); bad.add(map[k]); } map[k] = o.id; } }
  return bad;
}
function autoPatch(){ pushUndo(0, 'Patch automatique'); const ls = S.objs.filter(o => typeOf(o).cat === 'lum').sort((a, b) => a.n - b.n); ls.forEach(o => o.addr = 0); let uni = 1; for (const o of ls){ const ch = modeCh(o); if (!ch) continue; let a = freeAddr(uni, ch); if (!a){ uni++; a = freeAddr(uni, ch); } o.uni = uni; o.addr = a; } touch(); render(); toast('Patch recalculé dans l\'ordre des numéros.'); }
const addrStr = o => o.addr ? `${o.uni}.${String(o.addr).padStart(3, '0')}` : '—';

// ============================================================ mémoires
const snap = o => Object.fromEntries(LKEYS.map(k => [k, o[k]]));
// Les mémoires passent par le moteur (prog.js). Depuis l'Atelier : « enregistrer l'état » prend tout l'état visible, et rappeler une mémoire vide d'abord le programmeur.
function recCue(i){ const E = window.ENG; if (!E) return toast('Moteur lumière en cours de chargement.', true); const r = E.store(0, i >= 0 ? i : undefined, { look: true, replace: i >= 0 }); if (r.err) return toast(r.err, true); E.dropProg();
  if (i >= 0) toast(`Mémoire « ${r.name} » mise à jour.`); render(); window.DESK?.sync(); }
function goCue(i, o = {}){ const E = window.ENG; if (!E || !S.cues[i]) return; if (!o.keepProg) E.clearProg(); E.go(0, i, o); syncConsole(); }

// ============================================================ annuler / rétablir / enregistrer
// light = true (pas d'annulation) : les modèles 3D importés, lourds, ne sont pas recopiés à chaque pas — seulement leur référence
const MODELS = new Map(), serialize = light => JSON.stringify({ v: 3, name: S.name, objs: S.objs, cues: S.cues, lib: [...S.lib, ...LIB.filter(t => t.userCat && !S.lib.some(x => x.id === t.id) && S.objs.some(o => o.type === t.id))].map(({ raw, ...t }) => light === true && t.model && t.model.groups ? (MODELS.set(t.id, t.model), { ...t, model: { ref: t.id } }) : t), master: S.master, haze: S.haze, room: A.roomState(), rig: S.rig, audio: S.audio, follow: S.follow, pal: S.pal, salle: A.venue, prog: S.prog, xseq: S.xseq, seqMaster: S.seqMaster, seqName: S.seqName, ...(S.dsk ? { dsk: S.dsk } : {}), sups: S.sups || [], cornerKg: S.cornerKg || {}, safety: S.safety || null, dims: S.dims || [], shapes: S.shapes || [], layers: S.layers || {}, arrays: S.arrays || [], views: S.views || {}, ext: light !== true && window.PLUGINS && PLUGINS.ext ? PLUGINS.ext() : (S.ext || {}), needs: window.PLUGINS ? PLUGINS.needs(S.needs) : (S.needs || []) });          /* 4.76 : ext = le sac des modules (une clé par module), needs = les modules dont ce projet a besoin */          /* 4.80 : un pas d'annulation garde le sac en entier. Avant, les données d'un module « sans rien dedans » (aucune barre LED encore) n'y étaient pas : annuler le premier tracé remettait tous ses réglages à zéro. Le fichier enregistré, lui, ne garde que les modules qui servent. */
function pushUndo(key, label){ const now = performance.now(); if (key && pushUndo.k === key && now - pushUndo.t < 900){ pushUndo.t = now; return; } pushUndo.k = key; pushUndo.t = now; undoStack.push({ s: serialize(true), label: label || ULAB[key] || 'Modification', at: Date.now() }); if (undoStack.length > 100) undoStack.shift(); redoStack.length = 0; UI.dirty = true; UI.rev = (UI.rev || 0) + 1; histChanged(); }
const ULAB = { pcolor: 'Couleur', drag: 'Déplacement' };
function histChanged(){ const u = $('#undoBtn'), r = $('#redoBtn'); if (u){ u.disabled = !undoStack.length; u.title = undoStack.length ? 'Annuler : ' + undoStack[undoStack.length - 1].label + ' (Ctrl+Z)' : 'Rien à annuler'; r.disabled = !redoStack.length; r.title = redoStack.length ? 'Rétablir : ' + redoStack[redoStack.length - 1].label + ' (Ctrl+Y)' : 'Rien à rétablir'; } window.WS?.status(); }
function undo(){ if (!undoStack.length) return toast('Rien à annuler.'); const u = undoStack.pop(); redoStack.push({ s: serialize(true), label: u.label, at: u.at }); loadShow(JSON.parse(u.s), true); UI.dirty = true; UI.rev = (UI.rev || 0) + 1; histChanged(); toast('Annulé : ' + u.label); }
function undoTo(n){ let k = 0; while (undoStack.length > n && k++ < 200){ const u = undoStack.pop(); redoStack.push({ s: serialize(true), label: u.label, at: u.at }); loadShow(JSON.parse(u.s), true); } UI.dirty = true; histChanged(); }
function redo(){ if (!redoStack.length) return toast('Rien à rétablir.'); const u = redoStack.pop(); undoStack.push({ s: serialize(true), label: u.label, at: u.at }); loadShow(JSON.parse(u.s), true); UI.dirty = true; UI.rev = (UI.rev || 0) + 1; histChanged(); toast('Rétabli : ' + u.label); }
const blankShow = () => ({ name: 'Sans titre', objs: [], cues: [], follow: false, salle: { ...A.VOPEN } });
function loadShow(d, keepSel){
  if (!keepSel){ UI.rev = 0; UI.savedRev = 0; UI.savedAt = 0; }          /* 4.79 : un projet qu'on vient d'ouvrir ou de créer n'a rien à enregistrer ; « modifié » se compte en pas d'annulation (UI.rev) depuis le dernier enregistrement (UI.savedRev) */
  gizmo?.detach(); for (const id of [...RT.keys()]) unbuild(id);
  const raws = new Map(S.lib.filter(t => t.raw).map(t => [t.id, t.raw]));
  S.name = d.name || 'Sans titre'; S.objs = d.objs || []; { const known = new Set([...LIB, ...(d.lib || [])].map(t => t.id)), n0 = S.objs.length; S.objs = S.objs.filter(o => o && known.has(o.type) && Array.isArray(o.pos)); if (S.objs.length < n0) setTimeout(() => toast(`${n0 - S.objs.length} objet(s) d'un type inconnu ont été ignorés à l'ouverture.`, true), 50); } S.cues = d.cues || []; S.prog = d.prog && typeof d.prog === 'object' ? d.prog : {}; S.xseq = Array.isArray(d.xseq) ? d.xseq : []; S.seqMaster = d.seqMaster ?? 1; S.seqName = d.seqName || ''; S.dsk = d.dsk && typeof d.dsk === 'object' ? d.dsk : null;          /* 4.101 : les pools du pupitre (groupes libres, presets par famille) */ S.lib = (d.lib || []).map(t => ({ ...t, raw: raws.get(t.id), ...(t.model && t.model.ref ? { model: MODELS.get(t.model.ref) } : {}) })); setTimeout(rawRestore, 0); S.master = d.master ?? 1; S.haze = d.haze ?? .5; S.pal = d.pal && d.pal.color ? d.pal : null; S.follow = d.follow !== false; { const fc = document.querySelector('#followCfg'); if (fc) fc.checked = S.follow; }
  S.shapes = Array.isArray(d.shapes) ? d.shapes : []; S.sups = Array.isArray(d.sups) ? d.sups : []; S.safety = d.safety && typeof d.safety === 'object' ? d.safety : null; S.cornerKg = d.cornerKg && typeof d.cornerKg === 'object' ? d.cornerKg : {}; S.dims = Array.isArray(d.dims) ? d.dims : []; S.layers = d.layers && typeof d.layers === 'object' ? d.layers : {}; S.arrays = Array.isArray(d.arrays) ? d.arrays : []; S.views = d.views && typeof d.views === 'object' ? d.views : {}; S.ext = d.ext && typeof d.ext === 'object' ? d.ext : {}; if (d.gc && Array.isArray(d.gc.bars) && !S.ext.gc) S.ext.gc = d.gc;          /* projets de la 4.75 : les barres LED étaient à la racine */ S.needs = Array.isArray(d.needs) ? d.needs.slice() : (S.ext.gc && S.ext.gc.bars && S.ext.gc.bars.length ? ['led-garagecube'] : []); setTimeout(() => window.PLUGINS?.check(), 400); /* 4.73 : points de vue nommés de la caméra (outil regler_camera) */
  S.rig = d.rig && d.rig.def ? d.rig : { def: {}, per: {} }; S.audio = d.audio && d.audio.groups ? d.audio : { groups: {}, sens: 1, bpm: 120 }; window.AUDIO?.render();
  { const pd = d.planData && d.salle && d.salle.plan && d.salle.plan.id; if (pd) A.setPlanData(d.salle.plan.id, d.planData); const cur = JSON.stringify(A.venue), nv = d.salle && d.salle.type === 'param' ? d.salle : { type: 'onex' }; if (pd || JSON.stringify(nv) !== cur) A.setVenue(nv, keepSel); }
  if (!keepSel){ const ids = new Set(S.objs.map(o => o.id)); for (const id of [...MEDIA.keys()]) if (!ids.has(id)) mediaDrop(id); try { window.VIDEO?.retry?.(); } catch (_){ } }          /* 4.80 : un autre projet — les sources en direct de l'ancien s'arrêtent, celles du nouveau se rebranchent */
  S.objs.forEach(build); UI.fade = null; if (d.room) A.setRoomState(d.room);
  if (!keepSel) UI.cue = -1; window.ENG?.reset(!keepSel);
  window.PONTS?.sync(keepSel); window.PUB?.sync(); window.DRAW?.sync(); if (A.live && !keepSel && noLight()) setTimeout(() => { if (A.live && noLight()) setLive(false); }, 0);
  const sel = keepSel ? UI.sel.filter(id => RT.has(id)) : []; touch(true); select(sel);
}
let saveT = 0, db = null, me = null, dl = null, cloudState = '';
// un objet « sur perche » est toujours rattaché à la perche la plus proche : il s'aimante sur son axe
function snapPerches(){ const Ps = A.PERCHES; for (const o of S.objs){ if (o.hang !== 'perche') continue; let b = 0; Ps.forEach((P, i) => { if (Math.abs(P.z - o.pos[2]) < Math.abs(Ps[b].z - o.pos[2])) b = i; }); o.pi = b; o.pos[2] = Ps[b].z; { const hl = A.percheLen(b) / 2, cx = A.percheX(b); o.pos[0] = Math.max(cx - hl, Math.min(cx + hl, o.pos[0])); } } }
function touch(noSave){
  snapPerches(); window.PONTS?.snap(); window.RIG?.changed(); window.PONTS?.changed();
  for (const o of S.objs){ const r = RT.get(o.id); if (r) r.dirty = true; }
  if (UI.spl) splTimer = .35;
  if (noSave) return;
  UI.dirty = true; window.WS?.status();
  clearTimeout(saveT); saveT = setTimeout(() => { A.store.set('show', serialize()); }, 800);
}
async function cloud(){
  try { const c = window.claude; if (!c?.use) return;
    c.use('downloads').then(x => { dl = x; });
    const [d, u] = await Promise.all([c.use('db'), c.use('user')]); if (!d || !u) return; const id = await u.id(); if (!id) return; db = d; me = id; cloudState = 'ok'; if (UI.tab === 'doc') render(); } catch (_){}
}
const cloudDoc = () => db.doc('data/users/' + me + '/show');
/* le projet tel qu'il part en fichier (export et Ctrl+S de la version installée) : plan de salle et fiches GDTF compris */
function projFile(){ const d = JSON.parse(serialize()), pd = window.VENUE && VENUE.planData(), info = { n: 0, mo: 0 }; if (pd) d.planData = pd; /* 4.70 : les fiches GDTF importées voyagent avec le projet exporté (elles n'étaient gardées que dans le navigateur : sur un autre ordinateur le projet perdait la 3D, les roues et les axes). Seulement à l'export en fichier, jamais dans la sauvegarde automatique. */ { const gf = {}; let n = 0, by = 0; for (const t of S.lib) if (t.gdtf && t.raw && S.objs.some(o => o.type === t.id)){ gf[t.id] = b64of(t.raw); n++; by += t.raw.length; } /* 4.71 : aussi les fiches ATTACHÉES à une référence du catalogue (elles ne sont pas dans le projet mais dans les réglages de ce poste) : le fichier + ce que la référence prend de la fiche */ { const ga = {}; for (const t of LIB) if (t.gatt && t.raw && !gf[t.id] && S.objs.some(o => o.type === t.id)){ gf[t.id] = b64of(t.raw); ga[t.id] = {}; for (const k of GATTF) if (t[k] !== undefined) ga[t.id][k] = t[k]; n++; by += t.raw.length; } if (Object.keys(ga).length) d.gdtfAtt = ga; } if (n){ d.gdtfFiles = gf; info.n = n; info.mo = by / 1048576; } }  return { text: pd ? JSON.stringify(d) : JSON.stringify(d, null, 1), pd: !!pd, n: info.n, mo: info.mo }; }
const DISQ = () => !db && window.SF_DISQUE && SF_DISQUE.on;
const jpost = (u, b) => fetch(u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b || {}), signal: AbortSignal.timeout(60000) }).then(r => r.json());
/* version installée : Ctrl+S écrit le projet complet dans <dossier de données>/projets/<nom>.json ; l'ancien fichier part dans les sauvegardes datées */
async function diskSave(){ try { const f = projFile(), j = await jpost('/api/store/projet', { nom: S.name, json: f.text }); if (!j || !j.ok) throw new Error((j && j.error) || 'refus'); UI.dirty = false; UI.savedAt = Date.now(); UI.savedRev = UI.rev || 0; window.WS?.status(); try { window.FILES?.record(S.name || 'Sans titre', f.text, 'dossier'); } catch (_){ } toast('Projet enregistré : ' + j.fichier + (f.n ? ` (avec ${f.n} fiche${f.n > 1 ? 's' : ''} GDTF)` : '')); return j.fichier; } catch (e){ toast('Échec de l\'enregistrement : ' + (e.message || e), true); return null; } }
async function diskOpen(dir, file, why){ try { const j = await (await fetch('/api/store/projet?d=' + (dir === 's' ? 's' : 'p') + (file ? '&f=' + encodeURIComponent(file) : '&nom=' + encodeURIComponent(S.name)), { cache: 'no-store', signal: AbortSignal.timeout(60000) })).json(); if (!j || !j.ok) return toast(file ? 'Fichier introuvable.' : 'Ce projet n\'a pas encore été enregistré (Ctrl+S).', true); window.PARC?.backup(why || 'avant d\'ouvrir un projet enregistré'); await importFiles([new File([j.json], (file || S.name) + '.json')]); return true; } catch (e){ toast('Échec de l\'ouverture : ' + (e.message || e), true); } }
async function cloudSave(){ if (DISQ()) return diskSave(); if (!db) return window.FILES ? FILES.saveProj() : toast('Sauvegarde indisponible ici.', true);          /* 4.78 : sans dossier de données (version web), Ctrl+S enregistre un fichier .sfproj */
  try { await cloudDoc().set({ json: serialize(), at: new Date().toISOString(), name: S.name }); UI.dirty = false; UI.savedAt = Date.now(); UI.savedRev = UI.rev || 0; window.WS?.status(); toast('Projet enregistré en ligne.'); } catch (e){ toast('Échec de l\'enregistrement : ' + (e.message || e.code), true); } }
async function cloudLoad(){ if (DISQ()) return diskOpen('p', '', 'avant de revenir au dernier enregistrement'); if (!db) return toast('Sauvegarde en ligne indisponible ici.', true);
  try { const s = await cloudDoc().get(); if (!s.exists) return toast('Aucun projet enregistré en ligne.'); pushUndo(); loadShow(JSON.parse(s.data().json)); toast('Projet chargé (enregistré le ' + String(s.data().at).slice(0, 16).replace('T', ' à ') + ').'); } catch (e){ toast('Échec du chargement : ' + (e.message || e.code), true); } }
async function saveFile(filename, data, text){
  if (!dl && !window.claude){ const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data])); a.download = filename; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); return; }
  if (dl){ try { await dl.save({ filename, data }); return; } catch (e){ if (e?.code === 'declined') return; } }
  if (text !== undefined) modal(`<h1>${esc(filename)}</h1><div class="sub">Le téléchargement n'est pas disponible dans cette vue : copie le contenu ci-dessous.</div><textarea readonly>${esc(text)}</textarea><div class="btns"><button class="b" data-a="copy">Copier</button><button class="b" data-a="close">Fermer</button></div>`);
  else toast('Le téléchargement de fichiers n\'est pas disponible dans cette vue.', true);
}

// ============================================================ import / export
const FXV = 5;          /* version de la lecture des roues et fonctions GDTF : une fiche importée avant est relue à l'ouverture */
/* couleur CIE xyY d'un filtre (GDTF) → facteur RVB linéaire, borné à 1 : un filtre retire de la lumière, il n'en ajoute pas */
function xyY2rgb(v){ const q = String(v || '').split(',').map(Number); if (q.length < 3 || !(q[1] > 0)) return null; const Y = clamp(q[2] / 100, 0, 1), X = q[0] / q[1] * Y, Z = (1 - q[0] - q[1]) / q[1] * Y;
  return [3.2406 * X - 1.5372 * Y - .4986 * Z, -.9689 * X + 1.8758 * Y + .0415 * Z, .0557 * X - .2040 * Y + 1.0570 * Z].map(u => clamp(u, 0, 1)); }
/* teinte d'un corps noir (lieu de Planck, approximation de Kim et al., 1667 à 25000 K) en RVB linéaire, luminance 1 */
function kelvinRGB(T){ T = clamp(T, 1667, 25000); const u = 1e3 / T, u2 = u * u, u3 = u2 * u, x = T <= 4000 ? -.2661239 * u3 - .2343589 * u2 + .8776956 * u + .17991 : -3.0258469 * u3 + 2.1070379 * u2 + .2226347 * u + .24039, x2 = x * x, x3 = x2 * x;
  const y = T <= 2222 ? -1.1063814 * x3 - 1.3481102 * x2 + 2.18555832 * x - .20219683 : T <= 4000 ? -.9549476 * x3 - 1.37418593 * x2 + 2.09137015 * x - .16748867 : 3.081758 * x3 - 5.8733867 * x2 + 3.75112997 * x - .37001483, X = x / y, Z = (1 - x - y) / y;
  return [Math.max(0, 3.2406 * X - 1.5372 - .4986 * Z), Math.max(0, -.9689 * X + 1.8758 + .0415 * Z), Math.max(0, .0557 * X - .204 + 1.057 * Z)]; }
/* filtre qui fait passer une source de Ts kelvins à T kelvins : rapport des deux teintes, ramené à 1 au plus (la perte de flux propre au filtre n'est pas dans la fiche) */
function ctFilter(T, Ts, out){ const a = kelvinRGB(T), b = kelvinRGB(Ts || 6000), r = a[0] / Math.max(b[0], 1e-4), g = a[1] / Math.max(b[1], 1e-4), bl = a[2] / Math.max(b[2], 1e-4), m = Math.max(r, g, bl, 1e-4); return out.setRGB(r / m, g / m, bl / m); }
let fflate = null;
const zipLib = async () => fflate || (fflate = await import(window.ONEX_LIBS?.fflate || 'https://cdn.jsdelivr.net/npm/fflate@0.8.2/esm/browser.js'));
const num = (v, d = 0) => { const n = parseFloat(v); return isFinite(n) ? n : d; };
function parseGdtf(xmlText, fileName){
  const x = new DOMParser().parseFromString(xmlText, 'application/xml'), ft = x.querySelector('FixtureType'); if (!ft) throw new Error('description.xml sans FixtureType');
  const attrs = new Set([...x.querySelectorAll('ChannelFunction, LogicalChannel')].map(e => (e.getAttribute('Attribute') || '').split('.').pop()));
  const has = re => [...attrs].some(a => re.test(a));
  const modes = [...x.querySelectorAll('DMXModes > DMXMode')].map(m => { let max = 0; m.querySelectorAll('DMXChannel').forEach(c => String(c.getAttribute('Offset') || '').split(',').forEach(v => { max = Math.max(max, parseInt(v) || 0); })); return [m.getAttribute('Name') || 'Mode', max]; });
  const TOK = { Dimmer: 'dim', Pan: 'pan', Tilt: 'tilt', ColorAdd_R: 'r', ColorAdd_G: 'g', ColorAdd_B: 'b', ColorAdd_W: 'w', ColorAdd_A: 'a', ColorRGB_Red: 'r', ColorRGB_Green: 'g', ColorRGB_Blue: 'b', ColorSub_C: 'c', ColorSub_M: 'm', ColorSub_Y: 'y', Zoom: 'zoom', Shutter1: 'shutter', Gobo1: 'gobo', Gobo2: 'gobo2', Gobo3: 'gobo2', Gobo1Pos: 'gobor', Gobo2Pos: 'gobor', Color1: 'cw', Color2: 'cw2', CTO: 'cto', Iris: 'iris', Prism1: 'prism', Prism1Pos: 'prismr', ShaperRot: 'brot', Focus1: 'foc0' };
  for (let i = 1; i <= 4; i++){ TOK['Blade' + i + 'A'] = 'b' + i; TOK['Blade' + i + 'B'] = 'b' + i + 'b'; TOK['Blade' + i + 'Rot'] = 'b' + i + 'r'; }
  /* roues et fonctions de canal : uniquement ce que la fiche décrit. fx = listes propres à l'appareil (gobos avec leur image, filtres avec leur couleur CIE, prismes avec leur nombre de facettes) ; cfn = pour chaque mode et chaque canal, les plages DMX et ce qu'elles commandent */
  const d8 = v => { const [n, by] = String(v || '0/1').split('/').map(Number); return Math.round((n || 0) / Math.pow(256, (by || 1) - 1)); };
  const WH = {}; x.querySelectorAll('Wheels > Wheel').forEach(w => { WH[w.getAttribute('Name') || ''] = [...w.querySelectorAll(':scope > Slot')].map(q => ({ n: (q.getAttribute('Name') || '').trim(), f: q.getAttribute('MediaFileName') || '', c: q.getAttribute('Color') || '', k: q.querySelectorAll('Facet').length })); });
  const unit = {}; x.querySelectorAll('AttributeDefinitions Attributes > Attribute').forEach(e => { unit[e.getAttribute('Name')] = e.getAttribute('PhysicalUnit') || ''; });
  const fx = { gobo: [{ n: 'Ouvert' }], cw: [{ n: 'Ouvert' }], prism: [0], caps: {} }, slotOf = {}, OPEN = /^(open|ouvert|white|blanc|none|aucun|no ?gobo|no ?prism|)$/i, facets = n => { const m = /(\d+)\s*[- ]?\s*(facet|fach|way|x\b)/i.exec(n); return m ? clamp(+m[1], 0, 8) : 0; };
  const slot = (kind, wn, i) => { const key = kind + '|' + wn + '|' + i; if (key in slotOf) return slotOf[key]; const q = (WH[wn] || [])[i - 1]; let v = 0;
    if (q && kind === 'gobo'){ if (q.f || !OPEN.test(q.n)){ fx.gobo.push({ n: q.n || 'Gobo ' + i, f: q.f || undefined, w: wn }); v = fx.gobo.length - 1; } }
    else if (q && kind === 'cw'){ const c = xyY2rgb(q.c); if (c && !OPEN.test(q.n)){ fx.cw.push({ n: q.n || 'Filtre ' + i, c: c.map(u => Math.round(u * 1000) / 1000) }); v = fx.cw.length - 1; } }
    else if (q && kind === 'prism'){ v = q.k >= 2 ? Math.min(8, q.k) : facets(q.n); if (v && !fx.prism.includes(v)) fx.prism.push(v); }
    return (slotOf[key] = v); };
  const KIND = at => { let m;
    if ((m = /^Gobo(\d)(SelectSpin|SelectShake|SelectEffects)?$/.exec(at))) return ['gobo' + (m[1] === '1' ? '' : '2'), 'sel', 'gobo']; if (/^Gobo\dPos$/.test(at)) return ['gobor', 'deg']; if (/^Gobo\dPosRotate$/.test(at)) return ['gobos', 'spd'];
    if ((m = /^Color(\d)$/.exec(at))) return ['cw' + (m[1] === '1' ? '' : '2'), 'sel', 'cw']; if (at === 'CTO') return ['cto', 'cto']; if (at === 'Iris') return ['iris', 'iris']; if (at === 'Zoom') return ['zoom', 'deg'];
    if (/^Prism\d$/.test(at)) return ['prism', 'sel', 'prism']; if (/^Prism\dPos$/.test(at)) return ['prismr', 'deg']; if (/^Prism\dPosRotate$/.test(at)) return ['prisms', 'spd'];
    if ((m = /^Blade([1-4])(A|B|Rot)$/.exec(at))) return ['b' + m[1] + (m[2] === 'A' ? '' : m[2] === 'B' ? 'b' : 'r'), m[2] === 'Rot' ? 'deg' : 'ins']; if (at === 'ShaperRot') return ['brot', 'deg']; return null; };
  /* 4.108 (GDTF lot B) : une fonction peut dépendre d'un autre canal (ModeMaster : active seulement si ce canal est entre ModeFrom et ModeTo) et suivre une courbe (DMXProfile).
     cond(f) rend [place du canal maître, de, à] ; l'entrée du tableau la porte en [6], la courbe (17 points) en [7]. La fin d'une plage est le début de la fonction suivante QUI A LA MÊME CONDITION. */
  let NM = null; try { NM = window.GDTFN.read(xmlText); } catch (e){ console.warn('GDTF : lecture selon la norme', e); }
  const samp17 = f => Array.from({ length: 17 }, (_, k) => Math.round(f(k / 16) * 1e4) / 1e4);
  const fnTab = (lc, cond) => { const fns = [...lc.querySelectorAll(':scope > ChannelFunction')].map(f => ({ f, from: d8(f.getAttribute('DMXFrom')), key: (f.getAttribute('ModeMaster') || '') + '|' + (f.getAttribute('ModeFrom') || '') + '|' + (f.getAttribute('ModeTo') || '') })).sort((p, q) => p.from - q.from), tab = [];
    const fin = f => { const en = tab[tab.length - 1]; if (f.getAttribute('ModeMaster') && cond){ const q = cond(f); if (q) en[6] = q; } const pn = f.getAttribute('DMXProfile'); if (pn && NM){ const pf = window.GDTFN.profile(NM, pn.split('.').pop()); if (pf){ if (en[6] === undefined) en[6] = 0; en[7] = samp17(pf); } } };
    fns.forEach((e, i) => { const f = e.f, at = (f.getAttribute('Attribute') || '').split('.').pop(), K = KIND(at); let to = 255; for (let j = i + 1; j < fns.length; j++) if (fns[j].key === e.key && fns[j].from > e.from){ to = fns[j].from - 1; break; } if (!K || to < e.from) return;
      let p0 = num(f.getAttribute('PhysicalFrom')), p1 = num(f.getAttribute('PhysicalTo'), 1); const sets = [...f.querySelectorAll(':scope > ChannelSet')].map(q => ({ from: d8(q.getAttribute('DMXFrom')), n: (q.getAttribute('Name') || '').trim(), i: parseInt(q.getAttribute('WheelSlotIndex')) || 0 })).sort((p, q) => p.from - q.from);
      if (K[1] === 'sel'){ const wn = f.getAttribute('Wheel') || ''; if (WH[wn]) WH[wn].forEach((_, j) => slot(K[2], wn, j + 1));
        const ss = sets.map(q => [q.from, WH[wn] && q.i > 0 ? slot(K[2], wn, q.i) : K[2] === 'prism' ? facets(q.n) : 0]); if (K[2] === 'prism') for (const q of ss) if (q[1] && !fx.prism.includes(q[1])) fx.prism.push(q[1]);
        if (!ss.length) return; fx.caps[K[2] === 'cw' ? 'wheel' : K[2]] = true; tab.push([e.from, to, K[0], 0, 0, ss]); fin(f); return; }
      if (K[1] === 'spd'){ const k = /Frequency/i.test(unit[at] || '') ? 1 : 1 / 360; p0 *= k; p1 *= k; }          /* vitesse angulaire GDTF en degrés par seconde → tours par seconde */
      else if (K[1] === 'ins'){ if (p0 === p1){ p0 = 0; p1 = 1; } fx.caps.blades = true; }
      else if (K[1] === 'iris'){ const op = sets.find(q => /open|ouvert/i.test(q.n)), cl = sets.find(q => /clos|ferm|small|min/i.test(q.n)); if (op && cl){ p0 = op.from <= cl.from ? 1 : 0; p1 = 1 - p0; } else if (p0 === p1){ p0 = 1; p1 = 0; } fx.caps.iris = true; }
      else if (K[1] === 'cto'){ if (p0 > 1000 && p1 > 1000){ fx.ctoK = [Math.round(p0), Math.round(p1)]; p0 = 0; p1 = 1; } else if (p0 === p1){ p0 = 0; p1 = 1; } fx.caps.cto = true; }
      if (K[0] === 'brot') fx.caps.blades = true;
      tab.push([e.from, to, K[0], Math.round(p0 * 1e4) / 1e4, Math.round(p1 * 1e4) / 1e4]); fin(f); });
    return tab; };
  const cfn = [];
  const rng = {}, sh = []; let shDone = false;
  /* 4.108 (GDTF lot B) : PLUS AUCUN CANAL PERDU. Chaque canal du mode est posé à CHACUNE de ses adresses réelles (un canal décrit une fois et répété avec chaque lampe ou pixel l'est partout),
     avec son nom : un attribut que le logiciel sait piloter garde son mot (dim, pan, r…), tout autre porte « @ » + son nom GDTF (« @Frost1 »), l'octet fin d'un canal 16 ou 24 bits est « ~ ».
     Tous les canaux logiques d'un canal DMX sont lus (avant : le premier seulement). */
  const cf2 = [], NMS = [];
  const chs = [...x.querySelectorAll('DMXModes > DMXMode')].map((m, mi) => { const a = []; const CF = {}; cfn.push(CF); const F2 = {}; cf2.push(F2); let E = null; try { E = NM ? window.GDTFN.engine(NM, mi) : null; } catch (e){ E = null; } NMS.push(E); const byIdx = {}; if (E) for (const q of E.chans) (byIdx[q.idx] || (byIdx[q.idx] = [])).push(q);
    [...m.querySelectorAll('DMXChannel')].forEach((c, ci) => { const offs = String(c.getAttribute('Offset') || '').split(',').map(v => parseInt(v)).filter(v => v > 0); if (!offs.length) return;
      const lcs = [...c.querySelectorAll(':scope > LogicalChannel')], lc = lcs[0], at = (lc?.getAttribute('Attribute') || '').split('.').pop(), known = TOK[at], tk = known || (at ? '@' + at : ''); if (!tk) return;
      const insts = byIdx[ci] && byIdx[ci].length ? byIdx[ci] : [{ pos: offs.map(v => v - 1) }], hasMM = !!c.querySelector('ChannelFunction[ModeMaster]'); let shared = null, first = true;
      for (const q of insts){ const p = q.pos; if (!p.length || (a[p[0]] && a[p[0]] !== '-')) continue; a[p[0]] = tk;
        if (known){ const cond = f => { const ef = q.logs && q.logs.flatMap(l => l.fns).find(z => z.mm && z.name === (f.getAttribute('Name') || '') && (z.el.a.DMXFrom || '') === (f.getAttribute('DMXFrom') || '') && z.mm === f.getAttribute('ModeMaster')); if (!ef || !ef.master || !ef.master.pos.length) return null; const k = Math.pow(256, ef.master.bytes - 1); return [ef.master.pos[0], Math.floor(ef.mlo / k), Math.floor(ef.mhi / k)]; };
          const tab = hasMM ? lcs.flatMap(l => fnTab(l, cond)) : (shared || (shared = lcs.flatMap(l => fnTab(l, null)))); if (tab.length) CF[p[0]] = tab; }
        if (p[1] !== undefined){ a[p[1]] = tk === 'dim' || tk === 'pan' || tk === 'tilt' ? tk + 'F' : '~'; F2[p[0]] = p[1]; } for (let k = 2; k < p.length; k++) a[p[k]] = '~'; first = false; }
      if (!known) return;
      const cf = lc.querySelector('ChannelFunction'); if ((tk === 'pan' || tk === 'tilt') && cf && !rng[tk]){ const f = num(cf.getAttribute('PhysicalFrom')), t2 = num(cf.getAttribute('PhysicalTo')); if (f !== t2) rng[tk] = [f, t2]; }
      if (tk === 'shutter' && !shDone){ shDone = true; lc.querySelectorAll('ChannelFunction').forEach(f => { const strobe = /Strobe/i.test(f.getAttribute('Attribute') || ''), sets = [...f.querySelectorAll('ChannelSet')].filter(q => /open|clos/i.test(q.getAttribute('Name') || ''));
          if (strobe || !sets.length) sh.push([d8(f.getAttribute('DMXFrom')), strobe ? 'strobe' : 'open']); for (const q of sets) sh.push([d8(q.getAttribute('DMXFrom')), /clos/i.test(q.getAttribute('Name')) ? 'closed' : 'open']); }); sh.sort((p, q) => p[0] - q[0]); } });
    const n = a.length; for (let i = 0; i < n; i++) if (!a[i]) a[i] = '-'; return a; });
  /* 4.106 (GDTF lot 1) : les sorties de faisceau sont celles de l'arbre de géométrie du mode (attribut Geometry du DMXMode), en suivant les GeometryReference : un <Beam> répété dix fois = dix lampes. Sans arbre désigné : tous les <Beam> de la fiche, comme avant. */
  const gTop = {}; x.querySelectorAll('FixtureType > Geometries > *').forEach(g => { gTop[g.getAttribute('Name') || ''] = g; });
  const ggeo = [...x.querySelectorAll('DMXModes > DMXMode')].map(m => m.getAttribute('Geometry') || ''), lamps = (el, out, d = 0) => { if (el.tagName === 'Beam') out.push(el); else if (el.tagName === 'GeometryReference'){ const g = gTop[el.getAttribute('Geometry') || '']; if (g && d < 8) lamps(g, out, d + 1); } for (const c of el.children) lamps(c, out, d); return out; };
  const beams = gTop[ggeo[0]] ? lamps(gTop[ggeo[0]], []) : [...x.querySelectorAll('Geometries Beam')], b = beams[0];
  /* 4.107 (GDTF lot A) : le nombre de canaux d'un mode est sa plus haute adresse RÉELLE — celle des canaux répétés avec chaque lampe ou pixel (décalages <Break> des GeometryReference), comme sur une console.
     Avant : le plus grand Offset écrit dans le mode, faux dès qu'une fiche répète une géométrie (une barre de 96 canaux en annonçait 8). Plusieurs plages d'adresses : mises bout à bout. */
  NMS.forEach((m, i) => { if (m && modes[i] && m.total > modes[i][1]) modes[i][1] = m.total; });
  /* 4.108 (GDTF lot B) : ce qui commande chaque lampe, mode par mode. lmp[mode] = { n : lampes ; m : 1 s'il y a un gradateur général ; c : nombre de cellules (une lampe ou un groupe, chacune avec son gradateur) ; of : cellule de chaque lampe ;
     d : pour chaque lampe, les gradateurs qui la commandent [place, place de l'octet fin ou −1] (ils se multiplient) ; k : pour chaque lampe, les places de ses couleurs r / g / b / w / a, si la couleur se règle par lampe ; nm : nom des cellules }.
     dpf[mode] = la courbe du gradateur (17 points) si la fiche en donne une ; zdef = le zoom au repos (valeur par défaut de la fiche). */
  const lmp = NMS.map(E => { if (!E) return null; let c = null; try { c = window.GDTFN.cells(E); } catch (e){ c = null; } if (!c) return null; const P = q => [q.pos[0], q.pos[1] === undefined ? -1 : q.pos[1]];
    return { n: c.n, m: c.master ? 1 : 0, c: c.cells, of: c.cellOf, d: c.dims.map(L => L.map(P)), k: c.col ? c.col.map(o => { const r = {}; for (const k in o) r[k] = o[k].map(q => q.pos[0]); return r; }) : undefined, nm: c.names }; });
  const dpf = NMS.map(E => { const d = E && E.chans.find(c => c.attr === 'Dimmer' && c.logs[0] && c.logs[0].fns[0] && c.logs[0].fns[0].prof); return d ? samp17(d.logs[0].fns[0].prof) : null; });
  let zdef; try { for (const E of NMS){ if (!E || zdef !== undefined) continue; const d = window.GDTFN.defaults(E), z = window.GDTFN.decode(E, p => d[p]).find(v => v.attr === 'Zoom'); if (z && isFinite(z.phys) && z.phys > 0) zdef = Math.round(z.phys * 10) / 10; } } catch (e){ }          /* le premier mode qui a un zoom */
  let zoom = null; x.querySelectorAll('ChannelFunction').forEach(c => { if (/^Zoom$/.test((c.getAttribute('Attribute') || '').split('.').pop())){ const a = num(c.getAttribute('PhysicalFrom')), z = num(c.getAttribute('PhysicalTo')); if (z !== a) zoom = [Math.min(a, z), Math.max(a, z)]; } });
  const ba = b ? num(b.getAttribute('BeamAngle'), 25) : 25; if (!zoom) zoom = [ba, ba];
  const lm = beams.reduce((s, e) => s + num(e.getAttribute('LuminousFlux')), 0) || 5000;
  const mover = has(/^Pan$/) && has(/^Tilt$/), mix = has(/^Color(Add|Sub)_/) || has(/^Color\d$/) || has(/^CTO$/);
  const pw = num(x.querySelector('PowerConsumption')?.getAttribute('Value')) || beams.reduce((s, e) => s + num(e.getAttribute('PowerConsumption')), 0);
  /* 4.106 (GDTF lot 1) : le type de faisceau est celui que la fiche annonce (BeamType) ; deviné d'après le zoom et les gobos seulement si elle ne dit rien. Une lyre à gobos annoncée « Wash » reste une spot (c'est la valeur par défaut de l'éditeur de fiches). */
  const bt = b ? b.getAttribute('BeamType') || '' : '', guess = mover ? (zoom[1] <= 8 ? 'beam' : zoom[1] - zoom[0] > 25 && !has(/^Gobo/) ? 'wash' : 'spot') : (zoom[1] > 45 ? 'par' : 'prof');
  const name = ft.getAttribute('LongName') || ft.getAttribute('Name') || fileName, kind = bt === 'Wash' ? (mover ? (has(/^Gobo/) ? guess : 'wash') : 'par') : bt === 'Spot' ? (mover ? (guess === 'beam' ? 'beam' : 'spot') : 'prof') : (bt === 'Fresnel' || bt === 'PC') && !mover ? 'fresnel' : guess;
  /* 4.109 : le rapport champ / faisceau ne vaut que pour un appareil SANS zoom. Avec un canal Zoom, BeamAngle et FieldAngle ne décrivent qu'un état de l'appareil (souvent les deux bouts de sa course : 4° et 60° sur un B-EYE K10, pris à tort pour un champ quinze fois plus large que le faisceau) : c'est le canal Zoom qui donne l'angle. */
  const fa = b ? num(b.getAttribute('FieldAngle')) : 0, fk = fa > ba && ba > 0 && zoom[1] === zoom[0] ? Math.round(fa / ba * 1000) / 1000 : undefined;
  return { id: 'gdtf-' + (ft.getAttribute('FixtureTypeID') || uid()), cat: 'lum', kind, mover, name, brand: ft.getAttribute('Manufacturer') || '', lumens: Math.round(lm), zoom: zoom.map(v => Math.round(clamp(v, 1, 120) * 10) / 10), color: mix ? 'rgb' : 'white',
    modes: modes.length ? modes : [['Défaut', 1]], w: num(x.querySelector('PhysicalDescriptions Properties Weight')?.getAttribute('Value')), p: Math.round(pw), gdtf: fileName,
    chs: chs.map((a, i) => { const n = modes[i] ? modes[i][1] : a.length; while (a.length < n) a.push('-'); return a; }), rng, sh: sh.length ? sh : undefined,
    fx: Object.keys(fx.caps).length ? fx : undefined, cfn: cfn.some(q => Object.keys(q).length) ? cfn : undefined, lens: b ? { r: clamp(num(b.getAttribute('BeamRadius'), .05), .002, .5) } : undefined, cct: b ? num(b.getAttribute('ColorTemperature')) || undefined : undefined, fk, ggeo: ggeo.some(g => g) ? ggeo : undefined, cf2: cf2.some(q => Object.keys(q).length) ? cf2 : undefined, lmp: lmp.some(Boolean) ? lmp : undefined, dpf: dpf.some(Boolean) ? dpf : undefined, zdef, fxv: FXV };
}
// Personnalité Avolites Titan (.d4, XML) : un fichier par projecteur, tous ses modes, canaux dans l'ordre exact de Titan
function parseD4(xmlText, fileName){
  const x = new DOMParser().parseFromString(xmlText, 'application/xml'), fx = x.querySelector('Fixture'); if (!fx || !fx.querySelector(':scope > Mode')) throw new Error('fichier .d4 sans <Fixture> ni <Mode>');
  const A = {}; fx.querySelectorAll(':scope > Control > Attribute').forEach(a => { A[a.getAttribute('ID')] = a; });
  const TOK = { Dimmer: 'dim', Master_Dimmer: 'dim', Pan: 'pan', Tilt: 'tilt', Red: 'r', Green: 'g', Blue: 'b', White: 'w', Amber: 'a', Cyan: 'c', Magenta: 'm', Yellow: 'y', Zoom: 'zoom', Shutter: 'shutter' };
  const allModes = [...fx.querySelectorAll(':scope > Mode')], byName = Object.fromEntries(allModes.map(m => [m.getAttribute('Name'), m])), offs = e => String(e.getAttribute('ChannelOffset') || '').split(',').map(v => parseInt(v)).filter(v => v > 0);
  const put = (a, e, base, cell) => { const o = offs(e); if (!o.length) return; const id = e.getAttribute('ID'); let tk = TOK[id]; if (id === 'Master_Dimmer' && a.includes('dim')) tk = null; if (cell && tk === 'dim') tk = null;
    o.forEach((v, i) => { const k = base + v - 1; if (a[k] && a[k] !== '-') return; a[k] = i === 0 ? (tk || '-') : (tk === 'dim' || tk === 'pan' || tk === 'tilt' ? tk + 'F' : '-'); }); };
  const vis = allModes.filter(m => !m.getAttribute('Hidden')), used = new Set();
  const chs = vis.map(m => { const a = [];
    m.querySelectorAll(':scope > Include > Attribute').forEach(e => { used.add(e.getAttribute('ID')); put(a, e, 0); });
    const master = [...m.querySelectorAll(':scope > Cells > Master > Attribute')]; for (const e of master.filter(q => q.getAttribute('ID') !== 'Master_Dimmer')){ used.add(e.getAttribute('ID')); put(a, e, 0); } for (const e of master.filter(q => q.getAttribute('ID') === 'Master_Dimmer')){ used.add('Dimmer'); put(a, e, 0); }
    m.querySelectorAll(':scope > Cells > Cell').forEach(c => { const sub = byName[c.getAttribute('ModeLink')], base = (parseInt(c.getAttribute('ChannelOffset')) || 1) - 1; if (sub) sub.querySelectorAll(':scope > Include > Attribute').forEach(e => { used.add(e.getAttribute('ID')); put(a, e, base, true); }); });
    const n = Math.max(a.length, parseInt(m.getAttribute('Channels')) || 0); for (let i = 0; i < n; i++) if (!a[i]) a[i] = '-'; return a; });
  const modes = vis.map((m, i) => [(m.getAttribute('Name') || 'Mode ' + (i + 1)).replace(/,\s*\d+\s*DMX\s*$/i, ''), chs[i].length]);
  // obturateur : plages fermé / ouvert / strobe lues dans les fonctions de l'attribut Shutter (ramenées sur 8 bits)
  const sh = [], S8 = A.Shutter && A.Shutter.getAttribute('Size') === '2' ? 256 : 1; if (A.Shutter) A.Shutter.querySelectorAll('Function').forEach(f => { const d = String(f.getAttribute('Dmx') || '').split('~').map(Number); if (!isFinite(d[0])) return; const nm = f.getAttribute('Name') || ''; sh.push([Math.round(Math.min(d[0], d[1] ?? d[0]) / S8), /clos|black/i.test(nm) ? 'closed' : /strob|puls|random|flash/i.test(nm) ? 'strobe' : 'open']); }); sh.sort((p, q) => p[0] - q[0]);
  const fo = fx.querySelector('Mode > Physical > Focus'), pm = num(fo?.getAttribute('PanMax')), tm = num(fo?.getAttribute('TiltMax')), rng = {}; if (pm > 0) rng.pan = [-pm / 2, pm / 2]; if (tm > 0) rng.tilt = [-tm / 2, tm / 2];
  const ph = q => num(fx.querySelector('Mode > Physical > ' + q[0])?.getAttribute(q[1])), deg = ph(['Lens', 'Degrees']), lm = ph(['Bulb', 'Lumens']), kg = ph(['Weight', 'Kg']);
  const mover = used.has('Pan') && used.has('Tilt'), mix = ['Red', 'Green', 'Blue', 'Cyan', 'Magenta', 'Yellow'].some(k => used.has(k)), hasZoom = used.has('Zoom'), gobo = Object.keys(A).some(k => /^Gobo/i.test(k));
  const zoom = hasZoom ? [5, 50] : [deg > 0 ? deg : mover ? 20 : 30, deg > 0 ? deg : mover ? 20 : 30], brand = fx.getAttribute('Company') || '', nm = fx.getAttribute('Name') || fileName;
  return { id: 'd4-' + (brand + '-' + nm).toLowerCase().replace(/[^a-z0-9]+/g, '-'), cat: 'lum', kind: mover ? (gobo ? 'spot' : mix || hasZoom ? 'wash' : 'beam') : 'par', mover, name: (brand ? brand + ' ' : '') + nm, brand, lumens: Math.round(lm) || (mover ? 9000 : 4000), zoom, color: mix ? 'rgb' : 'white',
    modes: modes.length ? modes : [['Défaut', 1]], w: kg, p: 0, d4: fileName, chs, rng, sh: sh.length ? sh : undefined,
    /* 4.91 : l'identité EXACTE de la personnalité pour Titan (fabricant, nom, noms de modes non raccourcis) : c'est avec ces trois textes que la console patche */ tco: brand, tnm: fx.getAttribute('Name') || '', tmodes: vis.map(m => m.getAttribute('Name') || '') };
}
function addType(t){ if (t.raw && t.gdtf) rawPut(t.id, t.raw); const i = S.lib.findIndex(x => x.id === t.id); if (i >= 0) S.lib[i] = { ...S.lib[i], ...t }; else S.lib.push(t); return t; }
const m2a = (x, y, z) => [x / 1000, z / 1000, -y / 1000];           // MVR (mm, Z haut) -> app (m, Y haut, Z vers le public)
const a2m = v => [v.x, -v.z, v.y];
async function importFiles(files){
  let nT = 0, nO = 0, n3 = 0; const errs = []; pushUndo(0, 'Import');
  for (const f of files){
    try {
      let ext = f.name.split('.').pop().toLowerCase(), buf = new Uint8Array(await f.arrayBuffer());
      if (ext === 'sfproj'){ const u = await window.FILES.unpack(buf); buf = new TextEncoder().encode(u.text); ext = 'json'; }          /* 4.78 : le format de projet de StageFactory, une archive qui contient le projet complet */
      if (ext === 'json'){ const txt0 = new TextDecoder().decode(buf), d = JSON.parse(txt0);
        if (d.objs){ try { window.FILES?.record(d.name || f.name.replace(/\.[^.]+$/, ''), txt0, 'fichier'); } catch (_){ } const gf = d.gdtfFiles && typeof d.gdtfFiles === 'object' ? d.gdtfFiles : null, ga = d.gdtfAtt && typeof d.gdtfAtt === 'object' ? d.gdtfAtt : null; delete d.gdtfFiles; delete d.gdtfAtt; let gKept = 0; /* fiches attachées à des références du catalogue : remises sur CE poste, sauf si la référence y a déjà une autre fiche (on garde celle du poste et on le dit) */ if (gf && ga){ let ch = 0; for (const id in ga){ const t = LIB.find(q => q.id === id && q.cat === 'lum'), a = ga[id]; if (!t || !a || typeof gf[id] !== 'string' || !Array.isArray(a.modes) || !a.modes.length) continue; if (t.gatt){ if (t.gdtf !== a.gdtf) gKept++; continue; } let raw; try { raw = b64to(gf[id]); } catch (_){ continue; } gattApply(t, a); t.raw = raw; delete t.noDmx; await rawPut(t.id, raw); gattRefresh(t); ch++; } if (ch) gattSave(); if (gKept) setTimeout(() => toast(gKept + ' référence(s) du catalogue ont déjà une autre fiche GDTF sur ce poste : elle est gardée.', true), 2500); } if (gf){ const ids = new Set((d.lib || []).filter(t => t && t.gdtf).map(t => t.id)), ps = []; for (const id in gf) if (ids.has(id) && typeof gf[id] === 'string'){ try { ps.push(rawPut(id, b64to(gf[id]))); } catch (_){ } } await Promise.all(ps); } await busy('Ouverture du projet « ' + (d.name || 'sans nom') + ' »…', () => loadShow(d)); toast('Projet « ' + S.name + ' » chargé' + (gf ? ', avec ses fiches GDTF.' : '.')); return; }
        for (const t of (Array.isArray(d) ? d : d.types || d.lib || [])){ if (t.id && t.cat && t.name){ addType(t); nT++; } } }
      else if (ext === 'd4'){ addType(parseD4(new TextDecoder().decode(buf), f.name)); nT++; }
      else if (ext === 'gdtf'){ const z = (await zipLib()).unzipSync(buf); const k = Object.keys(z).find(n => /description\.xml$/i.test(n)); if (!k) throw new Error('description.xml introuvable');
        const t = parseGdtf(new TextDecoder().decode(z[k]), f.name); t.raw = buf; addType(t); nT++; }
      else if (ext === 'mvr' || ext === 'zip'){ const Z = await zipLib(), z = Z.unzipSync(buf); const k = Object.keys(z).find(n => /GeneralSceneDescription\.xml$/i.test(n)); if (!k) throw new Error('GeneralSceneDescription.xml introuvable');
        const types = {}; for (const n of Object.keys(z)) if (/\.gdtf$/i.test(n)){ try { const g = Z.unzipSync(z[n]); const dk = Object.keys(g).find(q => /description\.xml$/i.test(q)); const t = parseGdtf(new TextDecoder().decode(g[dk]), n); t.raw = z[n]; types[n.toLowerCase()] = addType(t); nT++; } catch (e){ errs.push(n + ' : ' + e.message); } }
        const x = new DOMParser().parseFromString(new TextDecoder().decode(z[k]), 'application/xml');
        for (const fx of x.querySelectorAll('Fixture')){
          const spec = (fx.querySelector(':scope > GDTFSpec')?.textContent || '').trim(), t = types[spec.toLowerCase()] || types[(spec + '.gdtf').toLowerCase()] || LIB.find(q => q.id === 'par-zoom');
          const o = defaults(t); o.name = fx.getAttribute('name') || t.name; o.hang = 'fixe';
          const mt = (fx.querySelector(':scope > Matrix')?.textContent || '').match(/-?[\d.]+(?:e-?\d+)?/gi)?.map(Number);
          if (mt?.length >= 12){ o.pos = m2a(mt[9], mt[10], mt[11]).map(v => Math.round(v * 1000) / 1000); const [dx, dy, dz] = m2a(-mt[6] * 1000, -mt[7] * 1000, -mt[8] * 1000); const L = Math.hypot(dx, dy, dz) || 1; o.tilt = Math.acos(clamp(-dy / L, -1, 1)) * R2D; o.pan = Math.atan2(dx, dz) * R2D; }
          const ad = (fx.querySelector('Addresses > Address')?.textContent || '').trim(); if (/^\d+\.\d+$/.test(ad)){ [o.uni, o.addr] = ad.split('.').map(Number); } else if (+ad > 0){ o.uni = Math.floor((+ad - 1) / 512) + 1; o.addr = (+ad - 1) % 512 + 1; }
          const md = (fx.querySelector(':scope > GDTFMode')?.textContent || '').trim(); const mi = t.modes.findIndex(q => q[0] === md); o.mode = Math.max(0, mi);
          o.n = parseInt(fx.querySelector(':scope > FixtureID')?.textContent) || nextNum('lum'); o.grp = fx.closest('Layer')?.getAttribute('name') || ''; o.dim = .6; o.pos[1] = Math.max(0, o.pos[1]);
          S.objs.push(o); build(o); nO++; } }
      else if (ext === 'obj' || ext === 'glb' || ext === 'stl'){ if (!window.IMPORT3D) throw new Error('import 3D pas encore prêt, réessaie dans un instant'); if (await IMPORT3D.importFile(f, files)){ nT++; n3++; } }
      else if (ext === 'mtl'){ if (!files.some(x => /\.obj$/i.test(x.name))) errs.push(f.name + ' : un .mtl s\'importe avec son .obj (choisis les deux fichiers ensemble)'); }
      else errs.push(f.name + ' : format non pris en charge');
    } catch (e){ errs.push(f.name + ' : ' + e.message); }
  }
  touch(); render();
  if (!(n3 && n3 === nT && !errs.length)) toast(`${nT} type${nT > 1 ? 's' : ''} ajouté${nT > 1 ? 's' : ''} à la bibliothèque` + (nO ? `, ${nO} projecteur${nO > 1 ? 's' : ''} posé${nO > 1 ? 's' : ''}` : '') + (errs.length ? ' · ' + errs.join(' · ') : '.'), errs.length > 0);
  if (nT && !nO && !n3){ UI.tab = 'lib'; UI.libCat = 'imp'; render(); }
}
const slug = n => (n || 'projet').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^\w\-]+/g, '_').replace(/^_+|_+$/g, '');
const csv = rows => rows.map(r => r.map(c => /[;"\n]/.test(String(c)) ? '"' + String(c).replace(/"/g, '""') + '"' : c).join(';')).join('\n');
function patchRows(){ const rows = [['N°', 'Nom', 'Type', 'Groupe', 'Univers', 'Adresse', 'Mode', 'Canaux', 'X (m)', 'Y (m)', 'Z (m)', 'Accroche']];
  for (const o of [...S.objs].sort((a, b) => a.n - b.n)){ const t = typeOf(o); if (t.cat !== 'lum') continue; rows.push([o.n, o.name, t.name, o.grp || '', o.uni, o.addr || '', t.modes[o.mode || 0]?.[0] || '', modeCh(o), ...o.pos.map(v => fmt(v)), o.hang ? (o.hang === 'perche' ? 'Perche' : o.hang === 'pont' ? 'Pont ' + (window.PONTS ? PONTS.nameOf(o.sid) : '') : 'Fixe') : 'Sol']); } return rows; }
function gearRows(){ const m = {}; for (const o of S.objs){ if (virt(o)) continue; const t = typeOf(o), cg = t.kind === 'circtruss' && CERC ? CERC.gear(o) : t.kind === 'drape' && RID ? RID.gear(o) : null; const g = m[cg ? cg.key : t.id] = m[cg ? cg.key : t.id] || { t, n: 0, w: 0, p: 0, nm: cg ? cg.name : null, unk: !!(cg && cg.kg == null) }; g.n++; g.w += weightOf(o); g.p += powerOf(o); }
  const rows = [['Catégorie', 'Matériel', 'Quantité', 'Poids unitaire (kg)', 'Poids total (kg)', 'Puissance unitaire (W)', 'Puissance totale (W)']];
  for (const { t, n, w, p, nm, unk } of Object.values(m).sort((a, b) => a.t.cat.localeCompare(b.t.cat))) rows.push([CATS[t.cat], nm || (t.brand ? t.brand + ' ' : '') + t.name, n, unk ? 'inconnu' : fmt(w / n, 1), unk ? 'inconnu' : fmt(w, 1), Math.round(p / n), Math.round(p)]); return rows; }
/* ---- 4.91 : les VOLUMES dans le MVR. Chaque décor, enceinte, écran, pont part avec son maillage (fichier .glb, glTF 2.0 binaire, cité par Geometry3D).
   Le maillage est « cuit » dans l'orientation du monde, autour du point de référence de l'objet : la Matrix du MVR n'a alors qu'une translation, et rien ne dépend d'une convention de rotation.
   glTF : mètres, Y vers le haut (sa propre norme). La norme MVR ne dit rien de plus pour les .glb ; la conversion Y haut → Z haut est celle que fait tout lecteur glTF. */
const MVR_TRI = 250000;
function mvrSoup(root, origin, swap){ const by = new Map(), M = new THREE.Matrix4(), I = new THREE.Matrix4(), v = new THREE.Vector3(); let nTri = 0, big = false;
  const okMat = m => m && m.visible !== false && m.colorWrite !== false && m.depthWrite !== false && !(m.transparent && m.opacity < .5) && !m.isShaderMaterial && !m.isLineBasicMaterial && !m.isSpriteMaterial && !m.isPointsMaterial;
  const add = (geo, mat, mx) => { const pos = geo.attributes.position; if (!pos) return; const idx = geo.index, n = idx ? idx.count : pos.count, t = Math.floor(n / 3); if (!t) return; if (nTri + t > MVR_TRI){ big = true; return; } nTri += t;
    const c = mat.color ? mat.color.getHex() : 0x8a8f99, key = c + '|' + (mat.metalness > .5 ? 'm' : 'd'); let a = by.get(key); if (!a) by.set(key, a = { c, metal: mat.metalness > .5, p: [] });
    for (let k = 0; k < t * 3; k++){ const q = idx ? idx.getX(k) : k; v.fromBufferAttribute(pos, q).applyMatrix4(mx); a.p.push(v.x - origin.x, v.y - origin.y, v.z - origin.z); } };
  const walk = (o, top) => { if (!top && o.visible === false) return; if (o.userData && (o.userData.ghost || o.userData.noExport)) return;
    if (o.isMesh && o.geometry){ let mat = Array.isArray(o.material) ? o.material.find(okMat) : o.material; if (swap && swap.has(mat)) mat = swap.get(mat);
      if (okMat(mat)){ if (o.isInstancedMesh){ for (let k = 0; k < o.count && !big; k++){ o.getMatrixAt(k, I); M.multiplyMatrices(o.matrixWorld, I); add(o.geometry, mat, M); } } else add(o.geometry, mat, o.matrixWorld); } }
    for (const ch of o.children) if (!big) walk(ch, false); };
  root.updateWorldMatrix(true, true); walk(root, true); return { parts: [...by.values()].filter(a => a.p.length), nTri, big }; }
async function mvrGlb(soup){ if (!soup.parts.length) return null; const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js'), sc = new THREE.Scene();
  for (const a of soup.parts){ const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(a.p), 3)); g.computeVertexNormals(); sc.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: a.c, metalness: a.metal ? .7 : .1, roughness: a.metal ? .4 : .8 }))); }
  const buf = await new GLTFExporter().parseAsync(sc, { binary: true }); sc.traverse(o => { if (o.isMesh){ o.geometry.dispose(); o.material.dispose(); } }); return new Uint8Array(buf); }
/* les modèles d'appareils du projet qui partiraient sans fiche GDTF : [{ t, n, how }] ; how = 'cat' (référence du catalogue : on peut lui attacher une fiche), 'gen' (modèle générique du logiciel), 'titan' (personnalité .d4), 'autre' */
function mvrMissing(){ const m = new Map(); for (const o of S.objs){ const t = typeOf(o); if (t.cat !== 'lum' || virt(o) || (t.raw && t.gdtf)) continue; const e = m.get(t.id) || { t, n: 0, how: LIB.includes(t) && t.base ? 'cat' : t.d4 ? 'titan' : LIB.includes(t) ? 'gen' : 'autre' }; e.n++; m.set(t.id, e); } return [...m.values()].sort((a, b) => b.n - a.n); }
/* avant l'export : s'il manque des fiches, on le dit et on propose de les chercher (GDTF Share, version installée) ou de les attacher. Rien n'est attaché sans le choix de l'utilisateur. */
function mvrAsk(){ const miss = mvrMissing(), nL = S.objs.filter(o => typeOf(o).cat === 'lum' && !virt(o)).length; UI.mvrBack = false; if (!miss.length) return exportMvr();
  const nM = miss.reduce((q, e) => q + e.n, 0), why = { gen: 'modèle générique du logiciel : il n\'a pas de fiche', titan: 'personnalité Avolites Titan : pas de fiche GDTF', autre: 'modèle créé à la main : pas de fiche' }; UI.mvrBack = true;
  modal(`<h1>Export MVR</h1><div class="sub"><b>${nM} appareil${nM > 1 ? 's' : ''} sur ${nL}</b> ${nM > 1 ? 'partiraient' : 'partirait'} <b>sans fiche GDTF</b> : l'autre logiciel ${nM > 1 ? 'les' : 'le'} recevra avec position, orientation, nom, numéro et adresse, mais <b>sans type</b>. Avec sa fiche GDTF, un appareil arrive avec son type, ses modes et son vrai maillage.</div>
    <div id="mvrMiss" style="max-height:46vh;overflow:auto;margin:8px 0">${miss.map(e => `<div style="display:flex;gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid var(--line,#2a2f38)"><span style="flex:1"><b>${esc((e.t.brand && !String(e.t.name).startsWith(e.t.brand) ? e.t.brand + ' ' : '') + e.t.name)}</b><br><small style="color:var(--mute,#a3abb8)">${e.n} appareil${e.n > 1 ? 's' : ''}${e.how === 'cat' ? '' : ' · ' + why[e.how]}</small></span>${e.how === 'cat' ? `<button class="b on" data-a="gdtffind" data-id="${esc(e.t.id)}" title="Cherche la fiche dans GDTF Share (version installée, compte GDTF Share)">Chercher sur GDTF Share</button><button class="b" data-a="gdtffile" data-id="${esc(e.t.id)}" title="Un fichier .gdtf que tu as déjà">Fichier .gdtf…</button>` : ''}</div>`).join('')}</div>
    <div class="btns"><button class="b on" data-a="xmvrgo">Exporter ${miss.some(e => e.how === 'cat') ? 'tel quel' : ''}</button><button class="b" data-a="close">Annuler</button></div>`); }
/* 4.96 : la fabrication du fichier (mvrBuild) est séparée de son enregistrement, pour pouvoir aussi l'envoyer par le réseau (MVR-xchange, mvrx.js).
   Les identifiants (uuid) ne sont plus tirés au hasard à chaque export : ils se calculent sur l'identifiant de l'objet dans le projet. Le même projecteur renvoyé deux fois garde le même uuid,
   ce qui laisse au logiciel qui reçoit la possibilité de le reconnaître au lieu de le doubler. */
async function mvrBuild(){
  let Z; try { Z = await zipLib(); } catch (_){ toast('Impossible de charger le module de compression.', true); return null; }
  const files = {}, enc = new TextEncoder(), g = key => { const fn = (seed, str) => { let h = seed >>> 0; for (let i = 0; i < str.length; i++) h = Math.imul(h ^ str.charCodeAt(i), 16777619) >>> 0; return h.toString(16).padStart(8, '0'); }, k = String(key), x = fn(2166136261, k) + fn(40389, k + '#') + fn(7919, '~' + k) + fn(104729, k + k); return `${x.slice(0, 8)}-${x.slice(8, 12)}-4${x.slice(13, 16)}-a${x.slice(17, 20)}-${x.slice(20, 32)}`.toUpperCase(); };
  const layers = {}, f = q => (Math.round(q * 1e6) / 1e6).toString(), put = (L, xml) => (layers[L] = layers[L] || []).push(xml); let nF = 0, nG = 0, nV = 0, nBig = 0, nNo = 0, nJ = 0, glbOk = true; const geos = new Map();
  /* un volume → son fichier dans l'archive ; deux objets au maillage identique partagent le même fichier */
  const geoOf = async (root, origin, swap) => { if (!glbOk || !root) return ''; const soup = mvrSoup(root, origin, swap); if (soup.big){ nBig++; return ''; } let bytes; try { bytes = await mvrGlb(soup); } catch (e){ glbOk = false; return ''; } if (!bytes){ nNo++; return ''; }
    let h = 2166136261; for (let i = 0; i < bytes.length; i += 1 + (bytes.length >> 16)) h = Math.imul(h ^ bytes[i], 16777619) >>> 0; const key = bytes.length + ':' + h; let name = geos.get(key); if (!name){ name = 'geo' + (geos.size + 1) + '.glb'; geos.set(key, name); files[name] = bytes; } nV++; return name; };
  const still = v => `{1,0,0}{0,1,0}{0,0,1}{${a2m(v).map(q => f(q * 1000)).join(',')}}`, geoXml = n => n ? `<Geometries><Geometry3D fileName="${esc(n)}"/></Geometries>` : '<Geometries/>';
  for (const o of S.objs){ const t = typeOf(o), r = RT.get(o.id); if ((t.cat === 'str' && t.kind === 'person') || virt(o)) continue;
    const p = posOf(o), num = Math.max(0, Math.round(+o.n) || 0);
    /* 4.90, relu sur la norme MVR 1.6 (DIN SPEC 15801:2023-12) le 4.12.2026 : FixtureID et FixtureIDNumeric obligatoires (appareil ET objet) ; GDTFSpec seulement si la fiche est DANS l'archive (tout fichier cité doit y être) ; Geometries obligatoire hors Fixture */
    if (t.cat === 'lum'){ const d = o.pan !== undefined ? dirOf(o.pan, o.tilt, new THREE.Vector3()) : new THREE.Vector3(0, -1, 0);
      const w = new THREE.Vector3(...a2m(d)).negate(), ref = Math.abs(w.z) > .95 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 0, 1), u = new THREE.Vector3().crossVectors(ref, w).normalize(), v = new THREE.Vector3().crossVectors(w, u);
      /* 4.100 — UNE LYRE PART BASE DROITE. Jusqu'ici tout projecteur partait tourné vers son point visé : juste pour un PAR ou une découpe (on les règle en les tournant), faux pour une lyre
         (sa base reste droite, c'est la tête qui bouge) et surtout incompatible avec le suivi du pan et du tilt par OSC (ma3.js) : la console compte ses angles depuis la position de repos de la fiche.
         Repère de la fiche GDTF : faisceau au repos vers -Z. Suspendue : Z de la fiche vers le haut ; posée : retournée autour de X. */
      if (t.mover){ const hg = o.hang ? 1 : -1; u.set(1, 0, 0); v.set(0, hg, 0); w.set(0, 0, hg); }
      const P = a2m(p).map(q => q * 1000), mtx = `{${f(u.x)},${f(u.y)},${f(u.z)}}{${f(v.x)},${f(v.y)},${f(v.z)}}{${f(w.x)},${f(w.y)},${f(w.z)}}{${f(P[0])},${f(P[1])},${f(P[2])}}`;
      const gd = t.raw && t.gdtf ? t.gdtf : '', md = t.modes[o.mode || 0]?.[0] || ''; if (gd) files[gd] = t.raw; else nG++;
      put(o.grp || 'Lumière', `<Fixture name="${esc(o.name)}" uuid="${g('o:' + o.id)}"><Matrix>${mtx}</Matrix>${gd ? `<GDTFSpec>${esc(gd)}</GDTFSpec>` : ''}${md ? `<GDTFMode>${esc(md)}</GDTFMode>` : ''}<Addresses>${o.addr ? `<Address break="0">${(o.uni - 1) * 512 + o.addr}</Address>` : ''}</Addresses><FixtureID>${num}</FixtureID><FixtureIDNumeric>${num}</FixtureIDNumeric><UnitNumber>${num}</UnitNumber><FixtureTypeId>0</FixtureTypeId><CustomId>0</CustomId></Fixture>`); nF++; continue; }
    /* décor, son, vidéo, cercle de pont : le volume cuit, la matrice sans rotation */
    const node = t.kind === 'circtruss' ? 'Truss' : 'SceneObject', gn = await geoOf(r && r.root, p);
    put(node === 'Truss' ? 'Structures' : CATS[t.cat], `<${node} name="${esc(o.name)}" uuid="${g('o:' + o.id)}"><Matrix>${still(p)}</Matrix>${geoXml(gn)}<FixtureID>${num || ''}</FixtureID><FixtureIDNumeric>${num}</FixtureIDNumeric></${node}>`); }
  /* les ponts et les tours (structures) : un Truss chacun, repère à son bout « a », à sa hauteur */
  if (window.PONTS && PONTS.mesh3) for (const sp of (S.sups || [])){ if (sp.kind !== 'truss' && sp.kind !== 'totem') continue; const m3 = PONTS.mesh3(sp.id); if (!m3) continue;
    const o3 = new THREE.Vector3(sp.a.x / 1000, (sp.zMm || 0) / 1000, -sp.a.y / 1000), gn = await geoOf(m3.g, o3, m3.swap);
    put('Structures', `<Truss name="${esc(sp.name)}" uuid="${g('s:' + sp.id)}"><Matrix>${still(o3)}</Matrix>${geoXml(gn)}<FixtureID></FixtureID><FixtureIDNumeric>0</FixtureIDNumeric></Truss>`); }
  /* 4.94 — Benjamin, 5.12.2026, après son import dans grandMA3 : « tu sais pourquoi les angles des structures ne passent pas en MVR ? » Les pièces de jonction (angles, tés, croix) sont dessinées
     dans un groupe à part des ponts ; l'export ne parcourait que les ponts. Chaque jonction part maintenant comme un Truss, avec son volume. */
  if (window.PONTS && PONTS.nodes3) for (const nd of PONTS.nodes3()){ const gn = await geoOf(nd.g, nd.at); nd.free(); nJ++;
    put('Structures', `<Truss name="${esc(nd.name)}" uuid="${g('n:' + nd.name + '@' + still(nd.at))}"><Matrix>${still(nd.at)}</Matrix>${geoXml(gn)}<FixtureID></FixtureID><FixtureIDNumeric>0</FixtureIDNumeric></Truss>`); }
  const body = Object.entries(layers).map(([n, xs]) => `<Layer name="${esc(n)}" uuid="${g('l:' + n)}"><ChildList>${xs.join('')}</ChildList></Layer>`).join('');
  files['GeneralSceneDescription.xml'] = enc.encode(`<?xml version="1.0" encoding="UTF-8"?>\n<GeneralSceneDescription verMajor="1" verMinor="6" provider="StageFactory" providerVersion="${esc((window.APP && APP.version) || '')}"><UserData/><Scene><Layers>${body}</Layers></Scene></GeneralSceneDescription>`);
  /* 4.90 — Benjamin, 4.12.2026 : « l'export MVR n'a pas l'air de marcher, ça me fait un zip avec un xml dedans ». Le fichier s'appelait « .mvr.zip » : l'ordinateur l'ouvrait comme un zip, et aucun logiciel ne le prenait pour un MVR. La norme : un zip dont l'extension est .mvr. Le double nom ne reste que dans Claude en ligne, où le téléchargement n'accepte que des extensions connues. */
  return { bytes: Z.zipSync(files), nF, nG, bad: !glbOk, msg: `${nF} appareil${nF > 1 ? 's' : ''}` + (nG ? `, dont ${nG} sans fiche GDTF (${nG > 1 ? 'ils arrivent' : 'il arrive'} sans type)` : nF ? ', fiches GDTF incluses' : '') + ` · ${nV} volume${nV > 1 ? 's' : ''} (décors, ponts)` + (nBig ? ` · ${nBig} objet${nBig > 1 ? 's' : ''} trop lourd${nBig > 1 ? 's' : ''}, parti${nBig > 1 ? 's' : ''} sans volume` : '') + (!glbOk ? ' · volumes non exportés (module glTF indisponible)' : '') + '.' };
}
async function exportMvr(){ const r = await mvrBuild(); if (!r) return; await saveFile(slug(S.name) + (window.claude ? '.mvr.zip' : '.mvr'), r.bytes); toast('MVR exporté : ' + r.msg, r.bad);
}

// ============================================================ interface
let toastT = 0;
function toast(msg, warn){ try { window.SFLOG && SFLOG.crumb((warn ? 'avis ! ' : 'avis : ') + msg); } catch (_){ } const el = $('#toast'); el.textContent = msg; el.className = warn ? 'warn' : ''; el.style.display = 'block'; clearTimeout(toastT); toastT = setTimeout(() => el.style.display = 'none', warn ? 7000 : 3500); }
// ---- « Nouveau modèle » : une référence à soi, avec ses vraies valeurs ; un champ vide reste « inconnu »
const saveUserCat = () => A.store.set('userCat', LIB.filter(t => t.userCat).map(t => t.def));
function libForm(t){ const d = t ? t.def : {}, v = x => x == null ? '' : esc(String(x).replace('.', ',')); UI.libEdit = t ? t.id : null;
  modal(`<h1>${t ? 'Modifier le modèle' : 'Nouveau modèle'}</h1><div class="sub">Recopie les valeurs de la fiche du fabricant. Laisse vide ce que tu ne connais pas : ce sera affiché « inconnu » et compté 0 dans les charges, jamais estimé.</div>
  <div class="pf"><label>Famille</label><select id="nm_fam">${FAMILIES.map(f => `<option value="${f[0]}" ${d.fam === f[0] ? 'selected' : ''}>${esc(f[1])}</option>`).join('')}</select>
  <label>Marque</label><input id="nm_brand" value="${esc(d.brand || '')}" placeholder="Shure"><label>Modèle</label><input id="nm_model" value="${esc(d.model || '')}" placeholder="Beta 58A">
  <label>Poids (kg)</label><input id="nm_w" value="${v(d.w)}" placeholder="inconnu" inputmode="decimal"><label>Largeur (mm)</label><input id="nm_dw" value="${v(d.dim?.[0])}" placeholder="inconnue" inputmode="decimal"><label>Hauteur (mm)</label><input id="nm_dh" value="${v(d.dim?.[1])}" placeholder="inconnue" inputmode="decimal"><label>Profondeur (mm)</label><input id="nm_dd" value="${v(d.dim?.[2])}" placeholder="inconnue" inputmode="decimal">
  <label>Puissance (W)</label><input id="nm_p" value="${v(d.p)}" placeholder="inconnue ; 0 = passif" inputmode="decimal"><label>Canaux DMX</label><input id="nm_ch" value="${v(d.over?.modes?.[0]?.[1])}" placeholder="lumière seulement" inputmode="numeric">
  <label>Lien de la fiche</label><input id="nm_src" value="${esc(d.src || '')}" placeholder="https://…"><label>Remarque</label><input id="nm_note" value="${esc(d.spec?.Remarque || '')}" placeholder="facultatif"></div>
  <div class="btns"><button class="b on" data-a="libok">${t ? 'Enregistrer' : 'Ajouter à ma bibliothèque'}</button><button class="b" data-a="close">Annuler</button></div>`); setTimeout(() => $('#nm_brand')?.focus(), 30); }
function modal(html){ const m = $('#modal'); m.firstElementChild.style.width = ''; m.firstElementChild.innerHTML = html; m.style.display = 'flex'; }
// en mode spectacle, rien n'éclaire la salle si aucun projecteur n'est allumé : on le dit et on laisse une veilleuse
const noLight = () => !window.PLUGINS?.lit() && !(window.DMX?.U?.size) && !S.objs.some(o => !o.hidden && typeOf(o).cat === 'lum' && (o.dim ?? 0) > .01) && !S.objs.some(o => !o.hidden && typeOf(o).cat === 'vid' && o.on !== false);
setInterval(() => { if (!A.live) return; const g = noLight(); if (g !== !!A.liveGuard){ A.liveGuard = g; A.applyAmb(); } }, 800);
/* 4.72.2 — panneau « ça charge » : ouvrir un gros projet fige l'affichage quelques secondes (la carte graphique prépare l'éclairage à la première image). On l'annonce AVANT de commencer,
   et on ne retire le panneau qu'une fois les premières images réellement affichées. fn peut rendre une promesse. */
/* 4.72.3 — PRÉPARER L'ÉCLAIRAGE SANS FIGER. Ce qui bloquait à l'ouverture d'un projet ou au passage en mode spectacle, c'est la compilation des programmes d'éclairage par la carte graphique,
   faite d'un bloc à la première image. warm() la demande D'AVANCE (renderer.compileAsync de three.js) : quand la carte sait compiler en parallèle (KHR_parallel_shader_compile : Chrome et la fenêtre
   StageFactory sous Windows et Mac), l'écran reste vivant pendant ce temps ; sinon la compilation se fait comme avant, à la première image. Pour que les programmes préparés soient EXACTEMENT ceux
   de l'image réelle, trois conditions (trouvées en comparant les sources) : (1) les ombres réparties AVANT (shadowPick) ; (2) le nombre de plans de coupe remis en place (three ne le fait pas dans
   compile : on dessine un objet invisible dans une cible à part) ; (3) la même cible de rendu que l'image (compositeur en qualité moyenne / haute, écran en qualité basse). */
let warmS = null, warmT = null, warmM = null, warmPh = null, warmLast = null;
async function warm(){ const R = A.renderer, info = { ok: false, ms: 0, par: false, avant: 0, apres: 0 }; warmLast = info;
  /* 4.72.11 — la préparation en arrière-plan (compileAsync, point 119) est DÉSACTIVÉE par défaut. Sur le PC de Benjamin (Windows, 30.11) elle restait bloquée à « 87 programmes sur 101 » pendant plus de 2 minutes,
     alors que la préparation à l'image (avant la 4.72.3) prenait une dizaine de secondes. On revient donc à celle-ci : le panneau est affiché, puis la première image fait le travail. Pour rouvrir le chantier :
     localStorage « onex.warm » = « 1 » (les essais t162 et t166 le font). */
  /* 4.72.15 — préparation en deux temps, visible : (1) on demande d'un coup tous les programmes dont la scène a besoin (la carte peut les préparer en parallèle) ; (2) on les termine UN PAR UN en rendant la main
     entre chacun, pour que la barre avance et que la fenêtre réponde. « onex.warm » = « 0 » : tout à la première image (comme la 4.72.11) ; « 1 » : attente en arrière-plan de la 4.72.9 (essais t162, t166). */
  let mode = ''; try { mode = localStorage.getItem('onex.warm') || ''; } catch (_){ } if (mode === '0') return info; info.async = true; const pas = mode !== '1'; info.pas = pas;
  if (!R || !R.compileAsync || document.body.classList.contains('planfull')) return info;
  const t0 = performance.now(), rt0 = R.getRenderTarget(); info.avant = R.info.programs ? R.info.programs.length : 0; try { info.par = !!R.getContext().getExtension('KHR_parallel_shader_compile'); } catch (_){ }
  try { for (const f of A.hooks.update) f(.016); shadowPick(); shT = UI.t; for (const f of A.hooks.update) f(.016);          /* l'état des lumières tel qu'il sera à la première image */
    if (!warmS){ warmS = new THREE.Scene(); warmM = new THREE.Mesh(new THREE.PlaneGeometry(.001, .001), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); warmM.frustumCulled = false; warmS.add(warmM); warmT = new THREE.WebGLRenderTarget(2, 2); warmPh = new THREE.MeshBasicMaterial(); }
    const target = A.drawMode && A.drawMode() === 'composer' && A.composer ? A.composer.readBuffer : null, nClip = m => (R.localClippingEnabled && m && m.clippingPlanes ? m.clippingPlanes.length : 0);
    /* three ne règle pas, dans compile(), le nombre de plans de coupe propre à chaque matière (il le fait objet par objet à l'image) : il garde celui du DERNIER objet dessiné.
       On prépare donc en plusieurs passes, une par nombre de plans : avant chacune, un objet invisible dessiné avec ce nombre de plans le met en place. */
    const clipState = (planes, inter) => { warmM.material.clippingPlanes = planes && planes.length ? planes : null; warmM.material.clipIntersection = !!inter; warmM.material.needsUpdate = true; R.setRenderTarget(warmT); R.render(warmS, A.camera); R.setRenderTarget(target); };
    // passe 1 : tout ce qui n'a pas de plan de coupe. Les objets qui en ont prêtent leur place à une matière neutre le temps du parcours (sinon ils seraient préparés avec 0 plan, pour rien).
    const swapped = [], groups = new Map(), seen = new Set();
    scene.traverse(o => { if (!(o.isMesh || o.isLine || o.isPoints) || !o.material) return; const ms = Array.isArray(o.material) ? o.material : [o.material]; if (!ms.some(m => nClip(m) > 0)) return;
      if (Array.isArray(o.material) || o.isSkinnedMesh || o.isBatchedMesh || !o.isMesh) return;          /* cas rares : laissés tels quels (préparés à la première image) */
      const m = o.material, g = o.geometry, k = m.uuid + '|' + (o.isInstancedMesh ? 'i' + (o.instanceColor ? 'c' : '') : 'm') + '|' + (o.receiveShadow ? 1 : 0) + '|' + (g ? Object.keys(g.attributes).sort().join(',') + (g.morphAttributes && Object.keys(g.morphAttributes).length ? 'M' : '') : '');
      swapped.push([o, m]); o.material = warmPh; if (seen.has(k)) return; seen.add(k);
      let px; if (o.isInstancedMesh){ px = new THREE.InstancedMesh(g, m, 1); if (o.instanceColor) px.setColorAt(0, new THREE.Color(1, 1, 1)); } else px = new THREE.Mesh(g, m); px.receiveShadow = o.receiveShadow; px.castShadow = o.castShadow; px.frustumCulled = false;
      const gk = nClip(m) + (m.clipIntersection ? 'x' : ''); if (!groups.has(gk)) groups.set(gk, { planes: m.clippingPlanes, inter: m.clipIntersection, root: new THREE.Group() }); groups.get(gk).root.add(px); });
    const waits = []; let pass;
    try { clipState(null, false); pass = R.compileAsync(scene, A.camera); } finally { for (const [o, m] of swapped) o.material = m; }
    waits.push(pass);
    // passes suivantes : les matières à plans de coupe (la salle), avec les lumières de la vraie scène
    for (const g of groups.values()){ clipState(g.planes, g.inter); waits.push(R.compileAsync(g.root, A.camera, scene)); }
    clipState(null, false); info.passes = waits.length; info.coupe = swapped.length;
    /* 4.72.9 (Benjamin, 30.11 : « j'ouvre la démo, je mets en mode spectacle et ça plante » ; puis 4.72.10 : « Afficher sans attendre » gelait tout — remplacé par « Annuler », qui revient à la vue de travail) : sur une vraie carte graphique la préparation peut durer longtemps, et rien ne le disait
       (barre sans fin, puis gel de l'image au bout de 40 s). Maintenant : on pousse les commandes à la carte (flush), on compte les programmes prêts, on l'affiche, et l'utilisateur peut passer outre. */
    let done = false; Promise.all(waits).then(() => { done = true; }, () => { done = true; }); const gl = R.getContext(); warmSkip = false; try { gl.flush(); } catch (_){ }
    if (pas){ const P = (R.info.programs || []).slice(), N = P.length; let n = 0, tY = performance.now(); for (const w of waits) w.catch(() => { });
      for (const p of P){ if (warmSkip) break; try { gl.getProgramParameter(p.program, gl.LINK_STATUS); } catch (_){ } n++;          /* attend CE programme, pas les autres : ils continuent d'être préparés pendant ce temps */
        if (performance.now() - tY > 45){ info.prets = n; info.total = N; if (warmProg) try { warmProg(n, N, performance.now() - t0); } catch (_){ } await new Promise(r => setTimeout(r, 0)); tY = performance.now(); } }
      info.prets = n; info.total = N; if (warmProg) try { warmProg(n, N, performance.now() - t0); } catch (_){ } done = !warmSkip; }
    while (!pas && !done && !warmSkip && performance.now() - t0 < 300000){ await new Promise(r => setTimeout(r, 150)); try { gl.flush(); } catch (_){ } const P = R.info.programs || []; let n = 0; for (const p of P){ try { if (!p.isReady || p.isReady()) n++; } catch (_){ } } info.prets = n; info.total = P.length; if (warmProg) try { warmProg(n, P.length, performance.now() - t0); } catch (_){ } }
    info.ok = done; info.saute = warmSkip && !done;
    for (const g of groups.values()) for (const px of g.root.children) if (px.isInstancedMesh) px.dispose();          /* les doublures n'ont servi qu'à désigner matière + géométrie */
  } catch (e){ console.warn('préparation de l’éclairage', e); } finally { R.setRenderTarget(rt0); }
  info.ms = Math.round(performance.now() - t0); info.apres = R.info.programs ? R.info.programs.length : 0; return info; }
/* panneau « ça charge » : annoncé AVANT le travail, retiré une fois les premières images réellement affichées. fn peut rendre une promesse. opt.detail : texte ; opt.tard : n'afficher le panneau
   que si la préparation dure (ms) — pour le passage en mode spectacle, immédiat la plupart du temps. */
let busyN = 0, warmSkip = false, warmProg = null;
function busy(label, fn, opt){ if (typeof opt === 'string') opt = { detail: opt }; opt = opt || {};
  let el = $('#busy'); if (!el){ el = document.createElement('div'); el.id = 'busy'; el.innerHTML = '<style>#busy{position:fixed;inset:0;z-index:60;display:none;align-items:center;justify-content:center;background:rgba(12,13,17,.55);cursor:progress}#busy>div{background:var(--panel,#1d2027);border:1px solid var(--line,#343945);border-radius:6px;padding:18px 22px 16px;min-width:320px;max-width:460px;box-shadow:0 12px 40px rgba(0,0,0,.5)}#busy b{display:block;font-size:14px;font-weight:600;margin-bottom:10px}#busy .bb{height:4px;border-radius:3px;background:#2a2e38;overflow:hidden}#busy .bb i{display:block;width:38%;height:100%;border-radius:3px;background:var(--accent,#f2a93b);will-change:transform;animation:busyRun 1.15s linear infinite}@keyframes busyRun{from{transform:translateX(-110%)}to{transform:translateX(290%)}}#busy small{display:block;margin-top:10px;color:var(--mute,#9aa0ad);font-size:12px;line-height:1.45}#busy em{display:block;margin-top:8px;font-style:normal;font-size:12px;color:var(--ink,#e9ebf0);min-height:16px}#busy button{cursor:pointer}</style><div role="status" aria-live="polite"><b></b><div class="bb"><i></i></div><small></small><em></em><button type="button" class="b" style="display:none;margin-top:10px">Annuler</button></div>'; document.body.appendChild(el); el.querySelector('button').onclick = () => { warmSkip = true; }; }
  const show = () => { el.querySelector('b').textContent = label; el.querySelector('small').textContent = opt.detail || 'La carte graphique prépare l’éclairage : cela peut prendre quelques secondes. Le logiciel ne s’est pas arrêté.'; el.querySelector('em').textContent = ''; el.querySelector('button').style.display = 'none'; { const bar = el.querySelector('.bb i'); bar.style.animation = ''; bar.style.width = ''; bar.style.transform = ''; } el.style.display = 'flex'; };
  warmProg = (n, t, ms) => { if (ms < 400) return; if (!shown){ shown = true; show(); } el.querySelector('em').textContent = `Éclairage prêt : ${n} programme${n > 1 ? 's' : ''} sur ${t} · ${Math.round(ms / 1000)} s`; const bar = el.querySelector('.bb i'); if (t > 0){ bar.style.animation = 'none'; bar.style.width = Math.max(4, Math.round(n / t * 100)) + '%'; bar.style.transform = 'none'; } if (ms > 8000) el.querySelector('small').textContent = 'La carte graphique prépare l’éclairage des projecteurs. La première fois, cela peut prendre plusieurs minutes sur certaines cartes ; le logiciel ne s’est pas arrêté et le reste de la fenêtre répond.'; if (ms > 4000 && opt.annuler) el.querySelector('button').style.display = ''; };
  let shown = false, lateT = 0; if (opt.tard) lateT = setTimeout(() => { shown = true; show(); }, opt.tard); else { shown = true; show(); } busyN++;
  const raf = f => document.hidden ? setTimeout(f, 30) : requestAnimationFrame(f);
  return new Promise(res => { const end = v => { A.hold = false; try { if (shown){ el.querySelector('em').textContent = 'Premières images…'; el.querySelector('button').style.display = 'none'; const bar = el.querySelector('.bb i'); bar.style.animation = ''; bar.style.width = ''; bar.style.transform = ''; } } catch (_){ }
      /* 4.72.14 (Benjamin, 30.11 : « la fenêtre d'attente disparaît mais le logiciel freeze après ») : quatre images ne suffisaient pas. Sur une vraie carte, une partie de la préparation se fait à la
         PREMIÈRE UTILISATION de chaque programme, donc pendant les images suivantes. Le panneau reste jusqu'à ce que l'image tourne vraiment : 6 images de suite sans à-coup (chacune sous 200 ms, ou pas
         plus lente que 1,6 fois la plus rapide vue — pour les machines lentes), et au moins 1,2 s ; 3 minutes au plus. */
      let k = 0, bon = 0, last = performance.now(), mini = Infinity; const t0 = last; const step = () => { const now = performance.now(), dt = now - last; last = now; k++; if (k > 1){ mini = Math.min(mini, dt); bon = dt < 200 || (k > 6 && dt <= mini * 1.6) ? bon + 1 : 0; }
        if (!(bon >= 6 && now - t0 > 1200) && now - t0 < 180000 && !document.hidden) return raf(step); clearTimeout(lateT); warmProg = null; if (--busyN <= 0){ busyN = 0; el.style.display = 'none'; } res(v); }; raf(step); };
    const go = () => { let v; A.hold = true;          /* plus aucune image tant que l'éclairage n'est pas prêt : c'est elle qui figerait tout */
      try { v = fn(); } catch (e){ console.error(e); toast('Ouverture impossible : ' + (e.message || e), true); }
      const guard = setTimeout(() => { A.hold = false; }, 320000);          /* quoi qu'il arrive, l'image repart */
      Promise.resolve(v).then(x => warm().catch(() => { }).then(w => { clearTimeout(guard); if (w && w.async && w.total && !w.ok && opt.annuler){ try { opt.annuler(w); } catch (e){ console.error(e); } } end(x); }), e => { console.error(e); clearTimeout(guard); end(); }); };
    if (opt.tard) go(); else raf(() => raf(go)); });
}
/* passage en mode spectacle demandé par l'utilisateur (bouton, menu, pupitre) : l'éclairage des projecteurs est préparé avant la première image ; le panneau n'apparaît que si cela dure */
function goLive(on){ on = on === undefined ? !A.live : !!on; if (!on || A.live) return void setLive(on); let asyncOn = false; try { asyncOn = localStorage.getItem('onex.warm') === '1'; } catch (_){ } return busy('Passage en mode spectacle…', () => setLive(true), { ...(asyncOn ? { tard: 350 } : {}), detail: asyncOn ? 'La carte graphique prépare l’éclairage des projecteurs. Le logiciel ne s’est pas arrêté.' : 'La carte graphique prépare l’éclairage des projecteurs, programme par programme : la barre avance au fur et à mesure. Le logiciel ne s’est pas arrêté.', annuler: w => { setLive(false); toast(w.saute ? 'Mode spectacle annulé : retour à la vue de travail.' : 'La carte graphique n’a pas fini de préparer l’éclairage en 5 minutes : retour à la vue de travail. Essaie « Rendu… » en qualité basse, puis relance.', !w.saute); } }); }
/* le mode spectacle ne s'enclenche jamais tout seul : quand on lance une mémoire, l'enchaînement ou la musique alors qu'il est éteint, on le dit UNE fois par séance */
let liveSaid = false; function liveHint(){ if (A.live || liveSaid) return; liveSaid = true; toast('Mode spectacle éteint : la lumière de service reste allumée. Le bouton « Mode spectacle » montre le rendu dans le noir.'); }
function setLive(on){ A.live = on; try { const g = A.groups && A.groups.reperes; if (g) for (const q of g.objs) q.visible = g.visible !== false && !on; } catch (_){ }          /* 4.73 : les repères de la salle (axe, nez de scène), tracés en rouge, luisaient dans le noir en mode spectacle */
  A.liveGuard = on && noLight(); if (A.liveGuard) toast(S.objs.some(o => typeOf(o).cat === 'lum') ? 'Mode spectacle : tous les projecteurs sont à zéro. Monte une intensité ou restitue une mémoire. Une veilleuse reste allumée en attendant.' : 'Mode spectacle : il n\'y a aucun projecteur dans ce projet. Pose-en depuis la bibliothèque (onglet Lumière). Une veilleuse reste allumée en attendant.', true); A.applyAmb(); for (const o of S.objs){ const r = RT.get(o.id); if (r) r.dirty = true; } render(); }
const rng = (k, min, max, step, val, unit = '') => `<div class="rv"><input type="range" data-k="${k}" min="${min}" max="${max}" step="${step}" value="${val}"><span data-v="${k}">${fmt(+val, step < 1 ? (step < .1 ? 2 : 1) : 0)}${unit}</span></div>`;
let LIBV = null; const libV = () => LIBV || (LIBV = Object.assign({ view: 'big', grp: 'brand', sort: 'name', proj: false, fiche: true, fav: [], rec: [] }, A.store.get('libv', null) || {})), libVSave = () => A.store.set('libv', libV());
function libHtml(){
  const Q = (UI.libQ || '').trim(), QW = refKey(Q, '') ? Q.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().split(/\s+/).filter(Boolean) : [], CATA = !QW.length && UI.libCat === 'cata', hay = t => ((t.brand || '') + ' ' + t.name + ' ' + (t.fam ? FAM.get(t.fam)?.[1] || '' : '') + ' ' + (t.grp || '')).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const LV = libV(), ALL = [...LIB, ...S.lib], cats = { fav: 'Favoris', rec: 'Utilisés récemment', lum: CATS.lum, vid: CATS.vid, son: CATS.son, str: 'Structure', dec: 'Décor', cata: 'Catalogue', imp: 'Importés', salle: 'Parc' }, PIN = !QW.length && (UI.libCat === 'fav' || UI.libCat === 'rec'), DEC = !QW.length && UI.libCat === 'dec', PK = !QW.length && UI.libCat === 'salle' && window.PARC ? PARC.libList() : null, list0 = QW.length ? [...LIB, ...S.lib].filter(t => !OLDLIB.has(t.id) && QW.every(w => hay(t).includes(w))).slice(0, 80) : CATA ? (UI.libBrand ? refTypes().filter(t => t.brand === UI.libBrand) : []) : PK ? PK.types.map(q => q.t) : UI.libCat === 'imp' ? S.lib : DEC ? LIB.filter(t => t.kind === 'sprop') : PIN ? LV[UI.libCat].map(id => ALL.find(t => t.id === id)).filter(Boolean) : [...LIB.filter(t => t.cat === UI.libCat && t.kind !== 'sprop' && !OLDLIB.has(t.id) && !t.catalog && !t.userCat), ...ALL.filter(t => t.cat === UI.libCat && (t.catalog || t.userCat) && !OLDLIB.has(t.id))], cnt = PK ? new Map(PK.types.map(q => [q.t.id, q])) : null;
  const kgs = t => t.noW ? 'poids inconnu' : (t.w < 1 ? Math.round(t.w * 1000) + ' g' : String(+(+t.w).toFixed(1)).replace('.', ',') + ' kg'), sub0 = t => t.catalog || t.userCat ? [FAM.get(t.fam)?.[1], kgs(t), t.cat === 'lum' && t.modes[0][1] ? t.modes.map(m => m[1]).join('/') + ' can.' : '', t.cat === 'son' && !t.noSpl ? t.spl + ' dB' : ''].filter(Boolean).join(' · ') : t.kind === 'sprop' ? (t.grp || '') : t.cat === 'lum' ? `${t.zoom[0] === t.zoom[1] ? t.zoom[0] + '°' : t.zoom[0] + '–' + t.zoom[1] + '°'} · ${t.modes[0][1]} can.` : t.cat === 'vid' ? `${t.throw[0]}–${t.throw[1]}:1 · ${t.res.join('×')}` : t.cat === 'son' ? `${t.spl} dB max · ${t.kind === 'sub' ? 'omni' : t.hd + '×' + t.vd + '°'}` : t.size ? t.size.join(' × ') + ' m' : '';
  const sub = t => { const q = cnt && cnt.get(t.id); return q ? `<span style="color:${q.placed > q.qty ? '#ff7b7b' : q.placed === q.qty ? '#f0c96a' : 'inherit'}">${q.placed} posé${q.placed > 1 ? 's' : ''} sur ${q.qty}${q.placed > q.qty ? ' · stock dépassé' : ''}</span>${q.dmx === false ? ' <span style="color:#ff7b7b">· DMX à décrire</span>' : ''}` : esc(sub0(t)); };
  const placed = new Map(); for (const o of S.objs) placed.set(o.type, (placed.get(o.type) || 0) + 1);
  const star = t => `<i class="lst${LV.fav.includes(t.id) ? ' on' : ''}" data-a="libfav" data-id="${esc(t.id)}" title="${LV.fav.includes(t.id) ? 'Retirer des favoris' : 'Mettre en favori'}">${LV.fav.includes(t.id) ? '★' : '☆'}</i>`, badge = t => placed.get(t.id) ? `<em class="lbd" title="Déjà dans ce projet">${placed.get(t.id)} posé${placed.get(t.id) > 1 ? 's' : ''}</em>` : '';
  /* d'où vient un modèle, et d'où vient sa forme 3D : écrit sur chaque tuile */
  const orig = t => { if (t.kind === 'sprop' || !(t.cat === 'lum' || t.cat === 'vid' || t.cat === 'son' || t.gdtf || t.d4 || t.model)) return '';
    const src = t.userCat ? ['#b58cff', 'Mon modèle', 'Créé par toi avec « Nouveau modèle… ».'] : t.catalog ? ['#35d0ff', 'Catalogue', 'Référence du catalogue : poids, cotes, puissance relevés sur la fiche du fabricant (voir la source dans sa fiche).'] : S.lib.includes(t) ? (t.gdtf ? ['#3fbf5a', 'Importé · GDTF', 'Fichier GDTF que tu as ajouté (depuis GDTF Share ou un fichier).'] : t.d4 ? ['#3fbf5a', 'Importé · Titan', 'Personnalité Avolites Titan que tu as ajoutée.'] : ['#3fbf5a', 'Importé', 'Ajouté par toi depuis un fichier.']) : ['#a3abb8', 'Générique', 'Modèle type du logiciel : valeurs courantes de la famille, pas celles d\'un appareil précis.'];
    const m3 = t.model ? ['fichier 3D importé', 'Forme 3D : le fichier 3D que tu as importé.'] : t.gdtf && t.raw && t.g3dPrim ? ['volumes simples de la fiche', 'Forme 3D : cette fiche GDTF ne contient aucun maillage, seulement des volumes simples (socle, lyre, tête) à ses cotes. Une autre révision de la fiche, souvent celle du fabricant, peut contenir le vrai modèle.'] : t.gdtf && t.raw && t.g3d !== false ? ['3D de la fiche GDTF', 'Forme 3D : le maillage contenu dans la fiche GDTF (celui du fabricant quand c\'est lui qui l\'a déposée).'] : t.gdtf ? ['3D générique', t.raw ? 'Forme 3D générique : cette fiche GDTF ne contient pas de maillage.' : 'Forme 3D générique : le fichier GDTF n\'est pas sur cet ordinateur.'] : ['3D générique', 'Forme 3D générique : une silhouette de la famille dessinée par le logiciel' + (t.dim ? ', mise aux cotes de la référence' : '') + '. Ce n\'est pas le modèle du fabricant.'];
    return `<small class="lorig" title="${esc(src[2] + ' ' + m3[1])}"><i style="background:${src[0]}"></i>${src[1]}${t.gatt ? ' + fiche GDTF' : ''} · ${m3[0]}</small>`; };
  const tile = t => { const du = t.kind === 'sprop' && window.DECOR && DECOR.ready ? DECOR.thumb(t.key) : null; return `<button draggable="true" data-a="pick" data-id="${esc(t.id)}" class="th ${UI.placing === t.id ? 'on' : ''}" title="Clic : choisir puis cliquer dans la vue · ou glisser directement dans la vue 3D ou le plan">${du ? `<img src="${du}" alt="" loading="lazy">` : `<img data-th="${esc(t.id)}" alt="">`}<span>${esc((t.brand ? t.brand + ' ' : '') + t.name)}${LV.view === 'small' ? '' : `<small>${sub(t)}</small>${orig(t)}`}</span>${badge(t)}${star(t)}</button>`; }, cur = UI.placing && [...LIB, ...S.lib].find(t => t.id === UI.placing), nRef = refTypes().length;
  const mm3 = d => d ? d.map(v => String(v)).join(' × ') + ' mm (l × h × p)' : null, unk = '<span style="color:#f0a23c">inconnu</span>';
  const fiche = t => `<div class="info" id="libFiche" style="border-left:3px solid var(--acc,#f2a93b);"><img class="big" data-th="${esc(t.id)}" data-big="1" alt=""><div><b>${esc(t.brand + ' ' + t.name)}</b> — ${esc(FAM.get(t.fam)?.[1] || '')}${t.userCat ? ' · <i>mon modèle</i>' : ''}</div><table class="t" style="margin:6px 0">
    <tr><td>Poids</td><td class="mono r">${t.noW ? unk : kgs(t)}</td></tr><tr><td>Dimensions</td><td class="mono r">${mm3(t.dim) || unk}</td></tr><tr><td>Puissance électrique</td><td class="mono r">${t.noP ? unk : t.p ? t.p + ' W' : 'aucune (passif)'}</td></tr>
    ${Object.entries(t.spec || {}).map(([k, v]) => `<tr><td>${esc(k)}</td><td class="r">${esc(v)}</td></tr>`).join('')}</table>
    ${t.noThrow ? '<div class="sub" style="color:#f0a23c">Rapport de projection non relevé (souvent : appareil vendu sans optique) : celui du modèle générique est utilisé, ce n\'est pas une donnée de cet appareil.</div>' : ''}${t.cat === 'lum' && (t.noZoom || t.noLm) ? `<div class="sub" style="color:#f0a23c">${[t.noZoom ? 'ouverture' : '', t.noLm ? 'flux' : ''].filter(Boolean).join(' et ')} non relevé${t.noZoom && t.noLm ? 's' : ''} : le faisceau dessiné reprend ${t.noZoom && t.noLm ? 'ceux' : 'celui'} du modèle générique, ce n\'est pas une donnée de cet appareil.</div>` : ''}${t.cat === 'lum' && t.noDmx ? '<div class="sub">DMX : le nombre de canaux est connu, pas leur ordre. L\'appareil se pose, se patche et se règle à la main ; pour le piloter en DMX, importe sa personnalité (Titan) ou décris ses canaux.</div>' : ''}
    <div class="sub">Modèle 3D : générique « ${esc(LIB.find(x => x.id === t.base)?.name || '')} »${t.kind === 'gear' ? ' — ' + ({ console: 'console sur pieds', rack: 'appareil en rack', di: 'boîte de direct', hoist: 'palan à chaîne', lift: 'pied de levage', panel: 'dalle LED', fog: 'machine à fumée' }[t.shape] || 'boîtier') + (t.noDim ? ', gabarit par défaut car les dimensions sont inconnues' : ', aux dimensions de la fiche') : t.kind === 'mic' ? ' — micro ' + ({ crayon: 'crayon', large: 'à large membrane', grave: 'de grosse caisse', plat: 'de surface', boule: 'main' }[t.micShape] || '') + (t.dim ? ' à sa taille réelle' : '') : t.dim ? ' mis aux dimensions de la fiche' : ''}. ${t.src ? `Source : <a href="${esc(t.src)}" target="_blank" rel="noopener">${esc(t.src.replace(/^https?:\/\/(www\.)?/, '').split('/')[0])}</a> (${t.srcKind === 'fabricant' ? 'fabricant' : t.srcKind === 'catalogue' ? 'catalogue du fabricant, lecture automatique' : t.srcKind === 'copie' ? 'fiche du fabricant, copie hébergée ailleurs' : t.srcKind === 'revendeur' ? 'revendeur' : 'saisie par toi'}).` : 'Source : saisie par toi, sans lien.'}</div>
    ${t.cat === 'lum' && LIB.includes(t) && t.base ? `<div class="sub" id="gdtfBox"><b>Fiche GDTF</b> (vrai maillage, modes, ordre des canaux DMX, roues de gobos et de couleurs) : ${t.gatt ? `attachée — « ${esc(t.gdtfName || t.gdtf)} », ${t.modes.length} mode(s)${t.raw ? '' : ' · fichier absent de cet ordinateur : rattache-le pour le maillage et les gobos'}.` : 'aucune.'}<div class="btns" style="margin-top:6px">${t.gatt ? `<button class="b" data-a="gdtfdetach" data-id="${esc(t.id)}">Retirer la fiche</button>` : ''}<button class="b${t.gatt ? '' : ' on'}" data-a="gdtffind" data-id="${esc(t.id)}">Chercher sur GDTF Share</button><button class="b" data-a="gdtffile" data-id="${esc(t.id)}">Attacher un fichier .gdtf…</button>${t.gatt && t.raw ? `<button class="b" data-a="gdtfrep" data-id="${esc(t.id)}">Rapport de conformité GDTF</button>` : ''}</div></div>` : ''}
    ${t.userCat ? `<div class="btns"><button class="b" data-a="libedit" data-id="${esc(t.id)}">Modifier</button><button class="b" data-a="libdel" data-id="${esc(t.id)}">Supprimer de ma bibliothèque</button></div>` : ''}</div>`;
  /* ---- filtres, tri, groupes : la liste à montrer ---- */
  const brandsOf = L => [...L.reduce((m, t) => m.set(t.brand || '', (m.get(t.brand || '') || 0) + 1), new Map())].sort((a, b) => a[0].localeCompare(b[0], 'fr')), BR = CATA ? brandsOf(refTypes()) : brandsOf(list0);
  let list = list0, FI = ''; if (UI.libBrand && !CATA && !QW.length) list = list.filter(t => UI.libBrand === '__gen' ? !t.brand : t.brand === UI.libBrand); if (LV.proj) list = list.filter(t => placed.get(t.id));
  const nm = t => (t.brand ? t.brand + ' ' : '') + t.name, num = (a, b, k) => (k(a) == null ? 1e12 : k(a)) - (k(b) == null ? 1e12 : k(b)), SORT = { name: (a, b) => t0(a) - t0(b) || a.name.localeCompare(b.name, 'fr', { numeric: true }), brand: (a, b) => (a.brand || '').localeCompare(b.brand || '', 'fr') || a.name.localeCompare(b.name, 'fr', { numeric: true }), w: (a, b) => num(a, b, t => t.noW || !(t.w > 0) ? null : t.w), p: (a, b) => num(a, b, t => t.noP || !(t.p > 0) ? null : t.p) }, t0 = t => t.brand ? 1 : 0;
  if (!(PIN && UI.libCat === 'rec') && !(LV.sort === 'name' && !list.some(t => t.brand))) list = [...list].sort(SORT[LV.sort] || SORT.name);          /* tri « nom » sur des modèles tous génériques : l'ordre d'origine de la bibliothèque est gardé */
  const famOf = t => t.kind === 'sprop' ? (t.grp || 'Décor') : t.fam ? (FAM.get(t.fam)?.[1] || 'Autres') : 'Génériques', keyB = t => t.brand || 'Génériques';
  function listing(){ if (!list.length) return `<div class="info">${LV.proj ? 'Aucun de ces modèles n\'est posé dans ce projet (filtre « Dans ce projet » du menu Affichage).' : UI.libCat === 'fav' && !QW.length ? 'Aucun favori pour l\'instant : clique l\'étoile ☆ d\'un modèle.' : UI.libCat === 'rec' && !QW.length ? 'Rien de posé récemment.' : PK ? '' : UI.libCat === 'imp' && !QW.length ? 'Aucun type importé pour l\'instant.' : 'Aucun modèle ici.'}</div>`;
    let gk = LV.grp === 'fam' ? famOf : LV.grp === 'brand' ? keyB : null; if (DEC && LV.grp !== 'none') gk = famOf; if (gk === keyB && new Set(list.map(keyB)).size < 2) gk = new Set(list.map(famOf)).size > 1 ? famOf : null;
    const G = new Map(); for (const t of list){ const k = gk ? gk(t) : ''; (G.get(k) || G.set(k, []).get(k)).push(t); } const keys = [...G.keys()].sort((a, b) => (a === 'Génériques' ? -1 : b === 'Génériques' ? 1 : 0) || a.localeCompare(b, 'fr', { numeric: true })), few = keys.length <= 3 || QW.length || UI.libBrand || DEC || PIN || PK;
    const CAP = LV.view === 'list' ? 800 : 160; let left = CAP, cut = 0;
    const kgs2 = t => t.noW || !(t.w > 0) ? '' : kgs(t), ch = t => t.cat === 'lum' && t.modes && t.modes[0] && t.modes[0][1] ? t.modes.map(m => m[1]).join(' / ') : '';
    const rowsOf = L => LV.view === 'list' ? `<table class="libt"><thead><tr><th></th><th data-a="libopt" data-id="sort:brand">Constructeur${LV.sort === 'brand' ? ' ▲' : ''}</th><th data-a="libopt" data-id="sort:name">Modèle${LV.sort === 'name' ? ' ▲' : ''}</th><th>Famille</th><th class="r" data-a="libopt" data-id="sort:w">Poids${LV.sort === 'w' ? ' ▲' : ''}</th><th class="r" data-a="libopt" data-id="sort:p">Puissance${LV.sort === 'p' ? ' ▲' : ''}</th><th class="r">Canaux DMX</th><th class="r">Posés</th></tr></thead><tbody>${L.map(t => `<tr draggable="true" data-a="pick" data-id="${esc(t.id)}" class="${UI.placing === t.id ? 'on' : ''}"><td>${star(t)}</td><td class="mu">${esc(t.brand || '')}</td><td>${esc(t.name)}</td><td class="mu">${esc(t.kind === 'sprop' ? (t.grp || '') : t.fam ? (FAM.get(t.fam)?.[1] || '') : 'générique')}</td><td class="r"${kgs2(t) ? '' : ' title="Poids inconnu / non relevé"'}>${kgs2(t)}</td><td class="r">${t.noP || !(t.p > 0) ? '' : t.p + ' W'}</td><td class="r">${ch(t)}</td><td class="r">${placed.get(t.id) || ''}</td></tr>`).join('')}</tbody></table>` : DEC && LV.view !== 'small' ? `<div class="lib dec">${L.map(t => { const u = DECOR.thumb(t.key); return `<button draggable="true" data-a="pick" data-id="${esc(t.id)}" class="${UI.placing === t.id ? 'on' : ''}">${u ? `<img src="${u}" alt="" loading="lazy">` : '<span class="ph"></span>'}${esc(t.name)}<small>${sub(t)}</small>${badge(t)}${star(t)}</button>`; }).join('')}</div>` : `<div class="lib${LV.view === 'small' ? ' sm' : ''}">${L.map(tile).join('')}</div>`;
    let h = ''; for (const k of keys){ const L = G.get(k), ov = UI.libOpen && UI.libOpen[k], open = !gk || (ov != null ? ov : few || k === 'Génériques' || L.some(t => t.id === UI.placing));
      if (gk) h += `<h2 class="libg" data-a="libgrp" data-id="${esc(k)}" data-open="${open ? 1 : 0}">${open ? '▾' : '▸'} ${esc(k)} <small>${L.length}</small></h2>`; if (!open) continue; const part = L.slice(0, Math.max(0, left)); left -= part.length; cut += L.length - part.length; if (part.length) h += rowsOf(part); }
    return h + (cut ? `<div class="info">${cut} modèle${cut > 1 ? 's' : ''} de plus non affiché${cut > 1 ? 's' : ''} : choisis un constructeur, replie des groupes, ou passe en « Liste ».</div>` : ''); }
  const opt = (k, v, l) => `<button data-a="libopt" data-id="${k}:${v}" class="${LV[k] === v ? 'on' : ''}">${LV[k] === v ? '●' : '○'} ${l}</button>`, chk = (k, l, on) => `<button data-a="libopt" data-id="${k}:!" class="${on ? 'on' : ''}">${on ? '☑' : '☐'} ${l}</button>`;
  return `<div class="libx"><div class="libmain"><div class="libtop"><input id="libQ" type="search" placeholder="Chercher dans toute la bibliothèque : marque, modèle, famille…" value="${esc(Q)}">
    <select class="inp" data-lv="cat" title="Catégorie"${QW.length ? ' disabled' : ''}>${Object.entries(cats).map(([k, v]) => `<option value="${k}"${UI.libCat === k ? ' selected' : ''}>${k === 'fav' ? '★ ' : ''}${v}${k === 'imp' && S.lib.length ? ' (' + S.lib.length + ')' : k === 'cata' ? ' : références réelles (' + nRef + ')' : k === 'fav' && LV.fav.length ? ' (' + LV.fav.length + ')' : ''}</option>${k === 'rec' ? '<option disabled>──────────</option>' : ''}`).join('')}</select>
    <select class="inp" data-lv="brand" title="Constructeur"${QW.length || DEC || PK || !BR.length ? ' disabled' : ''}><option value="">Tous les constructeurs</option>${BR.map(([b, n]) => `<option value="${b ? esc(b) : '__gen'}"${UI.libBrand === (b || '__gen') ? ' selected' : ''}>${b ? esc(b) : 'Génériques (sans marque)'} (${n})</option>`).join('')}</select>
    <details class="libmenu"><summary class="b">Affichage ▾</summary><div class="libpop"><b>Vue</b>${opt('view', 'big', 'Grandes vignettes')}${opt('view', 'small', 'Petites vignettes')}${opt('view', 'list', 'Liste détaillée')}<b>Grouper</b>${opt('grp', 'brand', 'Par constructeur')}${opt('grp', 'fam', 'Par famille')}${opt('grp', 'none', 'Sans groupe')}<b>Trier</b>${opt('sort', 'name', 'Par nom')}${opt('sort', 'brand', 'Par constructeur')}${opt('sort', 'w', 'Par poids')}${opt('sort', 'p', 'Par puissance')}<b>Options</b>${chk('proj', 'Seulement ce qui est dans ce projet', LV.proj)}${chk('fiche', 'Fiche technique du modèle choisi', LV.fiche !== false)}</div></details>
    <button class="b" data-a="libnew">Nouveau modèle…</button><button class="b" data-a="libwin" title="${window.LIBWIN && LIBWIN.on ? 'Remettre la bibliothèque dans le tiroir du bas' : 'Détacher la bibliothèque dans sa propre fenêtre, à déplacer et redimensionner'}">${window.LIBWIN && LIBWIN.on ? '⇲ Ancrer' : '⇱ Détacher'}</button></div>
  ${QW.length ? `<div class="info">${list.length ? list.length + ' résultat' + (list.length > 1 ? 's' : '') : 'Rien ne correspond. « Nouveau modèle… » permet de l\'ajouter avec ses vraies valeurs.'}</div>` : ''}${(FI = cur && (cur.catalog || cur.userCat) ? fiche(cur) : cur && cur.kind !== 'sprop' ? `<div class="info" id="libFiche" ><img class="big" data-th="${esc(cur.id)}" data-big="1" alt=""><div><b>${esc(cur.name)}</b>${cur.gdtf ? ` — fiche GDTF importée${cur.raw ? (cur.g3d === false ? ', sans modèle 3D dans la fiche : modèle générique' : ', modèle 3D de la fiche') : ' (le fichier n\'est plus en mémoire : réimporte-le pour revoir son modèle 3D)'}` : ' — modèle générique de la bibliothèque, valeurs indicatives'}</div><div class="sub">${esc(sub0(cur))}${cur.w ? ' · ' + kgs(cur) : ''}${cur.p ? ' · ' + cur.p + ' W' : ''}</div>${cur.gdtf && cur.raw ? `<div class="btns" style="margin-top:6px"><button class="b" data-a="gdtfrep" data-id="${esc(cur.id)}" title="Ce que StageFactory prend en charge dans cette fiche, et ce qu'il ne prend pas encore">Rapport de conformité GDTF</button></div>` : ''}</div>` : '', '')}${CATA ? `<div class="info">Références réelles : chaque valeur vient d'une fiche, ce qui n'a pas été lu reste « inconnu ». ${UI.libBrand ? 'Clique une référence pour voir sa fiche et la poser.' : 'Choisis une marque, ou cherche directement un modèle dans le champ ci-dessus.'}</div>${UI.libBrand ? `<div class="btns"><button class="b" data-a="libbrand" data-id="">← Toutes les marques</button><b style="align-self:center;margin-left:8px">${esc(UI.libBrand)}</b></div>` : `<div class="lib">${(m => [...m.entries()].sort((a, b) => a[0].localeCompare(b[0], 'fr')).map(([b, n]) => `<button data-a="libbrand" data-id="${esc(b)}">${esc(b)}<small>${n} référence${n > 1 ? 's' : ''}</small></button>`).join(''))(refTypes().reduce((m, t) => m.set(t.brand, (m.get(t.brand) || 0) + 1), new Map()))}</div>`}` : ''}${PK ? `<div class="info">${PK.head}</div><div class="btns"><button class="b on" data-a="parc">Parc de matériel…</button></div>` : ''}
  ${UI.placing ? (blkType(UI.placing) ? `<div class="info warn"><b>Praticables en bloc.</b> Trace un rectangle à la souris (vue 3D ou plan 2D) : il se remplit de modules. Ou clique une fois pour poser le bloc ci-dessous, centré sous le pointeur. Le coin de départ se colle aux praticables voisins. Maj : continuer. Échap : annuler.</div>
  <div class="pf" id="blkBox"><label>Colonnes</label><input type="number" data-ser="blkCols" min="1" max="40" step="1" value="${UI.blkCols}"><label>Rangées</label><input type="number" data-ser="blkRows" min="1" max="40" step="1" value="${UI.blkRows}"><label>Hauteur</label><select data-ser="blkH">${[.2, .4, .6, .8, 1, 1.2, 1.4, 1.6].map(v => `<option value="${v}" ${Math.abs(v - UI.blkH) < .01 ? 'selected' : ''}>${Math.round(v * 100)} cm</option>`).join('')}</select><label>Tourner les modules (1 × 2)</label><input type="checkbox" data-ser="blkRot" ${UI.blkRot ? 'checked' : ''}></div>` : `<div class="info warn">Clique dans la vue pour poser (perche, passerelle ou sol). <b>Plusieurs d'un coup</b> : règle la quantité ci-dessous, puis presse et tire une ligne à la souris, dans la vue 3D ou sur le plan 2D. Maj : continuer à poser. Échap : annuler.</div>
  <div class="pf" id="serieBox"><label>Quantité</label><input type="number" data-ser="serie" min="1" max="60" step="1" value="${UI.serie}"><label>ou un tous les (m)</label><input type="number" data-ser="serieStep" min="0" max="20" step="0.05" value="${UI.serieStep || ''}" placeholder="libre"><label>Symétrique à l'axe</label><input type="checkbox" data-ser="serieSym" ${UI.serieSym ? 'checked' : ''}></div>`) : `<div class="info">Choisis un matériel, puis clique dans la vue. Sur une perche ou une passerelle, il s'accroche dessous.</div>`}
  <div class="lorigleg" title="Chaque tuile dit d'où vient le modèle et d'où vient sa forme 3D. Survole la ligne d'une tuile pour le détail."><span><i style="background:#a3abb8"></i><b>Générique</b> modèle type du logiciel</span><span><i style="background:#35d0ff"></i><b>Catalogue</b> valeurs du fabricant</span><span><i style="background:#3fbf5a"></i><b>Importé</b> ton fichier GDTF ou Titan</span><span><i style="background:#b58cff"></i><b>Mon modèle</b></span><span>· <b>3D générique</b> = silhouette du logiciel, <b>3D de la fiche GDTF</b> = maillage du fichier</span></div>
  ${DEC && !(window.DECOR && DECOR.ready) ? (window.DECOR?.load(), '<div class="info">Lecture des modèles de décor et des personnages…</div>') : CATA && !UI.libBrand ? '' : listing()}${UI.libCat === 'str' && !QW.length && !PK && window.PONTS && PONTS.libHtml ? PONTS.libHtml() : ''}${PK && PK.other.length ? `<div class="info"><b>Sans modèle 3D</b> (micros, backline, accessoires) : ${PK.other.map(l => esc(l.qty + ' × ' + l.label)).join(' · ')}</div>` : ''}
  ${UI.libCat === 'str' ? `<div class="btns"><button class="b on" data-a="scene">Scène en praticables…</button></div>` : ''}<h2>Importer</h2><div class="btns"><button class="b on" data-a="flib">Bibliothèques Titan et GDTF Share…</button><button class="b" data-a="import">Fichiers GDTF, Avolites .d4, MVR ou JSON…</button></div>
  <div class="info">Une personnalité <b>Avolites .d4</b> (dossier FixtureLibrary de Titan) ajoute le projecteur avec tous ses modes et l'ordre exact de ses canaux : patché pareil dans Titan, il répond juste. Un <b>GDTF</b> ajoute un projecteur à la bibliothèque (modes DMX, zoom, flux, poids). Un <b>MVR</b> pose aussi les projecteurs à leur position avec leur patch. On en trouve sur gdtf-share.com et dans les exports Vectorworks, Capture ou grandMA3.</div></div>${FI && LV.fiche !== false ? `<aside class="libside"><a class="libx-x" data-a="libopt" data-id="fiche:!" title="Fermer la fiche (elle se rouvre par le menu Affichage)">✕</a>${FI}</aside>` : ''}</div>`;
}
function objHtml(){
  const bad = conflicts(), rows = Object.keys(CATS).map(c => { const os = S.objs.filter(o => typeOf(o).cat === c).sort((a, b) => a.n - b.n); if (!os.length) return '';
    return `<div style="color:var(--mute);font-size:10px;text-transform:uppercase;letter-spacing:.08em;cursor:default;padding-top:6px">${CATS[c]} · ${os.length}</div>` + os.map(o => `<div data-a="sel" data-id="${o.id}" class="${UI.sel.includes(o.id) ? 'sel' : ''}"><span class="mono" style="width:26px;color:var(--mute)">${o.n}</span><span>${esc(o.name)}</span><span class="ad mono ${bad.has(o.id) ? 'warn' : ''}">${c === 'lum' ? addrStr(o) : ''}</span></div>`).join(''); }).join('');
  return `<h2>Objets du projet (${S.objs.length})</h2><div class="olist">${rows || '<div>Aucun objet</div>'}</div>`;
}
function propHtml(){
  const sel = selObjs(); if (!sel.length) return `<div class="info">Rien de sélectionné. Clique un objet dans la vue ou dans la liste. Maj + clic pour en sélectionner plusieurs.</div>` + (window.OBJLIST ? OBJLIST.mini() : objHtml());
  const o = sel[sel.length - 1], t = typeOf(o), same = sel.filter(x => typeOf(x).cat === t.cat), multi = sel.length > 1;
  let h = `<div class="btns"><button class="b" data-a="dup">Dupliquer</button><button class="b" data-a="array">Répéter en ligne…</button>${o.pan !== undefined ? `<button class="b ${UI.aiming ? 'on' : ''}" data-a="aim">Viser un point (V)</button>` : ''}<button class="b red" data-a="del">Supprimer</button></div>`;
  h += `<div class="info"><b>${multi ? sel.length + ' objets · ' : ''}${esc((t.brand ? t.brand + ' ' : '') + t.name)}</b><br>${t.w && !sel.every(virt) ? fmt(multi ? t.w : weightOf(o), 1) + ' kg' : ''}${t.p ? ' · ' + t.p + ' W' : ''}${t.cat === 'lum' ? ' · ' + t.lumens.toLocaleString('fr') + ' lm' : ''}<span id="photo"></span></div>`;
  h += `<div class="pf">${multi ? '' : `<label>Nom</label><input type="text" data-k="name" value="${esc(o.name)}"><label>Numéro</label><input type="number" data-k="n" value="${o.n}">`}
    <label>Position</label><div class="tri">${[0, 1, 2].map(i => `<input type="number" step="0.05" data-pos="${i}" value="${o.pos[i]}" title="${['X : jardin − / cour +', 'Y : hauteur', 'Z : distance au nez de scène'][i]}">`).join('')}</div>
    ${t.kind === 'circtruss' && CERC && !multi ? `<label>Poids</label><input type="text" class="inp" disabled value="${CERC.info(o).kg != null ? fmt(CERC.info(o).kg, 1) + ' kg' : 'inconnu'}" title="Poids du catalogue du fabricant : il ne se saisit pas ici. Absent du catalogue, il reste inconnu.">` : `<label>Poids (kg)</label><input type="number" class="inp" data-k="w" min="0" step="0.1" value="${weightOf(o)}" title="Poids utilisé par le plan de charge. Valeur du modèle : ${fmt(t.w || 0, 1)} kg">
    <label>Accroche</label><select class="inp" data-k="hang"><option value="">Posé au sol</option><option value="fixe" ${o.hang === 'fixe' ? 'selected' : ''}>Accroche fixe</option><option value="perche" ${o.hang === 'perche' ? 'selected' : ''}>Sur perche (suit la hauteur)</option>${o.hang === 'cercle' ? '<option value="cercle" selected>Sur cercle (le suit)</option>' : ''}${window.PONTS && (S.sups || []).some(q => q.kind === 'truss') ? `<option value="pont" ${o.hang === 'pont' ? 'selected' : ''}>Sur pont${o.hang === 'pont' ? ' : ' + esc(PONTS.nameOf(o.sid)) : ' (le plus proche)'}</option>` : ''}</select>`}${window.LAYERS ? LAYERS.fiche(o) : ''}${window.LARRAY && o.la && !multi ? LARRAY.fiche(o) : ''}`;
    if (o.hang === 'perche' && !multi){ const sm = window.RIG ? RIG.sum(o.pi ?? 0) : null; h += `<label>Perche</label><select class="inp" data-k="pi">${A.PERCHES.map((P, i) => P.off ? '' : `<option value="${i}"${i === o.pi ? ' selected' : ''}>P${i + 1} — à ${fmt(P.z, 2)} m</option>`).join('')}</select>${sm ? `<div class="info" style="margin-top:6px;border:1px solid ${sm.col}">Perche ${o.pi + 1} : <b>${fmt(sm.kg, 0)} kg</b> utiles, taux <b>${fmt(sm.util * 100, 0)} %</b> · <a data-a="rig" style="cursor:pointer;text-decoration:underline">plan de charge</a></div>` : ''}`; }
  if (t.cat === 'lum'){
    h += `<label>Groupe</label><input type="text" data-k="grp" value="${esc(o.grp || '')}" list="grps"><datalist id="grps">${groups().map(g => `<option value="${esc(g)}">`).join('')}</datalist>
    ${multi ? '' : `<label>DMX</label><div class="tri"><input type="number" min="1" max="64" data-k="uni" value="${o.uni}" title="Univers"><input type="number" min="0" max="512" data-k="addr" value="${o.addr}" title="Adresse"><select class="inp" data-k="mode" title="Mode">${t.modes.map((m, i) => `<option value="${i}" ${i === (o.mode || 0) ? 'selected' : ''}>${esc(m[0])} · ${m[1]}</option>`).join('')}</select></div>`}
    <label>Intensité</label>${rng('dim', 0, 1, .01, o.dim)}${(() => { const LM = t.lmp && t.lmp[o.mode || 0]; if (multi || !LM || !LM.c) return ''; if (LM.c > 24) return `<label>Lampes</label><div class="sub">${LM.c} lampes ou groupes réglables un par un : à la ligne de commande du pupitre, « Fixture ${o.n ?? 1}.3 At 50 ».</div>`; return Array.from({ length: LM.c }, (_, i) => `<label title="${esc(LM.nm[i] || '')} — son niveau, multiplié par l'intensité. Au pupitre : Fixture ${o.n ?? 1}.${i + 1} At 50">Lampe ${i + 1}</label>${rng('cell' + i, 0, 1, .01, o.cells && o.cells[i] !== undefined ? o.cells[i] : 1)}`).join(''); })()}
    <label>Couleur</label><div class="sws">${SWATCH.map(c => `<i style="background:${c}" data-c="${c}"></i>`).join('')}<input type="color" data-k="color" value="${o.color}"></div>${t.color === 'rgb' && LEDW ? `<label title="La couleur est prise dans l'image d'un mur LED ou d'une source invisible, à l'endroit où l'appareil se trouve vu de face. Une barre LED y lit dix points sur sa longueur. Le réglage de couleur ci-dessus ne sert plus.">Piloté en vidéo</label><select class="inp" data-k="pixsrc"><option value="">Non</option>${LEDW.walls().map(w => `<option value="${w.id}"${o.pix && o.pix.src === w.id ? ' selected' : ''}>${esc(w.name || 'Mur LED')}</option>`).join('')}</select>` : ''}
    ${t.zoom[0] !== t.zoom[1] ? `<label>Zoom</label>${rng('zoom', t.zoom[0], t.zoom[1], .5, clamp(o.zoom, t.zoom[0], t.zoom[1]), '°')}` : ''}
    ${((FC, FL) => `${FC.iris ? `<label>Iris</label>${rng('iris', .15, 1, .01, o.iris ?? 1)}` : ''}${FC.gobo ? `<label>Gobo</label><select class="inp" data-k="gobo" title="${FL.real ? 'Gobos de la fiche GDTF de cet appareil, avec leurs images' : 'Motifs génériques dessinés par le logiciel (pas ceux d\'un fabricant)'}">${FL.gobos.map((g, i) => `<option value="${i}" ${(o.gobo || 0) === i ? 'selected' : ''}>${i ? i + ' · ' : ''}${esc(g)}</option>`).join('')}</select>${o.gobo ? `<label>Orientation du gobo</label>${rng('gobor', 0, 360, 1, o.gobor || 0, '°')}<label>Rotation du gobo</label>${rng('gobos', -2, 2, .05, o.gobos || 0, ' tr/s')}` : ''}` : ''}${FC.wheel ? `<label>Roue de couleurs</label><select class="inp" data-k="cw" title="${FL.real ? 'Filtres de la fiche GDTF (couleurs CIE de la fiche)' : 'Filtres génériques (pas ceux d\'un fabricant) : ils retirent de la lumière'}">${FL.wheel.map((c, i) => `<option value="${i}" ${(o.cw || 0) === i ? 'selected' : ''}>${esc(c[0])}</option>`).join('')}</select>` : ''}${FC.cto ? `<label>CTO</label>${rng('cto', 0, 1, .01, o.cto || 0)}` : ''}${FC.prism ? `<label>Prisme</label><select class="inp" data-k="prism">${FL.prisms.map(n => `<option value="${n}" ${(o.prism || 0) === n ? 'selected' : ''}>${n ? n + ' facettes' : 'Aucun'}</option>`).join('')}</select>${o.prism ? `<label>Orientation du prisme</label>${rng('prismr', 0, 360, 1, o.prismr || 0, '°')}<label>Rotation du prisme</label>${rng('prisms', -2, 2, .05, o.prisms || 0, ' tr/s')}` : ''}` : ''}${FC.gobo || FC.blades ? `<label>Netteté</label>${rng('focus', 0, 1, .01, o.focus || 0)}` : ''}${FC.blades ? ['haut', 'droit', 'bas', 'gauche'].map((n, i) => `<label>Couteau ${n}</label>${rng('b' + (i + 1), 0, 1, .01, o['b' + (i + 1)] || 0)}<label>Angle ${n}</label>${rng('b' + (i + 1) + 'r', -45, 45, .5, o['b' + (i + 1) + 'r'] || 0, '°')}`).join('') : ''}`)(fxCaps(t), fxLists(t))}
    <label>Pan</label>${rng('pan', -180, 180, .5, o.pan, '°')}<label>Tilt</label>${rng('tilt', 0, 180, .5, o.tilt, '°')}
    ${same.length > 1 ? `<label>Éventail</label>${rng('fan', -30, 30, .5, 0, '°')}` : ''}
    <label>Effet</label><select class="inp" data-k="fx">${Object.entries(FXS).map(([k, v]) => `<option value="${k}" ${o.fx === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
    <label>Effet 2</label><select class="inp" data-k="fx2">${Object.entries(FXS).map(([k, v]) => `<option value="${k}" ${(o.fx2 || 'fixe') === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
    <label>Effet 3</label><select class="inp" data-k="fx3">${Object.entries(FXS).map(([k, v]) => `<option value="${k}" ${(o.fx3 || 'fixe') === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
    <label>Vitesse</label>${rng('speed', .05, 3, .05, o.speed)}`;
  } else if (t.cat === 'vid'){
    h += `<label>Allumé</label><div><input type="checkbox" data-k="on" ${o.on !== false ? 'checked' : ''}></div>
    <label>Contenu</label><select class="inp" data-k="content">${[['mire', 'Mire de réglage'], ['blanc', 'Blanc'], ['degrade', 'Dégradé'], ['image', 'Image…'], ['video', 'Vidéo…'], ['cam', 'Source en direct : caméra, carte d\'acquisition, NDI…'], ['ndi', 'Source en direct : NDI (réseau)…'], ['ecran', 'Source en direct : écran ou fenêtre…']].map(([k, v]) => `<option value="${k}" ${o.content === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
    <label title="${esc(t.lensSrc || 'Aucune liste d\'optiques relevée pour cet appareil : tu peux saisir le rapport de la tienne.')}">Optique</label><select class="inp" data-k="lens">${t.lenses ? t.lenses.map(l => `<option value="${l.id}"${l.id === vpLens(o, t)?.id ? ' selected' : ''}>${esc(l.name)}</option>`).join('') : `<option value=""${o.lens === '__c' ? '' : ' selected'}>${t.noThrow || !(t.catalog || t.userCat) ? 'Générique' : 'Celle de la fiche'} (${fmt(t.throw[0], 2)}–${fmt(t.throw[1], 2)}:1)</option>`}<option value="__c"${vpLens(o, t)?.custom ? ' selected' : ''}>Saisir une optique…</option></select>
    ${vpLens(o, t)?.custom ? `<label title="Rapport de projection de ton optique, lu sur sa fiche : distance ÷ largeur d'image. Pour une optique fixe, mets la même valeur deux fois.">Son rapport</label><div style="display:flex;gap:6px;align-items:center"><input type="number" class="inp" data-k="lcA" min="0.2" max="20" step="0.01" value="${+(+o.lcA).toFixed(3)}" style="width:5.2em"> à <input type="number" class="inp" data-k="lcB" min="0.2" max="20" step="0.01" value="${+(+(o.lcB || o.lcA)).toFixed(3)}" style="width:5.2em"> :1</div>` : t.lensNominal ? `<label></label><div><small style="color:var(--text-muted,#a3abb8)">rapport nominal de la fiche ; décalage non relevé</small></div>` : ''}
    <label>Rapport</label>${vpThrow(o, t)[0] === vpThrow(o, t)[1] ? `<div><b>${fmt(vpThrow(o, t)[0], 2)}:1</b> <small style="color:var(--text-muted,#a3abb8)">optique fixe : pour changer la taille, déplace le projecteur</small></div>` : rng('throw', vpThrow(o, t)[0], vpThrow(o, t)[1], .01, clamp(o.throw, vpThrow(o, t)[0], vpThrow(o, t)[1]), ':1')}
    <label>Luminosité</label>${rng('bright', .1, 1, .01, o.bright ?? 1)}
    <label>Pan</label>${rng('pan', -180, 180, .5, o.pan, '°')}<label>Tilt</label>${rng('tilt', 0, 180, .5, o.tilt, '°')}
    ${(SH => { const src = SH.typ ? 'plage type, NON relevée chez le fabricant : à vérifier sur la fiche de l\'optique' : SH.max ? 'plage la plus large du projecteur d\'après le fabricant : elle se réduit avec certaines optiques' : 'plage de cette optique d\'après le fabricant', [lh, lv] = shiftFit(SH, o.lsh || 0, o.lsv || 0);
      if (SH.none) return `<label>Décalage</label><div><small style="color:var(--text-muted,#a3abb8)">cette optique ne se décale pas${SH.typ ? ' (ultra-courte focale : valeur type, à vérifier sur sa fiche)' : ' (fiche du fabricant)'}</small></div>`;
      const Z = shiftZone(SH), xs = Z.map(p => p[0]), ys = Z.map(p => p[1]), m = Math.max(...xs.map(Math.abs), ...ys.map(Math.abs), 10) * 1.12, X = x => (60 + x / m * 52).toFixed(1), Y = y => (46 - y / m * 40).toFixed(1);
      return `<label title="Décalage d'optique (lens shift) : l'optique se déplace devant la matrice, l'image glisse sur l'écran en restant rectangulaire (pas de trapèze, contrairement à une inclinaison). En % de la largeur d'image. ${src}.">Décalage H</label>${rng('lsh', SH.h[0], SH.h[1], .5, lh, ' %')}
    <label title="Décalage d'optique vertical, en % de la hauteur d'image. ${src}${SH.hung ? ' ; plage retournée car le projecteur est suspendu tête en bas' : ''}.">Décalage V</label>${rng('lsv', SH.v[0], SH.v[1], .5, lv, ' %')}
    <label title="Zone de décalage permise : plus l'optique est décalée dans un sens, moins il reste de marge dans l'autre.">Zone de décalage</label><div class="shz" data-shz="1"><svg viewBox="0 0 120 92" width="120" height="92" data-m="${m.toFixed(2)}" style="display:block"><rect x="1" y="1" width="118" height="90" rx="5" fill="none" stroke="currentColor" stroke-opacity=".18"/><line x1="8" y1="46" x2="112" y2="46" stroke="currentColor" stroke-opacity=".2"/><line x1="60" y1="6" x2="60" y2="86" stroke="currentColor" stroke-opacity=".2"/><polygon points="${Z.map(p => X(p[0]) + ',' + Y(p[1])).join(' ')}" fill="rgba(242,169,59,.14)" stroke="#f2a93b" stroke-width="1.2"${SH.typ ? ' stroke-dasharray="4 3"' : ''}/><circle cx="${X(lh)}" cy="${Y(lv)}" r="3.4" fill="#f2a93b"/></svg><small style="display:block;max-width:230px;color:var(--text-muted,#a3abb8)">${SH.typ ? '⚠ ' : ''}${src}.${SH.zone === 'rect' ? '' : ' Forme de la zone : losange prudent, le schéma de la notice fait foi.'}</small></div>`; })(vpShift(o, t))}${window.VIDEO ? VIDEO.fiche(o, t) : ''}`;
  } else if (t.cat === 'son'){
    h += `<label>Actif</label><div><input type="checkbox" data-k="on" ${o.on !== false ? 'checked' : ''}></div>
    <label>Niveau</label>${rng('gain', -30, 0, .5, o.gain || 0, ' dB')}
    <label>Pan</label>${rng('pan', -180, 180, .5, o.pan, '°')}<label>Tilt</label>${rng('tilt', 0, 180, .5, o.tilt, '°')}`;
  } else {
    h += `<label>Rotation</label>${rng('yaw', -180, 180, 1, o.yaw || 0, '°')}`;
    if (t.kind === 'ledwall'){ const I = LEDW.info(o); h += `</div><div class="info">${fmt(I.w, 2)} × ${fmt(I.h, 2)} m · ${I.px} × ${I.py} px${virt(o) ? '<br><b>Source d\'image invisible</b> : elle n\'est ni dessinée dans la salle ou sur le plan, ni comptée dans le matériel. Elle se choisit ici, dans la liste des objets.' : ' · ' + I.kg + ' kg'}</div><div class="btns"><button class="b on" data-a="ledcfg">Configurer le mur LED…</button></div><div class="pf">`; }
    if (t.kind === 'circtruss' && CERC){ const I = CERC.info(o); h += `</div><div class="info">${esc(I.name)}<br>Poids : ${I.kg != null ? fmt(I.kg, 1) + ' kg' : 'inconnu'}${I.udl != null ? ' · charge répartie admissible ' + I.udl + ' kg/m sur ' + I.c.pts + ' points' : ' · charges admissibles inconnues'}</div><div class="btns"><button class="b on" data-a="cerccfg">Régler le cercle…</button></div><div class="pf">`; }
    if (t.kind === 'drape') h += `${RID && RID.isArc(o) ? '' : `<label>Largeur</label>${rng('size0', .5, 30, .05, (o.size || t.size)[0], ' m')}`}<label>Hauteur</label>${rng('size1', .3, 20, .05, (o.size || t.size)[1], ' m')}${RID && RID.isD(o) && !multi ? RID.inspHtml(o) : ''}`;
    if (t.kind === 'mesh3d'){ const k = o.sc || 1, sz = t.size || [0, 0, 0]; h += `<label title="Agrandit ou réduit le modèle importé. 1 = la taille choisie à l'import.">Échelle</label><input type="number" class="inp" data-k="sc" min="0.01" step="0.05" value="${+(+k).toFixed(3)}"><label>Taille</label><div><b>${fmt(sz[0] * k, 2)} × ${fmt(sz[1] * k, 2)} × ${fmt(sz[2] * k, 2)} m</b> <small style="color:var(--text-muted,#a3abb8)">larg. × prof. × haut. · ${(t.model?.tri || 0).toLocaleString('fr')} triangles · ${esc(t.model?.src?.file || '')}</small></div>`; }
    if (t.kind === 'screen') h += `<label>Largeur</label>${rng('size0', 1, 14, .05, (o.size || t.size)[0], ' m')}<label>Hauteur</label>${rng('size1', .5, 8, .025, (o.size || t.size)[1], ' m')}`;
    if (t.kind === 'truss') h += `<label>Longueur</label>${rng('len', .5, 14, .5, o.len || t.len, ' m')}`;
    if (t.kind === 'prim'){ const sz = o.size || t.size, ni = (k, v, mn = .01) => `<input type="number" class="inp" data-k="${k}" min="${mn}" step="0.05" value="${+(+v).toFixed(3)}">`, flat = t.shape === 'plane';
      h += `<label>Largeur (m)</label>${ni('size0', sz[0])}<label>Profondeur (m)</label>${ni('size1', sz[1])}${flat ? '' : `<label>${t.shape === 'torus' ? 'Épaisseur (m)' : 'Hauteur (m)'}</label>${ni('size2', sz[2])}`}<label>Matière</label><select class="inp" data-k="mat">${MATS.map(([k, l]) => `<option value="${k}"${(o.mat || 'peint') === k ? ' selected' : ''}>${l}</option>`).join('')}</select><label>Couleur</label><input type="color" data-k="pcol" value="${o.pcol || MATBY.get(o.mat || 'peint').col}"><label>Bascule avant-arrière</label>${rng('rx', -180, 180, 1, o.rx || 0, '°')}<label>Bascule de côté</label>${rng('rz', -180, 180, 1, o.rz || 0, '°')}`; }
    if (t.kind === 'sprop'){ const sz = o.size || t.size, mx = v => Math.max(4, Math.ceil(v * 3)); h += `<label>Largeur</label>${rng('size0', .05, mx(t.size[0]), .01, sz[0], ' m')}<label>Profondeur</label>${rng('size1', .01, mx(t.size[1]), .01, sz[1], ' m')}<label>Hauteur</label>${rng('size2', .01, mx(t.size[2]), .01, sz[2], ' m')}${window.DECOR && DECOR.ready && !DECOR.isPerson(t.key) ? `<label>Teinte</label><select class="inp" data-k="tint">${DECOR.tints().map(([k, l]) => `<option value="${k}"${(o.tint || '') === k ? ' selected' : ''}>${l}</option>`).join('')}</select>` : ''}<label>Poids (kg)</label><input type="number" class="inp" data-k="w" min="0" step="0.5" value="${o.w ?? ''}" placeholder="inconnu">`; }
    if (t.kind === 'riser') h += `<label>Hauteur</label>${rng('size2', .2, 1.6, .2, (o.size || t.size)[2], ' m')}`;
    if (t.kind === 'stairs') h += `<label>Largeur</label>${rng('size0', .6, 3, .1, (o.size || t.size)[0], ' m')}<label>Hauteur</label>${rng('size2', .2, 1.6, .2, (o.size || t.size)[2], ' m')}`;
    if (t.kind === 'rail') h += `<label>Longueur</label>${rng('len', .5, 4, .5, o.len || t.len, ' m')}`;
    if (t.kind === 'riser' && !t.shape) h += `</div><div class="btns"><button class="b on" data-a="dress">Habiller la scène (jupe, garde-corps, escalier)…</button></div><div class="pf">`;
  }
  return h + '</div>' + (window.OBJLIST ? OBJLIST.mini() : objHtml());
}
function photo(){
  const el = $('#photo'); if (!el) return; const o = selObjs().pop(); if (!o) return; const t = typeOf(o), r = RT.get(o.id); let s = '';
  if (t.cat === 'lum'){ r.head.getWorldPosition(_v); const d = dirOf(o.pan, o.tilt, new THREE.Vector3()), h = hitAlong(_v.clone(), d), D = h ? h.distance : 0, z = clamp(o.zoom, t.zoom[0], t.zoom[1]);
    if (D) s = `<br>Distance <b>${fmt(D, 1)} m</b> · tache <b>⌀ ${fmt(2 * D * Math.tan(z * D2R / 2), 2)} m</b> · <b>${Math.round(candela(t.lumens, z) * (o.dim ?? 1) / (D * D)).toLocaleString('fr')} lux</b> au centre`; }
  else if (t.cat === 'vid' && r.geom){ const G = r.geom; s = `<br>Distance <b>${fmt(G.D, 1)} m</b> · image <b>${fmt(G.W, 2)} × ${fmt(G.H, 2)} m</b><br><b>${Math.round(G.lux).toLocaleString('fr')} lux</b> sur écran blanc · pixel <b>${fmt(G.px, 1)} mm</b>${G.kx > .01 || G.ky > .01 ? `<br><span style="color:var(--warn,#f2a93b)">Trapèze : ${G.kx > .01 ? `largeur ${fmt(G.wT, 2)} m en haut, ${fmt(G.wB, 2)} m en bas` : ''}${G.kx > .01 && G.ky > .01 ? ' · ' : ''}${G.ky > .01 ? `hauteur ${fmt(G.hL, 2)} m à gauche, ${fmt(G.hR, 2)} m à droite` : ''}</span>` : ''}${G.spill ? `<br><span style="color:var(--warn,#f2a93b)">L'image déborde de la surface visée.</span>` : ''}${G.op.warp ? `<br>4 coins réglés : ${Math.round(G.op.used * 100)} % de la matrice utilisée` : ''}${window.VIDEO ? VIDEO.info(o, G) : ''}`; }
  else if (t.cat === 'son'){ r.head.getWorldPosition(_v); const d = dirOf(o.pan, o.tilt, new THREE.Vector3()); const L = [{ o, t, src: _v.clone(), d }]; s = `<br>Dans l'axe : <b>${fmt(splAt(_v.clone().addScaledVector(d, 10), L), 0)} dB</b> à 10 m · <b>${fmt(splAt(_v.clone().addScaledVector(d, 20), L), 0)} dB</b> à 20 m (max, champ direct)`; }
  el.innerHTML = s;
}
const groups = () => [...new Set(S.objs.filter(o => typeOf(o).cat === 'lum' && o.grp).map(o => o.grp))];
function conHtml(){
  return `<div class="swt"><div><b>Mode spectacle</b><div class="dmx">Éteint la lumière de service, allume projecteurs et vidéo</div></div><div class="tg ${A.live ? 'on' : ''}" data-a="live"></div></div>
  <div class="btns"><button class="b on" data-a="desk">Ouvrir le pupitre lumière</button></div>${window.ENG && ENG.progCount().v ? `<div class="btns"><button class="b" data-a="pclear" title="Les réglages faits à la main passent devant les mémoires tant qu'ils ne sont pas vidés ou enregistrés">Vider le programmeur (${ENG.progCount().v} valeur(s))</button></div>` : ''}<h2>Mémoires</h2><div class="mem">${S.cues.map((c, i) => `<button data-a="cue" data-id="${i}" class="${UI.cue === i ? 'on' : ''}" title="Double-clic : renommer">${esc(c.name)}</button>`).join('')}</div>
  <div class="btns"><button class="b" data-a="rec">+ Enregistrer l'état</button>${UI.cue >= 0 && S.cues[UI.cue] ? `<button class="b" data-a="upd">Mettre à jour</button><button class="b" data-a="ren">Renommer</button><button class="b red" data-a="delcue">Suppr.</button>` : ''}</div>
  ${UI.cue >= 0 && S.cues[UI.cue] ? `<div class="pf" style="grid-template-columns:1fr 1fr"><label>Fondu d'entrée (s)</label><input type="number" class="inp" data-cq="fade" min="0" max="60" step="0.1" value="${S.cues[UI.cue].fade ?? 1.5}"><label>Tenue en enchaînement (s)</label><input type="number" class="inp" data-cq="hold" min="0.5" max="600" step="0.5" value="${S.cues[UI.cue].hold ?? 6}"></div>` : ''}
  <div class="btns"><button class="b${UI.auto ? ' on' : ''}" data-a="auto">${UI.auto ? '■ Arrêter l\'enchaînement' : '▶ Enchaîner les mémoires'}</button><button class="b" data-a="cnext">Suivante ▸</button></div>
  ${UI.cue >= 0 && S.cues[UI.cue] ? `<div class="pf"><label>Fondu</label>${rng('cuefade', 0, 8, .1, S.cues[UI.cue].fade ?? 1.5, ' s')}</div>` : ''}
  <h2>Général</h2><div class="pf"><label>Master</label>${rng('master', 0, 1, .01, S.master)}<label>Fumée</label>${rng('haze', 0, 1, .01, S.haze)}<label title="Un peu de lumière partout en mode spectacle, pour voir la salle et le matériel. Aussi à côté du bouton Spectacle.">Lumière d'ambiance</label>${rng('house', 0, 1, .01, A.houseLevel)}</div>
  <button class="bo ${S.black ? 'on' : ''}" data-a="black">BLACKOUT</button>
  <h2>Groupes</h2>${groups().map(g => { const os = S.objs.filter(o => o.grp === g), d = os.reduce((s, o) => s + (o.dim || 0), 0) / os.length;
    return `<div class="card"><div class="hd"><span class="dot" style="background:${os[0].fx === 'arc' ? 'conic-gradient(red,yellow,lime,cyan,blue,magenta,red)' : os[0].color}"></span><span class="nm" data-a="selgrp" data-id="${esc(g)}">${esc(g)}<br><span class="ad mono">${os.length} proj. · cliquer pour régler</span></span><input type="range" min="0" max="1" step="0.01" value="${d}" data-g="${esc(g)}"></div></div>`; }).join('') || '<div class="info">Donne un nom de groupe à tes projecteurs (onglet Réglages) pour les piloter ensemble ici.</div>'}`;
}
function docHtml(){
  const bad = conflicts(), W = S.objs.reduce((s, o) => s + weightOf(o), 0), Wh = S.objs.filter(o => o.hang).reduce((s, o) => s + weightOf(o), 0), P = S.objs.reduce((s, o) => s + powerOf(o), 0);
  const un = {}; for (const o of S.objs) if (typeOf(o).cat === 'lum' && o.addr) un[o.uni] = (un[o.uni] || 0) + modeCh(o);
  const gr = gearRows().slice(1);
  return `<div class="pf"><label>Projet</label><input type="text" data-k="showname" value="${esc(S.name)}"></div>
  <div class="btns"><button class="b" data-a="csave">${DISQ() ? 'Enregistrer' : 'Enregistrer en ligne'}</button><button class="b" data-a="cload">${DISQ() ? 'Dernier enregistrement' : 'Recharger'}</button>${DISQ() ? '<button class="b" data-a="dqList">Projets et sauvegardes…</button>' : ''}<button class="b" data-a="xproj">Exporter le projet</button><button class="b" data-a="import">Importer…</button><button class="b" data-a="demo">Projet de démo</button><button class="b red" data-a="clear">Tout vider</button></div>
  <div class="info">${db ? 'La sauvegarde en ligne est liée à ton compte.' : (DISQ() ? 'Sauvegardé automatiquement dans ' + esc(SF_DISQUE.dossier) + ', avec des copies datées. Ctrl+S : un fichier dans « projets ».' : 'Le projet est gardé dans ce navigateur. Pour le conserver ou le transférer, exporte-le.')} Annuler : Ctrl+Z.</div>
  <h2>Synthèse</h2><div class="info"><b>${S.objs.length}</b> objets · poids total <b>${fmt(W, 0)} kg</b>, dont <b>${fmt(Wh, 0)} kg accrochés</b><br>Puissance installée <b>${fmt(P / 1000, 1)} kW</b> · ${fmt(P / 230, 0)} A en mono 230 V · ${fmt(P / (400 * 1.732), 0)} A par phase en tri 400 V<br>
  DMX : ${Object.entries(un).map(([u, c]) => `univers ${u} : <b>${c}</b>/512`).join(' · ') || 'aucun canal'}${bad.size ? `<br><span class="warn">${bad.size} projecteur(s) en conflit d'adresse</span>` : ''}${window.PLUGINS ? PLUGINS.summary() : ''}</div>
  <div class="btns"><button class="b" data-a="autopatch">Patch automatique</button><button class="b" data-a="xpatch">Patch (CSV)</button><button class="b" data-a="xgear">Liste de matériel (CSV)</button><button class="b" data-a="rig">Plan de charge des perches</button><button class="b" data-a="xmvr">Export MVR</button></div>
  ${window.PUB ? PUB.docHtml() : ''}<h2>Affichage technique</h2>
  <label class="chk"><input type="checkbox" data-k="labels" ${UI.labels ? 'checked' : ''}> Étiquettes (numéro et adresse)</label>
  <label class="chk"><input type="checkbox" data-k="cov" ${UI.cov ? 'checked' : ''}> Couverture des enceintes et gabarits vidéo</label>
  <label class="chk"><input type="checkbox" data-k="spl" ${UI.spl ? 'checked' : ''}> Carte de niveau sonore (public)</label>
  ${UI.spl && UI.splRange ? `<div class="legend"><span>${UI.splRange[0]} dB</span><i></i><span>${UI.splRange[1]} dB</span></div><div class="info">Médiane dans le public : <b>${fmt(UI.splRange[2], 0)} dB</b> (niveau maximal des enceintes actives, hors subs).</div><div class="info">Niveau maximal en champ direct à hauteur d'oreille, sans réflexions ni occultation : une estimation de couverture, pas une simulation acoustique.</div>` : ''}
  <h2>Matériel</h2><table class="t"><tr><th>Matériel</th><th>Qté</th><th>kg</th><th>W</th></tr>${gr.map(r => `<tr><td>${esc(r[1])}</td><td>${r[2]}</td><td>${r[4]}</td><td>${r[6]}</td></tr>`).join('')}</table>`;
}
const panelFocus = () => { const a = document.activeElement; return $('#console').contains(a) || !!document.querySelector('#drawer')?.contains(a) || !!(a && a.closest && a.closest('.drp')); };
function render(){
  const DR = window.DRAWER; if (DR && (UI.tab === 'lib' || UI.tab === 'list' || UI.tab === 'con')){ DR.show(UI.tab); UI.tab = UI.sel.length || window.PONTS?.sel ? 'prop' : 'doc'; }
  const el = $('#console'), st = el.scrollTop, inner = [...el.querySelectorAll('.olist')].map(q => [q.id, q.scrollTop]), tabs = DR ? { prop: 'Réglages', doc: 'Projet' } : { lib: 'Biblio.', list: 'Objets', prop: 'Réglages', con: 'Console', doc: 'Projet' };
  el.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center"><h1>${DR ? 'Inspecteur' : 'Atelier'}</h1><span><span class="b" data-a="undo" title="Annuler (Ctrl+Z)">↶</span> <span class="b" data-a="redo" title="Rétablir (Ctrl+Y)">↷</span> <span style="cursor:pointer;color:var(--mute);margin-left:6px" data-a="closep">✕</span></span></div>
  <div class="tabs">${Object.entries(tabs).map(([k, v]) => `<button data-a="tab" data-id="${k}" class="${UI.tab === k ? 'on' : ''}">${v}${k === 'prop' && UI.sel.length ? ' (' + UI.sel.length + ')' : ''}</button>`).join('')}</div>
  <div id="tabBody">${{ lib: libHtml, list: () => window.WS ? WS.listHtml() : '', prop: () => (!UI.sel.length && window.PONTS && (PONTS.sel || PONTS.node) ? PONTS.propHtml() : propHtml()), con: conHtml, doc: docHtml }[UI.tab]()}</div>`;
  DR?.refresh(); window.DESK?.sync(); el.scrollTop = st; { const now = [...el.querySelectorAll('.olist')]; inner.forEach(([id, top], i) => { const q = id ? now.find(x => x.id === id) : now[i]; if (q && (!id || q.id === id)) q.scrollTop = top; }); } photo();
  A.canvas.style.cursor = UI.placing || UI.aiming ? 'crosshair' : '';
}
function refreshProps(){ if (UI.tab === 'prop' && !panelFocus()) render(); else if (UI.tab === 'prop'){ const o = selObjs().pop(); if (o) document.querySelectorAll('#console [data-pos]').forEach(i => { if (document.activeElement !== i) i.value = o.pos[+i.dataset.pos]; }); photo(); } }
function syncDoc(){ if (!panelFocus() || document.activeElement.type === 'checkbox') render(); }
function syncConsole(){ if ((UI.tab === 'con' || window.DRAWER?.is('con')) && !panelFocus()) render(); }
let fanBase = null;
function onInput(e){
  const el = e.target, k = el.dataset.k, val = el.type === 'checkbox' ? el.checked : el.value;
  const lab = el.parentElement?.querySelector(`[data-v="${k}"]`); if (lab) lab.textContent = fmt(+val, +el.step < 1 ? (+el.step < .1 ? 2 : 1) : 0) + (lab.textContent.match(/[^\d,.\-]+$/)?.[0] || '');
  if (el.dataset.cq){ const c = S.cues[UI.cue]; if (c){ pushUndo('cq', 'Temps de la mémoire'); c[el.dataset.cq] = Math.max(0, +val || 0); touch(); } return; }
  if (el.dataset.g){ pushUndo('g' + el.dataset.g); UI.fade = null; for (const o of S.objs) if (o.grp === el.dataset.g) o.dim = +val; touch(); return; }
  if (el.dataset.pos !== undefined){ pushUndo('pos'); const i = +el.dataset.pos, sel = selObjs(), p = sel[sel.length - 1], dlt = (+val || 0) - p.pos[i]; for (const o of sel) o.pos[i] = Math.round((o.pos[i] + dlt) * 1000) / 1000; touch(); photo(); return; }
  if (!k) return;
  if (k === 'master'){ S.master = +val; return; } if (k === 'haze'){ S.haze = +val; UI.fade = null; return touch(); } if (k === 'house'){ A.setHouse(+val); return; }
  if (k === 'cuefade'){ if (S.cues[UI.cue]) S.cues[UI.cue].fade = +val; return touch(); }
  if (k === 'showname'){ S.name = val; return touch(); }
  if (k === 'labels'){ UI.labels = val; return; } if (k === 'cov'){ UI.cov = val; return touch(true); } if (k === 'spl'){ UI.spl = val; splMap(); return render(); }
  const sel = selObjs(), p = sel[sel.length - 1]; if (!p) return; const cat = typeOf(p).cat, tg = sel.filter(o => typeOf(o).cat === cat);
  pushUndo('p' + k); UI.fade = null;
  if (k === 'pixsrc'){ for (const o of tg){ if (typeOf(o).color !== 'rgb') continue; if (val) o.pix = { src: val }; else delete o.pix; } return touch(); }
  if (k === 'fan'){ fanBase = fanBase && fanBase.key === UI.sel.join() ? fanBase : { key: UI.sel.join(), pan: tg.reduce((s, o) => s + o.pan, 0) / tg.length }; const so = [...tg].sort((a, b) => a.pos[0] - b.pos[0]); so.forEach((o, i) => o.pan = fanBase.pan + (i - (so.length - 1) / 2) * +val); return touch(); }
  if (k === 'name' || k === 'n' || k === 'uni' || k === 'addr'){ p[k] = k === 'name' ? val : Math.max(0, parseInt(val) || 0); return touch(); }
  for (const o of tg){
    if (/^size\d$/.test(k)){ o.size = [...(o.size || typeOf(o).size)]; o.size[+k[4]] = +val; }
    else if (k === 'pi'){ o.pi = +val; o.pos[2] = A.PERCHES[o.pi].z; }
    else if (k === 'hang'){ const was = !!o.hang; o.hang = val || null; if (o.hang !== 'perche') delete o.pi; if (o.hang === 'pont'){ if (!window.PONTS?.attachNearest(o)) o.hang = 'fixe'; } else delete o.sid; }
    else if (k === 'tint'){ if (val) o.tint = val; else delete o.tint; } else if (k === 'w'){ if (val === '' || !(+val >= 0)) delete o.w; else o.w = +val; } else if (['fx', 'fx2', 'fx3', 'color', 'content', 'grp', 'pcol', 'lens'].includes(k)) o[k] = val; else if (k === 'mat'){ o.mat = val; o.pcol = MATBY.get(val)?.col || o.pcol; } else if (k === 'on') o.on = val; else if (k === 'mode'){ o.mode = +val; delete o.cells; } else if (/^cell\d+$/.test(k)){ const n = typeOf(o).lmp?.[o.mode || 0]?.c || 0, cs = Array.from({ length: n }, (_, q) => o.cells && o.cells[q] !== undefined ? o.cells[q] : 1); cs[+k.slice(4)] = clamp(+val, 0, 1); o.cells = cs; } else o[k] = +val;
    if (k === 'sc') o.sc = clamp(+val || 1, .001, 1000);
    if (/^size|^len$|^hang$|^tint$|^pcol$|^rx$|^rz$|^mat$|^sc$/.test(k) || (k === 'mode' && typeOf(o).ggeo)) rebuild(o);          /* 4.106 : changer de mode peut changer d'arbre de géométrie (fiche GDTF) */
  }
  if (k === 'lsh' || k === 'lsv'){ for (const o of tg){ const t = typeOf(o); if (t.cat !== 'vid') continue; const [h, v] = shiftFit(vpShift(o, t), o.lsh || 0, o.lsv || 0, k === 'lsh' ? 'h' : 'v'); o.lsh = h; o.lsv = v; } { el.value = p[k]; if (lab) lab.textContent = fmt(p[k], 1) + ' %'; const sv = (el.closest('#console') || document).querySelector('.shz svg'), c = sv && sv.querySelector('circle'), m = sv && +sv.dataset.m; if (c && m){ c.setAttribute('cx', (60 + (p.lsh || 0) / m * 52).toFixed(1)); c.setAttribute('cy', (46 - (p.lsv || 0) / m * 40).toFixed(1)); } } }
  if (k === 'lens'){ for (const o of tg){ const t = typeOf(o); if (o.lens === '') delete o.lens; if (o.lens === '__c' && !(+o.lcA > 0)){ delete o.lens; const T0 = vpThrow(o, t); o.lcA = T0[0]; o.lcB = T0[1]; o.lens = '__c'; } const TR = vpThrow(o, t); o.throw = clamp(o.throw ?? TR[0], TR[0], TR[1]); const [h, v] = shiftFit(vpShift(o, t), o.lsh || 0, o.lsv || 0); o.lsh = h; o.lsv = v; } }
  if (k === 'hang' || k === 'mat' || k === 'lens') select(UI.sel); else if (/^size|^len$|^tint$|^pcol$|^rx$|^rz$|^sc$/.test(k) || (k === 'mode' && tg.some(o => typeOf(o).ggeo))) reattach();
  if (k === 'content' && (val === 'image' || val === 'video')) pickMedia(p, val); else if (k === 'content' && (val === 'cam' || val === 'ecran' || val === 'ndi') && window.VIDEO) VIDEO.live(p, val);
  touch(); photo();
}
function pickMedia(o, kind){
  const inp = document.createElement('input'); inp.type = 'file'; inp.accept = kind === 'image' ? 'image/*' : 'video/*';
  inp.onchange = () => { const f = inp.files[0]; if (!f) return; const url = URL.createObjectURL(f); let el;
    if (kind === 'image'){ el = new Image(); el.onload = () => touch(true); el.src = url; } else { el = document.createElement('video'); el.src = url; el.loop = true; el.muted = true; el.playsInline = true; el.play().catch(() => {}); }
    MEDIA.set(o.id, { el, kind }); touch(true); };
  inp.click();
}
let lastSel = { id: null, t: 0 };   // les deux clics d'un double-clic doivent tomber sur la même ligne (pas sur l'œil ou le cadenas)
function onClick(e){
  const sw = e.target.closest('.sws i'); if (sw){ pushUndo('pcolor'); UI.fade = null; for (const o of selObjs()) if (typeOf(o).cat === 'lum'){ o.color = sw.dataset.c; if (o.fx === 'arc') o.fx = 'fixe'; } touch(); return render(); }
  const el = e.target.closest('[data-a]'); if (!el) return; const a = el.dataset.a, id = el.dataset.id;
  const acts = {
    tab(){ UI.tab = id; render(); }, libcat(){ UI.libCat = id; UI.libBrand = ''; render(); }, libfav(){ const L = libV(), i = L.fav.indexOf(id); i < 0 ? L.fav.unshift(id) : L.fav.splice(i, 1); libVSave(); render(); }, libopt(){ const [k, v] = id.split(':'), L = libV(); L[k] = v === '!' ? !L[k] : v; libVSave(); render(); }, libgrp(){ UI.libOpen = UI.libOpen || {}; UI.libOpen[id] = !(el && el.dataset.open === '1'); render(); }, libwin(){ window.LIBWIN?.toggle(); }, parc(){ window.PARC?.open(); }, closep(){ A.toggleConsole(false); }, undo, redo,
    gdtfdetach(){ gdtfDetach(id); },
    async gdtfrep(){ const t = [...LIB, ...S.lib].find(q => q.id === id); if (t) modal(await gdtfReport(t)); },
    gdtffile(){ const i = document.createElement('input'); i.type = 'file'; i.accept = '.gdtf'; i.onchange = async () => { const f = i.files[0]; if (f && await gdtfAttach(id, await f.arrayBuffer(), f.name) && UI.mvrBack && $('#modal').style.display !== 'none') mvrAsk(); }; i.click(); },
    async gdtffind(){ const t = LIB.find(q => q.id === id); if (!t || !window.FLIB) return; const head = `<h1>Fiche GDTF de ${esc(t.brand + ' ' + t.name)}</h1><div class="sub">Recherche dans GDTF Share, par la marque et le modèle. Rien n'est attaché sans ton choix : vérifie le nom exact et la révision.</div>`, close = `<div class="btns">${UI.mvrBack ? '<button class="b on" data-a="xmvr">Retour à l\'export MVR</button>' : ''}<button class="b" data-a="close">Fermer</button></div>`;
      modal(head + '<div class="info">Recherche…</div>' + close); const r = await FLIB.find(t.brand, t.name); if ($('#modal').style.display === 'none' && !r.msg) return;
      if (r.msg){ $('#modal').style.display = 'none'; return toast(r.msg, true); }
      modal(head + (!r.list.length ? `<div class="info" style="border:1px solid #f0a23c">Rien de proche parmi les ${r.total} fiches de GDTF Share. Essaie la recherche libre (Bibliothèques de projecteurs → GDTF Share) : le fabricant peut l'avoir nommée autrement. Tu peux aussi télécharger la fiche toi-même et utiliser « Attacher un fichier .gdtf… ».</div>` : `<div id="gdtfCand">` + r.list.map(e => `<div class="librow" style="display:flex;gap:10px;align-items:center;padding:6px 0;border-bottom:1px solid var(--line,#2a2f38)"><span style="flex:1"><b>${esc(e.m)}</b> ${esc(e.f)}<br><small style="color:var(--text-muted,#a3abb8)">${esc(e.rev)}${e.modes.length ? ' · ' + e.modes.map(m => esc(m[0]) + ' (' + m[1] + ' can.)').join(', ') : ''}${e.up ? ' · déposée par ' + esc(e.up) : ''}</small></span><button class="b on" data-a="gdtfpick" data-id="${esc(id)}" data-rid="${e.rid}">Attacher</button></div>`).join('') + '</div>') + close); },
    async gdtfpick(){ const rid = el.dataset.rid; el.disabled = true; el.textContent = 'Téléchargement…'; const r = await FLIB.fetch(rid); if (r.msg){ el.disabled = false; el.textContent = 'Attacher'; return toast(r.msg, true); } if (await gdtfAttach(id, r.buf, r.name)){ $('#modal').style.display = 'none'; render(); if (UI.mvrBack) mvrAsk(); } },
    libbrand(){ UI.libBrand = id || ''; render(); }, libnew(){ libForm(null); }, libedit(){ libForm([...LIB, ...S.lib].find(t => t.id === id)); },
    libdel(){ const i = LIB.findIndex(t => t.id === id && t.userCat); if (i < 0) return; if (S.objs.some(o => o.type === id)){ const t = LIB[i]; if (!S.lib.some(x => x.id === id)) S.lib.push(t); } LIB.splice(i, 1); saveUserCat(); if (UI.placing === id) UI.placing = null; toast('Modèle retiré de ta bibliothèque.' + (S.objs.some(o => o.type === id) ? ' Il reste dans ce projet, où il est utilisé.' : '')); render(); },
    libok(){ const g = k => ($('#nm_' + k)?.value || '').trim(), n = k => { const v = parseFloat(g(k).replace(',', '.')); return isFinite(v) && v >= 0 ? v : null; }, brand = g('brand'), model = g('model'), edit = UI.libEdit || null;
      if (!brand || !model) return toast('Il faut au moins la marque et le modèle.', true); const dup = refDup(brand, model, edit); if (dup) return toast(`« ${dup.brand} ${dup.name} » existe déjà dans la bibliothèque : pas de doublon.`, true);
      const d = [n('dw'), n('dh'), n('dd')], c = { id: refKey(brand, model), brand, model, fam: g('fam'), w: n('w'), p: g('p') === '' ? null : n('p'), dim: d.every(v => v > 0) ? d : null, src: /^https?:\/\//.test(g('src')) ? g('src') : '', srcKind: g('src') ? 'saisie' : '', spec: g('note') ? { Remarque: g('note') } : {} };
      const ch = Math.round(n('ch') || 0); if (ch > 0) c.over = { modes: [[ch + ' canaux', ch]] }; const t = refType(c, true); if (!t) return toast('Famille inconnue.', true);
      const i = edit ? LIB.findIndex(x => x.id === edit) : -1; if (i >= 0){ if (t.id !== edit) for (const o of S.objs) if (o.type === edit) o.type = t.id; LIB[i] = t; const j = S.lib.findIndex(x => x.id === edit); if (j >= 0) S.lib[j] = t; } else LIB.push(t);
      saveUserCat(); $('#modal').style.display = 'none'; UI.libEdit = null; UI.libQ = ''; UI.libCat = 'cata'; UI.libBrand = t.brand; UI.placing = t.id; for (const o of S.objs) if (o.type === t.id){ const r = RT.get(o.id); if (r){ unbuild(o.id); build(o); } } toast(`${brand} ${model} ajouté à ta bibliothèque.`); render(); },
    pick(){ UI.placing = UI.placing === id ? null : id; UI.aiming = false; if (UI.placing && A.mode === 'walk') toast('Passe en vue Orbite ou Plan pour poser du matériel.', true); render(); },
    sel(){ select(e.shiftKey || e.ctrlKey ? [...UI.sel, id] : [id]); const dbl = e.detail >= 2 && lastSel.id === id && e.timeStamp - lastSel.t < 700; lastSel = { id, t: e.timeStamp }; if (dbl && !e.shiftKey && !e.ctrlKey && byId(id)){ UI.tab = 'prop'; A.toggleConsole(true); render(); requestAnimationFrame(() => { const pn = document.querySelector('#console .body, #console'); if (pn) pn.scrollTop = 0; }); } }, selgrp(){ UI.tab = 'prop'; select(S.objs.filter(o => o.grp === id).map(o => o.id)); },
    scene(){ modal(`<h1>Scène en praticables</h1><div class="sub">Une scène rectangulaire en modules de 2 × 1 m, centrée sur l'axe. Les dimensions sont arrondies au module.</div><div class="pf"><label>Largeur (m)</label><input type="number" id="scW" value="8" min="2" max="40" step="2"><label>Profondeur (m)</label><input type="number" id="scD" value="6" min="1" max="30" step="1"><label>Hauteur</label><select id="scH">${[.2, .4, .6, .8, 1, 1.2, 1.4, 1.6].map(v => `<option value="${v}" ${v === .8 ? 'selected' : ''}>${Math.round(v * 100)} cm</option>`).join('')}</select><label>Bord avant, depuis le nez de scène (m, vers le lointain)</label><input type="number" id="scZ" value="0" step="0.5">${dressForm(['avant', 'jardin', 'cour'], [], '')}</div><div class="btns"><button class="b on" data-a="sceneok">Créer</button><button class="b" data-a="close">Annuler</button></div>`); },
    sceneok(){ const W = +$('#scW').value || 8, D = +$('#scD').value || 6, zf = -(+$('#scZ').value || 0), H = +$('#scH').value || .8, dr = dressRead(); $('#modal').style.display = 'none'; makeScene(W, D, H, zf, dr); UI.tab = 'lib'; render(); },
    dress(){ const o = selObjs().find(q => typeOf(q).kind === 'riser' && !q.dress) || S.objs.find(q => typeOf(q).kind === 'riser' && !typeOf(q).shape && !q.dress); if (!o) return toast('Pose d\'abord des praticables.', true); UI.dressGrp = o.grp || '';
      modal(`<h1>Habiller la scène${o.grp ? ' « ' + esc(o.grp) + ' »' : ''}</h1><div class="sub">Jupe, garde-corps et escalier se posent sur le pourtour des praticables${o.grp ? ' du groupe' : ''}. L'habillage précédent de cette scène est remplacé. Le garde-corps s'ouvre devant l'escalier.</div><div class="pf">${dressForm(['avant', 'jardin', 'cour'], ['arriere', 'jardin', 'cour'], '')}</div><div class="btns"><button class="b on" data-a="dressok">Habiller</button><button class="b" data-a="close">Annuler</button></div>`); },
    dressok(){ const dr = dressRead(); $('#modal').style.display = 'none'; dressStage(UI.dressGrp, dr); render(); },
    dup(){ duplicate(1, [.5, 0, 0]); }, del: removeSel, aim(){ UI.aiming = !UI.aiming; UI.placing = null; render(); },
    array(){ modal(`<h1>Répéter en ligne</h1><div class="pf"><label>Copies</label><input type="number" id="arN" value="3" min="1" max="40"><label>Pas X (m)</label><input type="number" id="arX" value="1" step="0.1"><label>Pas Z (m)</label><input type="number" id="arZ" value="0" step="0.1"></div><div class="btns"><button class="b on" data-a="arrayok">Créer</button><button class="b" data-a="close">Annuler</button></div>`); },
    arrayok(){ duplicate(clamp(parseInt($('#arN').value) || 1, 1, 40), [+$('#arX').value || 0, 0, +$('#arZ').value || 0]); $('#modal').style.display = 'none'; },
    live(){ goLive(); }, black(){ S.black = !S.black; render(); },
    cue(){ goCue(+id); render(); }, auto(){ UI.auto = !UI.auto; UI.autoT = 1e9; if (UI.auto) window.ENG?.clearProg(); if (UI.auto) liveHint(); render(); }, cnext(){ if (S.cues.length){ goCue((UI.cue + 1) % S.cues.length); render(); } }, rec(){ recCue(-1); }, upd(){ recCue(UI.cue); }, delcue(){ window.ENG?.del(0, UI.cue); render(); }, pclear(){ pushUndo(0, 'Vider le programmeur'); window.ENG?.clearProg(); touch(); render(); },
    ren: openRename, _x(){ modal(`<h1>Renommer la mémoire</h1><div class="pf"><label>Nom</label><input type="text" id="cueName" value="${esc(S.cues[UI.cue].name)}"></div><div class="btns"><button class="b on" data-a="renok">OK</button><button class="b" data-a="close">Annuler</button></div>`); },
    renok(){ pushUndo(); S.cues[UI.cue].name = $('#cueName').value || S.cues[UI.cue].name; $('#modal').style.display = 'none'; touch(); render(); },
    flib(){ window.FLIB?.toggle(true); },
    import(){ const i = document.createElement('input'); i.type = 'file'; i.multiple = true; i.accept = '.sfproj,.gdtf,.d4,.mvr,.json,.zip,.obj,.mtl,.glb,.stl'; i.onchange = () => importFiles([...i.files]); i.click(); },
    autopatch: autoPatch, csave: cloudSave, cload: cloudLoad,
    xproj(){ const f = projFile(); if (f.n) setTimeout(() => toast(`Projet exporté avec ${f.n} fiche${f.n > 1 ? 's' : ''} GDTF (${fmt(f.mo, 1)} Mo) : il s'ouvrira complet sur un autre ordinateur.`), 60); saveFile(slug(S.name) + '.json', f.text, f.pd ? undefined : f.text); },
    xpatch(){ const t = csv(patchRows()); saveFile('patch.csv', '﻿' + t, t); }, xgear(){ const t = csv(gearRows()); saveFile('materiel.csv', '﻿' + t, t); }, xmvr: mvrAsk, xmvrgo(){ $('#modal').style.display = 'none'; UI.mvrBack = false; exportMvr(); },
    desk(){ window.DESK?.toggle(true); }, ledcfg(){ LEDW.toggle(true, UI.sel[UI.sel.length - 1]); }, cerccfg(){ CERC.open(UI.sel[UI.sel.length - 1]); },
    demo(){ busy('Ouverture de la démonstration…', () => { pushUndo(0, 'Charger la démo'); loadShow(demoShow()); try { window.VIEW3D?.goView('face'); } catch (_){ } /* 4.72.3 : cadrée depuis le public, au lieu de garder le point de vue du projet vierge */ toast('Projet de démo chargé.'); }); }, clear(){ window.WS ? WS.run('new') : loadShow({ name: 'Nouveau projet', objs: [], cues: [], follow: false }); },
    close(){ $('#modal').style.display = 'none'; }, copy(){ const ta = $('#modal textarea'); navigator.clipboard?.writeText(ta.value).then(() => toast('Copié.'), () => { ta.select(); toast('Sélectionné : Ctrl+C pour copier.'); }); },
  };
  if (acts[a]) acts[a](); else window.WS?.act(a, id, e, el);
}
const runAct = a => onClick({ target: { closest: s => s === '[data-a]' ? { dataset: { a } } : null } });
function openRename(){ if (!S.cues[UI.cue]) return; modal(`<h1>Renommer la mémoire</h1><div class="pf"><label>Nom</label><input type="text" id="cueName" value="${esc(S.cues[UI.cue].name)}"></div><div class="btns"><button class="b on" data-a="renok">OK</button><button class="b" data-a="close">Annuler</button></div>`); }
function reattach(){ for (const [id, r] of RT) r.boxh.visible = UI.sel.includes(id); const p = byId(UI.sel[UI.sel.length - 1]); if (p && A.mode !== 'walk'){ gizmo.attach(RT.get(p.id).root); setGizmoMode(); } }
const labelEls = new Map();
function drawLabels(){
  const box = $('#labels'), show = (UI.labels || A.mode === 'top') && A.mode !== 'walk' && !A.infoOff;
  if (!show){ if (labelEls.size){ box.innerHTML = ''; labelEls.clear(); } return; }
  const cam = A.camera, seen = new Set();
  for (const o of S.objs){ const t = typeOf(o); if (t.cat === 'str') continue; const r = RT.get(o.id); if (!r) continue;
    _v.copy(r.root.position); if (A.isClipped(_v) && A.mode !== 'top') continue; _v.project(cam); if (_v.z > 1 || Math.abs(_v.x) > 1.05 || Math.abs(_v.y) > 1.05) continue;
    let el = labelEls.get(o.id); if (!el){ el = document.createElement('span'); box.appendChild(el); labelEls.set(o.id, el); }
    const txt = t.cat === 'lum' && UI.labels ? `${o.n} · ${addrStr(o)}` : `${o.n}`; if (el.textContent !== txt) el.textContent = txt;
    el.className = UI.sel.includes(o.id) ? 'sel' : ''; el.style.left = ((_v.x + 1) / 2 * VW()) + 'px'; el.style.top = ((1 - _v.y) / 2 * VH() - 14) + 'px'; seen.add(o.id); }
  for (const [id, el] of labelEls) if (!seen.has(id)){ el.remove(); labelEls.delete(id); }
}

// ============================================================ projet de démonstration
// ---- projets de démonstration (refaits en 4.73) : personnages, instruments et mobilier de la bibliothèque de décor (modèles « sf- »),
// lyres spot à gobos, niveaux réglés à l'œil en mode spectacle depuis le public. Règle retenue : rien ne sature sur les interprètes, les couleurs vivent au lointain et en contre.
const demoCrowd = (add, n, x0, x1, z0, z1, y, num, seed = 7) => { let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, r2 = v => Math.round(v * 100) / 100; for (let i = 0; i < n; i++) add('sf-public-' + (1 + (i * 5 + seed) % 6), 'Public ' + (i + 1), [r2(x0 + (x1 - x0) * r()), y, r2(z0 + (z1 - z0) * r())], null, { yaw: 180 + Math.round((r() - .5) * 36) }, num + i); };
function bandShow(big){
  const objs = [], lin = (n, w) => Array.from({ length: n }, (_, i) => n === 1 ? 0 : -w + 2 * w * i / (n - 1)); let n = 1, addr = 1;
  const L = (type, grp, name, xs, y, z, hang, p) => xs.forEach((x, i) => { const t = LIB.find(q => q.id === type), P = typeof p === 'function' ? p(x, i) : p, o = { ...defaults(t), ...P, pos: [Math.round(x * 100) / 100, y, z], hang, grp, name: `${name} ${i + 1}`, n: n++, uni: 1, addr }; addr += t.modes[0][1]; objs.push(o); });
  L('par-led', 'Contres', 'Contre', lin(8, 6.3), 5.97, -3.84, 'perche', { dim: .6, color: '#2a4dff', pan: 0, tilt: 32 });
  L('beam', 'Beams', 'Beam', lin(6, 5.6), 5.97, -3.11, 'perche', { dim: .6, color: '#ffffff', zoom: 4, pan: 0, tilt: 22, fx: 'balayage', speed: .6 });
  L('spot', 'Spots', 'Spot', lin(4, 4.2), 5.97, -2.38, 'perche', x => ({ dim: .5, color: '#ffffff', zoom: 24, pan: -x * 3, tilt: 16, gobo: 2 }));
  L('wash', 'Wash', 'Wash', lin(6, 6), 5.97, -1.65, 'perche', { dim: .5, color: '#ff9a3c', zoom: 28, pan: 0, tilt: 14 });
  L('decoupe', 'Face', 'Face', [-4.6, -1.6, 1.6, 4.6], 6.68, 2.05, 'fixe', (x, i) => ({ dim: .4, color: '#fff0d8', zoom: 26, pan: 180 + Math.atan2(x - [-5.1, -2.6, .1, 2.8][i], 3.9) * 57.3, tilt: 36 }));
  const add = (type, name, pos, hang, p, num) => { const t = LIB.find(q => q.id === type); if (t) objs.push({ ...defaults(t), ...p, name, pos, hang, n: num }); };
  add('la6', 'Line array jardin', [-7.0, 6.68, 3.15], 'fixe', { pan: 6, tilt: 78 }, 601); add('la6', 'Line array cour', [7.0, 6.68, 3.15], 'fixe', { pan: -6, tilt: 78 }, 602);
  add('sub218', 'Sub jardin', [-6.6, 0, -.6], null, {}, 603); add('sub218', 'Sub cour', [6.6, 0, -.6], null, {}, 604);
  [-3.2, -1.1, 1.1, 3.2].forEach((x, i) => add('wedge', 'Retour ' + (i + 1), [x, 0, -.9], null, { pan: 180 }, 605 + i));
  add('ecran', 'Écran fond de scène', [0, 1.3, -4.25], null, { yaw: 0 }, 901);
  add('vp20', 'VP fond de scène', [0, 6.68, 8.75], 'fixe', { pan: 180, tilt: 75.8, throw: 2.3, content: 'degrade', bright: .5, on: true }, 501);
  add('prat', 'Praticable batterie', [0, 0, -3.4], null, {}, 902); add('prat', 'Praticable batterie', [0, 0, -2.4], null, {}, 903);
  add('sf-batterie', 'Batterie', [0, .4, -2.75], null, {}, 920); add('sf-batteur', 'Batteur', [0, .4, -3.45], null, {}, 910);
  add('sf-guitariste', 'Guitariste', [-2.7, 0, -1.7], null, { yaw: 12 }, 911); add('sf-guitariste', 'Bassiste', [2.7, 0, -1.8], null, { yaw: -14 }, 912); add('sf-chanteuse', 'Chant', [0, 0, -1.0], null, {}, 913);
  add('sf-ampli-guitare', 'Ampli guitare', [-3.4, 0, -2.9], null, { yaw: 15 }, 921); add('sf-ampli-basse', 'Ampli basse', [3.4, 0, -2.9], null, { yaw: -15 }, 922);
  add('sf-pied-micro', 'Micro chant', [0, 0, -.65], null, {}, 923); add('sf-pied-micro', 'Micro chœur jardin', [-2.7, 0, -1.25], null, {}, 924); add('sf-pied-micro', 'Micro chœur cour', [2.7, 0, -1.35], null, {}, 925);
  add('sf-clavier', 'Clavier', [-4.9, 0, -2.2], null, { yaw: 40 }, 926); add('sf-personne', 'Claviériste', [-5.35, 0, -2.75], null, { yaw: 40 }, 914); add('guitare-st', 'Guitare de rechange', [4.3, 0, -2.6], null, {}, 927); add('sf-flight-case', 'Flight case', [5.6, 0, -3.3], null, { yaw: 90 }, 928);
  const cue = (name, def, haze, fade = 1.5, hold = 6) => { const s = {}; for (const o of objs) if (o.grp) s[o.id] = { ...Object.fromEntries(LKEYS.map(k => [k, o[k]])), dim: 0, fx: 'fixe', ...(def[o.grp] || {}) }; return { name, fade, hold, haze, s }; };
  const cues = [
    cue('Intro', { Contres: { dim: .45, color: '#2a4dff', fx: 'vague', speed: .3 }, Beams: { dim: .3, color: '#bcd0ff', tilt: 8, fx: 'cercle', speed: .12 }, Wash: { dim: .12, color: '#1b2f9c', tilt: 20 }, Spots: { dim: .3, color: '#6f8cff', gobo: 3, tilt: 10 } }, .7, 4, 9),
    cue('Couplet 1', { Contres: { dim: .4, color: '#ffb347' }, Wash: { dim: .42, color: '#ff9a3c', tilt: 14 }, Spots: { dim: .32, color: '#ffd9a0', gobo: 2, tilt: 14 }, Face: { dim: .34 } }, .4, 3, 10),
    cue('Pré-refrain', { Contres: { dim: .55, color: '#ff3d8b', fx: 'vague', speed: .8 }, Beams: { dim: .38, color: '#ff9a3c', tilt: 22, fx: 'balayage', speed: .35 }, Wash: { dim: .42, color: '#ff4a2b', tilt: 18 }, Spots: { dim: .3, color: '#ffb0d0', gobo: 2, tilt: 14 }, Face: { dim: .3 } }, .5, 2.5, 6),
    cue('Refrain', { Contres: { dim: .8, color: '#ff1e1e', fx: 'vague', speed: 1.4 }, Beams: { dim: .6, color: '#ffffff', tilt: 34, fx: 'balayage', speed: 1 }, Wash: { dim: .55, color: '#ff2bd6', tilt: 24, fx: 'arc', speed: .4 }, Spots: { dim: .45, color: '#ffffff', gobo: 4, tilt: 30, fx: 'cercle', speed: .5 }, Face: { dim: .36 } }, .6, .8, 10),
    cue('Couplet 2', { Contres: { dim: .4, color: '#19d3c5' }, Beams: { dim: .25, color: '#00b7ff', tilt: 46 }, Wash: { dim: .4, color: '#0f8f9c', tilt: 12 }, Spots: { dim: .3, color: '#9ff0ff', gobo: 5, tilt: 14 }, Face: { dim: .32 } }, .45, 3, 9),
    cue('Pont', { Contres: { dim: .3, color: '#0a3cff' }, Beams: { dim: .2, color: '#8a2bff', tilt: 10, fx: 'cercle', speed: .2 }, Wash: { dim: .22, color: '#2a4dff', tilt: 30 }, Spots: { dim: .35, color: '#b78bff', gobo: 3, tilt: 8, fx: 'cercle', speed: .12 }, Face: { dim: .18 } }, .65, 5, 10),
    cue('Solo', { Contres: { dim: .7, color: '#ffb347', fx: 'vague', speed: 2 }, Beams: { dim: .55, color: '#ffd27a', tilt: 52, fx: 'cercle', speed: 1.1 }, Wash: { dim: .4, color: '#ff2a1a', tilt: 16 }, Spots: { dim: .55, color: '#fff0d8', gobo: 0, zoom: 12, tilt: 16 }, Face: { dim: .3 } }, .6, 1.2, 8),
    cue('Final', { Contres: { dim: .85, color: '#ffffff', fx: 'arc', speed: 1 }, Beams: { dim: .65, color: '#ffffff', tilt: 38, fx: 'balayage', speed: 1.6 }, Wash: { dim: .6, color: '#ff2bd6', tilt: 26, fx: 'arc', speed: .9 }, Spots: { dim: .5, color: '#ffffff', gobo: 4, tilt: 34, fx: 'huit', speed: 1 }, Face: { dim: .4 } }, .7, .6, 9),
    cue('Plein feu', { Contres: { dim: .6, color: '#fff0d8' }, Wash: { dim: .5, color: '#fff0d8', tilt: 14 }, Spots: { dim: .35, color: '#ffffff', gobo: 0, tilt: 14 }, Face: { dim: .5 } }, .35, 2, 5),
    cue('Noir', {}, .4, 4, 3),
  ];
  if (big){ L('blinder', 'Blinders', 'Blinder', lin(4, 5.4), 5.97, -.92, 'perche', { dim: 0, color: '#ffd9a0', pan: 0, tilt: 62 }); L('beam', 'Sol', 'Beam sol', lin(4, 4.2), 0, -4.0, null, { dim: .5, color: '#ffffff', zoom: 4, pan: 0, tilt: 150, fx: 'cercle', speed: .5 });
    const on = { Refrain: [.55, .55], Solo: [.25, .5], Final: [.6, .6], 'Plein feu': [.3, .3] }; for (const c of cues){ const [b, f] = on[c.name] || [0, c.name === 'Noir' ? 0 : .22]; for (const o of objs){ if (o.grp === 'Blinders') c.s[o.id] = { ...Object.fromEntries(LKEYS.map(k => [k, o[k]])), dim: b, fx: c.name === 'Final' ? 'chenillard' : 'fixe', speed: 1.2 }; if (o.grp === 'Sol') c.s[o.id] = { ...Object.fromEntries(LKEYS.map(k => [k, o[k]])), dim: f, color: c.s[objs.find(q => q.grp === 'Beams').id].color, fx: 'cercle', speed: c.name === 'Final' ? 1.3 : .4 }; } c.haze = Math.min(1, (c.haze || .5) + .12); }
    [-6.25, -3.75, -1.25, 1.25, 3.75, 6.25].forEach((x, i) => add('sf-barriere', 'Barrière ' + (i + 1), [x, -1.3, .95], null, {}, 960 + i));
    demoCrowd(add, 12, -6.6, 6.6, 1.7, 3.7, -1.3, 970, 11); demoCrowd(add, 12, -7, 7, 6.6, 11.5, 0, 982, 23); add('sf-regie', 'Régie façade', [0, 0, 14.2], null, { yaw: 180 }, 995); add('sf-technicien', 'Régisseur', [.3, 0, 15.0], null, { yaw: 180 }, 996); }
  for (const o of objs){ const st = cues[0].s[o.id]; if (st) Object.assign(o, st); }
  return { v: 2, name: big ? 'Démo — concert debout' : 'Démo — concert assis-debout', objs, cues, lib: [], master: 1, haze: big ? .7 : .5, follow: true };
}
// ---- éclairage décoratif de la salle : murs en bois éclairés du sol, charpente éclairée depuis les passerelles.
// Les couleurs de chaque mémoire sont déduites de celles du plateau, pour que la salle prolonge l'ambiance de la scène.
function addDeco(show, kind){
  const TH = { oneman: ['#5a2a9f', '#ffb066'], assisdb: ['#2a4dff', '#ff9a3c'], debout: ['#2a4dff', '#ff2bd6'], danse: ['#1e3cff', '#7fa8ff'], electro: ['#b04bff', '#2affd0'], diner: ['#ffb066', '#5b14f0'] }[kind] || ['#5b14f0', '#2affd0'];
  const objs = show.objs, par = LIB.find(q => q.id === 'par-zoom'), wash = LIB.find(q => q.id === 'wash'); let uni = Math.max(1, ...objs.map(o => o.uni || 1)) + 1, addr = 1, n = Math.max(0, ...objs.filter(o => o.n < 500).map(o => o.n)) + 1; const made = [];
  const put = (t, grp, name, pos, hang, p) => { const o = { ...defaults(t), ...p, pos, hang, grp, name, n: n++, uni, addr, fx: 'fixe', speed: .3 }; addr += t.modes[0][1]; objs.push(o); made.push(o); };
  [8.2, 11.7, 15.2, 18.6].forEach((z, i) => { for (const sx of [-1, 1]) put(par, 'Déco murs', `Mur ${sx < 0 ? 'jardin' : 'cour'} ${i + 1}`, [sx * 8.3, 0, z], null, { dim: .3, color: TH[0], zoom: 50, pan: sx * 90, tilt: 160 }); });
  [[-5.6, 6.2], [5.6, 6.2], [-5.6, 13.6], [5.6, 13.6]].forEach(([x, z], i) => put(wash, 'Déco charpente', `Charpente ${i + 1}`, [x, 7.0, z], 'fixe', { dim: .3, color: TH[1], zoom: 50, pan: 0, tilt: 178 }));
  const sat = hex => { _c.set(hex); const h = {}; _c.getHSL(h); const mx = Math.max(_c.r, _c.g, _c.b), mn = Math.min(_c.r, _c.g, _c.b); h.s = mx > 0 ? (mx - mn) / mx : 0; return h; }, quiet = /^(noir|sortie)$/i, strong = /drop|final|refrain|acid|solo/i, dk = { oneman: .55, danse: .3, diner: .9 }[kind] || 1;
  for (const c of show.cues){
    const cand = Object.entries(c.s).map(([id, st]) => ({ st, o: objs.find(q => q.id === id) })).filter(e => e.o && e.st.dim > .2 && e.st.fx !== 'arc' && sat(e.st.color || '#fff').s > .6).sort((a, b) => b.st.dim - a.st.dim);
    let c1 = cand[0]?.st.color || TH[0], c2 = (cand.find(e => Math.abs(sat(e.st.color).h - sat(c1).h) > .08) || {}).st?.color || TH[1];
    const k = (quiet.test(c.name) ? .1 : strong.test(c.name) ? .8 : .55) * dk, fx = kind === 'electro' && strong.test(c.name) ? 'pulse' : 'fixe';
    for (const o of made) c.s[o.id] = { ...Object.fromEntries(LKEYS.map(q => [q, o[q]])), dim: (o.grp === 'Déco murs' ? .45 : .5) * k, color: o.grp === 'Déco murs' ? c1 : c2, fx, speed: fx === 'pulse' ? 1 : .3 };
  }
  if (show.cues[0]) for (const o of made) Object.assign(o, show.cues[0].s[o.id]);
  // matériel réel du catalogue et éléments dessinés : retours de scène, console de retours, boîte de direct, mur de décor en matière
  { const T = id => LIB.find(q => q.id === id), x15 = T('c-l-acoustics-x15-hiq'), cl5 = T('c-yamaha-cl5'), di = T('c-radial-j48'), sm58 = T('c-shure-sm58'), extra = (t, name, pos, p, num) => { if (t) objs.push({ ...defaults(t), ...p, type: t.id, name, pos, hang: null, n: num }); };
    if (x15) for (const o of objs) if (o.type === 'wedge'){ o.type = x15.id; o.name = (o.name || 'Retour') + ' (X15 HiQ)'; }
    if (kind === 'assisdb' || kind === 'debout'){ extra(cl5, 'Console retours (CL5)', [-6.4, 0, -1.6], { yaw: 90 }, 950); const ab = objs.find(o => o.type === 'sf-ampli-basse'); if (ab) extra(di, 'Boîte de direct basse (J48)', [ab.pos[0] + .6, 0, ab.pos[2] + .35], {}, 951); }
    if (kind === 'oneman'){ extra(sm58, 'Micro main (SM58)', [1.25, .76, -1.95], {}, 952); show.shapes = [{ id: 'demo-mur', k: 'poly', p: [[-3.2, -3.05], [3.2, -3.05]], closed: false, h: 2.8, y: 0, col: '#ffffff', mat: 'brique', name: 'Mur de briques (décor)' }, { id: 'demo-estrade', k: 'poly', p: [[-2.6, -2.95], [2.6, -2.95], [2.6, -.5], [-2.6, -.5]], closed: true, rect: true, h: .02, y: 0, col: '#ffffff', mat: 'chene', name: 'Parquet (décor)' }]; }
    const used = new Set(objs.map(o => o.type)); show.lib = [...(show.lib || []), ...[x15, cl5, di, sm58].filter(t => t && used.has(t.id) && !LIB.some(q => q.id === t.id) && !(show.lib || []).some(q => q.id === t.id))]; }
  return show;
}
// ---- une scène et un plan de feu cohérents pour chaque configuration de la salle
function sceneShow(kind){
  if (kind === 'assisdb') return addDeco(bandShow(false), kind); if (kind === 'debout') return addDeco(bandShow(true), kind);
  const objs = [], lin = (n, w) => Array.from({ length: n }, (_, i) => n === 1 ? 0 : -w + 2 * w * i / (n - 1)); let n = 1, addr = 1, uni = 1;
  const L = (type, grp, name, xs, y, z, hang, p) => xs.forEach((x, i) => { const t = LIB.find(q => q.id === type), ch = t.modes[0][1]; if (addr + ch > 513){ uni++; addr = 1; } const P = typeof p === 'function' ? p(x, i) : p, o = { ...defaults(t), ...P, pos: [Math.round(x * 100) / 100, y, z], hang, grp, name: xs.length > 1 ? `${name} ${i + 1}` : name, n: n++, uni, addr }; addr += ch; objs.push(o); });
  const add = (type, name, pos, hang, p, num) => { const t = LIB.find(q => q.id === type); if (t) objs.push({ ...defaults(t), ...p, name, pos, hang, n: num }); };
  const cues = [], cue = (name, def, haze, fade = 2, hold = 8) => { const s = {}; for (const o of objs) if (o.grp) s[o.id] = { ...Object.fromEntries(LKEYS.map(k => [k, o[k]])), dim: 0, fx: 'fixe', ...(def[o.grp] || {}) }; cues.push({ name, fade, hold, haze, s }); };
  const first = () => { for (const o of objs){ const st = cues[0].s[o.id]; if (st) Object.assign(o, st); } };
  let name, haze = .3, audio;
  if (kind === 'oneman'){
    name = 'Démo — one man show'; haze = .12;
    L('decoupe', 'Face', 'Face', [-3.4, -1.15, 1.15, 3.4], 6.68, 2.05, 'fixe', x => ({ dim: .4, color: '#ffe9cf', zoom: 24, pan: 180 + Math.atan2(x * .8, 3.65) * 57.3, tilt: 38 }));
    L('decoupe', 'Douche', 'Douche', [0], 5.97, -1.65, 'perche', { dim: .3, color: '#fff3e2', zoom: 26, pan: 0, tilt: 2 });
    L('spot', 'Gobos', 'Gobo mur', [-2.6, 2.6], 5.97, -.92, 'perche', x => ({ dim: .4, color: '#ffc890', zoom: 34, pan: 180 + x * 2, tilt: 24, gobo: 3 }));
    L('par-led', 'Contres', 'Contre', lin(6, 4.6), 5.97, -3.84, 'perche', x => ({ dim: .4, color: '#ffb066', pan: -x * 2, tilt: 30 }));
    L('par-led', 'Rideau', 'Rideau', lin(6, 6), 5.97, -3.11, 'perche', { dim: .25, color: '#3a1f8f', pan: 180, tilt: 38 });
    L('poursuite', 'Poursuite', 'Poursuite', [-5.6], 5.8, 20.6, null, { dim: 0, color: '#ffffff', zoom: 7, pan: 180 - Math.atan2(5.6, 22.2) * 57.3, tilt: 78.6 });
    add('la6', 'Line array jardin', [-7.0, 6.68, 3.15], 'fixe', { pan: 6, tilt: 78 }, 601); add('la6', 'Line array cour', [7.0, 6.68, 3.15], 'fixe', { pan: -6, tilt: 78 }, 602); add('wedge', 'Retour', [1.9, 0, -.55], null, { pan: 200 }, 603);
    add('sf-comedien', 'Humoriste', [0, 0, -1.6], null, { yaw: 0 }, 910); add('sf-pied-micro', 'Micro sur pied', [.45, 0, -1.25], null, {}, 911); add('sf-tabouret', 'Tabouret haut', [1.25, 0, -1.95], null, {}, 912);
    add('sf-tapis', 'Tapis', [-.6, .02, -1.9], null, {}, 913); add('sf-fauteuil', 'Fauteuil', [-1.7, .03, -2.2], null, { yaw: 28 }, 914); add('sf-lampadaire', 'Lampadaire', [-2.45, 0, -2.65], null, {}, 915); add('sf-gueridon', 'Guéridon', [-.85, .03, -2.55], null, {}, 916); add('sf-plante', 'Plante', [2.5, 0, -2.6], null, {}, 917); add('sf-portant', 'Portant à costumes', [1.9, 0, -2.7], null, { yaw: -8 }, 918);
    cue('Entrée public', { Contres: { dim: .18, color: '#2a3dff' }, Rideau: { dim: .3, color: '#3a1f8f' }, Gobos: { dim: .22, color: '#6f5cff', gobo: 3 } }, .12, 3, 8);
    cue('Plein feu', { Face: { dim: .32 }, Douche: { dim: .2 }, Contres: { dim: .4, color: '#ffb066' }, Rideau: { dim: .25, color: '#5a2a9f' }, Gobos: { dim: .2, color: '#ffc890', gobo: 3 } }, .12, 1.5, 12);
    cue('Sketch intime', { Face: { dim: .1 }, Douche: { dim: .34 }, Poursuite: { dim: .22 }, Contres: { dim: .25, color: '#2a3dff' }, Rideau: { dim: .1, color: '#1b1f6f' }, Gobos: { dim: .16, color: '#4a5cff', gobo: 5 } }, .15, 3, 10);
    cue('Chute', { Face: { dim: .06 }, Douche: { dim: .45 }, Rideau: { dim: .45, color: '#ff2a4a' } }, .15, .3, 5);
    cue('Saluts', { Face: { dim: .38 }, Douche: { dim: .25 }, Poursuite: { dim: .2 }, Contres: { dim: .7, color: '#ffd9a0' }, Rideau: { dim: .45, color: '#ff8a3c' }, Gobos: { dim: .26, color: '#ffe2c0', gobo: 2 } }, .2, 1, 8);
    cue('Noir', {}, .12, 2, 3);
  } else if (kind === 'danse'){
    name = 'Démo — spectacle de danse'; haze = .22;
    for (const [k, z] of [[0, -7.2], [1, -4.6], [2, -2.0]]) for (const sx of [-1, 1]){ const side = sx < 0 ? 'J' : 'C', pan = sx < 0 ? 90 : -90;
      L('decoupe-l', 'Latéraux bas', `Bas ${side}${k + 1}`, [sx * 7.3], .35, z, null, { dim: .5, color: '#cfe0ff', zoom: 36, pan, tilt: 90 }); L('decoupe-l', 'Latéraux milieu', `Milieu ${side}${k + 1}`, [sx * 7.3], 1.15, z, null, { dim: .5, color: '#ffffff', zoom: 36, pan, tilt: 92 }); L('decoupe-l', 'Latéraux haut', `Haut ${side}${k + 1}`, [sx * 7.3], 1.95, z, null, { dim: .45, color: '#ffe9cf', zoom: 34, pan, tilt: 96 }); }
    L('wash', 'Contres', 'Contre', lin(6, 5.6), 5.97, -6.05, 'perche', { dim: .4, color: '#9fc0ff', zoom: 40, pan: 0, tilt: 24 });
    L('spot', 'Gobos', 'Gobo sol', lin(4, 4.5), 5.97, -3.84, 'perche', x => ({ dim: 0, color: '#ffffff', zoom: 38, pan: 0, tilt: 4, gobo: 4 }));
    L('par-zoom', 'Cyclo', 'Cyclo', lin(8, 6.2), 5.97, -8.24, 'perche', { dim: .3, color: '#1e3cff', zoom: 50, pan: 180, tilt: 30 });
    L('decoupe', 'Face', 'Face', [-3.2, 3.2], 6.68, 2.05, 'fixe', x => ({ dim: .12, color: '#ffe9cf', zoom: 28, pan: 180 - x * 3, tilt: 46 }));
    add('ecran', 'Cyclorama', [0, .1, -9.25], null, { yaw: 0, size: [15, 6.5] }, 901); add('la6', 'Line array jardin', [-7.0, 6.68, 3.15], 'fixe', { pan: 6, tilt: 78 }, 601); add('la6', 'Line array cour', [7.0, 6.68, 3.15], 'fixe', { pan: -6, tilt: 78 }, 602);
    [['sf-danseuse', -2.2, -3.4, 30], ['sf-danseuse', 0.4, -5.2, -15], ['sf-comedienne-genou', 2.6, -2.6, -40], ['sf-danseuse', -3.8, -6.2, 80], ['sf-comedien', 4.2, -5.6, -60]].forEach(([t, x, z, yaw], i) => add(t, 'Interprète ' + (i + 1), [x, 0, z], null, { yaw }, 910 + i));
    const lat = (dim, c1, c2, c3) => ({ 'Latéraux bas': { dim, color: c1 }, 'Latéraux milieu': { dim, color: c2 }, 'Latéraux haut': { dim: dim * .85, color: c3 } });
    cue('Froid', { ...lat(.5, '#bcd4ff', '#e6eeff', '#cfe0ff'), Contres: { dim: .3, color: '#7fa8ff' }, Cyclo: { dim: .25, color: '#1e3cff' }, Face: { dim: .08 } }, .22, 4, 10);
    cue('Chaud', { ...lat(.5, '#ffb878', '#ffe2c0', '#ffd0a0'), Contres: { dim: .35, color: '#ff9a4a' }, Cyclo: { dim: .28, color: '#ff4a1e' }, Face: { dim: .1 } }, .22, 5, 10);
    cue('Silhouettes', { Cyclo: { dim: .4, color: '#ff2a8a' }, Contres: { dim: .1, color: '#4a2aff' } }, .25, 3, 8);
    cue('Couloirs', { 'Latéraux bas': { dim: .7, color: '#9fffe6' }, Contres: { dim: .2, color: '#2a4dff' }, Cyclo: { dim: .1, color: '#0a1a7f' } }, .3, 2.5, 9);
    cue('Sous-bois', { Gobos: { dim: .55, color: '#d8ffb0', gobo: 4, fx3: 'fixe' }, 'Latéraux haut': { dim: .22, color: '#ffe9cf' }, Contres: { dim: .2, color: '#3fae7a' }, Cyclo: { dim: .15, color: '#0f6f5a' } }, .3, 4, 9);
    cue('Douches', { Contres: { dim: .6, color: '#ffffff', fx: 'pulse', speed: .25 }, 'Latéraux haut': { dim: .22, color: '#cfe0ff' }, Cyclo: { dim: .15, color: '#3a1f8f' } }, .3, 4, 9);
    cue('Plein feu', { ...lat(.6, '#ffffff', '#ffffff', '#fff3e2'), Contres: { dim: .5, color: '#ffffff' }, Cyclo: { dim: .3, color: '#6fa8ff' }, Face: { dim: .3 } }, .2, 2, 6);
    cue('Noir', {}, .2, 4, 3);
  } else if (kind === 'electro'){
    name = 'Démo — festival électro'; haze = .85;
    L('beam', 'Beams', 'Beam', lin(8, 6.4), 5.97, -6.05, 'perche', { dim: .6, color: '#ffffff', zoom: 3, pan: 0, tilt: 30, fx: 'balayage', speed: .8 });
    L('beam', 'Beams avant', 'Beam avant', lin(6, 5.6), 5.97, -2.38, 'perche', { dim: .5, color: '#2affd0', zoom: 3, pan: 0, tilt: 55, fx: 'huit', speed: .7 });
    L('wash', 'Wash', 'Wash', lin(6, 6), 5.97, -4.56, 'perche', { dim: .5, color: '#b04bff', zoom: 30, pan: 0, tilt: 26 });
    L('spot', 'Spots', 'Spot', lin(4, 4.8), 5.97, -3.11, 'perche', x => ({ dim: 0, color: '#ffffff', zoom: 22, pan: -x * 3, tilt: 40, gobo: 4 }));
    L('blinder', 'Blinders', 'Blinder', lin(6, 6.2), 5.97, -.92, 'perche', { dim: 0, color: '#fff0d8', pan: 0, tilt: 60 });
    L('barre', 'Barres', 'Barre LED', lin(8, 3.9), .42, -6.75, null, { dim: .6, color: '#2affd0', pan: 0, tilt: 100, fx: 'chenillard', speed: 1.2 });
    L('par-led', 'Sol', 'PAR sol', lin(6, 5.6), 0, -5.7, null, { dim: .45, color: '#5b14f0', pan: 0, tilt: 150 });
    add('mur-led', 'Mur LED', [0, 1.1, -9.7], null, { yaw: 0, w: 1630, led: { panel: '50x50', cols: 22, rows: 9, pitch: 3.9, bright: .55, curve: 0, content: 'spectre', color: '#5b14f0', color2: '#2affd0', speed: 1, glow: true } }, 901);
    add('la8', 'Line array jardin', [-7.0, 6.68, 3.15], 'fixe', { pan: 6, tilt: 76 }, 601); add('la8', 'Line array cour', [7.0, 6.68, 3.15], 'fixe', { pan: -6, tilt: 76 }, 602); [-6.9, -5.7, 5.7, 6.9].forEach((x, i) => add('sub218', 'Sub ' + (i + 1), [x, 0, -.7], null, {}, 603 + i));
    [-2, 0, 2].forEach((x, i) => { add('prat', 'Praticable DJ', [x, 0, -8.3], null, {}, 920 + i * 2); add('prat', 'Praticable DJ', [x, 0, -7.3], null, {}, 921 + i * 2); });
    add('sf-dj', 'Table de DJ', [0, .4, -7.45], null, {}, 930); add('sf-deejay', 'DJ', [0, .4, -8.15], null, { yaw: 0 }, 910); add('wedge', 'Retour DJ jardin', [-2.2, .4, -7.9], null, { pan: 90 }, 607); add('wedge', 'Retour DJ cour', [2.2, .4, -7.9], null, { pan: -90 }, 608);
    [-5, -2.5, 0, 2.5, 5].forEach((x, i) => add('sf-barriere', 'Barrière ' + (i + 1), [x, 0, 1.3], null, {}, 960 + i)); demoCrowd(add, 22, -6.8, 6.8, 2.1, 11, 0, 970, 5);
    cue('Warm-up', { Wash: { dim: .35, color: '#5b14f0', fx: 'pulse', speed: .3 }, Sol: { dim: .35, color: '#2a4dff' }, Barres: { dim: .3, color: '#b04bff', fx: 'vague', speed: .4 }, Beams: { dim: .22, color: '#7c8bff', tilt: 14, fx: 'cercle', speed: .15 }, Spots: { dim: .3, color: '#8f6cff', gobo: 3, tilt: 44, fx: 'cercle', speed: .1 } }, .75, 4, 9);
    cue('Montée', { Wash: { dim: .45, color: '#2affd0', fx: 'pulse', speed: 1 }, Sol: { dim: .45, color: '#2affd0' }, Barres: { dim: .5, color: '#ffffff', fx: 'chenillard', speed: 1.6 }, Beams: { dim: .5, color: '#ffffff', tilt: 60, fx: 'cercle', speed: .5 }, 'Beams avant': { dim: .4, color: '#2affd0', tilt: 70, fx: 'huit', speed: .6 }, Spots: { dim: .26, color: '#ffffff', gobo: 4, tilt: 50, fx: 'cercle', speed: .4 } }, .85, 6, 8);
    cue('Drop', { Wash: { dim: .65, color: '#ff2bd6', fx: 'arc', speed: 1.2 }, Sol: { dim: .6, color: '#ffffff', fx: 'strobe', speed: .5 }, Barres: { dim: .7, color: '#ffffff', fx: 'chenillard', speed: 2 }, Beams: { dim: .7, color: '#ffffff', tilt: 36, fx: 'balayage', speed: 1.8 }, 'Beams avant': { dim: .6, color: '#2affd0', tilt: 48, fx: 'huit', speed: 1.6 }, Spots: { dim: .5, color: '#ff8af0', gobo: 4, tilt: 58, fx: 'huit', speed: 1.2 }, Blinders: { dim: .55, fx: 'chenillard', speed: 2 } }, .95, .15, 10);
    cue('Acid', { Wash: { dim: .5, color: '#aaff1e', fx: 'scintille', speed: 1 }, Sol: { dim: .5, color: '#aaff1e' }, Barres: { dim: .65, color: '#ffe14a', fx: 'chenillard', speed: 1.4 }, Beams: { dim: .55, color: '#aaff1e', tilt: 44, fx: 'huit', speed: 1.2 }, 'Beams avant': { dim: .5, color: '#ffe14a', tilt: 58, fx: 'balayage', speed: 1.1 }, Spots: { dim: .4, color: '#ffe14a', gobo: 5, tilt: 52, fx: 'balayage', speed: .8 } }, .95, 1, 9);
    cue('Break', { Wash: { dim: .25, color: '#b04bff', fx: 'pulse', speed: .2 }, Barres: { dim: .2, color: '#5b14f0', fx: 'scintille', speed: .4 }, Beams: { dim: .32, color: '#b78bff', tilt: 8, fx: 'cercle', speed: .1 }, Spots: { dim: .3, color: '#d0b0ff', gobo: 3, tilt: 20, fx: 'cercle', speed: .08 } }, .8, 5, 8);
    cue('Noir', {}, .7, 3, 3);
    audio = { groups: { Beams: { mode: 'tempo', amt: .7 }, Wash: { mode: 'bass', amt: .7 }, Sol: { mode: 'flash', amt: .8 }, Barres: { mode: 'chase', amt: .9 } }, sens: 1, bpm: 128 };
  } else {                                                                                   // dîner spectacle : scène centrale dans la fosse
    name = 'Démo — dîner spectacle'; haze = .2;
    L('decoupe', 'Scène centrale', 'Scène', lin(6, 3.4), 5.97, -.19, 'perche', x => ({ dim: 0, color: '#ffe9cf', zoom: 26, pan: -x * 4, tilt: 30 }));
    L('wash', 'Douches', 'Douche', [-2.2, 0, 2.2, -2.2, 0, 2.2], 6.68, 2.6, 'fixe', (x, i) => ({ dim: .25, color: '#ffb066', zoom: 34, pan: 0, tilt: i < 3 ? 4 : 14 }));
    for (const z of [8.9, 12.2, 15.6]) L('par-zoom', 'Tables', `Tables ${z > 15 ? 'fond' : z > 12 ? 'milieu' : 'devant'}`, [-6, -2, 2, 6], 6.68, z, 'fixe', { dim: .4, color: '#ffc890', zoom: 46, pan: 0, tilt: 2 });
    L('par-zoom', 'Tables', 'Tables scène', [-5.5, -1.8, 1.8, 5.5], 5.97, -3.84, 'perche', { dim: .4, color: '#ffc890', zoom: 50, pan: 0, tilt: 4 });
    L('par-led', 'Rideau', 'Rideau', lin(8, 6.4), 5.97, -6.05, 'perche', { dim: .45, color: '#5b14f0', pan: 180, tilt: 30 });
    [[-7.2, 2.2, 20], [7.2, 2.2, -20], [-7.2, 12, 10], [7.2, 12, -10]].forEach(([x, z, pan], i) => add('pt15', 'Enceinte ' + (i + 1), [x, 6.68, z], 'fixe', { pan: x < 0 ? 90 - pan : -90 - pan, tilt: 60 }, 601 + i));
    add('sf-piano-droit', 'Piano droit', [-2.1, .3, 2.6], null, { yaw: 90 }, 901); add('sf-tabouret', 'Tabouret de piano', [-1.35, .3, 2.6], null, {}, 915); add('sf-personne-assise', 'Pianiste', [-1.3, .3, 2.6], null, { yaw: -90 }, 912); add('sf-chanteuse', 'Chanteuse', [.9, .3, 3.2], null, { yaw: 0 }, 910); add('sf-guitariste', 'Guitariste', [2.3, .3, 2.3], null, { yaw: -25 }, 911); add('sf-pied-micro', 'Micro chant', [.9, .3, 3.65], null, {}, 913); add('sf-ampli-guitare', 'Ampli guitare', [3.0, .3, 1.6], null, { yaw: -25 }, 914);
    cue('Accueil', { Tables: { dim: .45, color: '#ffc890' }, Rideau: { dim: .45, color: '#5b14f0' }, Douches: { dim: .12, color: '#b04bff' } }, .2, 4, 10);
    cue('Dîner', { Tables: { dim: .32, color: '#ffb878' }, Rideau: { dim: .3, color: '#1e3cff' }, Douches: { dim: .09, color: '#ffb066' }, 'Scène centrale': { dim: .1 } }, .2, 6, 12);
    cue('Numéro', { Tables: { dim: .08, color: '#ff9a5a' }, Rideau: { dim: .5, color: '#b04bff' }, Douches: { dim: .25, color: '#ffb066' }, 'Scène centrale': { dim: .5 } }, .3, 3, 12);
    cue('Slow', { Tables: { dim: .06, color: '#ff7a5a' }, Rideau: { dim: .4, color: '#ff2a8a', fx: 'pulse', speed: .15 }, Douches: { dim: .22, color: '#ff4a9a' }, 'Scène centrale': { dim: .3, color: '#ffd9c0' } }, .35, 5, 10);
    cue('Final', { Tables: { dim: .35, color: '#ffd9a0' }, Rideau: { dim: .7, color: '#2affd0', fx: 'arc', speed: .5 }, Douches: { dim: .34, color: '#ffffff', fx: 'cercle', speed: .5 }, 'Scène centrale': { dim: .55 } }, .4, 1.5, 9);
    cue('Sortie', { Tables: { dim: .55, color: '#ffe2c0' }, Rideau: { dim: .25, color: '#5b14f0' } }, .2, 5, 6);
  }
  first();
  return addDeco({ v: 2, name, objs, cues, lib: [], master: 1, haze, follow: true, ...(audio ? { audio } : {}) }, kind);
}
const demoShow = () => sceneShow(A.config || 'oneman');
// changement de configuration par l'utilisateur : la scène et la lumière suivent, sauf si on a décoché l'option
function followConfig(id){ if (S.follow === false || A.venue.type === 'param') return; const d = sceneShow(id); loadShow(d); A.setCurtainPerche(0, id === 'danse' ? 0 : 7); if (A.live) goCue(0); toast('Scène et lumière adaptées : ' + d.name.replace('Démo — ', '') + '. Ctrl+Z pour revenir à la précédente.'); }

// ============================================================ démarrage
export function init(APP){
  A = APP; $ = A.$; scene = A.scene; fmt = A.fmt; A.layHid = layHid; mats();
  for (const c of A.store.get('userCat') || []){ const t = c && refType(c, true); if (t && !LIB.some(x => x.id === t.id)) LIB.push(t); }
  { const m = A.store.get('gdtfAtt') || {}; for (const t of LIB) if (m[t.id] && t.cat === 'lum') gattApply(t, m[t.id]); }          /* fiches GDTF attachées à des références du catalogue */          // les modèles de l'utilisateur, gardés d'un projet à l'autre
  { let qt = 0; document.addEventListener('input', e => { if (e.target.id !== 'libQ') return; UI.libQ = e.target.value; clearTimeout(qt); qt = setTimeout(() => { render(); const back = () => { const q = [...document.querySelectorAll('#libQ')].find(x => x.offsetParent); if (q && document.activeElement !== q){ q.focus(); const n = q.value.length; try { q.setSelectionRange(n, n); } catch (_){ } } }; back(); setTimeout(back, 60); setTimeout(back, 220); }, 160); }); }
  // après une saisie, le panneau est redessiné : le champ où l'on vient d'arriver (Tab, clic) garde la main
  A.keepFocus = fn => setTimeout(() => { const a = document.activeElement, host = a && a.closest && a.closest('#console,#drawer,.drp'), d = a && a.dataset, sig = host && d && Object.keys(d).length ? a.tagName + Object.entries(d).map(([k, v]) => `[data-${k.replace(/[A-Z]/g, m => '-' + m.toLowerCase())}="${CSS.escape(v)}"]`).join('') : null;
    fn(); if (sig && !document.contains(a)){ const el = host.querySelector(sig); if (el){ el.focus({ preventScroll: true }); if (el.select && /text|number|search/.test(el.type)) el.select(); } } }, 0);
  LEDW = createLed(A, new Proxy({}, { get: (_, k) => window.STAGE[k] })); CERC = createCercle(A, new Proxy({}, { get: (_, k) => window.STAGE[k] })); RID = createRideau(A, new Proxy({}, { get: (_, k) => window.STAGE[k] }));
  initFiles(A, new Proxy({}, { get: (_, k) => window.STAGE[k] }));
  initPlugins(A, new Proxy({}, { get: (_, k) => k === 'esc' ? esc : window.STAGE[k] }));          /* 4.76 : les modules (dossier plugins/) se chargent quand la barre de gauche et l'assistant sont prêts */
  initRetours(A, new Proxy({}, { get: (_, k) => window.STAGE[k] })); initDepart(A, new Proxy({}, { get: (_, k) => window.STAGE[k] }));          /* 4.79 (Alpha 1) : signaler un problème, parcours d'essai, carte de départ, nouvelle version */
  gizmo = new TransformControls(A.camera, A.canvas); gizmo.setSize(.8); gizmo.setTranslationSnap(.05); gizmo.setRotationSnap(5 * D2R);
  gizmoHelper = gizmo.getHelper ? gizmo.getHelper() : gizmo; gizmoHelper.userData.noAO = true; scene.add(gizmoHelper);
  let start = null;
  gizmo.addEventListener('dragging-changed', e => {
    A.orbit.enabled = !e.value && A.mode === 'orbit'; A.orthoCtl.enabled = !e.value && (A.mode === 'top' || A.mode === 'side');
    if (e.value){ pushUndo(0, gizmo.mode === 'rotate' ? 'Rotation' : 'Déplacement'); start = gizmo.object.position.clone(); start.yaw = Object.fromEntries(selObjs().map(o => [o.id, o.yaw || 0])); start.mag = selObjs().map(o => [o, magState(o)]); }
    else { if (start && start.mag && gizmo.mode !== 'rotate'){ magnet(start.mag, .6, false, true); magSay(start.mag); } touch(); refreshProps(); select(UI.sel); }
  });
  gizmo.addEventListener('objectChange', () => {
    const sel = selObjs(), p = sel[sel.length - 1]; if (!p || !start) return; const root = gizmo.object;
    const dl = root.position.clone().sub(start); start.copy(root.position);
    for (const o of sel){ o.pos = [o.pos[0] + dl.x, o.pos[1] + dl.y, o.pos[2] + dl.z].map(v => Math.round(v * 1000) / 1000); RT.get(o.id).dirty = true; }
  });
  // anneau de rotation, affiché en même temps que les flèches : il tourne l'objet (structures) ou son pan (projecteurs, enceintes, vidéoprojecteurs)
  gizmoR = new TransformControls(A.camera, A.canvas); gizmoR.setMode('rotate'); gizmoR.showX = gizmoR.showZ = false; gizmoR.setSize(1.0); gizmoR.setRotationSnap(5 * D2R);
  { const hR = gizmoR.getHelper ? gizmoR.getHelper() : gizmoR; hR.userData.noAO = true; scene.add(hR); }
  let rs0 = null, rSkipS = false; const wrap = v => Math.round(((v + 540) % 360 + 360) % 360 - 180);
  gizmoR.addEventListener('dragging-changed', e => { if (e.value && gizmo.dragging){ rSkipS = true; return; } if (rSkipS){ if (!e.value) rSkipS = false; return; }          /* une flèche déjà tirée a la priorité sur l'anneau qui passe derrière elle */ A.orbit.enabled = !e.value && A.mode === 'orbit'; A.orthoCtl.enabled = !e.value && (A.mode === 'top' || A.mode === 'side');
    if (e.value){ pushUndo(0, 'Rotation'); rs0 = Object.fromEntries(selObjs().filter(o => !o.locked).map(o => [o.id, o.yaw !== undefined ? o.yaw || 0 : o.pan || 0])); } else { if (gizmoR.object) gizmoR.object.quaternion.identity(); touch(); refreshProps(); } });
  gizmoR.addEventListener('objectChange', () => { const root = gizmoR.object; if (rSkipS){ if (root) root.quaternion.identity(); return; } if (!root || !rs0) return; const dy = 2 * Math.atan2(root.quaternion.y, root.quaternion.w) * R2D; root.quaternion.identity();
    for (const o of selObjs()){ if (rs0[o.id] === undefined) continue; if (o.yaw !== undefined) o.yaw = wrap(rs0[o.id] + dy); else if (o.pan !== undefined) o.pan = wrap(rs0[o.id] + dy); const r = RT.get(o.id); if (r) r.dirty = true; } });
  A.hooks.update.push(() => { if (gizmoR.object !== gizmo.object){ if (gizmo.object) gizmoR.attach(gizmo.object); else gizmoR.detach(); } gizmoR.camera = gizmo.camera; if (!gizmoR.dragging) gizmoR.enabled = !gizmo.dragging && !gizmo.axis; if (!gizmo.dragging) gizmo.enabled = !gizmoR.dragging; });
  A.hooks.update.push(update);
  A.hooks.mode.push(m => { if (m === 'walk'){ gizmo.detach(); UI.placing = null; UI.aiming = false; } else if (UI.sel.length) select(UI.sel); gizmo.camera = A.camera; });
  A.hooks.amb.push(() => { if (A.live){ A.live = false; render(); } });
  A.hooks.perche.push(() => touch(true));
  const bindPanel = el => { el.addEventListener('input', e => { const k = e.target.dataset?.ser; if (!k) return; e.stopPropagation(); UI[k] = e.target.type === 'checkbox' ? e.target.checked : k === 'serie' || k === 'blkCols' || k === 'blkRows' ? Math.max(1, Math.min(60, Math.round(+e.target.value || 1))) : Math.max(0, +e.target.value || 0); }, true); el.addEventListener('input', onInput); el.addEventListener('change', e => { if (e.target.dataset?.ser) return; if (e.target.type !== 'range' && e.target.type !== 'color') A.keepFocus(render); });
  el.addEventListener('click', onClick); if (el.id === 'console') $('#modal').addEventListener('click', e => { if (e.target.id === 'modal') e.target.style.display = 'none'; else onClick(e); });
  el.addEventListener('dblclick', e => { const c = e.target.closest('[data-a="cue"]'); if (c){ UI.cue = +c.dataset.id; openRename(); } }); }; bindPanel($('#console')); A.bindPanel = bindPanel; A.panelHtml = { lib: libHtml, con: conHtml }; A.rows = { patch: patchRows, gear: gearRows };
  bindCanvas();
  let d = null, raw0 = null; try { raw0 = A.store.get('show', null); if (raw0) d = JSON.parse(raw0); } catch (_){}
  // à l'ouverture : toujours un projet vierge dans un espace vide. Le travail précédent est gardé pour « Reprendre le dernier projet ». (?demo : l'ancien démarrage, pour les essais)
  if (/[?&]demo\b/.test(location.search)) loadShow(d && d.objs ? d : demoShow());
  else { if (d && d.objs && (d.objs.length || (d.cues || []).length || (d.salle && d.salle.type === 'param' && !d.salle.open))) A.store.set('lastShow', raw0); loadShow(blankShow()); }
  undoStack.length = 0;
  setInterval(photo, 400);
  cloud(); histChanged();
  import('./app.js').then(m => m.initWS(A, window.STAGE)).catch(e => console.error(e));
  A.onUserConfig = followConfig; { const fc = document.querySelector('#followCfg'); if (fc){ fc.checked = S.follow !== false; fc.onchange = () => { S.follow = fc.checked; touch(); }; } }
  import('./prog.js').then(m => m.initProg(A, window.STAGE)).catch(e => console.error(e)).then(() => import('./desk.js')).then(m => m.initDesk(A, window.STAGE)).catch(e => console.error(e));
  import('./ai.js').then(m => m.initAI(A, window.STAGE)).catch(e => console.error(e));
          // le show démo en mode cinéma (cine.js) a été retiré à la demande de Benjamin le 24.11.2026 ; le fichier reste dans le dépôt, il n'est plus chargé
  import('./lib.js').then(m => m.initLib(A, window.STAGE)).catch(e => console.error(e));
  import('./titan.js').then(m => m.initTitan(A, window.STAGE)).catch(e => console.error(e));
  import('./mvrx.js').then(m => m.initMvrx(A, window.STAGE)).catch(e => console.error(e));
  import('./ma3.js').then(m => m.initMa3(A, window.STAGE)).catch(e => console.error(e));
  import('./phaser.js').then(m => m.initPhaser(A, window.STAGE, PHZ)).catch(e => console.error(e));
  import('./audio.js').then(m => m.initAudio(A, window.STAGE, AUD)).catch(e => console.error(e));
  import('./dmx.js').then(m => m.initDmx(A, window.STAGE, DMXIN)).catch(e => console.error(e));
  import('./rig.js').then(m => m.initRig(A, window.STAGE)).catch(e => console.error(e));
  import('./ponts.js').then(m => m.initPonts(A, window.STAGE)).catch(e => console.error(e));
  import('./scenes.js').then(m => m.initScenes(A, window.STAGE)).catch(e => console.error(e));
  import('./video.js').then(m => m.initVideo(A, window.STAGE)).catch(e => console.error(e));
  import('./import3d.js').then(m => m.initImport3d(A, window.STAGE)).catch(e => console.error(e));
  import('./layers.js').then(m => m.initLayers(A, window.STAGE)).catch(e => console.error(e));
  import('./objlist.js').then(m => m.initObjList(A, window.STAGE)).catch(e => console.error(e));
  import('./libwin.js').then(m => m.initLibWin(A, window.STAGE)).catch(e => console.error(e));
  import('./panels.js').then(m => m.initPanels(A, window.STAGE)).catch(e => console.error(e));
  import('./decor.js').then(m => m.initDecor(A, window.STAGE)).catch(e => console.error(e));
  import('./linearray.js').then(m => m.initLineArray(A, window.STAGE)).catch(e => console.error(e));
  import('./publish.js').then(m => m.initPublish(A, window.STAGE)).catch(e => console.error(e));
  import('./draw.js').then(m => m.initDraw(A, window.STAGE)).catch(e => console.error(e));
  setTimeout(() => import('./thumbs.js').then(m => m.initThumbs(A, window.STAGE)).catch(e => console.error(e)), 1500);
  setTimeout(() => import('./drawer.js').then(m => m.initDrawer(A, window.STAGE)).catch(e => console.error(e)), 1000);
  import('./plan.js').then(m => m.initPlan(A, window.STAGE)).catch(e => console.error(e));
  import('./parc.js').then(m => m.initParc(A, window.STAGE)).catch(e => console.error(e));
  import('./venue.js').then(m => m.initVenue(A, window.STAGE)).catch(e => console.error(e));
  import('./view.js').then(m => m.initView(A, window.STAGE)).catch(e => console.error(e));
  import('./render.js').then(m => m.initRender(A, window.STAGE)).catch(e => console.error(e));
  setTimeout(() => import('./wins.js').then(m => m.initWins(A, window.STAGE)).catch(e => console.error(e)), 600);
  setTimeout(() => import('./dock.js').then(m => m.initDock(A, window.STAGE)).catch(e => console.error(e)), 900);
  window.STAGE = { mvrBuild, mvrMissing, lyAuto, get LEDX(){ return LEDW; }, get CERC(){ return CERC; }, get RID(){ return RID; }, bake, makeScene, gearRows, GOBOS, CWHEEL, PRISMS, LNUM, fxCaps, fxLists, parseGdtf, zipLib, gdtfAttach, gdtfDetach, LIB, pickAt: e => pickScene(e, false), dropAt: (e, id) => { const h = pickScene(e, false); if (!h) return false; place(id, h); render(); return true; }, libHtml, addType, quadMap, triDraw, hitAlong, vpOptics, vpLens, vpThrow, vpShift, shiftFit, shiftZone, MEDIA, mediaDrop, MATS, matFor, boxUV, matTile, matCol: id => MATBY.get(id)?.col, parseD4, LKEYS, HIL, FLS, FXHOOK, sceneShow, dirOf, setDl: x => { dl = x; }, get gizmoR(){ return gizmoR; }, fmt, LED: LEDW, FXS, defaults, recCue, tick: update, weightOf, virt, LIBALL: () => LIB, removeSel, duplicate, cloudSave, cloudLoad, diskOpen, projFile, liveHint, busy, warm, goLive, warmInfo: () => warmLast, runAct, undoTo, hist: () => ({ undo: undoStack, redo: redoStack }), byId, build, unbuild, nextNum, freeAddr, modeCh, modal, esc, gizmo, uid, posOf, setGizmo: m => { UI.gizmo = m; setGizmoMode(); }, hasCloud: () => !!db, histChanged, typeOf, pushUndo, touch, refreshProps, addrStr, saveFile, toast, selObjs, undo, redo, conflicts, S, UI, RT, select, setLive, goCue, place, placeSeries, seriePts, percheNear, hitAt, blkType, blkCells, blkSnap, placeBlock, blkTip, stageEdges, dressStage, importFiles, loadShow, demoShow, blankShow, serialize, exportMvr, parseGdtf, splMap, render, magnet, magState, magSay, supportNear };
}
