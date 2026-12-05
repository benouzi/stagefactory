// « Lien grandMA3 » (OSC) : le programmeur de StageFactory pilote celui de grandMA3. 4.100, 6.12.2026.
// Benjamin, 5.12.2026, 22 h 57 : « le plus important serait que les pan et tilt et couleur et intensité etc suivent » ; 23 h 05 : « créer un show dans SF, pouvoir connecter gm3
// et avoir le même show et les mêmes paramètres qui se parlent dans les 2 sens ». Ce fichier est le sens StageFactory → grandMA3. Le canal est celui validé le 5.12 sur sa console
// (grandMA3 onPC 2.5.1.1) : un texte de ligne de commande envoyé à l'adresse OSC /cmd, par la passerelle locale (/api/osc/send).
//
// D'OÙ VIENNENT LES COMMANDES (manuel grandMA3 2.5, lu le 5.12.2026). Le canal /cmd est validé ; CES COMMANDES-CI N'ONT PAS ENCORE ÉTÉ ESSAYÉES SUR UNE VRAIE CONSOLE :
//   Fixture 1 At 75 ............................. page « OSC », exemple « /cmd,s,Fixture 1 At 75 » ; At 75 seul : mot-clé At (« sets the dimmer of the current selection »)
//   Fixture 1 Thru 4 + 8 ........................ mots-clés Thru et + (liste d'objets)
//   Attribute "Pan" At Absolute Physical 75.60 .. mot-clé Physical (degrés pour le pan)
//   Attribute "ColorRGB_R" At 100 ............... PAS dans le manuel : forum MA Lighting, fils 68152, 4079 et 7607
//   Off Attribute "Pan" ......................... mot-clé Attribute (« Off Attribute 1 » retire l'attribut du programmeur) ; ici par son nom, comme le manuel le conseille
//   ClearSelection, ClearAll .................... mots-clés du même nom
// UNE COMMANDE PAR MESSAGE : seule forme validée (HANDOVER 183, grandMA3 n'a appliqué qu'une propriété par commande).
// PAN ET TILT : StageFactory mesure le tilt depuis la verticale vers le bas et le pan autour de la verticale (0 = vers la salle). grandMA3 mesure depuis la position de repos de la fiche GDTF.
//   Le MVR envoie désormais les lyres base droite (stage.js, mvrBuild) ; la conversion ci-dessous suppose la règle de la main droite autour des axes de la fiche. C'EST UNE HYPOTHÈSE :
//   deux cases (« inverser ») et deux décalages la corrigent sans toucher au code, au premier essai sur un seul appareil.
export function initMa3(A, ST){
  const $ = s => document.querySelector(s), esc = ST.esc, S = ST.S, UI = ST.UI, LOCAL = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
  const get = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (_){ return d; } }, put = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (_){ } };
  const DEF = { dim: true, col: true, pos: true, zoom: true, sel: true, panInv: false, tiltInv: false, panOff: 0, tiltOff: 0, aPan: 'Pan', aTilt: 'Tilt', aZoom: 'Zoom', aR: 'ColorRGB_R', aG: 'ColorRGB_G', aB: 'ColorRGB_B' };
  const C = Object.assign({}, DEF, get('onex.ma3', {})), save = () => put('onex.ma3', C);
  const L = { open: false, on: false, sent: 0, err: '', log: [], last: new Map(), settle: new Map(), had: false, timer: 0, busy: false, selKey: null, selAt: 0, free: '', adv: false };
  /* l'adresse de la console est celle de la fenêtre MVR-xchange (mêmes réglages, mêmes clés) : une seule console, un seul réglage */
  const O = () => (window.MVRX && MVRX.O) || (L.o || (L.o = { host: get('onex.oscHost', '127.0.0.1'), port: +get('onex.oscPort', 8000) || 8000, prefix: get('onex.oscPrefix', '') }));
  const addr = () => (O().prefix ? '/' + O().prefix : '') + '/cmd';
  const lums = () => S.objs.filter(o => ST.typeOf(o).cat === 'lum' && !(o.led && o.led.virtual)), numOf = o => Math.max(0, Math.round(+o.n) || 0);
  const g1 = v => String(Math.round((+v || 0) * 10) / 10 || 0), log = t => { L.log.push(new Date().toLocaleTimeString('fr-CH') + '  ' + t); if (L.log.length > 300) L.log.splice(0, L.log.length - 300); };
  const rgb = c => { const m = /^#?([0-9a-f]{6})$/i.exec(String(c || '')); const v = m ? parseInt(m[1], 16) : 0xffffff; return [(v >> 16) & 255, (v >> 8) & 255, v & 255].map(x => g1(x / 2.55)); };
  // « Fixture 1 Thru 6 + 9 » : les numéros triés, les suites regroupées
  function listOf(nums){ const a = [...new Set(nums)].sort((x, y) => x - y), out = []; for (let i = 0; i < a.length;){ let j = i; while (j + 1 < a.length && a[j + 1] === a[j] + 1) j++; out.push(j === i ? String(a[i]) : j === i + 1 ? a[i] + ' + ' + a[j] : a[i] + ' Thru ' + a[j]); i = j + 1; } return 'Fixture ' + out.join(' + '); }
  // pan et tilt de StageFactory → ceux de la fiche GDTF (voir l'en-tête) ; suspendu : pan égal, tilt opposé ; posé : pan opposé, tilt compté depuis le haut
  const maPan = o => (C.panInv ? -1 : 1) * (o.hang ? 1 : -1) * (+o.pan || 0) + (+C.panOff || 0), maTilt = o => (C.tiltInv ? -1 : 1) * (o.hang ? -(+o.tilt || 0) : 180 - (+o.tilt || 0)) + (+C.tiltOff || 0);
  const NAMES = { dim: () => ['Dimmer'], color: () => [C.aR, C.aG, C.aB], pan: () => [C.aPan], tilt: () => [C.aTilt], zoom: () => [C.aZoom] };
  // les commandes de valeur d'un appareil, par paramètre de StageFactory
  function valsOf(o, keys){ const t = ST.typeOf(o), V = {};
    if (C.dim && keys.has('dim')) V.dim = ['At ' + g1((+o.dim || 0) * 100)];
    if (C.col && keys.has('color')){ const c = rgb(o.color); V.color = [`Attribute "${C.aR}" At ${c[0]}`, `Attribute "${C.aG}" At ${c[1]}`, `Attribute "${C.aB}" At ${c[2]}`]; }
    if (C.pos && t.mover){ if (keys.has('pan')) V.pan = [`Attribute "${C.aPan}" At Absolute Physical ${g1(maPan(o))}`]; if (keys.has('tilt')) V.tilt = [`Attribute "${C.aTilt}" At Absolute Physical ${g1(maTilt(o))}`]; }
    if (C.zoom && keys.has('zoom') && t.zoom && t.zoom[1] > t.zoom[0]) V.zoom = [`Attribute "${C.aZoom}" At Absolute Physical ${g1(o.zoom ?? t.zoom[0])}`];
    return V; }
  const ALL = new Set(['dim', 'color', 'pan', 'tilt', 'zoom']);
  /* Ce qu'il faut envoyer. mode : faux = suivi (seulement ce qui a changé dans le programmeur, ce qui en est sorti, et un rappel de la valeur finale 0,7 s après le dernier changement :
     l'OSC part en UDP, un message perdu ne se voit pas) ; 'prog' = tout le programmeur ; 'all' = l'état complet de chaque appareil numéroté.
     Les appareils qui reçoivent exactement les mêmes commandes partagent une sélection : glisser un curseur sur douze appareils donne trois messages, pas trente-six. */
  function plan(mode){ const P = S.prog || {}, now = Date.now(), groups = new Map(), gone = new Map(), out = []; let any = false;
    for (const o of lums()){ const n = numOf(o); if (!n) continue; const keys = mode === 'all' ? ALL : new Set(Object.keys(P[o.id] || {})), V = valsOf(o, keys), old = L.last.get(o.id) || {}, cur = {}; let ch = [];
      for (const k in V){ cur[k] = V[k].join('|'); if (mode || cur[k] !== old[k]) ch.push(k); }
      if (Object.keys(cur).length) any = true;
      if (!mode){ for (const k in old) if (!(k in cur)){ const q = NAMES[k]().join('|'); (gone.get(q) || gone.set(q, []).get(q)).push(n); }
        if (ch.length) L.settle.set(o.id, now); else if (L.settle.has(o.id) && now - L.settle.get(o.id) >= 700){ L.settle.delete(o.id); ch = Object.keys(V); } }
      if (ch.length){ const cmds = ch.flatMap(k => V[k]), sig = cmds.join('|'); (groups.get(sig) || groups.set(sig, { nums: [], cmds }).get(sig)).nums.push(n); }
      if (mode !== 'all'){ if (Object.keys(cur).length) L.last.set(o.id, cur); else L.last.delete(o.id); } }
    for (const id of [...L.last.keys()]) if (!ST.byId(id)) L.last.delete(id);
    const pick = nums => { const k = listOf(nums); if (k === L.selKey && now - L.selAt < 1000){ L.selAt = now; return; } out.push('ClearSelection', k); L.selKey = k; L.selAt = now; };
    /* le programmeur de StageFactory vient d'être vidé (Clear) : une seule commande suffit */
    if (!mode && L.had && !any && !(window.ENG && ENG.progCount().v)){ out.push('ClearAll'); L.selKey = ''; L.last.clear(); L.settle.clear(); L.had = false; return out; }
    for (const [names, nums] of gone){ pick(nums); for (const a of names.split('|')) out.push(`Off Attribute "${a}"`); }
    for (const g of groups.values()){ pick(g.nums); out.push(...g.cmds); }
    if (mode !== 'all' && any) L.had = true;
    /* la sélection de grandMA3 finit sur celle de StageFactory */
    if (C.sel && (L.on || out.length)){ const ns = ST.selObjs().filter(o => ST.typeOf(o).cat === 'lum').map(numOf).filter(Boolean), k = ns.length ? listOf(ns) : '';
      if (L.selKey === null && !k && !out.length) L.selKey = '';          /* rien d'envoyé, rien de sélectionné ici : on ne touche pas à la sélection de la console */
      else if (k !== L.selKey){ out.push('ClearSelection'); if (k) out.push(k); L.selKey = k; L.selAt = now; } }
    return out; }
  async function send(list){ if (!list.length) return true; const o = O();
    for (let i = 0; i < list.length; i += 150){ const part = list.slice(i, i + 150); let j; try { j = await (await fetch('/api/osc/send', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ host: o.host, port: o.port, msgs: part.map(s => ({ addr: addr(), s })) }) })).json(); } catch (_){ j = { error: 'passerelle locale injoignable' }; }
      if (j.error || !j.ok){ L.err = j.error || 'envoi refusé'; log('ERREUR : ' + L.err); return false; } L.err = ''; L.sent += j.n; for (const s of part) log(`→ ${o.host}:${o.port} ${addr()}  ${s}`); }
    return true; }
  async function push(mode){ if (L.busy) return false; L.busy = true; let ok = true; try { const out = plan(mode); ok = await send(out); if (!ok && L.on) off(true); if (out.length && shown()) render(); } finally { L.busy = false; } return ok; }
  function on(){ read(); L.on = true; L.err = ''; L.last.clear(); L.settle.clear(); L.had = false; L.selKey = null; clearInterval(L.timer); L.timer = setInterval(() => push(false), 200);
    log(`Suivi du programmeur en marche vers ${O().host}:${O().port}, adresse ${addr()}. Ce que le programmeur contient déjà part maintenant.`); if (shown()) render(); }
  function off(err){ L.on = false; clearInterval(L.timer); log(err ? 'Suivi arrêté : la passerelle n\'a pas pu envoyer.' : 'Suivi du programmeur arrêté.'); if (shown()) render(); }
  // ---------------------------------------------------------------- la fenêtre
  const shown = () => L.open && $('#modal').style.display !== 'none' && !!$('#modal h1') && /Lien grandMA3/.test($('#modal h1').textContent);
  function read(){ const o = O(), h = $('#m3Host'), p = $('#m3Port'), x = $('#m3Prefix'); if (h) o.host = h.value.trim() || '127.0.0.1'; if (p){ const v = Math.round(+p.value); o.port = v >= 1024 && v <= 65535 ? v : 8000; } if (x) o.prefix = x.value.trim().replace(/^\/+|\/+$/g, '').replace(/[^\w\-]/g, '').slice(0, 30);
    put('onex.oscHost', o.host); put('onex.oscPort', o.port); put('onex.oscPrefix', o.prefix);
    for (const k of ['dim', 'col', 'pos', 'zoom', 'sel', 'panInv', 'tiltInv']){ const e = $('#m3_' + k); if (e) C[k] = e.checked; } for (const k of ['panOff', 'tiltOff']){ const e = $('#m3_' + k); if (e) C[k] = Math.max(-360, Math.min(360, +e.value || 0)); }
    for (const k of ['aPan', 'aTilt', 'aZoom', 'aR', 'aG', 'aB']){ const e = $('#m3_' + k); if (e) C[k] = e.value.trim().replace(/["\\]/g, '').slice(0, 40) || DEF[k]; } const f = $('#m3Free'); if (f) L.free = f.value; save(); }
  const benchN = () => { const s = ST.selObjs().filter(o => ST.typeOf(o).cat === 'lum' && numOf(o)), o = s[0] || lums().find(numOf); return o ? numOf(o) : 1; };
  const bench = n => [['Sélection', ['ClearSelection', 'Fixture ' + n], `L'appareil ${n} est sélectionné, seul.`], ['Intensité', ['At 50'], 'Sa valeur Dimmer passe à 50, en rouge (programmeur).'],
    ['Pan', [`Attribute "${C.aPan}" At Absolute Physical 45`], 'Le pan passe à 45 degrés.'], ['Tilt', [`Attribute "${C.aTilt}" At Absolute Physical 30`], 'Le tilt passe à 30 degrés.'],
    ['Rouge', [`Attribute "${C.aR}" At 100`, `Attribute "${C.aG}" At 0`, `Attribute "${C.aB}" At 0`], 'La couleur passe au rouge.'], ['Zoom', [`Attribute "${C.aZoom}" At Absolute Physical 20`], 'Le zoom passe à 20 degrés.'],
    ['Retirer le pan', [`Off Attribute "${C.aPan}"`], 'Le pan quitte le programmeur (il n\'est plus en rouge).'], ['Tout vider', ['ClearAll'], 'Sélection et programmeur vides.']];
  async function test(){ read(); log(`Essai du port ${O().port} vers ${O().host}…`); render(); let j; try { j = await (await fetch('/api/osc/probe', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ host: O().host, port: O().port }) })).json(); } catch (_){ j = { error: 'passerelle locale injoignable' }; }
    let t, bad = false; const Q = j.listeners;
    if (j.error){ bad = true; t = j.error; } else if (!j.local) t = `La console est sur un autre poste (${j.host}) : impossible de voir d'ici si un programme y écoute. Le message d'essai est ${j.sent ? 'parti' : 'resté ici'}.`;
    else if (Q && !Q.length){ bad = true; t = `AUCUN programme n'écoute sur le port UDP ${j.port} de ce poste : les commandes partent dans le vide. Dans grandMA3 : le port de la ligne OSC, « Enable Input » allumé, mode UDP.`; }
    else if (Q){ const who = Q.map(q => `${q.name || 'programme n° ' + q.pid} (à l'adresse ${q.addr})`).join(', '); bad = Q.length > 1 || !Q.some(q => /gma|grandma/i.test(q.name || '')); t = `Sur le port UDP ${j.port} de ce poste écoute : ${who}.` + (bad ? ' Ce n\'est pas grandMA3 seul : change de port des deux côtés.' : ' C\'est bien grandMA3.'); }
    else if (j.busy === false){ bad = true; t = `AUCUN programme n'écoute sur le port UDP ${j.port} de ce poste : les commandes partent dans le vide.`; } else t = `Un programme écoute sur le port UDP ${j.port} de ce poste (lequel : pas lisible sur ce système).`;
    L.test = { bad, t }; log('Essai : ' + t); render(); }
  function render(){ if (!L.open) return; const o = O(), Lm = lums(), nums = Lm.map(numOf).filter(Boolean), n0 = Lm.length - nums.length, dup = nums.length - new Set(nums).size, pc = window.ENG ? ENG.progCount() : { v: 0, f: 0 }, n = benchN();
    const ck = (k, l, tip) => `<label style="display:inline-flex;gap:5px;align-items:center;margin-right:14px" title="${esc(tip || '')}"><input type="checkbox" id="m3_${k}" ${C[k] ? 'checked' : ''}>${l}</label>`, tx = (k, w) => `<input class="inp mono" id="m3_${k}" value="${esc(C[k])}" style="width:${w || 120}px">`;
    const css = '<style>#m3Win table{width:100%;border-collapse:collapse;font-size:12px}#m3Win td,#m3Win th{padding:4px 6px;border-bottom:1px solid var(--line,#2a2f38);text-align:left;vertical-align:top}#m3Win th{color:var(--mute,#a3abb8);font-weight:500}#m3Log{max-height:150px;overflow:auto;background:var(--bg,#15171c);border:1px solid var(--line,#2a2f38);border-radius:8px;padding:8px;font:11px/1.45 ui-monospace,Menlo,Consolas,monospace;white-space:pre-wrap;word-break:break-all;margin:6px 0}#m3Win .mono{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px}</style>';
    let h = '<h1>Lien grandMA3 (OSC) : le programmeur suit</h1>';
    if (!LOCAL) h += `<div class="info">Cette fonction passe par la passerelle de la <b>version installée</b> de StageFactory : c'est elle qui parle à la console. Elle n'existe pas dans la version en ligne.</div><div class="btns"><button class="b on" data-a="close">Fermer</button></div>`;
    else h += `<div id="m3Win"><div class="sub">Ce que tu règles à la main dans StageFactory (le programmeur) part dans le programmeur de grandMA3 : intensité, couleur, pan, tilt, zoom. Clear ici vide aussi celui de grandMA3. Les appareils se retrouvent par leur numéro : envoie d'abord le projet en MVR. <b>Le canal est validé sur ta console (5 décembre 2026) ; ces commandes-ci ne le sont pas encore</b> : commence par le banc d'essai, plus bas, avec un seul appareil.</div>
      <div class="pf" style="align-items:center"><label for="m3Host" title="L'adresse IP de la console. grandMA3 onPC sur ce même ordinateur : 127.0.0.1">Console</label><span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><input class="inp" id="m3Host" value="${esc(o.host)}" style="width:140px" ${L.on ? 'disabled' : ''}><label for="m3Port" style="margin:0 -2px 0 6px">Port</label><input class="inp" id="m3Port" type="number" min="1024" max="65535" value="${o.port}" style="width:84px" ${L.on ? 'disabled' : ''}><label for="m3Prefix" style="margin:0 -2px 0 6px" title="Seulement si la ligne OSC de grandMA3 a un préfixe. Vide sinon.">Préfixe</label><input class="inp" id="m3Prefix" value="${esc(o.prefix)}" placeholder="vide" style="width:84px" ${L.on ? 'disabled' : ''}><button class="b" data-m3="test" title="Regarde quel programme écoute sur ce port de ce poste">Tester</button></span></div>
      ${L.test ? `<div class="info" id="m3Test" style="border:1px solid ${L.test.bad ? '#f0a23c' : 'var(--ok,#4fd18b)'}"><b>Essai du port</b> : ${esc(L.test.t)}</div>` : ''}
      <div class="pf" style="align-items:center"><label>Ce qui suit</label><span>${ck('dim', 'Intensité')}${ck('col', 'Couleur (rouge, vert, bleu)')}${ck('pos', 'Pan et tilt', 'Pour les lyres seulement')}${ck('zoom', 'Zoom')}${ck('sel', 'La sélection', 'La sélection de grandMA3 finit sur celle de StageFactory')}</span></div>
      ${L.on ? `<div class="info" id="m3On" style="border:1px solid var(--ok,#4fd18b)"><b>Suivi en marche</b> vers ${esc(o.host)}:${o.port}, adresse <span class="mono">${esc(addr())}</span> · ${L.sent} commande${L.sent > 1 ? 's' : ''} partie${L.sent > 1 ? 's' : ''}. L'OSC ne renvoie rien : regarde la console.</div>` : `<div class="info" id="m3How"><b>Dans grandMA3</b> : Menu → In &amp; Out → <b>OSC</b>, <b>Enable Input</b> allumé, une ligne sur le port ${o.port} avec <b>Receive Command</b> sur <b>Yes</b> (à refaire dans chaque nouveau show). « Echo Input » sur Yes montre ce qui arrive dans le System Monitor.</div>`}
      ${L.err ? `<div class="info" id="m3Err" style="border:1px solid #f0a23c">${esc(L.err)}</div>` : ''}
      ${n0 || dup ? `<div class="info" style="border:1px solid #f0a23c">${n0 ? `${n0} appareil${n0 > 1 ? 's' : ''} sans numéro : pas suivi${n0 > 1 ? 's' : ''}. ` : ''}${dup ? `${dup} numéro${dup > 1 ? 's' : ''} en double : la console ne saura pas lequel régler.` : ''}</div>` : ''}
      <div class="btns"><button class="b${L.on ? '' : ' on'}" data-m3="${L.on ? 'off' : 'on'}">${L.on ? 'Arrêter le suivi' : 'Suivre le programmeur'}</button><button class="b" data-m3="prog" title="Envoie maintenant tout ce que contient le programmeur de StageFactory" ${pc.v ? '' : 'disabled'}>Envoyer le programmeur (${pc.v} valeur${pc.v > 1 ? 's' : ''})</button><button class="b" data-m3="all" title="Copie dans le programmeur de grandMA3 l'état de chaque appareil numéroté : intensité, couleur, pan, tilt, zoom">Envoyer l'état complet (${nums.length})</button><button class="b" data-m3="clr" title="Envoie ClearAll : vide la sélection et le programmeur de grandMA3">Vider grandMA3</button></div>
      <h2 style="margin-top:14px">Banc d'essai : une commande à la fois</h2><div class="sub">À faire une fois, avec l'appareil ${n} (le premier sélectionné ici, sinon le premier numéroté). Envoie une ligne, regarde grandMA3, passe à la suivante. Si une ligne ne donne pas le résultat annoncé, copie le journal : c'est elle qu'il faut corriger.</div>
      <table id="m3Bench"><tr><th>Essai</th><th>Commande envoyée</th><th>Ce que grandMA3 doit montrer</th><th></th></tr>${bench(n).map((b, i) => `<tr><td>${b[0]}</td><td class="mono">${b[1].map(esc).join('<br>')}</td><td>${esc(b[2])}</td><td><button class="b" data-m3b="${i}">Envoyer</button></td></tr>`).join('')}
        <tr><td>Libre</td><td colspan="2"><input class="inp mono" id="m3Free" value="${esc(L.free)}" placeholder="n'importe quelle commande de grandMA3, par exemple : Go+ Sequence 1" style="width:100%;box-sizing:border-box"></td><td><button class="b" data-m3="free">Envoyer</button></td></tr></table>
      <details id="m3Adv" ${L.adv ? 'open' : ''} style="margin-top:10px"><summary style="cursor:pointer">Réglages à caler au premier essai (sens du pan et du tilt, noms des attributs)</summary>
        <div class="sub" style="margin-top:6px">Essai : une lyre suspendue, pan 0, tilt 45 dans StageFactory. Son faisceau doit partir vers la salle dans grandMA3 aussi. S'il part vers le lointain : coche « Inverser le tilt ». S'il part de côté : décalage du pan de 90, 180 ou −90. Puis pan 45 : il doit tourner du même côté, sinon coche « Inverser le pan ».</div>
        <div class="pf" style="align-items:center"><label>Pan</label><span style="font-size:12px">${ck('panInv', 'Inverser le pan')} décalage <input class="inp" id="m3_panOff" type="number" step="1" value="${+C.panOff || 0}" style="width:70px"> °</span></div>
        <div class="pf" style="align-items:center"><label>Tilt</label><span style="font-size:12px">${ck('tiltInv', 'Inverser le tilt')} décalage <input class="inp" id="m3_tiltOff" type="number" step="1" value="${+C.tiltOff || 0}" style="width:70px"> °</span></div>
        <div class="pf" style="align-items:center"><label title="Les noms des attributs dans grandMA3 (commande : List Attribute)">Attributs</label><span style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;font-size:12px">pan ${tx('aPan', 70)} tilt ${tx('aTilt', 70)} zoom ${tx('aZoom', 70)} rouge ${tx('aR', 105)} vert ${tx('aG', 105)} bleu ${tx('aB', 105)}</span></div></details>
      <div class="btns"><button class="b" data-m3="copy" ${L.log.length ? '' : 'disabled'}>Copier le journal</button><button class="b" data-m3="mvr" title="Envoyer le projet (MVR-xchange) et suivre les positions">MVR et positions…</button><button class="b" data-a="close">Fermer</button></div>
      ${L.log.length ? `<div id="m3Log">${esc(L.log.slice(-80).join('\n'))}</div>` : ''}
      <div class="sub">Fermer cette fenêtre n'arrête pas le suivi. Ce qui ne part pas encore : gobos, iris, prisme, couteaux, roue de couleurs, effets ; les mémoires (séquences) font l'objet d'un envoi à part.</div></div>`;
    const mine = !!$('#modal h1') && /Lien grandMA3/.test($('#modal h1').textContent), keep = mine ? [...document.querySelectorAll('#modal input[id]')].filter(i => i.type !== 'checkbox').map(i => [i.id, i.value, document.activeElement === i]) : [], sc = mine && $('#modal').firstElementChild ? $('#modal').firstElementChild.scrollTop : 0;
    ST.modal(css + h); const box = $('#modal').firstElementChild; box.style.width = 'min(940px, 96vw)'; box.scrollTop = sc; const lg = $('#m3Log'); if (lg) lg.scrollTop = lg.scrollHeight;
    for (const [id, val, foc] of keep){ const i = document.getElementById(id); if (!i || i.disabled) continue; i.value = val; if (foc){ i.focus(); try { i.setSelectionRange(val.length, val.length); } catch (_){ } } } }
  function open(){ L.open = true; render(); clearInterval(L.wt); L.wt = setInterval(() => { if (!shown()){ L.open = false; return clearInterval(L.wt); } const sig = [L.on, L.sent, L.err, L.log.length, window.ENG ? ENG.progCount().v : 0, benchN(), lums().length].join(); if (sig !== L.sig){ const f = document.activeElement; if (f && f.closest && f.closest('#modal') && /INPUT|SELECT/.test(f.tagName) && f.type !== 'checkbox') return; L.sig = sig; render(); } }, 700); }
  document.addEventListener('toggle', e => { if (e.target && e.target.id === 'm3Adv') L.adv = e.target.open; }, true);
  document.addEventListener('change', e => { if (L.open && e.target.closest && e.target.closest('#m3Win')){ read(); if (e.target.type === 'checkbox' || /^m3_(a|pan|tilt)/.test(e.target.id)) render(); } });
  document.addEventListener('click', async e => { const b = e.target.closest('#modal [data-m3], #modal [data-m3b]'); if (!b){ if (L.open && e.target.closest('#modal [data-a=close]')) L.open = false; return; } if (!L.open) return; read();
    if (b.dataset.m3b !== undefined){ const q = bench(benchN())[+b.dataset.m3b]; if (q){ await send(q[1]); L.selKey = null; } return render(); }
    const a = b.dataset.m3;
    if (a === 'on') return on(); if (a === 'off') return off(); if (a === 'test') return void test(); if (a === 'prog' || a === 'all'){ await push(a); return render(); }
    if (a === 'clr'){ await send(['ClearAll']); L.selKey = null; L.last.clear(); L.had = false; return render(); }
    if (a === 'free'){ const t = (L.free || '').trim().replace(/[\r\n]+/g, ' '); if (!t) return ST.toast('Écris d\'abord une commande.', true); await send([t]); L.selKey = null; return render(); }
    if (a === 'mvr'){ L.open = false; return window.MVRX ? MVRX.open() : null; }
    if (a === 'copy'){ try { await navigator.clipboard.writeText(L.log.join('\n')); ST.toast('Journal copié : colle-le dans un message.'); } catch (_){ ST.toast('Copie impossible : sélectionne le texte du journal à la main.', true); } } });
  window.MA3 = { open, on, off, push, plan, send, test, listOf, valsOf, maPan, maTilt, bench, C, L, DEF, isOpen: shown };
}
