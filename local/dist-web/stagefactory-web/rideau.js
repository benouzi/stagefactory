// Rideaux, pendrillons, frises, cyclos (4.84) — points 9 à 11 validés par Benjamin le 2.12.2026.
//  9. un rideau accroché (perche, pont, cercle, accroche fixe) PEND : son haut est au point d'accroche (avant : il était dessiné au-dessus) ; il suit le pont ou le cercle ; son poids entre dans les charges ;
// 10. habiller un pont ou un cercle entier : lés à la laize du tissu, ampleur (plis), nombre de lés et métrage dans le matériel ;
// 11. rideau sur patience : ouverture réglable, gardée et rappelée par les mémoires de la conduite.
// Rien n'est inventé sur les tissus : laize et grammage viennent du catalogue du fabricant (TISSUS), ou sont saisis par l'utilisateur ; sans tissu choisi, pas de lés, pas de métrage, et le poids reste celui saisi.
export const TISSU_SOURCE = 'gerriets.com, boutique « Velours de scène » (Stage Velvets), fiches produits, relevé le 2.12.2026';
export const TISSUS = [
  { id: 'gerriets-ascona-400', maker: 'Gerriets', name: 'ASCONA 400', mat: '100 % coton', laizeMm: 1500, gsm: 400 },
  { id: 'gerriets-ascona-570', maker: 'Gerriets', name: 'ASCONA 570', mat: '100 % coton', laizeMm: 1500, gsm: 570 },
  { id: 'gerriets-clivia-450', maker: 'Gerriets', name: 'CLIVIA 450', mat: '100 % coton', laizeMm: 1500, gsm: 450 },
  { id: 'gerriets-clivia-600', maker: 'Gerriets', name: 'CLIVIA 600', mat: '100 % coton', laizeMm: 1500, gsm: 600 },
  { id: 'gerriets-alicante', maker: 'Gerriets', name: 'ALICANTE', mat: '100 % Trevira CS', laizeMm: 1400, gsm: 520 },
  { id: 'gerriets-barcelona-rtex', maker: 'Gerriets', name: 'BARCELONA R-TEX', mat: '100 % Trevira CS', laizeMm: 1400, gsm: 380 },
  { id: 'gerriets-toledo', maker: 'Gerriets', name: 'TOLEDO', mat: '100 % Trevira CS', laizeMm: 1600, gsm: 240 },
];
export const AMPLEURS = [[0, 'à plat (sans plis)'], [50, '50 % (plis légers)'], [100, '100 % (plis pleins)']];
/** Pur calcul : ce qu'un rideau demande en tissu. largeur et hauteur finies en mètres ; tissu = { laizeMm, gsm } ou null. */
export function rideauCalc(wM, hM, plPct, tissu){ const dev = wM * (1 + (plPct || 0) / 100); if (!tissu || !(tissu.laizeMm > 0)) return { dev, les: null, metrage: null, kg: null };
  const lz = tissu.laizeMm / 1000, les = Math.max(1, Math.ceil(dev / lz - 1e-6)), metrage = les * hM; return { dev, les, metrage, kg: tissu.gsm > 0 ? Math.round(les * lz * hM * tissu.gsm / 100) / 10 : null }; }
export function createRideau(A, ST){
  const THREE = A.THREE, D2R = Math.PI / 180, esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), f = (v, d = 1) => (+v).toFixed(d).replace('.', ','), cl = (v, a, b) => Math.max(a, Math.min(b, v)), $ = s => document.querySelector(s);
  const isD = o => !!o && ST.typeOf(o).kind === 'drape' && !ST.typeOf(o).skirt, PATS = [['', 'Aucune (rideau fixe)'], ['centre', 'Ouverture centrale (à la grecque)'], ['jardin', 'S\'ouvre vers jardin'], ['cour', 'S\'ouvre vers cour']];
  function cfg(o){ const d = o.dr && typeof o.dr === 'object' ? o.dr : {}, cat = TISSUS.find(t => t.id === d.tissu) || null, own = d.tissu === 'autre' && d.laizeMm > 0 ? { id: 'autre', maker: '', name: 'Tissu saisi', laizeMm: +d.laizeMm, gsm: +d.gsm > 0 ? +d.gsm : 0 } : null;
    return { tissu: cat || own, tid: cat ? cat.id : d.tissu === 'autre' ? 'autre' : '', laizeMm: +d.laizeMm || 0, gsm: +d.gsm || 0, pl: [0, 50, 100].includes(+d.pl) ? +d.pl : 0, pat: PATS.some(p => p[0] === d.pat) && !isArc(o) ? d.pat || '' : '', op: cl(+d.op || 0, 0, 1), stack: cl(+d.stack || 15, 5, 40) }; }
  const isArc = o => o.hang === 'cercle' || (o.arcR > 0 && Array.isArray(o.arc)), arcOf = o => { if (!isArc(o)) return null; const a = Array.isArray(o.arc) ? o.arc : [0, 360], a0 = +a[0] || 0, a1 = cl(+a[1] || 360, a0 + 5, a0 + 360), R = o.arcR > 0 ? +o.arcR : 2; return { a0, a1, R, len: R * (a1 - a0) * D2R }; };
  const sizeOf = o => { const s = o.size || ST.typeOf(o).size, a = arcOf(o); return [a ? a.len : s[0], s[1]]; };
  function info(o){ const [w, h] = sizeOf(o), c = cfg(o), k = rideauCalc(w, h, c.pl, c.tissu); return { c, w, h, arc: arcOf(o), ...k }; }
  const tName = t => t ? (t.maker ? t.maker + ' ' : '') + t.name : '';
  // ---- la 3D : une nappe le long d'une ligne ou d'un arc, avec ses plis ; accrochée, elle pend sous son point d'accroche
  function sheet(path, u0, u1, U0, U1, y0, y1, amp, lam, mat){ const fold = amp > 0, n = Math.max(1, Math.ceil(Math.abs(u1 - u0) / (fold ? lam / 8 : path.arc ? .12 : 1e9))), g = new THREE.PlaneGeometry(1, 1, n, 1), p = g.attributes.position;
    for (let i = 0; i <= n; i++){ const s = i / n, ur = u0 + s * (u1 - u0), un = U0 + s * (U1 - U0), [x, z, nx, nz] = path.at(un), d = fold ? amp * Math.sin(ur / lam * Math.PI * 2) : 0; p.setXYZ(i, x + nx * d, y1, z + nz * d); p.setXYZ(n + 1 + i, x + nx * d, y0, z + nz * d); }
    p.needsUpdate = true; g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; return m; }
  /* 4.88 — de quel côté du pont pend le rideau (Benjamin, 4.12.2026 : « les pendrillons sont censés bloquer la lumière »). Avant, il pendait dans l'axe du pont : un projecteur accroché
     au même pont avait sa lentille DANS le tissu, et rien ne l'arrêtait. Le rideau s'attache maintenant sur une membrure : o.dr.cote = 'a' (côté du +z local), 'b' (l'autre), 'axe', ou absent =
     automatique — côté extérieur quand le pont borde une structure d'au moins trois ponts, dans l'axe sinon. Le décalage n'est qu'un tracé : o.pos reste sur l'axe (accroche et charges inchangées). */
  const coteNom = (nx, ny) => Math.abs(nx) > Math.abs(ny) ? (nx > 0 ? 'cour' : 'jardin') : (ny > 0 ? 'lointain' : 'face');
  function side(o){ const none = { k: 0, off: 0, auto: false, pont: false }; if (!o || o.hang !== 'pont' || !window.PONTS || isArc(o)) return none; const s = PONTS.byId(o.sid); if (!s || s.kind !== 'truss') return none;
    const yw = (+o.yaw || 0) * D2R, n = [Math.sin(yw), -Math.cos(yw)], dx = s.b.x - s.a.x, dy = s.b.y - s.a.y, L = Math.hypot(dx, dy) || 1, par = Math.abs((dx * n[0] + dy * n[1]) / L) < .3, ct = (o.dr || {}).cote, auto = ct !== 'a' && ct !== 'b' && ct !== 'axe', names = [coteNom(n[0], n[1]), coteNom(-n[0], -n[1])];
    let k = ct === 'a' ? 1 : ct === 'b' ? -1 : 0, ext = false;
    if (auto && par){ const st = PONTS.structs().find(q => q.m.includes(s)); if (st && st.m.length >= 3){ let cx = 0, cy = 0; for (const m of st.m){ cx += (m.a.x + m.b.x) / 2; cy += (m.a.y + m.b.y) / 2; } cx /= st.m.length; cy /= st.m.length; const d = ((s.a.x + s.b.x) / 2 - cx) * n[0] + ((s.a.y + s.b.y) / 2 - cy) * n[1]; k = d > 300 ? 1 : d < -300 ? -1 : 0; ext = k !== 0; } }
    if (!par) k = 0; return { k, off: k * ((s.sectionMm || 290) / 2000 + .03), auto, ext, pont: true, names, par }; }
  const coteOpts = S0 => [['auto', 'Automatique : ' + (S0.auto && S0.k ? 'côté ' + S0.names[S0.k > 0 ? 0 : 1] + (S0.ext ? ' (extérieur de la structure)' : '') : 'dans l\'axe du pont')], ['axe', 'Dans l\'axe du pont'], ['a', 'Côté ' + S0.names[0]], ['b', 'Côté ' + S0.names[1]]];
  function build(r, o, mat, matBar){ const t = ST.typeOf(o), I = info(o), c = I.c, W = I.w, h = I.h, down = !!o.hang, y0 = down ? -h : 0, y1 = down ? 0 : h, a = I.arc, lam = .3, sd = side(o), amp = c.pl === 100 ? lam * .31 : c.pl === 50 ? lam * .19 : 0;
    const path = a ? { arc: true, at: u => { const an = (a.a0 * D2R) + u / a.R; return [Math.cos(an) * a.R, -Math.sin(an) * a.R, Math.cos(an), -Math.sin(an)]; } } : { at: u => [u - W / 2, sd.off, 0, 1] };
    const parts = []; if (!c.pat || c.op <= 0) parts.push([0, W, 0, W]); else { const keep = 1 - c.op * (1 - c.stack / 100); if (c.pat === 'centre') parts.push([0, W / 2, 0, W / 2 * keep], [W / 2, W, W - W / 2 * keep, W]); else if (c.pat === 'jardin') parts.push([0, W, 0, W * keep]); else parts.push([0, W, W - W * keep, W]); }
    for (const [u0, u1, U0, U1] of parts) r.head.add(sheet(path, u0, u1, U0, U1, y0, y1, amp || (c.pat && c.op > 0 ? .03 : 0), lam, mat));
    if (!a){ const bar = new THREE.Mesh(new THREE.BoxGeometry(W, c.pat ? .07 : .04, c.pat ? .06 : .04), matBar); bar.position.y = y1 + (c.pat ? .035 : .02); bar.position.z = sd.off; r.head.add(bar); }
    if (c.tissu && I.kg != null) o.w = I.kg;          /* le poids suit le tissu et les dimensions : c'est lui que lisent les charges du pont, de la perche ou du cercle */
    r.rid = { key: keyOf(o), mat, matBar, off: sd.off }; }
  const keyOf = o => JSON.stringify([o.size, o.dr || 0, o.hang || 0, o.arc || 0, o.arcR || 0]);
  // refaire sur place (ouverture qui bouge, cercle qui change) : l'objet garde sa racine, donc sa sélection et sa poignée
  function redo(o){ const r = ST.RT.get(o.id); if (!r || !r.rid) return; const ms = r.head.children.filter(m => m.isMesh), { mat, matBar } = r.rid;
    for (const m of ms){ r.head.remove(m); m.geometry.dispose(); } build(r, o, mat, matBar); ST.bake(r.head); for (const m of r.head.children) if (m.isMesh){ m.castShadow = m.receiveShadow = true; m.userData.oid = o.id; m.layers.enable(1); } if (window.PLAN && PLAN.P) PLAN.P.dirty = true; }
  function apply(o){ redo(o); if (ST.UI.sel.includes(o.id)) ST.select(ST.UI.sel); ST.touch(); }
  // ---- suivre le cercle ; jouer les ouvertures demandées par la conduite
  const anims = new Map();
  let sideT = 0;
  function update(dt){ sideT += dt; if (sideT > 1){ sideT = 0; for (const o of ST.S.objs){ if (o.hang !== 'pont' || !isD(o)) continue; const r = ST.RT.get(o.id); if (r && r.rid && Math.abs((r.rid.off || 0) - side(o).off) > 1e-4) redo(o); } }          /* le pont a rejoint ou quitté une structure, ou a changé de section */
    for (const o of ST.S.objs){ if (o.hang !== 'cercle') continue; const c = o.cid && ST.byId(o.cid), CE = ST.CERC;
      if (!c || !CE || !CE.isC(c)){ o.hang = 'fixe'; delete o.cid; continue; } const I = CE.info(c), y = Math.round((c.pos[1] - .03) * 1000) / 1000, moved = o.pos[0] !== c.pos[0] || o.pos[1] !== y || o.pos[2] !== c.pos[2], rch = o.arcR !== I.R;
      if (moved){ o.pos = [c.pos[0], y, c.pos[2]]; const r = ST.RT.get(o.id); if (r) r.dirty = true; } if (rch){ o.arcR = I.R; redo(o); } }
    for (const [id, a] of anims){ const o = ST.byId(id); if (!o || !isD(o)){ anims.delete(id); continue; } a.t += dt; const k = a.dur > 0 ? Math.min(1, a.t / a.dur) : 1, e = k * k * (3 - 2 * k); (o.dr = o.dr || {}).op = Math.round((a.from + (a.to - a.from) * e) * 1000) / 1000; redo(o); if (k >= 1) anims.delete(id); } }
  function setOp(o, v, dur = 0){ if (!isD(o)) return false; const to = cl(+v || 0, 0, 1); if (dur > 0){ anims.set(o.id, { from: cfg(o).op, to, t: 0, dur }); return true; } anims.delete(o.id); (o.dr = o.dr || {}).op = to; redo(o); return true; }
  const cueRec = cue => { const m = {}; for (const o of ST.S.objs) if (isD(o) && cfg(o).pat) m[o.id] = cfg(o).op; if (Object.keys(m).length) cue.rid = m; else delete cue.rid; };
  const cueGo = (cue, opt) => { if (!cue || !cue.rid) return; const dur = opt && opt.instant ? 0 : cue.fade ?? 1.5; for (const id in cue.rid){ const o = ST.byId(id); if (o && isD(o) && cfg(o).pat) setOp(o, cue.rid[id], dur); } };
  // ---- le plan : le trait du rideau (ou son arc) ; ouvert, les paquets en trait plein et le passage en pointillé
  function plan(c2, o, s, K){ const I = info(o), c = I.c, W = I.w * s; c2.lineWidth = 2.4 * K;
    if (I.arc){ const a = I.arc; c2.beginPath(); c2.arc(0, 0, a.R * s, a.a0 * D2R, a.a1 * D2R); c2.stroke(); return; }
    const yo = side(o).off * s, L = (x0, x1) => { c2.beginPath(); c2.moveTo(x0, yo); c2.lineTo(x1, yo); c2.stroke(); };
    if (!c.pat || c.op <= 0) return L(-W / 2, W / 2); const keep = 1 - c.op * (1 - c.stack / 100);
    c2.save(); c2.lineWidth = .8 * K; c2.setLineDash([4 * K, 3 * K]); L(-W / 2, W / 2); c2.restore(); if (c.pat === 'centre'){ L(-W / 2, -W / 2 + W / 2 * keep); L(W / 2 - W / 2 * keep, W / 2); } else if (c.pat === 'jardin') L(-W / 2, -W / 2 + W * keep); else L(W / 2 - W * keep, W / 2); }
  // ---- l'inspecteur
  const opt = (list, v) => list.map(([k, l]) => `<option value="${esc(k)}"${String(k) === String(v) ? ' selected' : ''}>${esc(l)}</option>`).join('');
  function inspHtml(o){ const I = info(o), c = I.c, d = o.dr || {};
    return `${I.arc ? `<label>De (°)</label><input type="number" class="inp" data-rdx="a0" step="5" value="${I.arc.a0}"><label>À (°)</label><input type="number" class="inp" data-rdx="a1" step="5" value="${I.arc.a1}">` : ''}
      <label>Tissu</label><select class="inp" data-rdx="tissu">${opt([['', '— non précisé —'], ...TISSUS.map(t => [t.id, `${tName(t)} · ${t.laizeMm / 10} cm · ${t.gsm} g/m²`]), ['autre', 'Autre : laize et grammage à saisir']], c.tid)}</select>
      ${c.tid === 'autre' ? `<label>Laize (cm)</label><input type="number" class="inp" data-rdx="laize" min="50" max="600" step="5" value="${d.laizeMm ? d.laizeMm / 10 : ''}" placeholder="d'après le fabricant"><label>Grammage (g/m²)</label><input type="number" class="inp" data-rdx="gsm" min="50" max="1500" step="10" value="${d.gsm || ''}" placeholder="inconnu">` : ''}
      <label>Ampleur</label><select class="inp" data-rdx="pl">${opt(AMPLEURS, c.pl)}</select>
      ${I.arc ? '' : `<label>Patience</label><select class="inp" data-rdx="pat">${opt(PATS, c.pat)}</select>`}
      ${(S0 => S0.pont && S0.par ? `<label title="Sur quelle membrure du pont le rideau est attaché. Un projecteur accroché au même pont est alors d'un côté du tissu, qui arrête sa lumière.">Côté du pont</label><select class="inp" data-rdx="cote">${opt(coteOpts(S0), S0.auto ? 'auto' : d.cote)}</select>` : '')(side(o))}
      ${c.pat ? `<label>Ouverture</label><div class="rv"><input type="range" data-rdx="op" min="0" max="100" step="1" value="${Math.round(c.op * 100)}"><span data-rdv="op">${Math.round(c.op * 100)} %</span></div><label title="La place que prend le rideau replié, en part de sa largeur : à régler d'après le rideau réel.">Paquets repliés (%)</label><input type="number" class="inp" data-rdx="stack" min="5" max="40" step="1" value="${c.stack}">` : ''}
      </div><div class="info" id="ridInfo">${infoText(o)}</div><div class="pf">`; }
  function infoText(o){ const I = info(o), c = I.c, base = `${I.arc ? 'Sur ' + f(I.arc.a1 - I.arc.a0, 0) + '° du cercle : ' : ''}${f(I.w, 2)} × ${f(I.h, 2)} m${c.pl ? `, ampleur ${c.pl} % : ${f(I.dev, 2)} m de tissu en largeur` : ', à plat'}`;
    if (!c.tissu) return base + '.<br>Tissu non précisé : ni lés, ni métrage, et le poids est celui saisi plus haut.';
    return `${base}.<br><b>${I.les} lé${I.les > 1 ? 's' : ''}</b> de ${f(c.tissu.laizeMm / 1000, 2)} m · <b>${f(I.metrage, 1)} m</b> de tissu (hors ourlets, têtes et raccords)${I.kg != null ? ` · <b>${f(I.kg, 1)} kg</b> (tissu seul, sans sangle ni chaîne de plomb)` : ' · poids inconnu (grammage non saisi)'}.${c.tissu.maker ? `<br><span style="opacity:.75">${esc(tName(c.tissu))}, ${esc(c.tissu.mat)} — source : ${esc(TISSU_SOURCE)}.</span>` : ''}${c.pat ? '<br>Patience : l\'ouverture se garde dans une mémoire de la conduite (« Enregistrer l\'état ») et se rejoue avec son temps de fondu.' : ''}`; }
  const curSel = () => { const o = ST.byId(ST.UI.sel[ST.UI.sel.length - 1]); return o && isD(o) ? o : null; };
  function setK(o, k, raw){ const d = o.dr = o.dr || {}, v = parseFloat(String(raw).replace(',', '.'));
    if (k === 'tissu'){ d.tissu = raw; if (raw !== 'autre'){ delete d.laizeMm; delete d.gsm; } if (!raw) delete d.tissu; } else if (k === 'laize') d.laizeMm = v > 0 ? Math.round(cl(v, 50, 600) * 10) : 0; else if (k === 'gsm') d.gsm = v > 0 ? cl(v, 50, 1500) : 0; else if (k === 'pl') d.pl = +raw || 0; else if (k === 'pat'){ d.pat = raw; if (!raw){ delete d.pat; d.op = 0; } } else if (k === 'op') d.op = cl((v || 0) / 100, 0, 1); else if (k === 'stack') d.stack = cl(v || 15, 5, 40); else if (k === 'cote'){ if (raw === 'a' || raw === 'b' || raw === 'axe') d.cote = raw; else delete d.cote; }
    else if (k === 'a0' || k === 'a1'){ const a = Array.isArray(o.arc) ? [...o.arc] : [0, 360]; a[k === 'a0' ? 0 : 1] = v || 0; a[0] = cl(a[0], -360, 360); a[1] = cl(a[1], a[0] + 5, a[0] + 360); o.arc = a; } }
  document.addEventListener('input', e => { const el = e.target, k = el.dataset && el.dataset.rdx; if (k !== 'op') return; const o = curSel(); if (!o) return; ST.pushUndo('ridop' + o.id, 'Ouverture du rideau'); anims.delete(o.id); setK(o, 'op', el.value); redo(o); const sp = el.parentElement.querySelector('[data-rdv]'); if (sp) sp.textContent = Math.round(el.value) + ' %'; ST.touch(); });
  document.addEventListener('change', e => { const el = e.target, k = el.dataset && el.dataset.rdx; if (!k) return; if (el.closest('#modal')){ DR[k] = el.value; return dressDraw(); } if (k === 'op') return; const o = curSel(); if (!o) return; ST.pushUndo('rid' + k + o.id, 'Rideau'); setK(o, k, el.value); apply(o); });
  // ---- habiller un pont ou un cercle entier
  const DR = { tissu: 'gerriets-ascona-570', pl: '50', pat: '', h: '', cote: 'auto' }; let DT = null;
  function dressOpen(kind, id){ DR.cote = 'auto';          /* le côté se choisit pont par pont : on ne reprend pas celui du rideau précédent */
    if (kind === 'pont'){ const s = window.PONTS && PONTS.byId(id || PONTS.sel); if (!s || s.kind !== 'truss') return; DT = { kind, id: s.id, name: s.name, len: PONTS.len(s) / 1000, top: s.zMm / 1000 - .03, yaw: Math.round(Math.atan2(s.b.y - s.a.y, s.b.x - s.a.x) / D2R * 10) / 10 }; } else { const c = ST.byId(id || ST.CERC.cur), CE = ST.CERC; if (!c || !CE.isC(c)) return; const I = CE.info(c); DT = { kind: 'cercle', id: c.id, name: I.name, len: I.circM, top: c.pos[1] - .03, R: I.R }; DR.pat = ''; }
    DR.h = String(Math.round(Math.max(.3, DT.top) * 100) / 100); dressDraw(); }
  function dressDraw(){ if (!DT) return; const t = TISSUS.find(q => q.id === DR.tissu) || null, h = cl(parseFloat(String(DR.h).replace(',', '.')) || DT.top, .3, 20), k = rideauCalc(DT.len, h, +DR.pl || 0, t);
    ST.modal(`<h1>Habiller ${DT.kind === 'pont' ? 'le pont' : 'le cercle'}</h1><div class="sub">Un rideau accroché sous « ${esc(DT.name)} », sur toute sa longueur (${f(DT.len, 2)} m). Il suit ${DT.kind === 'pont' ? 'le pont' : 'le cercle'} quand on le monte ou le déplace, et son poids entre dans ses charges.</div>
      <div class="pf pfw"><label>Tissu</label><select data-rdx="tissu">${opt([['', '— non précisé —'], ...TISSUS.map(q => [q.id, `${tName(q)} · ${q.laizeMm / 10} cm · ${q.gsm} g/m²`])], DR.tissu)}</select>
        <label>Hauteur du rideau (m)</label><input type="number" step="0.05" min="0.3" max="20" data-rdx="h" value="${h}"><label>Ampleur</label><select data-rdx="pl">${opt(AMPLEURS, DR.pl)}</select>
        ${DT.kind === 'pont' ? `<label>Patience</label><select data-rdx="pat">${opt(PATS, DR.pat)}</select><label title="Sur quelle membrure du pont le rideau est attaché. Un projecteur accroché au même pont est alors d'un côté du tissu, qui arrête sa lumière.">Côté du pont</label><select data-rdx="cote">${opt(coteOpts(side({ hang: 'pont', sid: DT.id, yaw: DT.yaw, dr: {} })), DR.cote)}</select>` : ''}</div>
      <div class="info" id="ridCalc">${t ? `<b>${k.les} lés</b> de ${f(t.laizeMm / 1000, 2)} m · <b>${f(k.metrage, 1)} m</b> de tissu (hors ourlets, têtes et raccords) · <b>${f(k.kg, 1)} kg</b> (tissu seul).<br><span style="opacity:.75">Source : ${esc(TISSU_SOURCE)}.</span>` : 'Tissu non précisé : le rideau est posé sans lés ni métrage ; son poids reste à saisir.'}${h > DT.top + .01 ? '<br><b style="color:#ffb35c">Le rideau est plus haut que l\'accroche : il traînera au sol.</b>' : ''}</div>
      <div class="btns"><button class="b" data-a="close">Annuler</button><button class="b on" data-rdb="ok">Poser le rideau</button></div>`); }
  function dress(kind, id, o = {}){ const h = +o.h > 0 ? cl(+o.h, .3, 20) : 0, dr = { ...(o.tissu ? { tissu: o.tissu } : {}), ...(kind === 'pont' && ['a', 'b', 'axe'].includes(o.cote) ? { cote: o.cote } : {}), pl: [0, 50, 100].includes(+o.pl) ? +o.pl : 0, ...(o.pat && kind === 'pont' ? { pat: o.pat, op: 0 } : {}) };
    if (kind === 'pont'){ const s = window.PONTS && PONTS.byId(id); if (!s || s.kind !== 'truss') return null; const L = PONTS.len(s) / 1000, mx = (s.a.x + s.b.x) / 2000, mz = -(s.a.y + s.b.y) / 2000, yaw = Math.round(Math.atan2(s.b.y - s.a.y, s.b.x - s.a.x) / D2R * 10) / 10;
      return ST.place('rideau-n', { point: { x: mx, y: s.zMm / 1000 - .03, z: mz }, object: { userData: {} } }, true, { size: [Math.round(L * 100) / 100, h || Math.round((s.zMm / 1000 - .03) * 100) / 100], yaw, hang: 'pont', sid: s.id, dr, name: 'Rideau · ' + s.name }); }
    const c = ST.byId(id), CE = ST.CERC; if (!c || !CE || !CE.isC(c)) return null; const I = CE.info(c);
    return ST.place('rideau-n', { point: { x: c.pos[0], y: c.pos[1] - .03, z: c.pos[2] }, object: { userData: {} } }, true, { size: [Math.round(I.circM * 100) / 100, h || Math.round((c.pos[1] - .03) * 100) / 100], yaw: 0, hang: 'cercle', cid: c.id, arc: [0, 360], arcR: I.R, dr, name: 'Rideau · ' + I.name }); }
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-rdb]'); if (!b) return; const a = b.dataset.rdb;
    if (a === 'pont' || a === 'cercle') return dressOpen(a, b.dataset.id); if (a !== 'ok' || !DT) return; $('#modal').style.display = 'none'; ST.pushUndo(0, 'Habiller ' + DT.name);
    const o = dress(DT.kind, DT.id, { h: parseFloat(String(DR.h).replace(',', '.')), tissu: DR.tissu, pl: +DR.pl, pat: DR.pat, cote: DR.cote }); DT = null; if (!o) return ST.toast('Le rideau n\'a pas pu être posé.', true); ST.touch(); ST.select([o.id]); const I = info(o); ST.toast(`Rideau posé : ${f(I.w, 2)} × ${f(I.h, 2)} m${I.les ? `, ${I.les} lés, ${f(I.metrage, 1)} m de tissu` : ''}.`); });
  // ---- le matériel : un rideau dont le tissu est connu se compte avec ses lés et son métrage
  const gear = o => { if (!isD(o)) return null; const I = info(o), c = I.c; if (!c.tissu) return null; const nm = `${ST.typeOf(o).id === 'frise' ? 'Frise' : ST.typeOf(o).id === 'cyclo' ? 'Cyclorama' : 'Rideau'} ${tName(c.tissu)} — ${f(I.w, 2)} × ${f(I.h, 2)} m, ${c.pl ? 'ampleur ' + c.pl + ' %' : 'à plat'}, ${I.les} lé${I.les > 1 ? 's' : ''}, ${f(I.metrage, 1)} m de tissu${c.pat ? ', sur patience' : ''}`; return { key: 'rid|' + nm, name: nm, kg: I.kg }; };
  return { isD, cfg, info, build, redo, apply, update, setOp, cueRec, cueGo, plan, inspHtml, infoText, dress, dressOpen, gear, isArc, side, TISSUS, AMPLEURS, rideauCalc };
}
