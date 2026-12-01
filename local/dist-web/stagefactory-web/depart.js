// StageFactory — premier lancement (4.79.0, Alpha 1).
// Le logiciel s'ouvre toujours sur un projet vide. Par-dessus, une carte de départ qui ne bloque rien : un clic à côté, Échap ou n'importe quel
// choix la referme. Elle dit par où commencer (projet vide, ouvrir, récents, démonstration), propose le parcours d'essai, et annonce
// une nouvelle version quand il y en a une. « Afficher au démarrage » se décoche ; Aide → Écran de départ la rouvre.
// Les réglages de l'alpha (nom de l'édition, adresse de contact, page « devenir testeur », adresse de vérification des versions) sont dans alpha.json.
export function initDepart(A, ST){
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), $ = s => document.querySelector(s);
  const cfg = () => window.SF_ALPHA || {};
  // la carte s'affiche au démarrage tant qu'on ne l'a pas décochée — sauf dans un navigateur ou une fenêtre pilotés par un outil d'essai, où elle couvrirait les clics (là, il faut la demander : onex.depart = true)
  const veut = () => A.store.get('depart', !(navigator.webdriver || (window.SF_COQUE && window.SF_COQUE.essai))) !== false;
  let el = null, maj = null;
  const charge = fetch('alpha.json', { cache: 'no-store' }).then(r => r.ok ? r.json() : {}).catch(() => ({})).then(c => { window.SF_ALPHA = Object.assign({}, c && typeof c === 'object' ? c : {}, window.SF_ALPHA || {}); return window.SF_ALPHA; });
  const pret = async () => { for (let i = 0; i < 1500 && !(window.STAGE && window.WS && $('#loader') && $('#loader').style.display === 'none'); i++) await new Promise(r => setTimeout(r, 100)); };
  const plus = (a, b) => { const x = String(a).split('.').map(n => parseInt(n, 10) || 0), y = String(b).split('.').map(n => parseInt(n, 10) || 0); for (let i = 0; i < 3; i++){ if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0); } return false; };          // a plus récent que b ?

  function css(){ if ($('#dpCss')) return; const s = document.createElement('style'); s.id = 'dpCss'; s.textContent = `
    #depart{position:fixed;inset:0;z-index:28;background:rgba(8,9,12,.42);display:flex;align-items:center;justify-content:center;padding:16px}
    #depart .dpC{width:min(820px,96vw);max-height:92vh;overflow:auto;background:var(--panel);border:1px solid var(--line);border-radius:14px;box-shadow:0 22px 70px rgba(0,0,0,.6);padding:18px 20px 12px;color:var(--ink)}
    #depart .dpT{display:flex;align-items:center;gap:12px;margin-bottom:12px} #depart .dpT img{height:34px;border-radius:6px} #depart .dpT b{font-size:17px} #depart .dpT span{color:var(--mute);font-size:12px;display:block}
    #depart .dpT button{all:unset;margin-left:auto;cursor:pointer;width:26px;height:26px;text-align:center;line-height:26px;border-radius:6px;color:var(--mute);font-size:17px} #depart .dpT button:hover{background:var(--raised);color:var(--ink)}
    #depart .dpG{display:grid;grid-template-columns:repeat(3,1fr);gap:14px} @media(max-width:700px){#depart .dpG{grid-template-columns:1fr}}
    #depart h3{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);margin:0 0 6px;font-weight:600}
    #depart .dpB{all:unset;box-sizing:border-box;display:block;width:100%;cursor:pointer;border:1px solid var(--line);border-radius:9px;padding:8px 10px;margin-bottom:6px} #depart .dpB:hover,#depart .dpB:focus-visible{border-color:var(--accent);background:var(--raised)}
    #depart .dpB b{display:block;font-size:12.5px} #depart .dpB span{display:block;color:var(--mute);font-size:11px;line-height:1.4;margin-top:1px} #depart .dpB.fort b{color:var(--accent)}
    #depart .dpV{color:var(--mute);font-size:11.5px;line-height:1.5;padding:4px 2px}
    #depart .dpS{margin-top:8px;border:1px solid var(--accent);border-radius:9px;padding:8px 11px;font-size:12px;line-height:1.5;display:flex;gap:12px;align-items:center} #depart .dpS div{flex:1} #depart .dpS a{text-decoration:none;white-space:nowrap}
    #depart .dpF{display:flex;align-items:center;gap:14px;margin-top:10px;padding-top:9px;border-top:1px solid var(--line);font-size:11px;color:var(--mute)} #depart .dpF label{cursor:pointer;display:flex;align-items:center;gap:6px} #depart .dpF span{margin-left:auto}
    #depart .dpF a{color:var(--mute);cursor:pointer;text-decoration:underline} #majPill{cursor:pointer;color:var(--accent);font-weight:600;white-space:nowrap;margin-right:10px} #majPill:hover{text-decoration:underline}`; document.head.appendChild(s); }
  const bouton = (a, t, d, x) => `<button class="dpB${x && x.fort ? ' fort' : ''}" data-dp="${a}"${x && x.c ? ` data-c="${esc(x.c)}"` : ''}${x && x.n !== undefined ? ` data-n="${x.n}"` : ''}><b>${t}</b><span>${d}</span></button>`;
  function show(){ css(); hide(); const R = (window.FILES ? FILES.recents() : []).slice(0, 4), web = !!window.SF_WEB, ed = cfg().nom, url = cfg().testeur || (window.SF_WEB && SF_WEB.url) || '';
    el = document.createElement('div'); el.id = 'depart';
    el.innerHTML = `<div class="dpC" role="dialog" aria-label="Écran de départ"><div class="dpT"><img src="icon.png" alt=""><div><b>StageFactory</b><span>${esc(A.version || '')}${ed ? ' · ' + esc(ed) : ''}${web ? ' · version web' : ''}</span></div><button data-dp="x" title="Fermer (Échap)">×</button></div>
      <div class="dpG"><div><h3>Commencer</h3>
          ${bouton('x', 'Projet vide', 'La page blanche qui t\'attend derrière cette carte.', { fort: 1 })}
          ${bouton('cmd', 'Nouveau projet…', 'Un nom, et un lieu : vide, dimensions, plein air.', { c: 'new' })}
          ${bouton('cmd', 'Ouvrir un fichier…', 'Un projet .sfproj, un plan, un modèle 3D.', { c: 'open' })}
          ${bouton('cmd', 'Ouvrir la démonstration', 'Une salle équipée, à passer en mode spectacle.', { c: 'demo' })}</div>
        <div><h3>Reprendre</h3>
          ${bouton('cmd', 'Le dernier projet', 'Là où tu t\'es arrêté la dernière fois.', { c: 'resume' })}
          ${R.length ? R.map((r, i) => bouton('rec', esc(r.name), new Date(r.t).toLocaleDateString('fr-CH', { day: 'numeric', month: 'long' }), { n: i })).join('') : '<div class="dpV">Les projets que tu enregistres apparaîtront ici.</div>'}</div>
        <div><h3>Découvrir</h3>
          ${bouton('tour', 'Parcours d\'essai', 'Huit missions, 45 minutes : la meilleure prise en main.', { fort: 1 })}
          ${bouton('cmd', 'Créer ta salle depuis ses plans…', 'Un PDF ou un DXF, quelques cotes, et le lieu est là.', { c: 'venue' })}
          ${bouton('cmd', 'Raccourcis clavier', 'Les gestes de la souris et les touches utiles.', { c: 'keys' })}</div></div>
      ${maj ? `<div class="dpS"><div><b>Nouvelle version disponible : ${esc(maj.version)}${maj.nom ? ' (' + esc(maj.nom) + ')' : ''}.</b>${maj.notes ? ' ' + esc(maj.notes) : ''}</div>${maj.url ? `<a class="b on" target="_blank" rel="noopener" href="${esc(maj.url)}">Télécharger</a>` : ''}</div>` : ''}
      ${innerWidth < 900 ? `<div class="dpS"><div><b>Cet écran est étroit.</b> StageFactory est pensé pour un ordinateur : une souris et un écran large. Ici tu peux regarder la démonstration, pas travailler confortablement.</div></div>` : ''}
      ${web ? `<div class="dpS"><div><b>Tu es sur la version web.</b> Le DMX de ta console, le NDI, la sortie Art-Net et les fichiers sur disque demandent la version installée, réservée aux testeurs.</div>${url ? `<a class="b on" target="_blank" rel="noopener" href="${esc(url)}">Devenir testeur de l'alpha</a>` : `<button class="b on" data-dp="web">En savoir plus</button>`}</div>` : ''}
      <div class="dpF"><label><input type="checkbox" id="dpAuto"${veut() ? ' checked' : ''}> Afficher cette carte au démarrage</label><a data-dp="report">Signaler un problème</a><span>Un clic à côté ou Échap pour fermer</span></div></div>`;
    document.body.appendChild(el); addEventListener('keydown', touche, true); window.SFLOG?.crumb('départ : carte affichée'); }
  function hide(){ if (!el) return; el.remove(); el = null; removeEventListener('keydown', touche, true); }
  const touche = e => { if (e.key === 'Escape' && el){ e.preventDefault(); e.stopImmediatePropagation(); hide(); } };
  addEventListener('pointerdown', e => { if (el && e.target === el) hide(); }, true);                                      // un clic à côté de la carte
  addEventListener('change', e => { if (e.target && e.target.id === 'dpAuto') A.store.set('depart', !!e.target.checked); });
  addEventListener('click', e => { const b = el && e.target.closest && e.target.closest('[data-dp]'); if (!b) return; const a = b.dataset.dp; hide();
    if (a === 'cmd'){ try { window.WS && WS.run(b.dataset.c); } catch (err){ console.error(err); } }
    else if (a === 'rec'){ const r = (window.FILES ? FILES.recents() : [])[+b.dataset.n]; if (r) ST.busy ? ST.busy('Ouverture de « ' + r.name + ' »…', () => FILES.openRecent(r.name)) : FILES.openRecent(r.name); }
    else if (a === 'tour') window.RETOURS && RETOURS.tour.open();
    else if (a === 'report') window.RETOURS && RETOURS.dialog();
    else if (a === 'web') window.SFWEB && SFWEB.welcome(); });

  // nouvelle version : seulement dans la version installée (la version web est toujours la dernière). La passerelle lit l'adresse donnée dans alpha.json.
  async function verifier(){ try { if (window.SF_WEB || !cfg().maj || !(/^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname) || window.SF_MAJ_ESSAI)) return null;          /* seulement derrière la passerelle locale */ const r = await fetch('/api/maj', { cache: 'no-store' }); if (!r.ok) return null; const j = await r.json();
      if (!j || !j.version || !plus(j.version, A.version)) return null; maj = { version: String(j.version).slice(0, 20), nom: String(j.nom || '').slice(0, 40), url: /^https?:\/\//.test(j.url || '') ? j.url : '', notes: String(j.notes || '').slice(0, 200) };
      const st = $('#status'); if (st && !$('#majPill')){ css(); const p = document.createElement('span'); p.id = 'majPill'; p.textContent = 'Nouvelle version ' + maj.version; p.title = 'Une version plus récente de StageFactory est disponible'; p.onclick = show; st.insertBefore(p, $('#stSel') || null); }
      if (el) show(); return maj; } catch (_){ return null; } }

  const D = { show, hide, verifier, get maj(){ return maj; }, get visible(){ return !!el; }, auto: false, plus };
  window.DEPART = D;
  D.auto = veut() && !/[?&]demo\b/.test(location.search);                                                              // dit à web.js que la carte s'occupe de l'accueil
  (async () => { await Promise.all([charge, pret()]); setTimeout(verifier, 2500);
    if (!D.auto) return; await new Promise(r => setTimeout(r, 650));
    const m = $('#modal'); if (m && m.style.display && m.style.display !== 'none') return;                               // une fenêtre est déjà ouverte (un projet réclame un module, par exemple) : on ne passe pas devant
    show(); })();
  return D;
}
