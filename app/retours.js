// StageFactory — retours des testeurs (4.79.0, Alpha 1).
// « Aide → Signaler un problème » : le logiciel prépare un fichier .zip (rapport lisible, détail technique, projet en cours, image de la vue)
// que le testeur envoie lui-même. Rien ne part tout seul, aucun serveur, aucune collecte.
// « Aide → Parcours d'essai » : huit petites missions, chacune notée Réussi / Difficile / Bloqué avec un mot ; c'est à la fois la prise en main
// et le questionnaire de l'alpha. Les réponses partent dans le même fichier.
// Le journal des erreurs et des gestes vient de journal.js (chargé avant tout le reste).
export function initRetours(A, ST){
  const L = window.SFLOG || (window.SFLOG = { t0: Date.now(), errs: [], crumbs: [], err(){}, crumb(){}, texte(){ return ''; } });
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const $ = s => document.querySelector(s), enc = s => new TextEncoder().encode(s), p2 = n => String(n).padStart(2, '0');
  const cfg = () => window.SF_ALPHA || {};                                                                // alpha.json : { nom, contact, testeur, maj }
  const fermer = () => { const m = $('#modal'); if (m) m.style.display = 'none'; };

  // ------------------------------------------------------------------ ce que le rapport contient
  const gpu = () => { try { const gl = A.renderer.getContext(), x = gl.getExtension('WEBGL_debug_renderer_info'); return String(x ? gl.getParameter(x.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)); } catch (_){ return 'inconnue'; } };
  const ips = () => new Promise(r => { let n = 0; const t0 = performance.now(), f = () => { n++; performance.now() - t0 < 600 ? requestAnimationFrame(f) : r(Math.round(n / ((performance.now() - t0) / 1000))); }; requestAnimationFrame(f); setTimeout(() => r(0), 2500); });
  function stats(){ const S = ST.S || {}, by = {}; for (const o of S.objs || []){ let c = '?'; try { c = ST.typeOf(o).cat || '?'; } catch (_){ } by[c] = (by[c] || 0) + 1; }
    return { nom: S.name || '', objets: (S.objs || []).length, parMetier: by, supports: (S.sups || []).length, formes: (S.shapes || []).length, modules: Object.keys(S.ext || {}).filter(k => { const v = S.ext[k]; return v && (Array.isArray(v.bars) ? v.bars.length : Object.keys(v).length); }) }; }
  function info(){ const cq = window.SF_COQUE, q = $('#qual'); return {
    logiciel: 'StageFactory ' + (A.version || ''), edition: cfg().nom || '', quand: new Date().toISOString(),
    support: cq ? 'application installée (' + (cq.plateforme || '?') + ', Chromium ' + String(cq.chromium || '').split('.')[0] + ')' : window.SF_WEB ? 'version web' : 'navigateur',
    navigateur: navigator.userAgent, langue: navigator.language || '', carteGraphique: gpu(),
    ecran: screen.width + ' × ' + screen.height + ' (×' + (window.devicePixelRatio || 1) + ')', fenetre: innerWidth + ' × ' + innerHeight,
    disposition: window.PANELS && PANELS.on ? 'panneaux' : 'anciennes fenêtres', qualite: q ? q.value : '', spectacle: !!A.live,
    modulesCharges: A.store.get('plugins', []) || [], ouvertDepuis: Math.round((Date.now() - L.t0) / 1000),
    memoire: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null }; }
  // 4.80 : le réseau et les sources en direct, pour qu'un retour du genre « je ne reçois pas le sACN » ou « le NDI ne marche pas » dise de lui-même ce que le logiciel voyait
  function reseau(){ const out = { dmx: null, sources: [] };
    try { const X = window.DMX; if (X){ const i = X.D.info; out.dmx = { etat: X.D.state, reglages: { on: !!X.P.on, sacn: X.P.sacn, artOff: X.P.artOff }, artnet: i ? i.artnet : null, sacn: i ? i.sacn : null, cartes: i ? i.ifaces : [], emetteurs: i ? i.sources : [], universRecus: [...X.U.keys()].sort((a, b) => a - b) }; } } catch (_){ }
    try { for (const [id, m] of ST.MEDIA){ const o = ST.byId(id); out.sources.push({ objet: o ? (o.name || '') : id, genre: m.live || m.kind || '?', nom: m.label || m.file || '', signal: m.live === 'ndi' ? !!(m.st && m.st.sig) : !!(m.el && (m.el.videoWidth || m.el.naturalWidth || m.el.width)), erreur: (m.st && m.st.err) || '' }); } } catch (_){ }
    return out; }
  const NOTE = { ok: 'RÉUSSI', dur: 'DIFFICILE', ko: 'BLOQUÉ' };
  function texte(d){ const i = d.info, s = d.projet, o = [], T = (t, c) => { o.push('', t, c.repeat(t.length)); };
    o.push('RETOUR STAGEFACTORY', '===================', `${i.logiciel}${i.edition ? ' (' + i.edition + ')' : ''} — ${i.support}`, `Date : ${i.quand.slice(0, 16).replace('T', ' ')} UTC`, `Carte graphique : ${i.carteGraphique}`,
      `Écran : ${i.ecran} · fenêtre : ${i.fenetre} · rythme d'affichage : ${d.ips || '?'} images/s`, `Disposition : ${i.disposition} · qualité : ${i.qualite || '?'} · mode spectacle : ${i.spectacle ? 'oui' : 'non'}`,
      `Modules chargés : ${i.modulesCharges.join(', ') || 'aucun'} · ouvert depuis ${Math.round(i.ouvertDepuis / 60)} min${i.memoire ? ' · mémoire : ' + i.memoire + ' Mo' : ''}`);
    T('CE QUE DIT LE TESTEUR', '-'); o.push(d.message || '(rien)');
    if (d.parcours && d.parcours.length){ T('PARCOURS D\'ESSAI', '-'); d.parcours.forEach((m, k) => o.push(`${k + 1}. ${m.titre} : ${m.note ? NOTE[m.note] : 'pas noté'}${m.detecte ? ' · fait (vu par le logiciel)' : ''}${m.duree ? ' · ' + Math.max(1, Math.round(m.duree / 60)) + ' min' : ''}${m.mot ? '\n   « ' + m.mot + ' »' : ''}`)); }
    T('PROJET', '-'); o.push(`« ${s.nom || 'sans nom'} » : ${s.objets} objet${s.objets > 1 ? 's' : ''}${s.objets ? ' (' + Object.entries(s.parMetier).map(([k, v]) => ({ lum: 'lumière', son: 'son', vid: 'vidéo', str: 'scène et structure' }[k] || k) + ' ' + v).join(', ') + ')' : ''}, ${s.supports} pont${s.supports > 1 ? 's' : ''}, perche${s.supports > 1 ? 's' : ''} ou accroche${s.supports > 1 ? 's' : ''}, ${s.formes} forme${s.formes > 1 ? 's' : ''} dessinée${s.formes > 1 ? 's' : ''}${s.modules.length ? ', données de modules : ' + s.modules.join(', ') : ''}`, d.avecProjet ? 'Le projet est joint : projet.sfproj' : 'Le projet n\'est pas joint.');
    if (d.reseau){ const x = d.reseau.dmx, sa = x && x.sacn, rx = sa && sa.rx; T('RÉSEAU ET SOURCES EN DIRECT', '-');
      o.push(!x ? 'DMX : pas de réception dans cette version (page en ligne).' : x.etat !== 'ok' ? `DMX : passerelle ${x.etat === 'absent' ? 'absente (version en ligne)' : 'non connectée (' + x.etat + ')'}.` : `DMX : passerelle connectée · Art-Net port ${x.artnet ? x.artnet.port + (x.artnet.ok ? ' ouvert' : ' FERMÉ (' + (x.artnet.err || '?') + ')') : '?'} · sACN port ${sa ? sa.port + (sa.ok ? ' ouvert' : ' FERMÉ (' + (sa.err || '?') + ')') : '?'}`);
      if (x && x.etat === 'ok'){ o.push(`sACN : univers saisis « ${x.reglages.sacn} »${sa && sa.uni ? ', écoutés : ' + (sa.uni.join(', ') || 'aucun') + ' sur ' + (sa.cartes || 0) + ' carte(s) réseau' + (sa.refus ? ', ' + sa.refus + ' abonnement(s) refusé(s)' : '') : ''}${rx ? ` · reçu : ${rx.data} trame(s) de données, ${rx.sync} de synchronisation, ${rx.annonce} annonce(s), ${rx.autre} illisible(s)` : ''}`);
        o.push(`Cartes réseau du poste : ${(x.cartes || []).join(', ') || 'aucune'} · émetteurs vus : ${(x.emetteurs || []).map(q => q.ip + ' (' + q.proto + (q.name ? ', ' + q.name : '') + ')').join(', ') || 'aucun'} · univers reçus : ${x.universRecus.join(', ') || 'aucun'} · les consoles pilotent : ${x.reglages.on ? 'oui' : 'non'}`);
        if (sa && sa.annonces && sa.annonces.length) o.push('Émetteurs sACN annoncés : ' + sa.annonces.map(q => `${q.name || q.ip} (${q.ip}) univers ${q.unis.join(', ')}`).join(' · ')); }
      o.push(d.reseau.sources.length ? 'Sources en direct et fichiers : ' + d.reseau.sources.map(q => `« ${q.objet} » ${q.genre}${q.nom ? ' « ' + q.nom + ' »' : ''} : ${q.signal ? 'image reçue' : 'PAS D\'IMAGE' + (q.erreur ? ' (' + q.erreur + ')' : '')}`).join(' · ') : 'Sources en direct : aucune.'); }
    T(`ERREURS NOTÉES PAR LE LOGICIEL (${d.erreurs.length})`, '-'); if (!d.erreurs.length) o.push('aucune'); d.erreurs.forEach(e => o.push(`${e.t} s  [${e.k}]${e.n > 1 ? ' ×' + e.n : ''}  ${e.m}${e.w ? '  (' + e.w + ')' : ''}`));
    T('DERNIERS GESTES', '-'); if (!d.gestes.length) o.push('aucun'); d.gestes.forEach(c => o.push(`${c.t} s  ${c.x}`));
    return o.join('\r\n') + '\r\n'; }
  async function donnees(o){ return { format: 'stagefactory-retour', formatVersion: 1, info: info(), ips: await ips(), message: String(o.message || '').trim().slice(0, 6000), parcours: TOUR.resume(), projet: stats(), avecProjet: !!o.projet, reseau: reseau(), erreurs: L.errs.slice(), gestes: L.crumbs.slice(-60) }; }
  // le fichier : une archive ordinaire, lisible sans StageFactory (rapport.txt), que l'on joint à un message
  async function fichier(o){ const d = await donnees(o), z = await ST.zipLib(), F = { 'rapport.txt': enc(texte(d)), 'rapport.json': enc(JSON.stringify(d, null, 1)) };
    if (o.projet){ try { const p = await window.FILES.pack(); F['projet.sfproj'] = p.bytes; } catch (e){ L.err('retour', 'projet non joint : ' + (e && e.message || e)); } }
    if (o.image){ try { const u = A.snapshot(), b = atob(u.split(',')[1]), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); F['vue.png'] = a; } catch (e){ L.err('retour', 'image non jointe : ' + (e && e.message || e)); } }
    const n = new Date(), nom = `retour-stagefactory-${n.getFullYear()}-${p2(n.getMonth() + 1)}-${p2(n.getDate())}-${p2(n.getHours())}${p2(n.getMinutes())}.zip`;
    return { nom, bytes: z.zipSync(F, { level: 6 }), d }; }

  // ------------------------------------------------------------------ la fenêtre « Signaler un problème » / « Préparer mon retour »
  const dest = () => cfg().contact ? ` à <b>${esc(cfg().contact)}</b>` : ' à la personne qui t\'a invité à essayer StageFactory';
  function dialog(o){ o = o || {}; const s = stats(), fait = TOUR.resume().filter(m => m.note).length; L.crumb('retour : fenêtre ouverte');
    ST.modal(`<h1>${o.tour ? 'Préparer mon retour' : 'Signaler un problème'}</h1>
      <div class="sub">Le logiciel prépare un fichier, que tu envoies toi-même${dest()}. Rien ne part tout seul.</div>
      <textarea id="rtMsg" style="width:100%;box-sizing:border-box;height:120px;min-height:80px;resize:vertical;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:7px;padding:8px;font-family:inherit;font-size:12.5px;line-height:1.5" placeholder="${o.tour ? 'Un mot sur ton essai : ce qui t\'a plu, ce qui t\'a manqué, ce que tu utiliserais vraiment.' : 'Que faisais-tu ? Que s\'est-il passé ? Qu\'attendais-tu à la place ?'}"></textarea>
      <label style="display:block;font-size:12px;margin:8px 0 3px;cursor:pointer"><input type="checkbox" id="rtProj" checked> Joindre le projet en cours (${s.objets} objet${s.objets > 1 ? 's' : ''})</label>
      <label style="display:block;font-size:12px;margin:3px 0 8px;cursor:pointer"><input type="checkbox" id="rtShot" checked> Joindre une image de la vue 3D</label>
      <div class="info">Le fichier contient aussi la version du logiciel, ton système et ta carte graphique, les erreurs notées par le logiciel (${L.errs.length}), tes derniers gestes dans les menus et les outils${fait ? `, et tes réponses au parcours d'essai (${fait} mission${fait > 1 ? 's' : ''})` : ''}. Ni nom ni adresse, sauf si tu les écris toi-même.</div>
      <div class="btns"><button class="b on" data-rt="faire">Préparer le fichier</button><button class="b" data-rt="voir">Voir ce qu'il contient</button><button class="b" data-rt="fermer">Annuler</button></div>`);
    setTimeout(() => $('#rtMsg')?.focus(), 30); }
  const saisie = () => ({ message: $('#rtMsg')?.value || '', projet: !!$('#rtProj')?.checked, image: !!$('#rtShot')?.checked });
  async function faire(){ const o = saisie(); try { const f = await fichier(o); await ST.saveFile(f.nom, f.bytes); L.crumb('retour : fichier préparé');
      const c = cfg().contact, mo = (f.bytes.length / 1048576).toFixed(1).replace('.', ','), sujet = encodeURIComponent('Retour StageFactory ' + (A.version || '')), corps = encodeURIComponent('Bonjour,\n\nVoici mon retour sur StageFactory. Le fichier ' + f.nom + ' est en pièce jointe.\n\n');
      ST.modal(`<h1>Fichier prêt</h1><div class="sub"><b>${esc(f.nom)}</b> (${mo} Mo) vient d'être enregistré, en général dans tes téléchargements.</div>
        <div class="info" style="font-size:12px">Envoie-le en pièce jointe${dest()}. Merci : c'est ce qui fait avancer le logiciel.</div>
        <div class="btns">${c ? `<a class="b on" style="text-decoration:none" target="_blank" rel="noopener" href="mailto:${esc(c)}?subject=${sujet}&body=${corps}">Écrire le message</a>` : ''}<button class="b" data-rt="fermer">Fermer</button></div>`); return f;
    } catch (e){ console.error(e); ST.toast('Le fichier de retour n\'a pas pu être préparé : ' + (e && e.message || e), true); } }
  async function voir(){ const o = saisie(), d = await donnees(o); ST.modal(`<h1>Contenu du rapport</h1><div class="sub">C'est le fichier rapport.txt.${o.projet ? ' Le projet (projet.sfproj)' + (o.image ? ' et l\'image de la vue (vue.png) sont joints' : ' est joint') + ' à côté.' : o.image ? ' L\'image de la vue (vue.png) est jointe à côté.' : ''}</div>
      <textarea readonly style="width:100%;box-sizing:border-box;min-height:300px;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:7px;padding:8px;font:11.5px/1.5 'JetBrains Mono',monospace">${esc(texte(d))}</textarea>
      <div class="btns"><button class="b on" data-rt="retourDlg">Revenir</button><button class="b" data-rt="fermer">Fermer</button></div>`); VU = o; }
  let VU = null;

  // ------------------------------------------------------------------ le parcours d'essai
  const cat = c => (ST.S.objs || []).filter(o => { try { return ST.typeOf(o).cat === c; } catch (_){ return false; } });
  const nomType = re => (ST.S.objs || []).filter(o => { try { const t = ST.typeOf(o); return re.test((t.id || '') + ' ' + (t.name || '') + ' ' + (t.kind || '')); } catch (_){ return false; } });
  const geste = re => L.crumbs.some(c => re.test(c.x));
  const M = [
    { id: 'scene', t: 'Monter la scène', but: 'Une scène de 8 m par 6, à 1 m de haut.', pas: ['Onglet <b>Scène</b>, outil « Scène en praticables… ».', 'Garder 8 × 6 m, choisir la hauteur 100 cm, puis « Créer ».', 'Tourner autour dans la vue 3D : glisser pour tourner, molette pour zoomer.'], ok: () => nomType(/pratic|deck/i).length >= 4 },
    { id: 'pont', t: 'Poser un pont de face', but: 'Un pont de 8 m, à 6 m de haut, devant la scène.', pas: ['Onglet <b>Rigging</b>, outil « Pont » : mettre « Hauteur sous pont » à 6 m dans la barre de l\'outil.', 'Cliquer un bout, puis l\'autre, devant la scène : environ 8 m.', 'Échap pour terminer. Les moteurs arrivent avec le pont.'], ok: () => (ST.S.sups || []).some(q => q.kind === 'truss') },
    { id: 'projos', t: 'Accrocher six projecteurs', but: 'Six projecteurs identiques sur le pont, au même écartement.', pas: ['Onglet <b>Lumière</b>, outil « Projecteur » : choisir un projecteur dans la bibliothèque, en bas.', 'Tirer une ligne le long du pont : six appareils au même écartement.', 'Vérifier dans la vue 3D qu\'ils sont accrochés sous le pont.'], ok: () => cat('lum').length >= 6 },
    { id: 'patch', t: 'Patcher et allumer', but: 'Chaque projecteur a son adresse DMX, et la scène est éclairée.', pas: ['Outil « Patch DMX automatique ».', 'Bouton <b>Spectacle</b> : la salle passe au noir, les faisceaux apparaissent.', 'Outil « Pupitre lumière » : monter l\'intensité, changer une couleur.'], ok: () => cat('lum').filter(o => o.addr > 0).length >= 6 && !!A.live },
    { id: 'son', t: 'Sonoriser', but: 'Une enceinte de chaque côté de la scène, et la carte du niveau sonore.', pas: ['Onglet <b>Son</b>, outil « Enceinte » : en poser une à jardin, une à cour.', 'Outil « Carte de pression sonore » : le niveau s\'affiche dans la salle.'], ok: () => cat('son').length >= 2 },
    { id: 'video', t: 'Projeter une image', but: 'Un écran au lointain, un vidéoprojecteur qui le vise.', pas: ['Onglet <b>Vidéo</b>, outil « Écran » : le poser au fond de la scène.', 'Outil « Vidéoprojecteur » : en choisir un dans la bibliothèque, le poser face à l\'écran et l\'orienter (inspecteur, à droite).', 'Regarder le gabarit d\'image sur le plan.'], ok: () => cat('vid').length >= 2 },
    { id: 'plan', t: 'Sortir le plan', but: 'Un PDF du plan, bon à envoyer.', pas: ['Menu <b>Fichier → Publier en PDF…</b>', 'Choisir le format, relire le cartouche, enregistrer.', 'Ouvrir le PDF : l\'enverrais-tu tel quel à une compagnie ?'], ok: () => geste(/^(menu|outil) : (pubPdf|kpub)$/) },
    { id: 'fichier', t: 'Enregistrer et rouvrir', but: 'Retrouver ton projet après avoir fermé.', pas: ['Menu <b>Fichier → Enregistrer le projet</b> (Ctrl+S).', '<b>Fichier → Nouveau projet…</b>, puis rouvrir le tien depuis <b>Fichier → Récent</b>.', 'Tout est-il revenu à sa place ?'], ok: () => geste(/^menu : save$/) && geste(/^menu : rec_/) }];
  const etat = () => { const e = A.store.get('parcours', null); return e && typeof e === 'object' ? Object.assign({ r: {}, at: M[0].id, open: false, plie: false, pos: null }, e) : { r: {}, at: M[0].id, open: false, plie: false, pos: null }; };
  let E = etat(), el = null, tick = null, depuis = Date.now();
  const garde = () => A.store.set('parcours', E), rep = id => E.r[id] || (E.r[id] = { v: '', c: '', s: 0, d: false });
  const TOUR = {
    missions: M,
    resume: () => M.map(m => { const r = E.r[m.id] || {}; return { id: m.id, titre: m.t, note: r.v || '', mot: r.c || '', duree: r.s || 0, detecte: !!r.d }; }).filter(m => m.note || m.mot || m.detecte),
    open(){ E.open = true; E.plie = false; garde(); dessiner(); L.crumb('parcours : ouvert'); }, close(){ E.open = false; garde(); if (el) el.remove(); el = null; clearInterval(tick); tick = null; },
    reset(){ E = { r: {}, at: M[0].id, open: E.open, plie: false, pos: E.pos }; garde(); dessiner(); }, state: () => E };
  const temps = () => { const r = rep(E.at); r.s = (r.s || 0) + Math.round((Date.now() - depuis) / 1000); depuis = Date.now(); };          // temps passé sur la mission en cours
  function detecter(){ if (!el || E.plie) return; const m = M.find(x => x.id === E.at); if (!m) return; let ok = false; try { ok = !!m.ok(); } catch (_){ } const r = rep(m.id); if (ok && !r.d){ r.d = true; garde(); dessiner(); } }
  function css(){ if ($('#trCss')) return; const s = document.createElement('style'); s.id = 'trCss'; s.textContent = `
    #tour{position:fixed;left:74px;bottom:38px;width:326px;max-height:min(76vh,640px);z-index:19;background:var(--panel);border:1px solid var(--line);border-radius:10px;box-shadow:0 14px 40px rgba(0,0,0,.55);display:flex;flex-direction:column;font-size:12px;color:var(--ink)}
    #tour .trH{display:flex;align-items:center;gap:8px;padding:8px 10px;cursor:move;border-bottom:1px solid var(--line);user-select:none} #tour.plie .trH{border-bottom:0}
    #tour .trH b{flex:1;font-size:12.5px} #tour .trH span{color:var(--accent);font-weight:600} #tour .trH button{all:unset;cursor:pointer;width:20px;height:20px;text-align:center;border-radius:5px;color:var(--mute);font-size:14px;line-height:20px} #tour .trH button:hover{background:var(--raised);color:var(--ink)}
    #tour .trB{overflow:auto;padding:8px 10px 10px} #tour.plie .trB{display:none}
    #tour .trD{display:flex;gap:5px;margin-bottom:9px} #tour .trM{all:unset;cursor:pointer;flex:1;height:22px;border-radius:6px;border:1px solid var(--line);text-align:center;line-height:22px;font-size:11px;color:var(--mute)} #tour .trM:hover{border-color:var(--line2);color:var(--ink)}
    #tour .trM.ok{background:rgba(79,209,139,.18);border-color:var(--ok);color:var(--ok)} #tour .trM.dur{background:var(--accsoft);border-color:var(--accent);color:var(--accent)} #tour .trM.ko{background:rgba(229,72,77,.18);border-color:#e5484d;color:#e5484d} #tour .trM.cur{outline:2px solid var(--ink);outline-offset:1px;color:var(--ink)}
    #tour .trC h4{margin:0 0 2px;font-size:13px} #tour .trC .but{color:var(--mute);margin:0 0 6px} #tour .trC ol{margin:0 0 6px;padding-left:18px;line-height:1.55}
    #tour .trC .vu{color:var(--ok);font-size:11.5px;margin:0 0 6px} #tour .trN{display:flex;gap:5px;margin:6px 0} #tour .trN .b{flex:1;text-align:center} #tour .trN .b.ok.on{border-color:var(--ok);color:var(--ok)} #tour .trN .b.ko.on{border-color:#e5484d;color:#e5484d}
    #tour textarea{width:100%;box-sizing:border-box;min-height:44px;resize:vertical;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px;font-family:inherit;font-size:12px;line-height:1.45;height:52px}
    #tour .trF{display:flex;gap:5px;margin-top:8px;align-items:center} #tour .trF .b.on{flex:1;text-align:center}`; document.head.appendChild(s); }
  function dessiner(){ if (!E.open){ if (el) el.remove(); el = null; return; } css(); if (!el){ el = document.createElement('div'); el.id = 'tour'; document.body.appendChild(el); glisser(); depuis = Date.now(); }
    if (!tick) tick = setInterval(detecter, 1500);
    el.classList.toggle('plie', !!E.plie); if (E.pos){ el.style.left = Math.max(0, Math.min(innerWidth - 80, E.pos[0])) + 'px'; el.style.top = Math.max(0, Math.min(innerHeight - 40, E.pos[1])) + 'px'; el.style.bottom = 'auto'; }
    const fait = M.filter(m => (E.r[m.id] || {}).v).length, k = Math.max(0, M.findIndex(m => m.id === E.at)), m = M[k], r = rep(m.id), mot = el.querySelector('#trMot'), garderMot = mot && mot.dataset.id === m.id && document.activeElement === mot;
    if (garderMot){ el.querySelector('.trH span').textContent = fait + ' / ' + M.length; el.querySelectorAll('.trN .b').forEach(b => b.classList.toggle('on', b.dataset.v === r.v)); const pm = el.querySelector('.trM.cur'); if (pm) pm.className = 'trM ' + (r.v || '') + ' cur'; return; }                    // on ne redessine pas sous les doigts de quelqu'un qui écrit
    el.innerHTML = `<div class="trH"><b>Parcours d'essai</b><span>${fait} / ${M.length}</span><button data-rt="plier" title="${E.plie ? 'Déplier' : 'Replier'}">${E.plie ? '▴' : '▾'}</button><button data-rt="clore" title="Fermer (Aide → Parcours d'essai pour y revenir)">×</button></div>
      <div class="trB"><div class="trD">${M.map((x, i) => `<button class="trM ${(E.r[x.id] || {}).v || ''}${x.id === m.id ? ' cur' : ''}" data-rt="aller" data-id="${x.id}" title="${i + 1}. ${esc(x.t)}">${i + 1}</button>`).join('')}</div>
        <div class="trC"><h4>${k + 1}. ${esc(m.t)}</h4><div class="but">${esc(m.but)}</div><ol>${m.pas.map(p => `<li>${p}</li>`).join('')}</ol>${r.d ? '<div class="vu">✓ Fait : le logiciel l\'a vu.</div>' : ''}
          <div class="trN"><button class="b ok${r.v === 'ok' ? ' on' : ''}" data-rt="note" data-v="ok">Réussi</button><button class="b${r.v === 'dur' ? ' on' : ''}" data-rt="note" data-v="dur">Difficile</button><button class="b ko${r.v === 'ko' ? ' on' : ''}" data-rt="note" data-v="ko">Bloqué</button></div>
          <textarea id="trMot" data-id="${m.id}" placeholder="Un mot : ce qui t'a gêné, ce que tu cherchais, ce qui manque.">${esc(r.c || '')}</textarea>
          <div class="trF">${k < M.length - 1 ? '<button class="b on" data-rt="suite">Mission suivante</button><button class="b" data-rt="bilan" title="Quand tu veux, même sans avoir tout fait">Mon retour…</button>' : '<button class="b on" data-rt="bilan">Préparer mon retour</button>'}</div></div></div>`; }
  function glisser(){ let g = null; el.addEventListener('pointerdown', e => { if (!e.target.closest('.trH') || e.target.closest('button')) return; const b = el.getBoundingClientRect(); g = [e.clientX - b.left, e.clientY - b.top]; el.setPointerCapture(e.pointerId); });
    el.addEventListener('pointermove', e => { if (!g) return; E.pos = [e.clientX - g[0], e.clientY - g[1]]; el.style.left = Math.max(0, Math.min(innerWidth - 80, E.pos[0])) + 'px'; el.style.top = Math.max(0, Math.min(innerHeight - 40, E.pos[1])) + 'px'; el.style.bottom = 'auto'; });
    const fin = e => { if (!g) return; g = null; try { el.releasePointerCapture(e.pointerId); } catch (_){ } garde(); }; el.addEventListener('pointerup', fin); el.addEventListener('pointercancel', fin);
    el.addEventListener('input', e => { if (e.target.id === 'trMot'){ rep(e.target.dataset.id).c = e.target.value.slice(0, 1500); garde(); } });
    for (const t of ['keydown', 'keyup', 'keypress', 'wheel', 'contextmenu']) el.addEventListener(t, e => e.stopPropagation()); }                   // écrire dans le parcours ne déclenche aucun raccourci du logiciel

  addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-rt]'); if (!b) return; const a = b.dataset.rt;
    if (a === 'fermer') return fermer(); if (a === 'faire') return void faire(); if (a === 'voir') return void voir();
    if (a === 'retourDlg'){ const o = VU || {}; dialog(); setTimeout(() => { if ($('#rtMsg')) $('#rtMsg').value = o.message || ''; if ($('#rtProj')) $('#rtProj').checked = o.projet !== false; if ($('#rtShot')) $('#rtShot').checked = o.image !== false; }, 40); return; }
    if (a === 'plier'){ E.plie = !E.plie; garde(); return dessiner(); } if (a === 'clore') return TOUR.close();
    if (a === 'aller'){ temps(); E.at = b.dataset.id; garde(); return dessiner(); }
    if (a === 'suite'){ temps(); const k = M.findIndex(m => m.id === E.at); E.at = M[Math.min(M.length - 1, k + 1)].id; garde(); return dessiner(); }
    if (a === 'note'){ temps(); const r = rep(E.at); r.v = r.v === b.dataset.v ? '' : b.dataset.v; garde(); L.crumb('parcours : ' + E.at + ' = ' + (r.v || 'pas noté')); return dessiner(); }
    if (a === 'bilan'){ temps(); garde(); return dialog({ tour: true }); } });

  const R = { dialog, fichier, donnees, texte, info, stats, tour: TOUR, cfg };
  window.RETOURS = R; if (E.open) setTimeout(dessiner, 900);
  return R;
}
