// LED by garageCube — calculs sans affichage (4.75.0) : découpe en barres, formes toutes faites, câblage, liste de matériel.
// Les chiffres viennent des manuels du fabricant (docs/garagecube) et de sa boutique ; ce qui n'y figure pas est marqué « à vérifier » dans l'interface.
export const GC_SPEC = {
  prof: [.025, .015],                                   // profilé aluminium : 2,5 × 1,5 cm
  px: { rgb: 20, white: 60 },                           // points pilotés par mètre
  ch: { rgb: 3, white: 1 },                             // canaux DMX par point
  w: { rgb: 15.3, white: 12 },                          // watts max par mètre
  kg: { 1: .4, .5: .225, .25: .16 },                    // masse d'une barre
  maxCircuit: 8, halfLine: 4, maxLead: 5,               // 8 m de barres par circuit ; au-delà de 4 m d'une seule ligne, réinjection de courant (T2) ; 5 m de câble au plus avant la première barre
  cables: [1, 2, 5],                                    // rallonges du fabricant
  psu: { p1: { n: 'Alimentation P1 (150 W, 1 univers)', w: 150, m: 8, c: 1 }, p4: { n: 'Alimentation 4 univers (350 W)', w: 350, m: 32, c: 4 } },
  ctl: { usb: { n: 'Contrôleur USB → DMX C1 (1 univers)', o: 1 }, an8: { n: 'Contrôleur Art-Net → DMX 8 univers', o: 8 }, an16: { n: 'Contrôleur Art-Net → DMX 16 univers', o: 16 } },
  kit: { 1: 8, .5: 16 }
};
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), R3 = v => Math.round(v * 1000) / 1000;
// découpe d'une longueur en barres du catalogue, les plus longues d'abord ; le reste (plus court que la plus petite barre) est abandonné
export function gcSplit(L, sizes = [1, .5, .25]){ const out = []; let r = L + 1e-6; for (const s of [...sizes].sort((a, b) => b - a)) while (r >= s){ out.push(s); r -= s; } return out; }

// ---- formes toutes faites : une liste de segments [p0, p1] autour de l'origine. 2D : dans le plan XY (z = 0). Solides : posés sur y = 0.
export const GC_SHAPES = [
  ['ligne', 'Ligne', '2d'], ['cadre', 'Cadre (rectangle)', '2d'], ['poly', 'Polygone régulier', '2d'], ['etoile', 'Étoile', '2d'], ['zigzag', 'Zigzag', '2d'], ['eventail', 'Éventail, soleil', '2d'], ['grille', 'Grille', '2d'], ['spirale', 'Spirale carrée', '2d'], ['paralleles', 'Lignes parallèles', '2d'],
  ['tetra', 'Tétraèdre (6 arêtes)', '3d'], ['cube', 'Cube (12 arêtes)', '3d'], ['octa', 'Octaèdre (12 arêtes)', '3d'], ['dodeca', 'Dodécaèdre (30 arêtes)', '3d'], ['icosa', 'Icosaèdre (30 arêtes)', '3d'], ['pyramide', 'Pyramide à base carrée', '3d'], ['prisme', 'Prisme (base à n côtés)', '3d'], ['tunnel', 'Tunnel de cadres', '3d']];
export function gcShape(kind, q = {}){
  const c = Math.max(.25, +q.c || 1), n = Math.max(2, Math.round(+q.n || 5)), w = Math.max(.25, +q.w || 2), h = Math.max(.25, +q.h || 1), ang = (+q.ang || 60) * Math.PI / 180, S = [], P = (x, y, z = 0) => [R3(x), R3(y), R3(z)], seg = (a, b) => S.push([a, b]);
  const ring = (pts, close = true) => { for (let i = 0; i < pts.length - (close ? 0 : 1); i++) seg(pts[i], pts[(i + 1) % pts.length]); };
  if (kind === 'ligne') seg(P(-w / 2, 0), P(w / 2, 0));
  else if (kind === 'cadre') ring([P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2)]);
  else if (kind === 'poly'){ const m = Math.max(3, n), R = c / (2 * Math.sin(Math.PI / m)); ring(Array.from({ length: m }, (_, i) => { const a = Math.PI / 2 + i * 2 * Math.PI / m + (m % 2 ? 0 : Math.PI / m); return P(R * Math.cos(a), R * Math.sin(a)); })); }
  else if (kind === 'etoile'){ const m = Math.max(3, n), k = .45, R = c / Math.sqrt(1 + k * k - 2 * k * Math.cos(Math.PI / m)); ring(Array.from({ length: 2 * m }, (_, i) => { const a = Math.PI / 2 + i * Math.PI / m, r = i % 2 ? R * k : R; return P(r * Math.cos(a), r * Math.sin(a)); })); }
  else if (kind === 'zigzag'){ const pts = [], dx = c * Math.sin(ang / 2), dy = c * Math.cos(ang / 2); for (let i = 0; i <= n; i++) pts.push(P((i - n / 2) * dx, i % 2 ? dy / 2 : -dy / 2)); ring(pts, false); }
  else if (kind === 'eventail'){ const op = Math.min(2 * Math.PI, ang), full = op > 6.2, r0 = Math.max(0, +q.r0 || 0); for (let i = 0; i < n; i++){ const a = full ? Math.PI / 2 + i * 2 * Math.PI / n : Math.PI / 2 + (n > 1 ? (i / (n - 1) - .5) * op : 0); seg(P(r0 * Math.cos(a), r0 * Math.sin(a)), P((r0 + c) * Math.cos(a), (r0 + c) * Math.sin(a))); } }
  else if (kind === 'grille'){ const cols = Math.max(1, Math.round(+q.cols || 3)), rows = Math.max(1, Math.round(+q.rows || 2)), W = cols * c, H = rows * c; for (let j = 0; j <= rows; j++) for (let i = 0; i < cols; i++) seg(P(-W / 2 + i * c, -H / 2 + j * c), P(-W / 2 + (i + 1) * c, -H / 2 + j * c)); for (let i = 0; i <= cols; i++) for (let j = 0; j < rows; j++) seg(P(-W / 2 + i * c, -H / 2 + j * c), P(-W / 2 + i * c, -H / 2 + (j + 1) * c)); }
  else if (kind === 'spirale'){ let x = 0, y = 0, d = 0; const pts = [P(0, 0)], D = [[1, 0], [0, 1], [-1, 0], [0, -1]]; for (let i = 0; i < n; i++){ const L = c * (Math.floor(i / 2) + 1); x += D[d][0] * L; y += D[d][1] * L; pts.push(P(x, y)); d = (d + 1) % 4; } const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cy = pts.reduce((s, p) => s + p[1], 0) / pts.length; ring(pts.map(p => P(p[0] - cx, p[1] - cy)), false); }
  else if (kind === 'paralleles'){ const gap = Math.max(.05, +q.gap || .5), vert = !!q.vert; for (let i = 0; i < n; i++){ const o = (i - (n - 1) / 2) * gap; vert ? seg(P(o, -c / 2), P(o, c / 2)) : seg(P(-c / 2, o), P(c / 2, o)); } }
  else if (kind === 'prisme' || kind === 'tunnel'){ const m = Math.max(3, kind === 'tunnel' ? 4 : n), R = c / (2 * Math.sin(Math.PI / m)), k = kind === 'tunnel' ? Math.max(2, n) : 2, dep = kind === 'tunnel' ? Math.max(.25, +q.gap || 1) : Math.max(.25, +q.h || c), rings = [];
    for (let j = 0; j < k; j++){ const z = (j - (k - 1) / 2) * dep; rings.push(Array.from({ length: m }, (_, i) => { const a = Math.PI / 2 + i * 2 * Math.PI / m + (m % 2 ? 0 : Math.PI / m); return P(R * Math.cos(a), R * Math.sin(a) + R * Math.cos(Math.PI / m), z); })); ring(rings[j]); }
    if (kind === 'prisme') for (let i = 0; i < m; i++) seg(rings[0][i], rings[1][i]); }
  else { const f = (1 + Math.sqrt(5)) / 2; let V;
    if (kind === 'tetra'){ const r = 1 / Math.sqrt(3), hh = Math.sqrt(2 / 3); V = [[r, 0, 0], [-r / 2, 0, .5], [-r / 2, 0, -.5], [0, hh, 0]]; }
    else if (kind === 'cube') V = [-1, 1].flatMap(x => [-1, 1].flatMap(y => [-1, 1].map(z => [x, y, z])));
    else if (kind === 'octa') V = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
    else if (kind === 'icosa') V = [-1, 1].flatMap(a => [-f, f].flatMap(b => [[0, a, b], [a, b, 0], [b, 0, a]]));
    else if (kind === 'dodeca') V = [...[-1, 1].flatMap(x => [-1, 1].flatMap(y => [-1, 1].map(z => [x, y, z]))), ...[-1 / f, 1 / f].flatMap(a => [-f, f].flatMap(b => [[0, a, b], [a, b, 0], [b, 0, a]]))];
    else if (kind === 'pyramide') V = [[-.5, 0, -.5], [.5, 0, -.5], [.5, 0, .5], [-.5, 0, .5], [0, Math.SQRT1_2, 0]];
    else return [];
    let dm = 1e9; for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) dm = Math.min(dm, dist(V[i], V[j]));
    const k = c / dm, y0 = Math.min(...V.map(v => v[1])), W = V.map(v => P(v[0] * k, (v[1] - y0) * k, v[2] * k)); for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) if (dist(V[i], V[j]) < dm * 1.01) seg(W[i], W[j]); }
  return S;
}

// ---- câblage : des barres (a = entrée, b = sortie) aux circuits. Un circuit = une sortie de contrôleur = un univers DMX = 8 m de barres au plus.
// mode 'auto' : l'outil suit les barres de proche en proche et choisit lui-même le sens de chaque barre ; les chaînes « man » (listes d'identifiants, dans l'ordre de branchement) passent d'abord et gardent le sens dessiné.
const cableFor = gap => { const need = gap * 1.1 + .1; for (const c of GC_SPEC.cables) if (c >= need) return [c]; const out = []; let r = need; while (r > 0 && out.length < 6){ const c = [...GC_SPEC.cables].reverse().find(x => x <= r) || GC_SPEC.cables[0]; out.push(c); r -= c; } return out; };
export function gcWire(bars, W = {}){
  const tol = .08, jump = W.jump ?? 2, maxL = GC_SPEC.maxCircuit, by = new Map(bars.map(b => [b.id, b])), used = new Set(), runs = [], len = b => b.len || dist(a3(b.a), a3(b.b)), a3 = p => p;
  const item = (b, flip) => ({ id: b.id, b, flip: !!flip, in: flip ? b.b : b.a, out: flip ? b.a : b.b, len: len(b), ch: Math.round(len(b) * GC_SPEC.px[b.kind]) * GC_SPEC.ch[b.kind], w: GC_SPEC.w[b.kind] * len(b) });
  for (const ch of W.man || []){ const r = []; for (const id of ch){ const b = by.get(id); if (b && !used.has(id)){ used.add(id); r.push(item(b, false)); } } if (r.length) runs.push({ items: r, man: true }); }
  const free = () => bars.filter(b => !used.has(b.id)), near = (p, list) => { const out = []; for (const b of list){ const da = dist(p, b.a), db = dist(p, b.b); if (da <= tol) out.push([b, false, da]); else if (db <= tol) out.push([b, true, db]); } return out; };
  const dirOf = it => { const d = sub(it.out, it.in), L = Math.hypot(...d) || 1; return d.map(v => v / L); };
  while (free().length){ const F = free();
    // départ : un bout libre (personne d'autre à cet endroit), le plus bas puis le plus à jardin ; sinon (boucle fermée) la première barre
    let st = null; for (const b of F) for (const flip of [false, true]){ const p = flip ? b.b : b.a; if (bars.some(o => o !== b && (dist(p, o.a) <= tol || dist(p, o.b) <= tol))) continue; if (!st || p[1] < st[2][1] - .01 || (Math.abs(p[1] - st[2][1]) <= .01 && p[0] < st[2][0])) st = [b, flip, p]; }
    if (!st) st = [F[0], false, F[0].a]; let cur = item(st[0], W.keep ? false : st[1]); if (W.keep && st[1] && !bars.some(o => o !== st[0] && dist(st[0].a, o.b) <= tol)) cur = item(st[0], false);
    const r = [cur]; used.add(cur.id);
    for (;;){ let c = near(cur.out, free()); if (W.keep) c = c.filter(x => !x[1]); if (!c.length) break; const d0 = dirOf(cur); c.sort((x, y) => { const ix = item(x[0], x[1]), iy = item(y[0], y[1]), dx = dirOf(ix), dy = dirOf(iy); return (dy[0] * d0[0] + dy[1] * d0[1] + dy[2] * d0[2]) - (dx[0] * d0[0] + dx[1] * d0[1] + dx[2] * d0[2]); }); cur = item(c[0][0], c[0][1]); used.add(cur.id); r.push(cur); }
    runs.push({ items: r }); }
  // des suites aux circuits : une suite trop longue est coupée à 8 m ; les suites courtes voisines (moins de « jump » mètres de câble) se regroupent sur le même circuit
  const pieces = []; for (const r of runs){ let cur = [], L = 0; for (const it of r.items){ if (cur.length && L + it.len > maxL + 1e-6 && !r.man){ pieces.push({ items: cur, L }); cur = []; L = 0; } cur.push(it); L += it.len; } if (cur.length) pieces.push({ items: cur, L, man: r.man }); }
  const circuits = [], left = pieces.slice();
  while (left.length){ const c = left.shift(), items = c.items.slice(); let L = c.L;
    if (!c.man && W.merge !== false) for (;;){ const end = items[items.length - 1].out; let bi = -1, bd = jump; left.forEach((p, i) => { if (p.man || L + p.L > maxL + 1e-6) return; const d = dist(end, p.items[0].in); if (d < bd){ bd = d; bi = i; } }); if (bi < 0) break; const p = left.splice(bi, 1)[0]; items.push(...p.items); L += p.L; }
    circuits.push({ items, len: R3(L), man: !!c.man }); }
  const alerts = [], cab = {}, addCab = l => { cab[l] = (cab[l] || 0) + 1; }; let direct = 0, t2 = 0;
  circuits.forEach((c, i) => { let ch = 0, w = 0, acc = 0; c.n = i + 1; c.uni = (W.uni0 ?? 1) + i; c.t2 = -1; c.links = [];
    c.items.forEach((it, k) => { it.addr = ch + 1; ch += it.ch; w += it.w; if (k){ const gap = dist(c.items[k - 1].out, it.in); if (gap <= tol) direct++; else { const cs = cableFor(gap); cs.forEach(addCab); c.links.push({ k, gap: R3(gap), cables: cs }); if (gap > GC_SPEC.maxLead) alerts.push(`Circuit ${c.n} : ${gap.toFixed(1).replace('.', ',')} m entre deux barres — c'est plus que la plus longue rallonge (5 m).`); } }
      if (c.t2 < 0 && c.len > GC_SPEC.halfLine + 1e-6 && acc + it.len >= c.len / 2 - 1e-6) c.t2 = k + 1 < c.items.length ? k + 1 : k; acc += it.len; });
    c.ch = ch; c.w = Math.round(w * 10) / 10; if (c.t2 >= 0) t2++;
    if (c.len > maxL + 1e-6) alerts.push(`Circuit ${c.n} : ${c.len.toFixed(2).replace('.', ',')} m de barres — le fabricant limite un circuit à ${maxL} m.`);
    if (ch > 512) alerts.push(`Circuit ${c.n} : ${ch} canaux — un univers DMX n'en porte que 512.`);
    if (W.from){ c.lead = R3(dist(W.from, c.items[0].in)); if (c.lead > GC_SPEC.maxLead) alerts.push(`Circuit ${c.n} : ${c.lead.toFixed(1).replace('.', ',')} m de câble entre l'alimentation et la première barre — ${GC_SPEC.maxLead} m au plus. Rapproche l'alimentation.`); else cableFor(c.lead).forEach(addCab); } });
  const ctl = GC_SPEC.ctl[W.ctl] || GC_SPEC.ctl.an8, nCtl = Math.ceil(circuits.length / ctl.o), psu = GC_SPEC.psu[W.psu] || GC_SPEC.psu.p1, groups = [];
  for (let i = 0; i < circuits.length; i += psu.c){ const g = circuits.slice(i, i + psu.c), m = g.reduce((s, c) => s + c.len, 0), w = g.reduce((s, c) => s + c.w, 0); groups.push({ n: groups.length + 1, circuits: g.map(c => c.n), m: R3(m), w: Math.round(w), pct: Math.round(w / psu.w * 100) }); if (m > psu.m + 1e-6) alerts.push(`Alimentation ${groups.length} : ${m.toFixed(1).replace('.', ',')} m de barres pour ${psu.m} m admis.`); }
  circuits.forEach((c, i) => { c.ctl = Math.floor(i / ctl.o) + 1; c.out = i % ctl.o + 1; c.psu = Math.floor(i / psu.c) + 1; });
  return { circuits, alerts, cables: cab, direct, t2, ctl, nCtl, psu, groups, ch: circuits.reduce((s, c) => s + c.ch, 0), w: Math.round(circuits.reduce((s, c) => s + c.w, 0)) };
}

// ---- liste de matériel
export function gcBom(bars, W){
  const rows = [], cnt = {}, add = (a, b, c = '') => { if (b) rows.push([a, b, c]); }, LN = { 1: '1 m', .5: '50 cm', .25: '25 cm' }, KN = { rgb: 'RVB', white: 'blanc pur' }; let kg = 0, m = 0, solid = 0;
  for (const b of bars){ const L = b.len, k = L + '|' + b.kind; cnt[k] = (cnt[k] || 0) + 1; kg += GC_SPEC.kg[L] || .4 * L; m += L; if (b.solid) solid++; }
  for (const L of [1, .5, .25]) for (const k of ['rgb', 'white']) add(`Barre sfx-01 ${LN[L]} ${KN[k]}`, cnt[L + '|' + k], `${Math.round(L * GC_SPEC.px[k])} points, ${Math.round(L * GC_SPEC.px[k]) * GC_SPEC.ch[k]} canaux`);
  const n = bars.length, nb = k => bars.filter(b => b.diff === k).length;
  add('Diffuseur blanc', nb('blanc'), 'livré avec chaque barre'); add('Capot transparent', nb('transp'), 'livré avec chaque barre'); add('Pièce de montage (vis M4)', n * 2, 'deux par barre');
  add('Connecteur à imprimer (solides)', solid * 2, 'deux par arête, modèle selon le solide');
  for (const c of GC_SPEC.cables) add(`Rallonge ${c} m`, W.cables[c], 'entre barres éloignées' + (W.circuits.some(q => q.lead) ? ' et depuis l\'alimentation' : ''));
  add('Câble en T courant + signal (T1)', W.circuits.length, 'un par circuit, au départ'); add('Câble en T courant (T2)', W.t2, 'réinjection au milieu des circuits de plus de 4 m');
  add('Bouchon de fin de ligne', W.circuits.length, 'un par circuit'); add(W.psu.n, W.groups.length, `${W.w} W au maximum en tout`); add(W.ctl.n, W.nCtl, `${W.circuits.length} sortie${W.circuits.length > 1 ? 's' : ''} utilisée${W.circuits.length > 1 ? 's' : ''}`);
  const k1 = Math.ceil((cnt['1|rgb'] || 0) / GC_SPEC.kit[1]), k5 = Math.ceil((cnt['0.5|rgb'] || 0) / GC_SPEC.kit[.5]);
  return { rows, kg: Math.round(kg * 10) / 10, m: R3(m), n, kits: [k1 ? `${k1} kit${k1 > 1 ? 's' : ''} 1 m (8 barres)` : '', k5 ? `${k5} kit${k5 > 1 ? 's' : ''} 50 cm (16 barres)` : ''].filter(Boolean).join(' + ') };
}
