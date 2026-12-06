// Pools du pupitre, à la manière de grandMA3 : familles de paramètres, groupes numérotés, presets par famille, références des mémoires vers les presets. 4.101, 6.12.2026.
// Demande de Benjamin (5.12.2026) : « une refonte du pupitre, plus de possibilités, plus proche de gm3 ».
// Rien n'est perdu des anciens projets : les palettes restent dans S.pal (couleurs = pool 4, positions = pool 2, faisceaux/zoom = pool 6 « Focus », où grandMA3 range le zoom),
// le groupe principal d'un appareil reste o.grp. Ce qui est nouveau va dans S.dsk, créé seulement quand on y enregistre quelque chose (un projet qu'on ouvre sans y toucher ne change pas).
export function initPools(A, ST){
  const S = ST.S, T = A.THREE, isLum = o => ST.typeOf(o).cat === 'lum', lums = () => S.objs.filter(o => isLum(o) && !o.hidden).sort((a, b) => a.n - b.n);
  // ---------------------------------------------------------------- familles (les « feature groups » de grandMA3, mêmes numéros) et paramètres
  /* 4.102 : l'effet d'un paramètre (phdim, phpan…) fait partie de sa famille, comme un phaser de la console est rangé dans le preset de son attribut */
  const FAM = [{ n: 1, k: 'dim', name: 'Dimmer', a: ['dim', 'phdim'] }, { n: 2, k: 'pos', name: 'Position', a: ['pan', 'tilt', 'phpan', 'phtilt'] }, { n: 3, k: 'gobo', name: 'Gobo', a: ['gobo', 'gobor', 'gobos'] }, { n: 4, k: 'color', name: 'Color', a: ['color', 'cw', 'cto', 'phcol'] },
    { n: 5, k: 'beam', name: 'Beam', a: ['iris', 'prism', 'prismr', 'prisms', 'phiris'] }, { n: 6, k: 'focus', name: 'Focus', a: ['zoom', 'focus', 'phzoom'] }, { n: 8, k: 'shap', name: 'Shapers', a: ['b1', 'b1r', 'b2', 'b2r', 'b3', 'b3r', 'b4', 'b4r'] },
    { n: 21, k: 'all', name: 'All', a: null }];
  const FALIAS = { dimmer: 1, dim: 1, intensité: 1, intensite: 1, position: 2, pos: 2, gobo: 3, gobos: 3, color: 4, colour: 4, couleur: 4, couleurs: 4, beam: 5, faisceau: 5, focus: 6, zoom: 6, shapers: 8, shaper: 8, couteaux: 8, all: 21, tout: 21 };
  const famOf = x => { const s = String(x).toLowerCase(); return FAM.find(f => String(f.n) === s || f.k === s) || FAM.find(f => f.n === FALIAS[s]) || null; };
  const famAttrs = f => f.a || ST.LKEYS, famOfAttr = a => FAM.find(f => f.a && f.a.includes(a)) || null;
  const pc = v => Math.round(v * 100) + ' %', dg = v => (Math.round(v * 10) / 10) + '°', x2 = v => (Math.round(v * 100) / 100).toString().replace('.', ',');
  // l : libellé ; ma : nom de l'attribut dans grandMA3 (fiches GDTF) ; min/max/step : plage de l'encodeur ; show : affichage ; need : capacité demandée à l'appareil (fxCaps) ; list : liste de choix
  const ATTR = { dim: { l: 'Dim', ma: 'Dimmer', min: 0, max: 1, step: .01, show: pc, k100: true }, pan: { l: 'Pan', ma: 'Pan', min: -270, max: 270, step: 1, show: dg, mover: true }, tilt: { l: 'Tilt', ma: 'Tilt', min: -135, max: 180, step: 1, show: dg, mover: true },
    zoom: { l: 'Zoom', ma: 'Zoom', min: 2, max: 60, step: .5, show: dg, zoom: true }, focus: { l: 'Netteté', ma: 'Focus1', min: 0, max: 1, step: .01, show: pc, k100: true, need: ['gobo', 'blades'] },
    iris: { l: 'Iris', ma: 'Iris', min: .15, max: 1, step: .01, show: pc, k100: true, need: ['iris'] }, gobo: { l: 'Gobo', ma: 'Gobo1', list: 'gobos', need: ['gobo'] }, gobor: { l: 'Orient. gobo', ma: 'Gobo1Pos', min: 0, max: 360, step: 1, show: dg, need: ['gobo'] },
    gobos: { l: 'Rotation gobo', ma: 'Gobo1PosRotate', min: -2, max: 2, step: .05, show: x2, need: ['gobo'] }, color: { l: 'Couleur', ma: 'ColorRGB' }, cw: { l: 'Roue', ma: 'Color1', list: 'wheel', need: ['wheel'] },
    cto: { l: 'CTO', ma: 'CTO', min: 0, max: 1, step: .01, show: pc, k100: true, need: ['cto'] }, prism: { l: 'Prisme', ma: 'Prism1', list: 'prisms', need: ['prism'] }, prismr: { l: 'Orient. prisme', ma: 'Prism1Pos', min: 0, max: 360, step: 1, show: dg, need: ['prism'] },
    prisms: { l: 'Rotation prisme', ma: 'Prism1PosRotate', min: -2, max: 2, step: .05, show: x2, need: ['prism'] },
    fx: { l: 'Effet 1' }, fx2: { l: 'Effet 2' }, fx3: { l: 'Effet 3' }, speed: { l: 'Vitesse 1', min: 0, max: 2, step: .05, show: x2 }, speed2: { l: 'Vitesse 2', min: 0, max: 2, step: .05, show: x2 }, speed3: { l: 'Vitesse 3', min: 0, max: 2, step: .05, show: x2 }, amp: { l: 'Ampleur', min: 0, max: 2, step: .05, show: x2 } };
  ['haut', 'droit', 'bas', 'gauche'].forEach((nm, i) => { ATTR['b' + (i + 1)] = { l: 'Couteau ' + nm, ma: 'Blade' + (i + 1) + 'A', min: 0, max: 1, step: .01, show: pc, k100: true, need: ['blades'] }; ATTR['b' + (i + 1) + 'r'] = { l: 'Angle ' + nm, ma: 'Blade' + (i + 1) + 'Rot', min: -45, max: 45, step: .5, show: dg, need: ['blades'] }; });
  // ce qu'un appareil sait faire d'un paramètre, et sa plage (le zoom dépend du modèle)
  const can = (o, a) => { const t = ST.typeOf(o), m = ATTR[a]; if (!m) return true; if (m.mover) return !!t.mover; if (m.zoom) return !!(t.zoom && t.zoom[1] > t.zoom[0]); if (m.need){ const c = ST.fxCaps ? ST.fxCaps(t) : {}; return m.need.some(k => c[k]); } return true; };
  const range = (o, a) => { const m = ATTR[a] || {}; if (m.zoom && o){ const z = ST.typeOf(o).zoom; return [z[0], z[1], m.step]; } return [m.min ?? 0, m.max ?? 1, m.step ?? .01]; };
  const clampA = (o, a, v) => { if (typeof v !== 'number' || !ATTR[a] || ATTR[a].list) return v; const r = range(o, a); return Math.max(r[0], Math.min(r[1], v)); };
  const same = (a, b) => typeof a === 'number' && typeof b === 'number' ? Math.abs(a - b) < 1e-6 : a === b;

  // ---------------------------------------------------------------- S.dsk
  const EMPTY = Object.freeze({ groups: Object.freeze([]), gnum: Object.freeze({}), pre: Object.freeze({}), pid: 0 });
  const dsk = () => (S.dsk && typeof S.dsk === 'object' ? S.dsk : EMPTY), own = () => { if (!S.dsk || typeof S.dsk !== 'object') S.dsk = { v: 1 }; const D = S.dsk; D.groups = Array.isArray(D.groups) ? D.groups : []; D.gnum = D.gnum && typeof D.gnum === 'object' ? D.gnum : {}; D.pre = D.pre && typeof D.pre === 'object' ? D.pre : {}; D.pid = +D.pid || 0; return D; };

  // ---------------------------------------------------------------- groupes
  // Deux sortes, dans le même pool : le groupe principal d'un appareil (o.grp, un seul par appareil : il sert aussi à la musique et aux anciens effets) et les groupes libres
  // (liste d'appareils dans l'ordre où ils ont été sélectionnés, un appareil peut être dans plusieurs). Chacun a un numéro, comme dans grandMA3.
  function groups(){ const L = lums(), D = dsk(), by = new Map(); for (const o of L) if (o.grp) (by.get(o.grp) || by.set(o.grp, []).get(o.grp)).push(o);
    const free = (D.groups || []).filter(g => g && g.n > 0 && Array.isArray(g.ids)), used = new Set(free.map(g => g.n)), out = free.map(g => ({ n: g.n, name: g.name || 'Groupe ' + g.n, ids: g.ids.filter(id => { const o = ST.byId(id); return o && isLum(o); }), free: true }));
    const names = [...by.keys()], known = names.filter(nm => D.gnum && D.gnum[nm] > 0 && !used.has(D.gnum[nm]) && names.filter(q => D.gnum[q] === D.gnum[nm])[0] === nm);
    for (const nm of known){ used.add(D.gnum[nm]); out.push({ n: D.gnum[nm], name: nm, ids: by.get(nm).map(o => o.id), auto: true }); }
    let k = 1; for (const nm of names){ if (known.includes(nm)) continue; while (used.has(k)) k++; used.add(k); out.push({ n: k, name: nm, ids: by.get(nm).map(o => o.id), auto: true }); }
    return out.sort((a, b) => a.n - b.n); }
  const groupBy = ref => { const G = groups(), s = String(ref).trim().toLowerCase(); return (/^\d+$/.test(s) ? G.find(g => g.n === +s) : null) || G.find(g => g.name.toLowerCase() === s) || (/^\d+$/.test(s) ? null : G.find(g => g.name.toLowerCase().startsWith(s))) || null; };
  const freeze = D => { for (const g of groups()) if (g.auto) D.gnum[g.name] = g.n; };          // les numéros des groupes principaux ne bougent plus
  function storeGroup(n, name, objs){ if (!objs.length) return { err: 'Sélectionne des projecteurs à mettre dans le groupe.' }; const G = groups(); n = Math.max(0, Math.round(+n) || 0); const ex = n ? G.find(g => g.n === n) : null; name = String(name || '').trim().slice(0, 24);
    ST.pushUndo(0, 'Enregistrer un groupe'); const D = own(); freeze(D);
    if (ex && ex.auto){ const nm = name || ex.name; for (const o of lums()) if (o.grp === ex.name && !objs.includes(o)) delete o.grp; for (const o of objs) o.grp = nm; if (nm !== ex.name) delete D.gnum[ex.name]; D.gnum[nm] = ex.n; name = nm; }
    else if (ex){ const g = D.groups.find(q => q.n === n); g.ids = objs.map(o => o.id); if (name) g.name = name; name = g.name; }
    else { if (!n){ const used = new Set(G.map(g => g.n)); n = 1; while (used.has(n)) n++; } name = name || 'Groupe ' + n; D.groups.push({ n, name, ids: objs.map(o => o.id) }); }
    ST.touch(); return { n, name, count: objs.length }; }
  function delGroup(n){ const g = groups().find(q => q.n === +n); if (!g) return false; ST.pushUndo(0, 'Supprimer un groupe'); const D = own(); freeze(D); if (g.auto){ for (const o of lums()) if (o.grp === g.name) delete o.grp; delete D.gnum[g.name]; } else D.groups = D.groups.filter(q => q.n !== g.n); ST.touch(); return g; }
  function labelGroup(n, name){ const g = groups().find(q => q.n === +n); name = String(name || '').trim().slice(0, 24); if (!g || !name) return false; ST.pushUndo(0, 'Renommer un groupe'); const D = own(); freeze(D);
    if (g.auto){ for (const o of lums()) if (o.grp === g.name) o.grp = name; delete D.gnum[g.name]; D.gnum[name] = g.n; } else D.groups.find(q => q.n === g.n).name = name; ST.touch(); return true; }

  // ---------------------------------------------------------------- presets
  const COLS = [['Blanc chaud', '#ffe9cf'], ['Blanc froid', '#dfe8ff'], ['Rouge', '#ff1e1e'], ['Ambre', '#ff9a1f'], ['Jaune', '#ffe14a'], ['Vert', '#3cff6a'], ['Menthe', '#2affd0'], ['Cyan', '#19d3ff'], ['Bleu', '#2a4dff'], ['Indigo', '#5b14f0'], ['Violet', '#b04bff'], ['Magenta', '#ff2bd6']];
  const POS = [['Plateau centre', { aim: [0, 1, -3] }], ['Avant-scène', { aim: [0, 1.2, -1] }], ['Lointain', { aim: [0, 1, -7] }], ['Croisés', { cross: -3 }], ['Éventail', { fan: 5, tilt: 40 }], ['Public', { aimX: 9 }], ['Plafond', { fan: 3, tilt: 150 }], ['Douche', { fan: 0, tilt: 0 }]];
  const BEAM = [['Serré', 0], ['Moyen', .45], ['Large', 1]];
  const pal = () => (S.pal && S.pal.color ? S.pal : (S.pal = { color: COLS.map(([name, color]) => ({ name, color })), pos: POS.map(([name, p]) => ({ name, ...p })), beam: BEAM.map(([name, k]) => ({ name, k })) }));
  const LEG = { 2: 'pos', 4: 'color', 6: 'beam' }, LEGK = { pos: 2, color: 4, beam: 6 };
  const pool = n => (LEG[n] ? pal()[LEG[n]] : (dsk().pre && dsk().pre[n]) || []), poolW = n => { if (LEG[n]) return pal()[LEG[n]]; const D = own(); return D.pre[n] || (D.pre[n] = []); };
  const pidOf = p => p.pid || (p.pid = ++own().pid);
  const aimPT = (o, t) => { const p = ST.posOf(o); p.y -= 0.3; const d = new T.Vector3(t[0] - p.x, t[1] - p.y, t[2] - p.z).normalize(); return [Math.round(Math.atan2(d.x, d.z) * 57.2958), Math.round(Math.acos(Math.max(-1, Math.min(1, -d.y))) * 57.2958)]; };
  // les valeurs qu'un preset donne à UN appareil (rien s'il ne le concerne pas)
  function valsFor(pn, p, o){ const t = ST.typeOf(o); let v = null;
    if (p.vals || p.u){ const q = (p.vals && p.vals[o.id]) || p.u; if (!q) return null; v = {}; for (const a in q) if (can(o, a)) v[a] = clampA(o, a, q[a]); return Object.keys(v).length ? v : null; }
    if (pn === 4 && p.color) return { color: p.color };
    if (pn === 6 && p.k !== undefined){ const z = t.zoom; return z && z[1] > z[0] ? { zoom: Math.round((z[0] + (z[1] - z[0]) * (p.k ?? .5)) * 10) / 10 } : null; }
    if (pn === 2){ if (!t.mover && !p.map) return null; let pt = null; if (p.map && p.map[o.id]) pt = p.map[o.id]; else if (p.map){ const q = Object.values(p.map); if (!q.length) return null; pt = [Math.round(q.reduce((a, r) => a + r[0], 0) / q.length), Math.round(q.reduce((a, r) => a + r[1], 0) / q.length)]; }
      else if (p.aim) pt = aimPT(o, p.aim); else if (p.aimX !== undefined) pt = aimPT(o, [o.pos[0] * .8, 1.2, p.aimX]); else if (p.cross !== undefined) pt = aimPT(o, [-o.pos[0] * .7, 1, p.cross]); else pt = [Math.round(o.pos[0] * (p.fan || 0)), p.tilt ?? 30];
      return { pan: pt[0], tilt: pt[1] }; }
    return null; }
  // Références : une valeur posée par un preset garde le souvenir du preset. À l'enregistrement d'une mémoire, si la valeur n'a pas été retouchée, la mémoire note « preset 4.3 » :
  // modifier ensuite le preset met à jour toutes les mémoires qui s'en servent (comme sur la console).
  const REF = new Map();
  const refOf = (o, a) => { const r = REF.get(o.id), q = r && r[a]; return q && same(o[a], q.v) ? q : null; };
  const presetByRef = s => { const m = /^(\d+):(\d+)$/.exec(String(s || '')); if (!m) return null; const P = pool(+m[1]), i = P.findIndex(p => p && p.pid === +m[2]); return i < 0 ? null : { pn: +m[1], i, p: P[i] }; };
  function applyPreset(pn, i, objs){ const p = pool(pn)[i]; if (!p) return { err: 'Preset introuvable.' }; if (!objs.length) return { err: 'Sélectionne d\'abord des projecteurs (groupe, numéros ou clic dans la vue).' };
    ST.pushUndo(0, 'Preset ' + p.name); let n = 0; const pid = pidOf(p);
    for (const o of objs){ const v = valsFor(pn, p, o); if (!v) continue; n++; const r = REF.get(o.id) || REF.set(o.id, {}).get(o.id);
      for (const a in v){ o[a] = v[a]; r[a] = { pn, pid, v: v[a] }; }
      if (v.color !== undefined && o.fx === 'arc') o.fx = 'fixe'; if (v.pan !== undefined && /^(balayage|cercle|huit)$/.test(o.fx || '')) o.fx = 'fixe'; }
    ST.touch(); return { n, name: p.name, total: objs.length }; }
  // Enregistrer : les valeurs du programmeur de la famille, pour la sélection (sinon pour tout ce que le programmeur tient). Si le programmeur ne tient rien de cette famille : l'état actuel de la sélection.
  function storePreset(pn, i, objs, opt = {}){ const F = famOf(pn); if (!F) return { err: 'Pool de presets inconnu. Pools : ' + FAM.map(f => f.n + ' ' + f.name).join(', ') + '.' }; pn = F.n; const P0 = (window.ENG ? ENG.prog() : {}), keys = famAttrs(F);
    if (!objs.length) objs = lums().filter(o => P0[o.id] && keys.some(a => a in P0[o.id])); if (!objs.length) return { err: 'Rien à enregistrer : sélectionne des projecteurs, ou règle d\'abord une valeur.' };
    const inProg = objs.some(o => P0[o.id] && keys.some(a => a in P0[o.id])), vals = {};
    for (const o of objs){ const v = {}; for (const a of keys){ if (o[a] === undefined || !can(o, a)) continue; if (inProg ? (P0[o.id] && a in P0[o.id]) : !!F.a && !(/^ph/.test(a) && !o[a])) v[a] = o[a]; } if (Object.keys(v).length) vals[o.id] = v; }
    const ids = Object.keys(vals); if (!ids.length) return { err: F.a ? 'Ces projecteurs n\'ont aucun paramètre de la famille ' + F.name + '.' : 'Programmeur vide : un preset « All » enregistre ce que le programmeur contient.' };
    /* i : la case demandée (elle peut être vide, ou plus loin que la dernière : les cases entre deux restent vides, comme dans un pool de la console) ; sans i : la première case libre */
    ST.pushUndo(0, 'Enregistrer un preset'); const P = poolW(pn); if (i === undefined || i === null || i < 0){ i = P.findIndex(q => !q); if (i < 0) i = P.length; } i = Math.min(Math.round(i), 998); const old = P[i] || null; while (P.length < i) P.push(null); const sig = v => JSON.stringify(Object.keys(v).sort().map(a => [a, v[a]])), uni = ids.every(id => sig(vals[id]) === sig(vals[ids[0]]));
    const name = String(opt.name || (old && old.name) || F.name + ' ' + (i + 1)).slice(0, 24), first = vals[ids[0]], only = k => uni && Object.keys(first).length === 1 && first[k] !== undefined; let p;
    if (opt.mode === 'merge' && old && (old.vals || old.u)){ p = old; p.name = name; if (uni && p.u && !p.vals) Object.assign(p.u, first); else { p.vals = p.vals || {}; for (const id of ids) p.vals[id] = Object.assign(p.vals[id] || {}, vals[id]); } }
    else if (pn === 4 && only('color')) p = { name, color: first.color };
    else if (pn === 2 && ids.every(id => Object.keys(vals[id]).every(q => q === 'pan' || q === 'tilt'))){ const map = Object.fromEntries(ids.filter(id => vals[id].pan !== undefined || vals[id].tilt !== undefined).map(id => { const o = ST.byId(id); return [id, [Math.round(vals[id].pan ?? o.pan), Math.round(vals[id].tilt ?? o.tilt)]]; })); p = { name, map: opt.mode === 'merge' && old && old.map ? Object.assign({}, old.map, map) : map }; }
    else if (pn === 6 && only('zoom') && ids.length === 1){ const o = ST.byId(ids[0]), z = ST.typeOf(o).zoom; p = { name, k: z[1] > z[0] ? (first.zoom - z[0]) / (z[1] - z[0]) : .5 }; }
    else p = uni ? { name, u: first } : { name, vals };
    if (old && old.pid) p.pid = old.pid; P[i] = p; const nref = old && old.pid ? propagate(pn, p) : 0;
    /* les appareils de la sélection suivent désormais ce preset */
    const pid = pidOf(p); for (const o of objs){ const v = valsFor(pn, p, o); if (!v) continue; const r = REF.get(o.id) || REF.set(o.id, {}).get(o.id); for (const a in v) if (same(o[a], v[a])) r[a] = { pn, pid, v: v[a] }; }
    ST.touch(); return { i, name, n: ids.length, uni, nref, fam: F }; }
  /* supprimer laisse la case vide : les numéros des autres presets ne bougent pas (une commande « Preset 4.7 », une mémoire ou la console en face s'y réfèrent) */
  function delPreset(pn, i){ const P = poolW(pn); if (!P[i]) return null; ST.pushUndo(0, 'Supprimer un preset'); const p = P[i]; P[i] = null; while (P.length && !P[P.length - 1]) P.pop(); ST.touch(); return p; }
  function labelPreset(pn, i, name){ const p = pool(pn)[i]; name = String(name || '').trim().slice(0, 24); if (!p || !name) return false; ST.pushUndo(0, 'Renommer un preset'); p.name = name; ST.touch(); return true; }
  const eachCue = fn => { const q = window.ENG ? ENG.seqs() : []; q.forEach((sq, si) => sq.cues.forEach((c, ci) => fn(c, si, ci))); };
  // le preset a changé : toutes les mémoires qui s'y réfèrent prennent ses nouvelles valeurs
  function propagate(pn, p){ if (!p.pid) return 0; const key = pn + ':' + p.pid; let n = 0; eachCue(c => { if (!c.r) return; for (const id in c.r){ const o = ST.byId(id); if (!o) continue; let v = null; for (const a in c.r[id]){ if (c.r[id][a] !== key) continue; v = v || valsFor(pn, p, o) || {}; if (v[a] !== undefined && c.s[id]){ c.s[id][a] = v[a]; n++; } } } }); if (n && window.ENG && ENG.refresh) ENG.refresh(); return n; }
  // après « Store » : la mémoire note, valeur par valeur, le preset d'où elle vient (ou l'oublie si la valeur a été retouchée)
  function stamp(cue, content){ if (!cue) return 0; let n = 0; for (const id in content){ const o = ST.byId(id); if (!o) continue; for (const a in content[id]){ const q = refOf(o, a); if (q){ ((cue.r || (cue.r = {}))[id] || (cue.r[id] = {}))[a] = q.pn + ':' + q.pid; n++; } else if (cue.r && cue.r[id]){ delete cue.r[id][a]; if (!Object.keys(cue.r[id]).length) delete cue.r[id]; } } } if (cue.r && !Object.keys(cue.r).length) delete cue.r; return n; }
  const usedBy = (pn, p) => { if (!p || !p.pid) return 0; const key = pn + ':' + p.pid; let n = 0; eachCue(c => { if (c.r && Object.values(c.r).some(q => Object.values(q).includes(key))) n++; }); return n; };
  // pastille d'un preset : sa couleur s'il en a une
  const swatch = (pn, p) => p.color || (p.u && p.u.color) || (p.vals && (Object.values(p.vals).find(v => v.color) || {}).color) || '';
  const scope = p => (p.vals ? Object.keys(p.vals).filter(id => ST.byId(id)).length : p.map ? Object.keys(p.map).filter(id => ST.byId(id)).length : 0);
  return { FAM, ATTR, LEG, LEGK, famOf, famAttrs, famOfAttr, can, range, clampA, same, lums, dsk, own, groups, groupBy, storeGroup, delGroup, labelGroup, pal, pool, poolW, valsFor, applyPreset, storePreset, delPreset, labelPreset, propagate, stamp, refOf, presetByRef, usedBy, swatch, scope, aimPT, REF };
}
