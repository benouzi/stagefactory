// Effets façon « phasers » de grandMA3. 4.102, 6.12.2026 — demande de Benjamin : « plus d'effets, plus proche de gm3 ».
// Un effet par PARAMÈTRE et par APPAREIL (intensité, pan, tilt, zoom, iris, couleur) : une forme, une vitesse, deux bornes, une largeur, et SA phase. C'est la phase, différente d'un appareil
// à l'autre, qui fait la vague ou le chenillard ; elle est calculée une fois, à la pose de l'effet, d'après l'ordre de la sélection (groupes, blocs, ailes : les « MAtricks » de la console).
// Chaque effet est une petite chaîne de texte dans un paramètre de l'appareil (phdim, phpan, phtilt, phzoom, phiris, phcol) : il entre donc dans le programmeur, les mémoires, le suivi
// et les presets comme n'importe quelle valeur, sans rien changer au moteur (prog.js). Chaîne vide = pas d'effet (et « effet arrêté » quand c'est une mémoire qui le dit).
// Les dix anciens effets (o.fx, o.fx2, o.fx3) restent tels quels à côté.
//   f : forme (sin, ramp, iramp, tri, sq, bump, rnd, flick) · r : vitesse en cycles par minute (BPM) · s/m : calé sur le tempo général (Tap) × m
//   lo / hi : bornes — intensité : fraction de la valeur de base (0 à 1) ; pan, tilt : écart en degrés autour de la valeur de base ; zoom : degrés ; iris : 0 à 1
//   p : phase (0 à 1, un tour) · w : largeur (part du cycle occupée par la forme, le reste au repos sur « lo ») · c : couleurs parcourues (ou "hue" : arc-en-ciel)
import * as THREE from 'three';
export function initPhaser(A, ST, PHZ){
  const S = ST.S, KEYS = { dim: 'phdim', pan: 'phpan', tilt: 'phtilt', zoom: 'phzoom', iris: 'phiris', color: 'phcol' }, ATTRS = Object.keys(KEYS);
  const FORMS = { sin: 'Sinus', tri: 'Triangle', ramp: 'Rampe montante', iramp: 'Rampe descendante', sq: 'Carré', bump: 'Impulsion', rnd: 'Aléatoire (paliers)', flick: 'Aléatoire (souple)' };
  const cache = new Map(), parse = s => { if (!s) return null; let p = cache.get(s); if (p === undefined){ try { p = JSON.parse(s); if (!p || typeof p !== 'object') p = null; } catch (_){ p = null; } if (cache.size > 6000) cache.clear(); cache.set(s, p); } return p; };
  const r4 = v => Math.round(v * 10000) / 10000, norm = p => { const q = { f: FORMS[p.f] ? p.f : 'sin' }; if (p.s) { q.s = 1; q.m = +p.m || 1; } else q.r = Math.max(.5, Math.min(1200, +p.r || 60)); if (p.c) q.c = p.c; else { q.lo = r4(+p.lo || 0); q.hi = r4(p.hi === undefined ? 1 : +p.hi); } q.p = r4((((+p.p || 0) % 1) + 1) % 1); const w = p.w === undefined ? (q.f === 'sq' ? .5 : 1) : Math.max(.02, Math.min(1, +p.w)); if (w !== (q.f === 'sq' ? .5 : 1)) q.w = r4(w); return q; };
  const enc = p => (p ? JSON.stringify(norm(p)) : ''), get = (o, a) => parse(o[KEYS[a]]), set = (o, a, p) => { o[KEYS[a]] = enc(p); };
  let clock = 0; const bpm = () => Math.max(20, Math.min(400, +(S.dsk && S.dsk.bpm) || 120));
  const hash = (n, seed) => { const x = Math.sin(n * 127.1 + seed * 311.7) * 43758.5453; return x - Math.floor(x); };
  // u : place dans le cycle (0 à 1) → hauteur de la forme (0 à 1)
  function wave(f, u, w, seed, cyc){ if (f === 'rnd') return u < w ? hash(cyc, seed) : 0; if (f === 'flick'){ const a = hash(cyc, seed), b = hash(cyc + 1, seed), k = u * u * (3 - 2 * u); return a + (b - a) * k; }
    if (f === 'sq') return u < w ? 1 : 0; if (w < 1){ if (u >= w) return 0; u /= w; }
    return f === 'ramp' ? u : f === 'iramp' ? 1 - u : f === 'tri' ? (u < .5 ? u * 2 : 2 - u * 2) : f === 'bump' ? Math.sin(u * Math.PI) : .5 - .5 * Math.cos(u * 2 * Math.PI); }
  const OUT = { dim: undefined, pan: undefined, tilt: undefined, zoom: undefined, iris: undefined, col: null, hard: false }, _c = new THREE.Color(), _a = new THREE.Color(), _b = new THREE.Color();
  // appelé par stage.js pour chaque projecteur, à chaque image : ce que les effets ajoutent à ses valeurs de base (rien s'il n'en a pas)
  function run(o){ if (!(o.phdim || o.phpan || o.phtilt || o.phzoom || o.phiris || o.phcol)) return null; let any = false; OUT.dim = OUT.pan = OUT.tilt = OUT.zoom = OUT.iris = undefined; OUT.col = null; OUT.hard = false; const seed = (o.n || 1) * 7.13;
    for (const a of ATTRS){ const s = o[KEYS[a]]; if (!s) continue; const p = parse(s); if (!p) continue; any = true;
      const x = clock * (p.s ? bpm() * (p.m || 1) : p.r || 60) / 60 + (p.p || 0), cyc = Math.floor(x), u = x - cyc, f = p.f || 'sin', w = p.w ?? (f === 'sq' ? .5 : 1), v = wave(f, u, w, seed + a.length, cyc);
      if (a === 'color'){ if (p.c === 'hue') OUT.col = _c.setHSL(f === 'sin' || f === 'tri' || f === 'bump' ? v * .999 : u, 1, .55); else if (Array.isArray(p.c) && p.c.length){ const n = p.c.length, y = Math.max(0, Math.min(.9999, v)) * (n - 1), k = Math.min(n - 2, Math.floor(y)); OUT.col = n === 1 ? _c.set(p.c[0]) : _c.copy(_a.set(p.c[k])).lerp(_b.set(p.c[k + 1]), y - k); } continue; }
      OUT[a] = (p.lo ?? 0) + ((p.hi ?? 1) - (p.lo ?? 0)) * v; if (a === 'dim' && (f === 'sq' || f === 'rnd')) OUT.hard = true; }
    return any ? OUT : null; }
  PHZ.run = run; PHZ.tick = dt => { clock += dt; };
  /* La place de chaque appareil dans la vague (0 à 1), d'après son rang dans la sélection. bloc : les appareils vont par paquets de N ; groupe : le motif se répète tous les N appareils ;
     ailes : la sélection est coupée en N parts, une part sur deux à l'envers (2 = symétrie autour du milieu) ; inv : sens inverse ; mel : ordre mélangé (toujours le même pour une même taille). */
  function spread(n, o = {}){ const bloc = Math.max(1, Math.round(o.bloc || 1)), grp = Math.max(0, Math.round(o.grp || 0)), ailes = Math.max(1, Math.round(o.ailes || 1)); let s = Array.from({ length: n }, (_, i) => Math.floor(i / bloc)), m = n ? s[n - 1] + 1 : 0;
    if (ailes > 1 && m > 1){ const seg = Math.ceil(m / ailes); s = s.map(v => { const k = Math.floor(v / seg), q = v - k * seg; return k % 2 ? seg - 1 - q : q; }); m = seg; }
    if (grp > 0 && grp < m){ s = s.map(v => v % grp); m = grp; }
    if (o.inv) s = s.map(v => m - 1 - v);
    if (o.mel && m > 1){ const perm = Array.from({ length: m }, (_, i) => i); for (let i = m - 1; i > 0; i--){ const j = Math.floor(hash(i, m) * (i + 1)); [perm[i], perm[j]] = [perm[j], perm[i]]; } s = s.map(v => perm[v]); }
    return s.map(v => (m > 1 ? v / m : 0)); }
  const can = (o, a) => { const t = ST.typeOf(o); return a === 'pan' || a === 'tilt' ? !!t.mover : a === 'zoom' ? !!(t.zoom && t.zoom[1] > t.zoom[0]) : a === 'iris' ? !!(ST.fxCaps && ST.fxCaps(t).iris) : true; };
  /* Pose un effet (une ou plusieurs lignes, une par paramètre) sur des appareils, dans leur ordre. ph : [de, à] en degrés, répartis sur la sélection ; les options de répartition sont celles de spread.
     Bornes du zoom données en fraction de la plage du modèle (z : true). */
  function apply(lines, objs, o = {}){ let n = 0; for (const ln of lines){ const L = objs.filter(q => can(q, ln.a)), U = spread(L.length, o), ph = o.ph || ln.ph || [0, 360];
      L.forEach((q, i) => { const p = { f: ln.f, r: (o.r || ln.r || 60) * (ln.mul || 1), lo: ln.lo, hi: ln.hi, w: ln.w, c: ln.c, p: (ph[0] + (ph[1] - ph[0]) * U[i]) / 360 + (ln.off || 0) };
        if (o.sync){ p.s = 1; p.m = (o.m || 1) * (ln.mul || 1); } if (ln.z){ const z = ST.typeOf(q).zoom; p.lo = z[0] + (z[1] - z[0]) * (ln.lo ?? 0); p.hi = z[0] + (z[1] - z[0]) * (ln.hi ?? 1); }
        if (ln.c === 'own') p.c = [q.color || '#ffffff', ln.c2 || '#2a4dff']; set(q, ln.a, p); n++; }); }
    return n; }
  const stop = (objs, attrs) => { let n = 0; for (const o of objs) for (const a of attrs || ATTRS) if (o[KEYS[a]]){ o[KEYS[a]] = ''; n++; } return n; };
  // change un réglage des effets déjà posés (vitesse, largeur, bornes, forme) sans toucher aux phases
  function tune(objs, a, ch){ let n = 0; for (const o of objs){ const p = get(o, a); if (!p) continue; const q = { ...p, ...ch }; if (ch.r !== undefined){ delete q.s; delete q.m; } if (ch.s){ delete q.r; } set(o, a, q); n++; } return n; }
  // refait la répartition des phases des effets déjà posés
  function rephase(objs, a, ph, o = {}){ const L = objs.filter(q => get(q, a)), U = spread(L.length, o); L.forEach((q, i) => set(q, a, { ...get(q, a), p: (ph[0] + (ph[1] - ph[0]) * U[i]) / 360 })); return L.length; }
  // le pool d'effets : des recettes, valables pour toute sélection
  const TPL = [{ name: 'Vague', a: [{ a: 'dim', f: 'sin', r: 30, lo: .05, hi: 1 }] }, { name: 'Chenillard', a: [{ a: 'dim', f: 'bump', r: 60, lo: .04, hi: 1, w: .34 }] }, { name: 'Chenillard net', a: [{ a: 'dim', f: 'sq', r: 90, lo: 0, hi: 1, w: .2 }] },
    { name: 'Respiration', a: [{ a: 'dim', f: 'sin', r: 15, lo: .25, hi: 1, ph: [0, 0] }] }, { name: 'Scintillement', a: [{ a: 'dim', f: 'flick', r: 300, lo: .2, hi: 1 }] }, { name: 'Stroboscope', a: [{ a: 'dim', f: 'sq', r: 600, lo: 0, hi: 1, w: .18, ph: [0, 0] }] },
    { name: 'Balayage', a: [{ a: 'pan', f: 'sin', r: 20, lo: -40, hi: 40, ph: [0, 0] }] }, { name: 'Vague de pan', a: [{ a: 'pan', f: 'sin', r: 20, lo: -40, hi: 40 }] }, { name: 'Hochement', a: [{ a: 'tilt', f: 'sin', r: 24, lo: -18, hi: 18, ph: [0, 0] }] },
    { name: 'Cercle', a: [{ a: 'pan', f: 'sin', r: 22, lo: -25, hi: 25 }, { a: 'tilt', f: 'sin', r: 22, lo: -18, hi: 18, off: .25 }] }, { name: 'Huit', a: [{ a: 'pan', f: 'sin', r: 20, lo: -30, hi: 30 }, { a: 'tilt', f: 'sin', r: 20, mul: 2, lo: -12, hi: 12 }] },
    { name: 'Ballyhoo', a: [{ a: 'pan', f: 'flick', r: 40, lo: -70, hi: 70 }, { a: 'tilt', f: 'flick', r: 34, lo: -30, hi: 30 }] }, { name: 'Zoom pulsé', a: [{ a: 'zoom', f: 'sin', r: 30, lo: 0, hi: 1, z: true }] }, { name: 'Iris pulsé', a: [{ a: 'iris', f: 'sin', r: 40, lo: .2, hi: 1 }] },
    { name: 'Arc-en-ciel', a: [{ a: 'color', f: 'ramp', r: 10, c: 'hue' }] }, { name: 'Deux couleurs', a: [{ a: 'color', f: 'sin', r: 20, c: 'own', c2: '#2a4dff' }] }, { name: 'Feu', a: [{ a: 'color', f: 'flick', r: 200, c: ['#ff2a00', '#ff9a1f', '#ffe14a'] }, { a: 'dim', f: 'flick', r: 260, lo: .45, hi: 1 }] },
    { name: 'Police', a: [{ a: 'color', f: 'sq', r: 120, c: ['#2a4dff', '#ff1e1e'], w: .5 }, { a: 'dim', f: 'sq', r: 480, lo: .1, hi: 1, w: .5, ph: [0, 0] }] }];
  const pool = () => [...TPL, ...((S.dsk && Array.isArray(S.dsk.fx)) ? S.dsk.fx : [])];
  // enregistrer la sélection comme recette : les effets du premier appareil qui en a, pour chaque paramètre
  function capture(objs, name){ const a = []; for (const k of ATTRS){ const o = objs.find(q => get(q, k)); if (!o) continue; const p = get(o, k), ln = { a: k, f: p.f, r: p.r || 60, w: p.w }; if (p.c) ln.c = p.c; else { ln.lo = p.lo; ln.hi = p.hi; } a.push(ln); } return a.length ? { name: String(name || 'Effet').slice(0, 24), a, user: true } : null; }
  // tempo général : Tap
  const taps = []; function tap(){ const now = performance.now(); if (taps.length && now - taps[taps.length - 1] > 2500) taps.length = 0; taps.push(now); if (taps.length > 6) taps.shift(); if (taps.length < 2) return null; const iv = (taps[taps.length - 1] - taps[0]) / (taps.length - 1), v = Math.round(60000 / iv); return Math.max(20, Math.min(400, v)); }
  const has = o => !!(o.phdim || o.phpan || o.phtilt || o.phzoom || o.phiris || o.phcol), list = o => ATTRS.filter(a => o[KEYS[a]]);
  window.PHASER = { KEYS, ATTRS, FORMS, TPL, pool, get, set, enc, parse, norm, run, wave, spread, apply, stop, tune, rephase, capture, tap, bpm, can, has, list, clock: () => clock, setClock: v => { clock = v; } };
  return window.PHASER;
}
