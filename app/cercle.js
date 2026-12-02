// Cercle de pont (4.82) : un objet à réglages, comme le mur LED, qui n'existe que tel qu'un catalogue le propose (truss-data.js : CIRCLES).
// Décisions de Benjamin du 2.12.2026 : pas de cercle dessiné librement (« on n'invente pas des objets non existants ») ; un cercle Prolyte à la découpe est admis,
// la règle du fabricant affichée à la création ; un poids absent du catalogue reste « inconnu » ; l'accroche suit le catalogue (3, 4, 6, 8 ou 10 points régulièrement espacés).
// Le diamètre du catalogue est pris sur l'axe du pont. Charges : celles du tableau du fabricant, jamais calculées ici.
import * as C from './sceno-core.js';
import { CIRCLES, CIRCLE_RULE, CIRCLE_LOAD_NOTE, circleCuts, extendTruss } from './truss-data.js';
export function createCercle(A, ST){
  extendTruss(C); const THREE = A.THREE, esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), f = (v, d = 1) => (+v).toFixed(d).replace('.', ',');
  const DEF = { series: 'prolyte-h30v', dMm: 4000, mode: 'pieces', code: 'H30V-R200-4', segDeg: 90, cuts: 4, pts: 4, on: 'moteurs' };
  const libOf = id => CIRCLES.find(c => c.series === id) || null, seOf = id => C.seriesOf(id) || {}, isC = o => !!o && ST.typeOf(o).kind === 'circtruss';
  const itemKey = it => it.mode + '|' + it.dMm + '|' + (it.code || ''), itemLabel = it => `Ø ${f(it.dMm / 1000, it.dMm % 1000 ? 1 : 0)} m — ` + (it.mode === 'pieces' ? `${it.cuts} éléments de ${it.segDeg}° (${it.code})` : 'à la découpe');
  // les réglages, toujours ramenés à ce que le catalogue propose
  function cfg(o){ let c = o.circ; if (!c || typeof c !== 'object') c = o.circ = { ...DEF }; let lib = libOf(c.series); if (!lib){ Object.assign(c, DEF); lib = libOf(c.series); }
    let it = lib.items.find(q => q.mode === c.mode && q.dMm === c.dMm && (q.mode !== 'pieces' || q.code === c.code)) || lib.items.find(q => q.dMm === c.dMm) || lib.items[0]; c.mode = it.mode; c.dMm = it.dMm;
    if (it.mode === 'pieces'){ c.code = it.code; c.segDeg = it.segDeg; c.cuts = it.cuts; } else { delete c.code; const cs = circleCuts(it.dMm); if (!cs.some(q => q.cuts === c.cuts)) c.cuts = (cs.find(q => q.reco) || cs[0]).cuts; c.segDeg = 360 / c.cuts; }
    if (!lib.suspensions.includes(c.pts)) c.pts = lib.suspensions.includes(4) ? 4 : lib.suspensions[0]; c.on = c.on === 'tours' ? 'tours' : 'moteurs'; return c; }
  const itemOf = c => libOf(c.series).items.find(q => q.mode === c.mode && q.dMm === c.dMm && (q.mode !== 'pieces' || q.code === c.code));
  function info(o){ const c = cfg(o), lib = libOf(c.series), se = seOf(c.series), it = itemOf(c), sec = (se.sectionMm || 290) / 1000, circM = Math.PI * c.dMm / 1000, kg = it && it.kg != null ? Math.round(it.kg * c.cuts * 10) / 10 : null;
    const ld = lib.loads && lib.loads[c.dMm] && lib.loads[c.dMm][c.pts] || null; return { c, lib, se, it, sec, R: c.dMm / 2000, circM, segM: circM / c.cuts, kg, udl: ld ? ld[0] : null, cpl: ld ? ld[1] : null, name: label(o) }; }
  const label = o => { const c = cfg(o), se = seOf(c.series); return `Cercle ${se.maker || ''} ${se.name || ''} Ø ${f(c.dMm / 1000, c.dMm % 1000 ? 1 : 0)} m, ${c.cuts} ${c.mode === 'pieces' ? 'éléments' : 'segments'}`.replace(/\s+/g, ' '); };
  // ce qui est accroché au cercle : les objets dont le plan tombe sur l'anneau (à 15 cm près) et qui sont à sa hauteur ou jusqu'à 1,5 m dessous
  function hung(o){ const I = info(o), [cx, cy, cz] = o.pos, out = []; for (const q of ST.S.objs){ if (q === o || ST.virt(q) || isC(q)) continue; if (q.hang === 'cercle'){ if (q.cid === o.id) out.push(q); continue; }          /* 4.84 : un rideau qui habille le cercle */ const d = Math.hypot(q.pos[0] - cx, q.pos[2] - cz); if (Math.abs(d - I.R) > I.sec / 2 + .15) continue; const dy = q.pos[1] - cy; if (dy > I.sec + .3 || dy < -1.5) continue; out.push(q); }
    let kg = 0, unk = 0, max = 0; for (const q of out){ const w = ST.weightOf(q); if (w > 0){ kg += w; max = Math.max(max, w); } else unk++; } return { list: out, kg: Math.round(kg * 10) / 10, unk, max }; }
  // ---- la 3D : membrures en anneaux, barreaux, plaques aux coupes, moteurs ou tours aux points de suspension
  const MAT = new THREE.MeshStandardMaterial({ color: '#c3c7cd', roughness: .38, metalness: .85 }), MATJ = new THREE.MeshStandardMaterial({ color: '#8d9299', roughness: .4, metalness: .9 }), MATM = new THREE.MeshStandardMaterial({ color: '#f2c200', roughness: .5, metalness: .3 }), MATC = new THREE.MeshStandardMaterial({ color: '#3a3d42', roughness: .5, metalness: .8 });
  const BOX = new THREE.BoxGeometry(1, 1, 1), CYL = new THREE.CylinderGeometry(1, 1, 1, 8);
  const keyOf = o => JSON.stringify(cfg(o)) + '|' + o.pos[1] + '|' + (A.venue && !A.venue.open && A.venue.h || 0), MINE = new Set([MAT, MATJ, MATM, MATC]);
  // des pièces simples : stage.js les fusionne par matériau (bake) juste après, il n'en reste que quatre objets à dessiner
  function build(r, o){ const I = info(o), c = I.c, g = r.head, R = I.R, h = I.sec / 2, s = I.sec, shape = I.se.shape, n0 = { rings: 0, rungs: 0, plates: 0, motors: 0, legs: 0 }, add = m => { g.add(m); return m; };
    const ring = (rad, y) => { const m = new THREE.Mesh(new THREE.TorusGeometry(rad, .024, 6, Math.max(48, Math.round(rad * 44))), MAT); m.rotation.x = Math.PI / 2; m.position.y = y; add(m); n0.rings++; };
    const ch = shape === 'tri' ? [[R - h, s], [R + h, s], [R, 0]] : shape === 'ladder' ? [[R - h, 0], [R + h, 0]] : [[R - h, 0], [R + h, 0], [R - h, s], [R + h, s]]; for (const [rad, y] of ch) ring(rad, y);
    // barreaux : un pas d'environ 50 cm le long de l'axe
    const n = Math.max(12, Math.round(I.circM / .5));
    const bar = (a, r0, y0, r1, y1) => { const dr = r1 - r0, dy = y1 - y0, m = new THREE.Mesh(BOX, MAT); m.position.set(Math.cos(a) * (r0 + r1) / 2, (y0 + y1) / 2, -Math.sin(a) * (r0 + r1) / 2); m.rotation.set(0, a, Math.atan2(dy, dr), 'YXZ'); m.scale.set(Math.hypot(dr, dy), .016, .016); add(m); n0.rungs++; };
    for (let i = 0; i < n; i++){ const a = (i + .5) / n * Math.PI * 2; if (shape === 'tri'){ bar(a, R - h, s, R + h, s); bar(a, R - h, s, R, 0); bar(a, R + h, s, R, 0); } else if (shape === 'ladder') bar(a, R - h, 0, R + h, 0); else { bar(a, R - h, 0, R + h, 0); bar(a, R - h, s, R + h, s); bar(a, R - h, 0, R - h, s); bar(a, R + h, 0, R + h, s); } }
    // les coupes : une plaque à chaque raccord
    for (let i = 0; i < c.cuts; i++){ const a = i / c.cuts * Math.PI * 2, m = new THREE.Mesh(BOX, MATJ); m.scale.set(s + .05, shape === 'ladder' ? .06 : s + .05, .014); m.position.set(Math.cos(a) * R, shape === 'ladder' ? 0 : s / 2, -Math.sin(a) * R); m.rotation.y = a; add(m); n0.plates++; }
    // les points de suspension, régulièrement espacés (au milieu d'un segment quand le compte tombe juste)
    const top = shape === 'ladder' ? .03 : s, H = A.venue && !A.venue.open && A.venue.h ? Math.max(o.pos[1] + top + .6, A.venue.h) : o.pos[1] + top + 1.6, a0 = Math.PI / c.cuts;
    for (let i = 0; i < c.pts; i++){ const a = a0 + i / c.pts * Math.PI * 2, x = Math.cos(a) * R, z = -Math.sin(a) * R;
      if (c.on === 'moteurs'){ const L = H - o.pos[1] - top, ch2 = new THREE.Mesh(CYL, MATC); ch2.scale.set(.007, L, .007); ch2.position.set(x, top + L / 2, z); add(ch2); const mo = new THREE.Mesh(BOX, MATM); mo.scale.set(.2, .3, .2); mo.position.set(x, top + .45, z); add(mo); n0.motors++; }
      else { const L = o.pos[1] + top; for (const [dx, dz] of [[-h, -h], [h, -h], [-h, h], [h, h]]){ const t = new THREE.Mesh(CYL, MAT); t.scale.set(.024, L, .024); t.position.set(x + dx, top - L / 2, z + dz); add(t); n0.legs++; } const bp = new THREE.Mesh(BOX, MATJ); bp.scale.set(.7, .03, .7); bp.position.set(x, -o.pos[1] + .015, z); add(bp); } }
    r.circ = { key: keyOf(o), n: n0 }; }
  // la hauteur change (poignée, inspecteur, annuler) : les chaînes ou les tours suivent, sans reconstruire l'objet (une poignée en cours de glissement y reste attachée)
  function update(){ if (cur && !ST.byId(cur)){ cur = null; draw(); }          /* le cercle réglé vient d'être supprimé : sa fenêtre se ferme tout de suite */
    for (const r of ST.RT.values()){ if (!r.circ) continue; const o = r.o; if (!o || r.circ.key === keyOf(o)) continue; for (const m of [...r.head.children]) if (m.isMesh && MINE.has(m.material)){ r.head.remove(m); m.geometry.dispose(); }
      build(r, o); ST.bake(r.head); for (const m of r.head.children) if (m.isMesh){ m.castShadow = m.receiveShadow = true; m.userData.oid = o.id; m.layers.enable(1); } if (window.PLAN && PLAN.P) PLAN.P.dirty = true; } }
  function apply(o){ const I = info(o); o.w = I.kg ?? 0; ST.unbuild(o.id); ST.build(o); if (ST.UI.sel.includes(o.id)) ST.select(ST.UI.sel); if (window.PLAN && PLAN.P) PLAN.P.dirty = true; ST.touch(); }
  // ---- le symbole du plan : appelé par plan.js, repère local de l'objet, s = pixels par mètre
  function plan(c2, o, s, K, INK){ const I = info(o), R = I.R * s, h = I.sec / 2 * s, cf = I.c; c2.lineWidth = 1.2 * K; c2.strokeStyle = INK; for (const rr of [R - h, R + h]){ c2.beginPath(); c2.arc(0, 0, Math.max(1, rr), 0, Math.PI * 2); c2.stroke(); }
    c2.lineWidth = .8 * K; for (let i = 0; i < cf.cuts; i++){ const a = i / cf.cuts * Math.PI * 2; c2.beginPath(); c2.moveTo(Math.cos(a) * (R - h - 3 * K), Math.sin(a) * (R - h - 3 * K)); c2.lineTo(Math.cos(a) * (R + h + 3 * K), Math.sin(a) * (R + h + 3 * K)); c2.stroke(); }
    const a0 = Math.PI / cf.cuts; for (let i = 0; i < cf.pts; i++){ const a = a0 + i / cf.pts * Math.PI * 2, x = Math.cos(a) * R, y = Math.sin(a) * R, q = Math.max(4 * K, .11 * s); c2.lineWidth = 1.2 * K; c2.beginPath(); if (cf.on === 'moteurs'){ c2.arc(x, y, q, 0, Math.PI * 2); c2.moveTo(x - q, y); c2.lineTo(x + q, y); c2.moveTo(x, y - q); c2.lineTo(x, y + q); } else c2.rect(x - q, y - q, q * 2, q * 2); c2.stroke(); } }
  // ---- la fenêtre des réglages
  const css = document.createElement('style'); css.textContent = `#cercWin{position:fixed;right:372px;top:92px;z-index:60;width:372px;max-height:calc(100vh - 130px);overflow:auto;background:var(--panel,#17181c);border:1px solid var(--line,#33363c);border-radius:12px;padding:12px;font-size:12.5px;color:var(--ink,#e8e8ea);box-shadow:0 12px 40px #0009;display:none}
    #cercWin h3{margin:0 0 8px;font-size:14px;display:flex;justify-content:space-between;align-items:center}#cercWin h4{margin:12px 0 6px;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--mute,#9a9ca3)}#cercWin .g{display:grid;grid-template-columns:118px 1fr;gap:6px 8px;align-items:center}#cercWin label{color:var(--mute,#9a9ca3)}
    #cercWin select,#cercWin input{width:100%;min-width:0;background:var(--field,#0f1013);color:inherit;border:1px solid var(--line,#33363c);border-radius:7px;padding:4px 6px;font:inherit}#cercWin .info{margin-top:8px;padding:8px 10px;border-radius:8px;background:#ffffff0a;line-height:1.45}#cercWin .info.regle{background:#f2c2001c;border:1px solid #f2c20055}#cercWin .warn{color:#ffb35c}#cercWin .x{cursor:pointer;border:0;background:none;color:inherit;font-size:16px}#cercWin .src{font-size:11px;color:var(--mute,#9a9ca3);margin-top:6px}`; document.head.appendChild(css);
  const W = document.createElement('div'); W.id = 'cercWin'; document.body.appendChild(W); let cur = null;
  const opt = (list, v) => list.map(([k, l]) => `<option value="${esc(k)}"${String(k) === String(v) ? ' selected' : ''}>${esc(l)}</option>`).join('');
  function draw(){ const o = cur && ST.byId(cur); if (!o || !isC(o)){ W.style.display = 'none'; cur = null; return; } const I = info(o), c = I.c, lib = I.lib, H = hung(o), cuts = c.mode === 'decoupe' ? circleCuts(c.dMm) : null, avg = H.kg / I.circM;
    W.innerHTML = `<h3><span>Cercle de pont</span><button class="x" data-c="close" title="Fermer">×</button></h3><div class="g">
      <label>Gamme</label><select data-cerc="series">${opt(CIRCLES.map(q => [q.series, C.seriesLabel(seOf(q.series))]), c.series)}</select>
      <label>Cercle du catalogue</label><select data-cerc="item">${opt(lib.items.map(q => [itemKey(q), itemLabel(q)]), itemKey(I.it))}</select>
      ${cuts ? `<label>Découpe</label><select data-cerc="cuts">${opt(cuts.map(q => [q.cuts, `${q.cuts} segments de ${f(q.segMm / 1000, 2)} m${q.reco ? ' (conseillé)' : ''}`]), c.cuts)}</select>` : ''}
      <label>Accroche</label><select data-cerc="on">${opt([['moteurs', 'Suspendu à des moteurs'], ['tours', 'Posé sur des tours']], c.on)}</select>
      <label>Points</label><select data-cerc="pts" title="Régulièrement espacés : c'est la condition des charges du catalogue.">${opt(lib.suspensions.map(n => [n, n + ' points régulièrement espacés']), c.pts)}</select>
      <label>Hauteur sous le cercle</label><input type="number" data-cerc="h" step="0.1" min="0" max="30" value="${Math.round(o.pos[1] * 100) / 100}"></div>
      ${cuts ? `<div class="info regle" id="cercRegle"><b>Cercle fabriqué à la commande.</b> ${esc(CIRCLE_RULE.text)}</div>` : ''}
      <div class="info" id="cercInfo">${esc(I.name)}<br>Tour : ${f(I.circM, 2)} m · segments de ${f(I.segM, 2)} m · section ${Math.round(I.sec * 1000)} mm<br>Poids : <b>${I.kg != null ? f(I.kg, 1) + ' kg' : 'inconnu'}</b>${I.kg == null ? ' (le catalogue relevé ne le donne pas ; rien n\'est estimé)' : ''}${c.on === 'tours' ? '<br>Tours : ' + c.pts + ' tours de ' + f(o.pos[1] + I.sec, 2) + ' m, à composer en éléments droits de la gamme (poids non compté).' : ''}</div>
      <h4>Charges du catalogue</h4><div class="info" id="cercCharges">${I.udl != null ? `Sur ${c.pts} points : charge répartie admissible <b>${I.udl} kg/m</b> · charge ponctuelle admissible <b>${I.cpl} kg</b>.<br>${esc(CIRCLE_LOAD_NOTE)}` : 'Charges admissibles : <b>inconnues</b>. Aucun tableau du fabricant n\'a été relevé pour ce cercle ; rien n\'est calculé à sa place.'}</div>
      <h4>Accroché au cercle</h4><div class="info" id="cercHung">${H.list.length ? `${H.list.length} objet${H.list.length > 1 ? 's' : ''} sur l'anneau : <b>${f(H.kg, 1)} kg</b>${H.unk ? ` (+ ${H.unk} sans poids connu)` : ''}, soit ${f(avg, 1)} kg/m en moyenne ; le plus lourd : ${f(H.max, 1)} kg.${I.udl != null ? (avg > I.udl || H.max > I.cpl ? `<br><span class="warn"><b>Au-dessus des valeurs du catalogue.</b></span>` : '<br>En dessous des valeurs du catalogue, si la charge est bien répartie dans chaque travée.') : ''}` : 'Rien pour l\'instant. Un objet compte quand son plan tombe sur l\'anneau (à 15 cm près) et qu\'il est à la hauteur du cercle ou jusqu\'à 1,5 m dessous.'}</div>
      <div style="margin-top:8px"><button class="b" data-rdb="cercle" data-id="${esc(o.id)}" title="Un rideau accroché sous le cercle, sur tout son tour ou une partie">Habiller le cercle d'un rideau…</button></div>
      <div class="src">Source : ${esc(lib.source)}</div>`; W.style.display = 'block'; }
  W.addEventListener('click', e => { if (e.target.closest('[data-c=close]')){ cur = null; draw(); } });
  W.addEventListener('keydown', e => e.stopPropagation());
  W.addEventListener('change', e => { const el = e.target, k = el.dataset.cerc, o = cur && ST.byId(cur); if (!k || !o) return; const c = cfg(o); ST.pushUndo('cerc' + k, 'Cercle de pont');
    if (k === 'series'){ c.series = el.value; const lib = libOf(c.series), it = lib.items.find(q => q.dMm === c.dMm) || lib.items[0]; c.mode = it.mode; c.dMm = it.dMm; c.code = it.code; }
    else if (k === 'item'){ const it = libOf(c.series).items.find(q => itemKey(q) === el.value); if (it){ c.mode = it.mode; c.dMm = it.dMm; c.code = it.code; if (it.mode === 'decoupe') c.cuts = 0; } }
    else if (k === 'cuts') c.cuts = +el.value; else if (k === 'on') c.on = el.value; else if (k === 'pts') c.pts = +el.value; else if (k === 'h') o.pos[1] = Math.max(0, Math.min(30, parseFloat(String(el.value).replace(',', '.')) || 0));
    cfg(o); apply(o); draw(); });
  function open(id){ const o = ST.byId(id); if (!o || !isC(o)) return false; cur = id; draw(); return true; }
  setInterval(() => { if (!cur) return; const o = ST.byId(cur); if (!o){ cur = null; draw(); return; } const a = document.activeElement; if (a && W.contains(a) && /INPUT|SELECT/.test(a.tagName)) return; const h = document.getElementById('cercHung'), k = JSON.stringify([hung(o).kg, hung(o).list.length, o.pos[1], cfg(o)]); if (W.dataset.k !== k){ W.dataset.k = k; draw(); } }, 900);
  // poser un cercle : l'objet de la bibliothèque arrive avec le cercle standard du catalogue, la fenêtre s'ouvre
  function onPlaced(o){ if (!isC(o)) return; cfg(o); o.w = info(o).kg ?? 0; if (!(o.pos[1] > 0)) o.pos[1] = 4; open(o.id); }
  // la ligne du matériel : un cercle se compte par référence du catalogue
  const gear = o => { const I = info(o), c = I.c; return { key: 'cerc|' + JSON.stringify([c.series, c.dMm, c.mode, c.code, c.cuts]), name: I.name + (c.code ? ' — ' + c.code : ' — à la découpe'), kg: I.kg }; };
  return { cfg, info, build, update, plan, open, draw, apply, hung, label, gear, onPlaced, isC, DEF, get cur(){ return cur; }, CIRCLES, CIRCLE_RULE, circleCuts };
}
