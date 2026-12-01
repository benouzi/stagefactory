// StageFactory — script chargé dans la page par la fenêtre du logiciel (local/coque/main.js).
// Il ne donne à la page AUCUN accès à l'ordinateur : il dit seulement dans quelle fenêtre elle tourne,
// et, sur Mac, rend aux champs de saisie Cmd+C / V / X / A / Z (sans menu « Édition », macOS ne les fait pas tout seul).
'use strict';
const { contextBridge, ipcRenderer } = require('electron');
let info = {}; try { info = ipcRenderer.sendSync('sf-coque-info') || {}; } catch (_){ }
contextBridge.exposeInMainWorld('SF_COQUE', Object.freeze({ fenetre: 'StageFactory', version: info.version || '', chromium: process.versions.chrome || '', electron: process.versions.electron || '', plateforme: process.platform, moteur: info.moteur || '', essai: !!info.essai, setMoteur: v => { ipcRenderer.send('sf-moteur', String(v || '')); },
  /* 4.79 : la page s'abonne aux projets ouverts par double-clic ; elle reçoit { nom, b64 } et rien d'autre */
  onOuvrir: cb => { if (typeof cb !== 'function') return; ipcRenderer.on('sf-ouvrir', (e, d) => { try { cb({ nom: String(d && d.nom || ''), b64: String(d && d.b64 || '') }); } catch (_){ } }); ipcRenderer.send('sf-pret'); } }));
if (process.platform === 'darwin'){
  const CMD = { c: 'copy', v: 'paste', x: 'cut', a: 'selectAll', z: 'undo' };
  const editable = t => !!t && (t.isContentEditable || t.tagName === 'TEXTAREA' || (t.tagName === 'INPUT' && !/^(button|checkbox|radio|range|color|file|submit|reset|image)$/i.test(t.type || 'text')));
  // en fin de course (phase de remontée, sur window) : si le logiciel a déjà traité la frappe (preventDefault), on ne fait rien
  window.addEventListener('keydown', e => {
    if (e.defaultPrevented || !e.metaKey || e.ctrlKey || e.altKey || !editable(e.target)) return;
    const k = (e.key || '').toLowerCase(); let c = CMD[k]; if (!c) return; if (k === 'z' && e.shiftKey) c = 'redo';
    e.preventDefault(); ipcRenderer.send('sf-edit', c);
  });
}
