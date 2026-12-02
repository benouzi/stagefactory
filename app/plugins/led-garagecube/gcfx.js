// Effets lumineux des barres LED (4.80) — le calcul seul, sans page ni 3D : il s'essaie avec Node (tools/t190.py).
// Demande de Benjamin (1.12.2026) : « le contenu d'effet sur les barres me plaît, j'aimerais faire plein d'effets différents, changer les couleurs, et envoyer en Art-Net ».
//
// Un « look » = ce que montrent les barres : un effet de fond (a), un effet par-dessus facultatif (b), un taux de glitch.
// Une couche = { fx, speed, size, sharp, dir, rev, sym, quant, colm, pal[] } ; la couche du dessus a en plus { on, mix, level }.
// Un effet rend, pour un point lumineux et un instant, une intensité v (0 à 1) et une place c dans la palette (0 à 1) ; quelques effets rendent leur couleur eux-mêmes.
// La plupart des effets sont un profil qui se déplace le long d'une DIRECTION : c'est elle qui change tout (le même chenillard file de la face au lointain, tourne autour du centre,
// suit le câblage ou court le long de chaque barre). « quant » fait réagir chaque barre d'un bloc ; « rev » inverse le sens ; « sym » part du milieu.
//
// Le point lumineux, préparé par gcled.js (rien n'est alloué par point) :
//   p.D[k] : sa place de 0 à 1 selon chaque direction (voir DIRS) ; p.B[k] : la place de sa barre, par marches égales (les barres au même endroit forment une marche ; p.ng[k] : nombre de marches) ;
//   p.nd[k] : nombre de points lumineux d'un bout à l'autre de la direction ; p.x, p.y, p.z : sa position en mètres ;
//   p.bi, p.bn : rang de sa barre et nombre de barres ; p.j : son rang dans la barre ; p.g : sa place le long de la barre en partant du haut (pour la pluie) ;
//   p.rb : un hasard fixe par barre ; p.id : un entier propre au point.

export const GC_DIRS = [['x', 'de jardin à cour'], ['y', 'de bas en haut'], ['z', 'de la face au lointain'], ['r', 'du centre vers les bords'], ['ang', 'en tournant autour du centre'], ['trace', 'barre après barre (ordre du tracé)'], ['fil', 'le long du câblage (circuit après circuit)'], ['circ', 'le long de chaque circuit (tous ensemble)'], ['bar', 'le long de chaque barre']];
export const GC_DIRK = { x: 0, y: 1, z: 2, r: 3, ang: 4, trace: 5, fil: 6, circ: 7, bar: 8 };
export const GC_COLM = [['pos', 'selon la place (dégradé dans l\'espace)'], ['fx', 'selon l\'effet (son intensité)'], ['fixe', 'une seule (la première)'], ['temps', 'qui tourne dans le temps'], ['barre', 'une par barre']];
export const GC_MIX = [['add', 'Ajouter'], ['max', 'Le plus fort des deux'], ['over', 'Par-dessus (recouvre le fond)'], ['mul', 'Masque (découpe le fond)']];

// l'arc-en-ciel en cinq couleurs (une palette en a cinq au plus) : cinq teintes à égale distance sur le cercle, du rouge au violet
const ARC = ['#ff0000', '#ccff00', '#00ff66', '#0066ff', '#cc00ff'];
// Les effets : [id, nom, famille, direction par défaut, mode de couleur par défaut, palette par défaut, ce que règlent les curseurs (pour l'aide)]. Neuf identifiants (arc, vague, balai, feu, chen, scint, ordre, blanc, off) sont ceux des « contenus d'essai » d'avant la 4.80 : ils ne changeront plus.
export const GC_FX = [
  ['blanc', 'Plein feu', 'Couleurs', 'x', 'fixe', ['#ffffff'], 'Toutes les barres à la première couleur.'],
  ['degrade', 'Dégradé', 'Couleurs', 'x', 'fx', ['#ff2bd6', '#2a4dff', '#00ffc8'], 'La palette étalée le long de la direction. Vitesse : elle glisse (0 = fixe). Taille : nombre de répétitions.'],
  ['arc', 'Arc-en-ciel', 'Couleurs', 'x', 'fx', ARC, 'Toutes les teintes, qui glissent.'],
  ['respire', 'Respiration', 'Couleurs', 'x', 'pos', ['#2a4dff', '#00ffc8'], 'Tout s\'allume et s\'éteint doucement. Netteté : temps passé éteint.'],
  ['vague', 'Vague', 'Mouvements', 'x', 'pos', ['#0a3cff', '#00e5ff'], 'Des ondes qui avancent. Taille : longueur d\'onde. Netteté : crêtes plus fines.'],
  ['balai', 'Balayage', 'Mouvements', 'y', 'temps', ARC, 'Une bande de lumière qui traverse, en boucle. Taille : largeur de la bande.'],
  ['pingpong', 'Aller-retour', 'Mouvements', 'x', 'fixe', ['#ffffff'], 'La même bande, qui rebondit aux deux bouts.'],
  ['chen', 'Chenillard', 'Mouvements', 'trace', 'fixe', ['#ffbf4d'], 'Une fenêtre de lumière qui file. Avec « de la face au lointain » et « par barre entière », elle saute de cadre en cadre.'],
  ['comete', 'Comète', 'Mouvements', 'fil', 'fx', ['#ffffff', '#2a4dff'], 'Une tête vive et une traîne. Taille : longueur de la traîne.'],
  ['ordre', 'Remplissage', 'Mouvements', 'circ', 'fixe', ['#ffffff'], 'Les barres se remplissent, puis tout repart. Par défaut le long de chaque circuit : on voit l\'ordre de branchement.'],
  ['rideau', 'Rideau', 'Mouvements', 'x', 'pos', ['#ff2bd6', '#2a4dff'], 'S\'ouvre depuis le milieu, puis se referme.'],
  ['theatre', 'Pointillés qui courent', 'Mouvements', 'fil', 'fixe', ['#ffd9a0'], 'Un point sur trois, qui avance : l\'enseigne de théâtre. Taille : longueur des tirets.'],
  ['plasma', 'Plasma', 'Mouvements', 'x', 'fx', ['#3a0ca3', '#f72585', '#4cc9f0'], 'Des nappes de couleur qui se déforment dans l\'espace. Taille : échelle des nappes.'],
  ['scint', 'Scintillement', 'Hasard', 'x', 'fixe', ['#ffffff'], 'Chaque point palpite à son rythme.'],
  ['etinc', 'Étincelles', 'Hasard', 'x', 'fixe', ['#ffffff'], 'Des éclats brefs, au hasard. Taille : densité. Netteté : éclats plus courts.'],
  ['pluie', 'Pluie', 'Hasard', 'bar', 'fixe', ['#9fd3ff'], 'Des gouttes qui tombent le long de chaque barre, du haut vers le bas. Taille : longueur des traînes.'],
  ['feu', 'Feu', 'Hasard', 'y', 'fx', ['#ff0000', '#ff8c1a'], 'Des flammes qui montent.'],
  ['flashbar', 'Barres au hasard', 'Hasard', 'x', 'barre', ['#ff2bd6', '#2a4dff', '#00ffc8', '#ffe14d'], 'Des barres entières s\'allument au hasard. Taille : combien à la fois.'],
  ['neige', 'Neige', 'Hasard', 'x', 'fixe', ['#ffffff'], 'Un grain qui change sans cesse. Netteté : grain plus rare.'],
  ['eclair', 'Éclairs', 'Hasard', 'x', 'fixe', ['#dfe9ff'], 'Des éclairs d\'orage, par paquets de barres. Taille : fréquence.'],
  ['strobe', 'Stroboscope', 'Hasard', 'x', 'fixe', ['#ffffff'], 'Vitesse : cadence (1 à 13 éclats par seconde). Netteté : éclat plus court.'],
  ['vu', 'Niveau sonore', 'Musique', 'y', 'pos', ['#00ff66', '#ffe14d', '#ff2a2a'], 'Les barres se remplissent avec le niveau de la musique jouée dans StageFactory.'],
  ['spectre', 'Spectre', 'Musique', 'x', 'pos', ['#5b14f0', '#b78bff', '#2affd0'], 'Les graves d\'un côté, les aigus de l\'autre.'],
  ['beat', 'Battement', 'Musique', 'x', 'temps', ['#ff2bd6', '#2a4dff', '#00ffc8', '#ffe14d'], 'Un éclat à chaque temps ; la couleur change à chaque temps.'],
  ['off', 'Éteint', 'Couleurs', 'x', 'fixe', ['#000000'], '']
];
const FXK = new Map(GC_FX.map(f => [f[0], f]));
export const gcFxDef = id => FXK.get(id) || FXK.get('arc');

export const GC_PALS = [['Blanc', ['#ffffff']], ['Blanc chaud', ['#ffd9a0']], ['Ambre', ['#ffbf4d']], ['Arc-en-ciel', ARC], ['Néon', ['#ff2bd6', '#2a4dff', '#00ffc8']], ['Océan', ['#03045e', '#0096c7', '#90e0ef']], ['Coucher de soleil', ['#3a0ca3', '#f72585', '#ffb703']],
  ['Feu', ['#ff0000', '#ff8c1a', '#ffe14d']], ['Forêt', ['#0b3d2e', '#2dc653', '#d4ff8a']], ['Glace', ['#ffffff', '#9fd3ff', '#2a4dff']], ['Aurore', ['#00ffa3', '#7b2cff', '#00c2ff']], ['Rouge et blanc', ['#ff1a1a', '#ffffff']], ['Bleu et ambre', ['#1a3cff', '#ffbf4d']], ['Pastel', ['#ffc6ff', '#bde0fe', '#caffbf', '#fdffb6']]];

const hex = h => { const m = /^#?([0-9a-f]{6})$/i.exec(String(h || '').trim()); if (!m) return null; const n = parseInt(m[1], 16); return [(n >> 16) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };
const fract = x => x - Math.floor(x), clamp = x => x < 0 ? 0 : x > 1 ? 1 : x, tri = x => { const f = fract(x); return f < .5 ? f * 2 : 2 - f * 2; };
export const gcHash = (a, b) => { let h = Math.imul((a | 0) + 0x9e3779b9, 0x85ebca6b) ^ Math.imul((b | 0) + 0x7f4a7c15, 0xc2b2ae35); h = Math.imul(h ^ (h >>> 15), 0x2c1b3c6d); h = Math.imul(h ^ (h >>> 12), 0x297a2d39); return ((h ^ (h >>> 15)) >>> 0) / 4294967296; };
const H = gcHash;

// ---- une couche en ordre : valeurs par défaut de son effet, bornes, palette de 1 à 5 couleurs
const num = (v, d, a, b) => { v = +v; return isFinite(v) ? Math.max(a, Math.min(b, v)) : d; };
export function gcLayer(L, fxId){ const id = FXK.has(L && L.fx) ? L.fx : FXK.has(fxId) ? fxId : 'arc', d = FXK.get(id), q = L || {};
  const pal = (Array.isArray(q.pal) ? q.pal : []).filter(c => hex(c)).slice(0, 5);
  return { fx: id, speed: num(q.speed, 1, 0, 3), size: num(q.size, 1, .1, 5), sharp: num(q.sharp, .4, 0, 1), dir: q.dir in GC_DIRK ? q.dir : d[3], rev: !!q.rev, sym: !!q.sym, quant: !!q.quant, colm: GC_COLM.some(c => c[0] === q.colm) ? q.colm : d[4], pal: pal.length ? pal : d[5].slice(0, 5) }; }
// changer d'effet : direction, mode de couleur et palette suivent le nouvel effet (sinon un feu resterait bleu) — sauf ceux qu'on avait réglés soi-même, qui restent.
// Vitesse, taille, netteté et sens restent toujours.
export function gcSetFx(L, id){ const d = gcFxDef(id), o = gcFxDef(L && L.fx), q = gcLayer(L), same = (a, b) => a.join().toLowerCase() === b.slice(0, 5).join().toLowerCase();
  return gcLayer({ ...q, fx: d[0], dir: q.dir === o[3] ? d[3] : q.dir, colm: q.colm === o[4] ? d[4] : q.colm, pal: same(q.pal, o[5]) ? d[5] : q.pal, sym: d[0] === 'rideau' ? true : o[0] === 'rideau' ? false : q.sym }); }
export function gcLook(k){ const q = k && typeof k === 'object' ? k : {}, b = q.b && typeof q.b === 'object' ? q.b : {};
  return { a: gcLayer(q.a), b: { ...gcLayer(b, 'etinc'), on: !!b.on, mix: GC_MIX.some(m => m[0] === b.mix) ? b.mix : 'add', level: num(b.level, 1, 0, 1) }, glitch: num(q.glitch, 0, 0, 1), sens: num(q.sens, 1, .2, 4) }; }
// les contenus d'essai d'avant la 4.80 (g.fx, g.speed) deviennent un look : même identifiant d'effet, ses réglages par défaut
export const gcLegacy = (fx, speed) => gcLook({ a: { fx: FXK.has(fx) ? fx : 'arc', speed: speed == null ? 1 : speed, ...(fx === 'chen' ? { sharp: 0 } : {}) } });          /* le chenillard d'avant : une fenêtre en triangle, sans plateau — il garde exactement son allure */

// ---- looks tout faits : des points de départ, et la démonstration de ce que permettent direction, « par barre », symétrie et seconde couche
export const GC_LOOKS = [
  ['Arc-en-ciel', { a: { fx: 'arc' } }],
  ['Tunnel qui file', { a: { fx: 'chen', dir: 'z', quant: true, size: 1.2, sharp: .25, speed: 1.4, colm: 'pos', pal: ['#2a4dff', '#00ffc8', '#ffffff'] } }],
  ['Tunnel, aller-retour', { a: { fx: 'pingpong', dir: 'z', quant: true, size: 1.6, colm: 'temps', pal: ['#ff2bd6', '#2a4dff', '#00ffc8'] } }],
  ['Anneaux', { a: { fx: 'vague', dir: 'r', size: 1.4, sharp: .5, pal: ['#3a0ca3', '#f72585', '#ffb703'] } }],
  ['Radar', { a: { fx: 'comete', dir: 'ang', size: 1.6, speed: 1.2, colm: 'fixe', pal: ['#00ff66'] } }],
  ['Aurore', { a: { fx: 'plasma', size: 1.6, speed: .5, pal: ['#00ffa3', '#7b2cff', '#00c2ff'] } }],
  ['Feu', { a: { fx: 'feu' } }],
  ['Pluie sur fond de nuit', { a: { fx: 'blanc', pal: ['#02103a'] }, b: { on: true, fx: 'pluie', mix: 'add', pal: ['#9fd3ff'] } }],
  ['Orage', { a: { fx: 'respire', speed: .4, pal: ['#02103a', '#0a2a6b'] }, b: { on: true, fx: 'eclair', mix: 'add', size: 1.5 } }],
  ['Étincelles sur dégradé', { a: { fx: 'degrade', speed: .3, pal: ['#3a0ca3', '#f72585'] }, b: { on: true, fx: 'etinc', mix: 'add', size: 1.5 } }],
  ['Enseigne', { a: { fx: 'theatre', pal: ['#ffd9a0'] } }],
  ['Disco', { a: { fx: 'flashbar', speed: 1.5, size: 1.5 } }],
  ['Rideau de lumière', { a: { fx: 'rideau', dir: 'x', sym: true, speed: .8, pal: ['#ffffff', '#ffbf4d'] } }],
  ['Glitch', { a: { fx: 'chen', dir: 'z', quant: true, colm: 'fixe', pal: ['#00ffc8'] }, glitch: .6 }],
  ['Battement', { a: { fx: 'beat' } }],
  ['Spectre de la musique', { a: { fx: 'spectre' } }]
];

// ---- palette : c de 0 à 1 → couleur. « cyc » : la dernière couleur rejoint la première (pour ce qui tourne).
const PC = new Map();
function palRGB(pal){ const k = pal.join(); let r = PC.get(k); if (!r){ r = pal.map(c => hex(c) || [1, 1, 1]); if (PC.size > 200) PC.clear(); PC.set(k, r); } return r; }
export function gcPal(pal, c, cyc, out){ const P = palRGB(pal), n = P.length; out = out || [0, 0, 0]; if (n === 1){ out[0] = P[0][0]; out[1] = P[0][1]; out[2] = P[0][2]; return out; }
  let x = cyc ? fract(c) * n : clamp(c) * (n - 1), i = Math.floor(x); if (!cyc && i >= n - 1){ i = n - 2; x = n - 1; } const f = x - i, a = P[i % n], b = P[(i + 1) % n]; out[0] = a[0] + (b[0] - a[0]) * f; out[1] = a[1] + (b[1] - a[1]) * f; out[2] = a[2] + (b[2] - a[2]) * f; return out; }
const hue = (h, out) => { const x = fract(h) * 6, i = Math.floor(x), f = x - i; const q = 1 - f; out[0] = i === 0 || i === 5 ? 1 : i === 1 ? q : i === 4 ? f : 0; out[1] = i === 1 || i === 2 ? 1 : i === 0 ? f : i === 3 ? q : 0; out[2] = i === 3 || i === 4 ? 1 : i === 2 ? f : i === 5 ? q : 0; return out; };

// bord d'une bande : x = distance au centre, w = demi-largeur, s = netteté (0 : fondu jusqu'au centre ; 1 : bord franc)
const band = (x, w, s) => x >= w ? 0 : clamp((w - x) / (w * (1 - .95 * s)));
// la musique : ce que joue StageFactory (AUDIO), ou un faux signal quand rien ne joue, pour que l'effet se voie
export function gcAudio(A, t){ const st = A && A.st, on = !!(st && ((st.el && !st.el.paused) || st.clockOn || st.lvl > .01 || st.beat > .01));
  if (on) return { on: true, lvl: clamp(st.lvl || 0), bass: clamp(st.bass || 0), beat: clamp(st.beat || 0), nb: st.nb | 0, spec: st.spec && st.el && !st.el.paused ? d => (st.spec[Math.floor(Math.pow(clamp(d), 1.8) * 380) + 2] || 0) / 255 : d => clamp((d < .33 ? st.bass : d < .66 ? st.mid : st.high) || 0) };
  const b = fract(t * 2); return { on: false, lvl: .45 + .3 * Math.sin(t * 2.1) + .15 * Math.sin(t * 5.3), bass: Math.pow(1 - b, 2), beat: Math.pow(1 - b, 3), nb: Math.floor(t * 2), spec: d => clamp(.32 + .22 * Math.sin(t * 2 + d * 21) + .12 * Math.sin(t * 3.1 - d * 43) + .25 * Math.pow(1 - b, 3) * (1 - d)) }; }

// ---- une couche : intensité (retour) et couleur (dans col). e = { au : la musique }.
export function gcLayerAt(L, p, t, e, col){ const fx = L.fx, k = GC_DIRK[L.dir] | 0, S = L.size, sh = L.sharp, T = t * L.speed;
  let d = L.quant ? p.B[k] : p.D[k]; if (L.sym) d = Math.abs(2 * d - 1); if (L.rev) d = 1 - d;
  let v = 1, c = d, own = false;                                      // own : l'effet a écrit sa couleur lui-même
  switch (fx){
    case 'off': v = 0; break;
    case 'blanc': v = 1; break;
    case 'degrade': c = d * S - T * .08; break;
    case 'arc': hue(d * S * .8 - T * .07, col); own = true; break;
    case 'respire': v = Math.pow(.5 - .5 * Math.cos(6.2832 * T * .25), 1 + 3 * sh); break;
    case 'vague': v = Math.pow(.5 + .5 * Math.sin(6.2832 * (d * 2 / S - T * .35)), 1 + 5 * sh); break;
    case 'balai': { const x = Math.abs(d - fract(T * .25)); v = band(Math.min(x, 1 - x), .12 * S, sh); break; }
    case 'pingpong': v = band(Math.abs(d - tri(T * .125)), .12 * S, sh); break;
    case 'chen': { const x = Math.abs(d - fract(T * .25)); v = band(Math.min(x, 1 - x), (L.quant ? .5 / Math.max(1, p.ng[k]) + 1e-4 : 1 / 6) * S, sh); break; }          /* par barre entière : la fenêtre fait une marche (un cadre du tunnel) */
    case 'comete': { const x = fract(fract(T * .25) - d), len = Math.min(.95, .35 * S); v = x < len ? Math.pow(1 - x / len, 1 + 4 * sh) : 0; c = x / len; break; }
    case 'ordre': v = d < (T * .25) % 1.15 ? 1 : .04; break;
    case 'rideau': { const o = tri(T * .1) * 1.1; v = clamp((o - d) / (.02 + .3 * (1 - sh))); break; }
    case 'theatre': { const K = Math.max(2, Math.round((L.quant ? p.ng[k] : p.nd[k]) / (3 * S))), f = fract(d * K - T * .6); v = band(Math.abs(f - .5), .17, .5 + .5 * sh); break; }
    case 'plasma': { const a = 1 / S; v = clamp(.5 + .22 * (Math.sin(p.x * 1.7 * a + T) + Math.sin(p.y * 2.3 * a - T * .8) + Math.sin((p.x + p.z) * 1.1 * a + T * .6) + Math.sin(Math.hypot(p.x, p.y - 2) * 2 * a - T * 1.2))); c = .5 + .5 * Math.sin(p.x * .8 * a - p.z * .6 * a + p.y * .5 * a + T * .3); v = .25 + .75 * Math.pow(v, 1 + 2 * sh); break; }
    case 'scint': v = Math.pow(.5 + .5 * Math.sin(p.j * 12.9898 + p.bi * 78.233 + T * (3 + (p.j * 7 + p.bi * 3) % 5)), 6); break;
    case 'etinc': { const r = T * 6, k0 = Math.floor(r), dens = .045 * S, life = 1.6 - sh; v = 0; for (let q = 0; q < 2; q++){ const kk = k0 - q; if (H(p.id, kk) < dens){ const age = r - kk - H(p.id, kk + 7919); if (age >= 0 && age < life) v = Math.max(v, 1 - age / life); } } v *= v; break; }
    case 'pluie': { const len = Math.min(.9, .3 * S); v = 0; for (let q = 0; q < 2; q++){ const x = fract(T * (.22 + .3 * H(p.bi, q + 11)) + H(p.bi, q + 3) - p.g); if (x < len) v = Math.max(v, Math.pow(1 - x / len, 1 + 4 * sh)); } break; }
    case 'feu': v = clamp(.55 + .45 * Math.sin(p.x * 5 / S + T * 6 + Math.sin(p.y * 7 / S - T * 9)) - p.y * .12); c = v; break;
    case 'flashbar': { const r = T * 3, kk = Math.floor(r), f = r - kk; v = H(p.bi, kk) < .22 * S ? band(Math.abs(f - .5), .5, .3 + .7 * sh) : 0; c = H(p.bi, kk + 99); break; }
    case 'neige': v = Math.pow(H(p.id, Math.floor(T * 14)), 1 + 9 * sh); break;
    case 'eclair': { const r = T * 1.3, kk = Math.floor(r), f = r - kk, at = H(kk, 5) * .5; v = 0; if (H(kk, 1) < .4 * S && f > at && H(p.bi, kk) < .65){ const a = (f - at) * 5; v = a < 1 ? (1 - a) * (.55 + .45 * Math.sin(a * 55)) : 0; } break; }
    case 'strobe': v = fract(T * 4.3 + .0001) < .5 - .42 * sh ? 1 : 0; break;
    case 'vu': { const top = e.au.lvl * 1.15 * (e.sens || 1); v = d <= top ? 1 : band(d - top, .001 + .06 * (1 - sh), 0); break; }
    case 'spectre': v = Math.pow(clamp(e.au.spec(d) * 1.2 * (e.sens || 1)), 1 + 2 * sh); break;
    case 'beat': v = Math.pow(clamp(e.au.beat * (e.sens || 1)), .6 + 2 * sh); c = e.au.nb * .37; break;
    default: v = 1;
  }
  if (!own){ const m = fx === 'beat' ? 'temps' : L.colm;
    if (m === 'fixe') gcPal(L.pal, 0, false, col); else if (m === 'temps') gcPal(L.pal, fx === 'beat' ? c : T * .05, true, col); else if (m === 'barre') gcPal(L.pal, p.rb + (fx === 'flashbar' ? c : 0), true, col);
    else if (m === 'fx') gcPal(L.pal, fx === 'degrade' ? c : fx === 'comete' || fx === 'feu' || fx === 'plasma' ? c : v, fx === 'degrade', col); else gcPal(L.pal, fx === 'flashbar' ? c : d, false, col); }
  return v < 0 ? 0 : v > 1 ? 1 : v; }

// ---- le look entier, pour un point : couleur finale de 0 à 1 dans out
const _a = [0, 0, 0], _b = [0, 0, 0];
export function gcEval(look, p, t, e, out){ out = out || [0, 0, 0]; let tt = t, cut = 0, sw = false;
  // glitch : par instants (un dixième de seconde), des barres décrochent — temps décalé, noir, éclat blanc, couleurs permutées
  const G = look.glitch; if (G > 0){ const k = Math.floor(t * 10); if (H(k, 77) < G * .55 + .05 * G){ const m = Math.floor(H(k, 5) * 4), h = H(p.bi, k); if (m === 0){ if (h < .55) tt = t + (H(p.bi, k + 1) - .5) * 4; } else if (m === 1){ if (h < .2 + .4 * G) cut = 1; } else if (m === 2){ if (h < .1 + .25 * G) cut = 2; } else if (h < .6) sw = true; } }
  let va = gcLayerAt(look.a, p, tt, e, _a), r = _a[0] * va, g = _a[1] * va, b = _a[2] * va; const B = look.b;
  if (B.on && B.level > 0){ const vb = gcLayerAt(B, p, tt, e, _b) * B.level, m = B.mix;
    if (m === 'add'){ r += _b[0] * vb; g += _b[1] * vb; b += _b[2] * vb; } else if (m === 'max'){ r = Math.max(r, _b[0] * vb); g = Math.max(g, _b[1] * vb); b = Math.max(b, _b[2] * vb); }
    else if (m === 'over'){ r += (_b[0] - r) * vb; g += (_b[1] - g) * vb; b += (_b[2] - b) * vb; } else { const q = 1 - B.level + vb; r *= q; g *= q; b *= q; } }
  if (cut === 1) r = g = b = 0; else if (cut === 2) r = g = b = .95; else if (sw){ const x = r; r = g; g = b; b = x; }
  out[0] = r < 0 ? 0 : r > 1 ? 1 : r; out[1] = g < 0 ? 0 : g > 1 ? 1 : g; out[2] = b < 0 ? 0 : b > 1 ? 1 : b; return out; }

// résumé d'un look en quelques mots (liste des mémoires, assistant)
export const gcLookText = k => { const n = id => gcFxDef(id)[1]; return n(k.a.fx) + (k.b.on ? ' + ' + n(k.b.fx) : '') + (k.glitch > 0 ? ' · glitch' : ''); };
