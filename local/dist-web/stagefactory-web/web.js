// Version web de StageFactory (4.77.0) : le même logiciel, servi comme un site, pour essayer l'alpha sans rien installer.
// Chargé seulement par la version web (local/build-web.sh pose window.SF_WEB dans index.html). Ce qui demande l'ordinateur — console en DMX, NDI, sortie Art-Net,
// fichiers sur le disque, connecteur Claude, modules ajoutés — n'existe que dans la version installée : cette page le dit et propose de la demander.
const W = window.SF_WEB || {}, URL_ALPHA = W.url || '', esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const ready = async () => { for (let i = 0; i < 1200 && !(window.STAGE && window.APP && document.querySelector('#loader') && document.querySelector('#loader').style.display === 'none'); i++) await new Promise(r => setTimeout(r, 100)); };
const NEED = [['Ta console en DMX', 'Art-Net et sACN reçus : ce que tu programmes se voit dans la prévisualisation.'], ['Les sources NDI', 'et la sortie Art-Net vers du vrai matériel.'], ['Tes projets en fichiers', 'un dossier sur ton ordinateur, des sauvegardes datées, Ctrl+S.'], ['Le connecteur Claude', 'et le dossier où ajouter tes propres modules.'], ['Hors ligne', 'le logiciel tourne sans internet, dans sa propre fenêtre.']];
const cta = cls => URL_ALPHA ? `<a class="b on ${cls || ''}" href="${esc(URL_ALPHA)}" target="_blank" rel="noopener" data-web="go">Devenir testeur de l'alpha</a>` : `<span class="info" style="margin:0">Pour devenir testeur : ${esc(W.contact || 'contacte Benjamin Ducrot')}.</span>`;
function welcome(){ const ST = window.STAGE;
  ST.modal(`<h1>StageFactory, version web</h1><div class="sub">Le logiciel tourne ici, dans ton navigateur, sans rien installer. Il s'ouvre sur un projet vide : pose du matériel, ou ouvre la démonstration pour voir une salle éclairée et passer en <b>mode spectacle</b>. Tes projets s'enregistrent en fichier (.sfproj) et se rouvrent depuis « Fichier → Récent ».</div>
    <h2 style="margin:14px 0 6px;font-size:13px">Avec la version installée de l'alpha, en plus</h2><div style="display:grid;grid-template-columns:1fr 1fr;gap:6px 14px;font-size:12px;line-height:1.45">${NEED.map(([a, b]) => `<div><b>${a}</b><br><span style="color:var(--mute)">${b}</span></div>`).join('')}</div>
    <div class="info" style="margin-top:12px">L'alpha installée est réservée aux testeurs : on te demande de l'essayer sur un vrai projet et de dire ce qui cloche.</div>
    <div class="btns">${cta()}<button class="b" data-web="demo">Ouvrir la démonstration</button><button class="b" data-web="close">Partir d'un projet vide</button></div>`); }
(async () => { await ready(); const ST = window.STAGE, A = window.APP;
  const css = document.createElement('style'); css.textContent = `#webPill{cursor:pointer;color:#f9a023;font-weight:600;white-space:nowrap;margin-right:10px} #webPill:hover{text-decoration:underline} a.b{text-decoration:none;display:inline-block}`; document.head.appendChild(css);
  const pill = document.createElement('span'); pill.id = 'webPill'; pill.title = 'Ce que la version installée apporte en plus, et comment devenir testeur'; pill.textContent = 'Version web · obtenir l\'alpha'; const st = document.querySelector('#status'), ref = document.querySelector('#stSel'); if (st) st.insertBefore(pill, ref || null); pill.onclick = welcome;
  addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-web]'); if (!b) return; if (b.dataset.web === 'close') document.querySelector('#modal').style.display = 'none'; if (b.dataset.web === 'demo'){ document.querySelector('#modal').style.display = 'none'; window.STAGE.runAct('demo'); } }, true);
  if (!A.store.get('webSeen', false)){ A.store.set('webSeen', true); setTimeout(welcome, 600); }
  // les fenêtres qui ont besoin de l'ordinateur le disent
  try { const D = window.DMX; if (D && D.open && !D._web){ const o = D.open; D._web = true; D.open = function(){ const r = o.apply(this, arguments); ST.toast('Recevoir le DMX d\'une console demande la version installée : la version web ne peut pas écouter le réseau.', true); return r; }; } } catch (_){ }
  window.SFWEB = { welcome, url: URL_ALPHA };
})();
