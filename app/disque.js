// StageFactory — dossier de données (version installée, 4.72).
// Script classique, chargé AVANT tout le reste : il doit avoir remis les réglages en place avant que les modules ne les lisent.
// Le logiciel continue de lire et d'écrire dans le stockage du navigateur (immédiat) ; ce fichier
//   1. au démarrage, relit tout depuis le dossier de données de l'ordinateur (passerelle locale, /api/store/…) ;
//   2. recopie ensuite chaque écriture « onex.* » dans ce dossier (0,6 s après), ainsi que les fiches GDTF et les plans ;
//   3. retient ce qui n'a pas encore été recopié (clé « sf.disque.attente ») : au prochain démarrage, cela passe devant le disque.
// Hors version installée (version en ligne, essais servis par tools/h.py) : rien ne se passe, window.SF_DISQUE.on reste faux.
(function(){
  'use strict';
  var D = window.SF_DISQUE = { on: false, dossier: '', erreur: '', blobPut: function(){ return Promise.resolve(false); }, blobGet: function(){ return Promise.resolve(null); }, flush: function(){ return Promise.resolve(); } };
  if (location.protocol !== 'http:' || !/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
  var LS; try { LS = window.localStorage; LS.getItem('x'); } catch (e){ return; }
  var PEND = 'sf.disque.attente', setN = Storage.prototype.setItem, remN = Storage.prototype.removeItem;
  var mine = function(k){ return typeof k === 'string' && k.indexOf('onex.') === 0; };
  var readPend = function(){ try { var a = JSON.parse(LS.getItem(PEND) || '[]'); return Array.isArray(a) ? a : []; } catch (e){ return []; } };
  var localKeys = function(){ var o = {}; for (var i = 0; i < LS.length; i++){ var k = LS.key(i); if (mine(k)) o[k] = LS.getItem(k); } return o; };

  // ---- 1. démarrage : lecture synchrone (quelques dizaines de ms en local), avant tout module
  var r; try { var x = new XMLHttpRequest(); x.open('GET', '/api/store/all', false); x.send(); if (x.status !== 200) return; r = JSON.parse(x.responseText); } catch (e){ return; }
  if (!r || !r.on){ D.erreur = (r && r.error) || ''; return; }
  D.on = true; D.dossier = r.dossier || '';
  var disk = r.keys || {}, P0 = readPend(), tout = P0.indexOf('*') >= 0, dirty = {}, k;
  if (tout || r.vide){ var all = localKeys(); for (k in all) dirty[k] = 1; D.remplace = tout; D.premier = !!r.vide && !tout; }          // premier lancement avec un dossier vide, ou reprise des réglages de l'ancienne fenêtre : le navigateur fait foi
  else {
    var pend = {}; P0.forEach(function(q){ pend[q] = 1; });
    for (k in disk){ if (pend[k]){ dirty[k] = 1; continue; } if (LS.getItem(k) !== disk[k]){ try { setN.call(LS, k, disk[k]); } catch (e){ D.erreur = 'Le stockage du navigateur est plein : « ' + k + ' » n\'a pas pu être relu du dossier.'; } } }
    var loc = localKeys(); for (k in loc) if (!(k in disk)) dirty[k] = 1;          // présent ici, absent du dossier : on l'y ajoute (jamais d'effacement silencieux)
  }

  // ---- 2. chaque écriture part aussi dans le dossier
  var timer = 0, busy = false, again = false, fails = 0;
  var savePend = function(){ try { var a = Object.keys(dirty); if (D.remplace) a.push('*'); if (a.length) setN.call(LS, PEND, JSON.stringify(a)); else remN.call(LS, PEND); } catch (e){ } };
  var plan = function(ms){ clearTimeout(timer); timer = setTimeout(flush, ms); };
  function flush(){
    if (busy){ again = true; return Promise.resolve(); }
    var keys = Object.keys(dirty); if (!keys.length && !D.remplace) return Promise.resolve();
    var set = {}, del = [], sent = {}; keys.forEach(function(q){ var v = LS.getItem(q); sent[q] = v; if (v === null) del.push(q); else set[q] = v; });
    if (D.remplace){ var a2 = localKeys(); for (var q2 in a2){ set[q2] = a2[q2]; sent[q2] = a2[q2]; } }
    busy = true; var rep = !!D.remplace;
    return fetch('/api/store/set', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ set: set, del: del, all: rep }) }).then(function(z){ return z.json(); }).then(function(j){
      if (!j || !j.ok) throw new Error((j && j.error) || 'refus');
      for (var q in sent) if (LS.getItem(q) === sent[q]) delete dirty[q];          // modifié entre-temps : il repartira
      if (rep) D.remplace = false; fails = 0; D.erreur = ''; D.ecrit = Date.now(); savePend();
    }).catch(function(e){ fails++; D.erreur = 'Écriture dans le dossier de données impossible : ' + (e && e.message || e); }).then(function(){ busy = false; if (again || Object.keys(dirty).length){ again = false; plan(fails ? Math.min(30000, 2000 * fails) : 600); } });
  }
  var touch = function(q){ dirty[q] = 1; savePend(); plan(600); };
  Storage.prototype.setItem = function(q, v){ setN.call(this, q, v); if (this === LS && mine(q)) touch(q); };
  Storage.prototype.removeItem = function(q){ remN.call(this, q); if (this === LS && mine(q)) touch(q); };
  D.flush = function(){ clearTimeout(timer); return flush(); };
  D.attente = function(){ return Object.keys(dirty).length + (D.remplace ? 1 : 0); };
  savePend(); if (Object.keys(dirty).length || D.remplace) plan(1500);
  addEventListener('pagehide', function(){ clearTimeout(timer); flush(); });          // dernière chance ; ce qui ne part pas reste noté dans « attente » et repartira au prochain démarrage

  // ---- 3. fiches GDTF et plans (IndexedDB) : même principe, fichier par fichier
  var B = { gdtf: ['stagefactory-gdtf', 'f'], plans: ['stagefactory', 'plans'] };
  var toBytes = function(kind, v){ if (kind === 'plans') return new TextEncoder().encode(JSON.stringify(v)); if (v instanceof Uint8Array) return v; if (v instanceof ArrayBuffer) return new Uint8Array(v); if (v && v.buffer instanceof ArrayBuffer) return new Uint8Array(v.buffer, v.byteOffset, v.byteLength); return null; };
  D.blobPut = function(kind, id, v){ if (!B[kind] || !id) return Promise.resolve(false); var u = '/api/store/blob?b=' + kind + '&id=' + encodeURIComponent(id);
    if (v === null || v === undefined) return fetch(u, { method: 'DELETE' }).then(function(){ return true; }, function(){ return false; });
    var by; try { by = toBytes(kind, v); } catch (e){ by = null; } if (!by) return Promise.resolve(false);
    return fetch(u, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: by }).then(function(z){ return z.json(); }).then(function(j){ return !!(j && j.ok); }, function(){ return false; }); };
  D.blobGet = function(kind, id){ if (!B[kind] || !id) return Promise.resolve(null);
    return fetch('/api/store/blob?b=' + kind + '&id=' + encodeURIComponent(id), { cache: 'no-store' }).then(function(z){ if (z.status !== 200) return null; return kind === 'plans' ? z.json() : z.arrayBuffer().then(function(a){ return new Uint8Array(a); }); }).catch(function(){ return null; }); };
  // au démarrage : ce que ce navigateur a et que le dossier n'a pas encore y est copié (tout, après une reprise)
  var openDb = function(name, store){ return new Promise(function(ok, ko){ var q = indexedDB.open(name, 1); q.onupgradeneeded = function(){ q.result.createObjectStore(store); }; q.onsuccess = function(){ ok(q.result); }; q.onerror = function(){ ko(q.error); }; }); };
  var readAll = function(db, store){ return new Promise(function(ok, ko){ var out = [], c = db.transaction(store).objectStore(store).openCursor(); c.onsuccess = function(){ var z = c.result; if (!z) return ok(out); out.push([z.key, z.value]); z.continue(); }; c.onerror = function(){ ko(c.error); }; }); };
  D.seme = function(force){ var n = 0, chain = Promise.resolve();
    Object.keys(B).forEach(function(kind){ chain = chain.then(function(){ return fetch('/api/store/blobs?b=' + kind, { cache: 'no-store' }).then(function(z){ return z.json(); }).then(function(j){ var have = {}; (j.ids || []).forEach(function(i){ have[i] = 1; });
      return openDb(B[kind][0], B[kind][1]).then(function(db){ return readAll(db, B[kind][1]).then(function(rows){ db.close(); var c2 = Promise.resolve(); rows.forEach(function(row){ if (typeof row[0] !== 'string' || (have[row[0]] && !force)) return; c2 = c2.then(function(){ return D.blobPut(kind, row[0], row[1]).then(function(ok){ if (ok) n++; }); }); }); return c2; }); }); }).catch(function(){ }); }); });
    return chain.then(function(){ D.seme.fait = n; return n; }); };
  var forceSeed = tout; addEventListener('load', function(){ setTimeout(function(){ D.seme(forceSeed); }, 4000); });
})();
