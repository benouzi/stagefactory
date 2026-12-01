// StageFactory — journal (4.79.0, Alpha 1). Script ordinaire, chargé AVANT tout le reste (voir index.html).
// 1. Il note les erreurs du logiciel (script, promesse, fichier qui ne se charge pas, console.error) et les derniers gestes de l'utilisateur :
//    c'est ce que « Aide → Signaler un problème » joint au rapport (retours.js). Rien ne part tout seul : le journal reste dans la page.
// 2. Il vérifie que la 3D peut s'afficher (WebGL 2). Sinon : un message clair, au lieu d'une page vide.
// 3. Il surveille le démarrage : si le logiciel ne s'est pas lancé (un fichier manquant, une erreur de script), il le dit et propose de recharger.
(function(){
  var L = window.SFLOG = { t0: Date.now(), errs: [], crumbs: [], nogl: false, bloque: false };
  var MAXE = 60, MAXC = 120;
  function now(){ return Math.round((Date.now() - L.t0) / 100) / 10; }                                   // secondes depuis l'ouverture
  function court(a){ try { if (a && a.stack) return String(a.stack).split('\n').slice(0, 3).join(' | '); if (a && typeof a === 'object') return JSON.stringify(a).slice(0, 300); } catch (_){ } return String(a); }
  // une erreur : même message que la précédente → on compte, on n'empile pas (une erreur dans la boucle d'affichage en ferait des milliers)
  L.err = function(kind, msg, where){ msg = String(msg == null ? '' : msg).slice(0, 600); if (!msg) return; var last = L.errs[L.errs.length - 1];
    if (last && last.m === msg){ last.n++; last.t = now(); return; }
    L.errs.push({ t: now(), k: kind, m: msg, w: where ? String(where).slice(0, 200) : '', n: 1 }); if (L.errs.length > MAXE) L.errs.splice(0, L.errs.length - MAXE); };
  // un geste : commande de menu, outil de la barre, avis affiché
  L.crumb = function(txt){ L.crumbs.push({ t: now(), x: String(txt).slice(0, 160) }); if (L.crumbs.length > MAXC) L.crumbs.splice(0, L.crumbs.length - MAXC); };
  L.texte = function(){ var o = ['StageFactory — journal', navigator.userAgent, 'ouvert depuis ' + now() + ' s', ''];
    o.push('Erreurs (' + L.errs.length + ') :'); L.errs.forEach(function(e){ o.push('  ' + e.t + ' s  [' + e.k + ']' + (e.n > 1 ? ' ×' + e.n : '') + '  ' + e.m + (e.w ? '  (' + e.w + ')' : '')); });
    o.push('', 'Derniers gestes :'); L.crumbs.slice(-30).forEach(function(c){ o.push('  ' + c.t + ' s  ' + c.x); }); return o.join('\n'); };

  addEventListener('error', function(e){ try {
    var t = e && e.target; if (t && t !== window && t.tagName){ var u = t.src || t.href; if (u) L.err('fichier', 'ne se charge pas : ' + String(u).split('?')[0].split('/').slice(-2).join('/')); return; }
    L.err('erreur', (e && e.error && e.error.stack) ? court(e.error) : (e && e.message), e && e.filename ? (String(e.filename).split('/').pop() + ':' + e.lineno + ':' + e.colno) : '');
  } catch (_){ } }, true);
  addEventListener('unhandledrejection', function(e){ try { var r = e && e.reason; L.err('promesse', r == null ? 'rejet sans raison' : court(r && r.message && !r.stack ? r.message : r)); } catch (_){ } });
  var ce = console.error; console.error = function(){ try { L.err('console', Array.prototype.map.call(arguments, court).join(' ')); } catch (_){ } return ce.apply(console, arguments); };

  // ---- messages de démarrage (aucune dépendance : le reste du logiciel n'est peut-être pas chargé)
  function carte(id, plein, html){ var d = document.getElementById(id); if (!d){ d = document.createElement('div'); d.id = id; (document.body || document.documentElement).appendChild(d); }
    d.style.cssText = plein ? 'position:fixed;inset:0;z-index:99999;background:#15171c;color:#e9ebf0;font:14px/1.6 Inter,system-ui,sans-serif;display:flex;align-items:center;justify-content:center;padding:24px;overflow:auto'
      : 'position:fixed;left:50%;bottom:34px;transform:translateX(-50%);z-index:99999;background:#1d2027;color:#e9ebf0;border:1px solid #f2a93b;border-radius:10px;font:13px/1.5 Inter,system-ui,sans-serif;padding:12px 16px;max-width:min(620px,92vw);box-shadow:0 12px 40px rgba(0,0,0,.6)';
    d.innerHTML = plein ? '<div style="max-width:580px">' + html + '</div>' : html; return d; }
  var BT = 'all:unset;cursor:pointer;border:1px solid #6e7787;border-radius:7px;padding:5px 11px;font-size:12.5px;margin:10px 8px 0 0;color:#e9ebf0';
  function echappe(s){ return String(s).replace(/[&<>"]/g, function(c){ return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function boutons(d){ d.addEventListener('click', function(e){ var a = e.target && e.target.getAttribute && e.target.getAttribute('data-j'); if (!a) return;
    if (a === 'recharger') location.reload();
    if (a === 'copier'){ var t = L.texte(); try { navigator.clipboard.writeText(t).then(function(){ e.target.textContent = 'Copié'; }, function(){ prompt('Copie ce texte :', t); }); } catch (_){ prompt('Copie ce texte :', t); } }
    if (a === 'fermer') d.remove(); }); }

  // la 3D : three.js demande WebGL 2. Sans lui la page resterait vide, sans un mot.
  L.glOk = function(){ try { var c = document.createElement('canvas'); return !!c.getContext('webgl2'); } catch (_){ return false; } };
  function sansGl(){ L.nogl = true; L.err('affichage', 'WebGL 2 indisponible');
    var d = carte('sfNoGl', true, '<h1 style="font-size:20px;margin:0 0 10px;color:#f2a93b">StageFactory ne peut pas afficher la 3D ici</h1>'
      + '<p>Le logiciel a besoin de l\'accélération graphique (WebGL 2). Elle n\'est pas disponible sur cet appareil ou dans ce navigateur.</p>'
      + '<p style="margin:12px 0 4px"><b>À essayer, dans cet ordre :</b></p><ol style="margin:0;padding-left:20px">'
      + '<li>Chrome ou Edge à jour : Paramètres → Système → « Utiliser l\'accélération graphique si disponible », puis relancer le navigateur.</li>'
      + '<li>Mettre à jour le pilote de la carte graphique.</li>'
      + '<li>Un autre ordinateur : sur une machine ancienne, un bureau à distance ou une machine virtuelle, la 3D peut rester indisponible.</li></ol>'
      + '<p style="color:#a3abb8;font-size:12px;margin-top:14px">' + echappe(navigator.userAgent) + '</p>'
      + '<button style="' + BT + '" data-j="recharger">Réessayer</button><button style="' + BT + '" data-j="copier">Copier le détail</button>');
    boutons(d); }
  function verifier(){ if (window.SF_NOGL_TEST || !L.glOk()) sansGl(); }                                  // SF_NOGL_TEST : pour l'essai automatique
  if (document.body) verifier(); else addEventListener('DOMContentLoaded', verifier);

  // le démarrage : window.STAGE apparaît dès que le logiciel est en place (il affiche ensuite son propre écran de chargement).
  // S'il n'apparaît pas — erreur de script, fichier manquant, connexion coupée — on le dit au lieu de laisser un écran figé.
  var W = setInterval(function(){ var s = (Date.now() - L.t0) / 1000, p = document.getElementById('sfLent');
    if (window.STAGE){ if (p) p.remove(); L.bloque = false; return clearInterval(W); }
    if (L.nogl) return clearInterval(W);
    if (p || !((s > 15 && L.errs.length) || s > 75)) return;
    L.bloque = true; var e = L.errs[0];
    boutons(carte('sfLent', false, '<b style="color:#f2a93b">StageFactory ne démarre pas.</b> ' + (e ? 'Une erreur bloque le lancement : <span style="color:#a3abb8">' + echappe(e.m.slice(0, 160)) + '</span>' : 'Le chargement est anormalement long (connexion lente ?).')
      + '<br><button style="' + BT + '" data-j="recharger">Recharger</button><button style="' + BT + '" data-j="copier">Copier le détail</button><button style="' + BT + '" data-j="fermer">Fermer</button>')); }, 1500);
})();
