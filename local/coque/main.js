// StageFactory — la fenêtre du logiciel (Electron).
// Elle remplace la fenêtre Chrome / Edge « en mode application » : même page, même passerelle locale (serveur.js, lancée ici
// avec le Node livré à côté), mais dans une fenêtre à nous, avec son moteur d'affichage embarqué. Rien d'autre ne change :
// DMX, NDI, connecteur Claude, GDTF Share passent toujours par serveur.js.
'use strict';
const { app, BrowserWindow, Menu, shell, dialog, session, desktopCapturer, ipcMain } = require('electron');
const path = require('path'), fs = require('fs'), http = require('http'), { spawn } = require('child_process');
const WIN = process.platform === 'win32', MAC = process.platform === 'darwin', PORTS = [+process.env.ONEX_PORT || 8765, 8766, 8767, 8768, 8769, 8770];

app.setName('StageFactory');
if (process.env.SF_USERDATA) app.setPath('userData', process.env.SF_USERDATA);          // essais : profil à part
if (WIN) app.setAppUserModelId('ch.benjaminducrot.stagefactory');
/* 4.72.12 — moteur graphique de la fenêtre, au choix de l'utilisateur (Aide → À propos). Sur le PC de Benjamin (30.11.2026) le passage en mode spectacle bloquait plus de 4 minutes dans cette fenêtre :
   la préparation des programmes d'éclairage par Direct3D. Le choix est gardé dans « moteur.json » du profil et lu AVANT le démarrage de l'affichage ; '' = choix de Chromium (Direct3D 11 sous Windows). */
const MOTEURS = ['', 'gl', 'd3d11', 'd3d11on12', 'vulkan'], MOTF = () => path.join(app.getPath('userData'), 'moteur.json');
let MOTEUR = ''; try { const m = JSON.parse(fs.readFileSync(MOTF(), 'utf8')).angle; if (MOTEURS.includes(m)) MOTEUR = m; } catch (_){ }
if (MOTEUR) app.commandLine.appendSwitch('use-angle', MOTEUR);
/* garde-fou : si l'affichage tombe dans la première minute avec un moteur choisi à la main, on revient au moteur automatique et on relance (sinon la fenêtre pourrait ne plus s'ouvrir du tout) */
{ const T0 = Date.now(); app.on('child-process-gone', (e, d) => { if (!MOTEUR || !d || d.type !== 'GPU' || Date.now() - T0 > 60000 || process.env.SF_NORELANCE) return; try { fs.unlinkSync(MOTF()); } catch (_){ } app.relaunch(); app.exit(0); }); }
app.commandLine.appendSwitch('force_high_performance_gpu');                             // portable à deux cartes graphiques : la carte dédiée
if (process.env.SF_ARGS) for (const a of process.env.SF_ARGS.split(' ').filter(Boolean)){ const [k, v] = a.replace(/^--/, '').split('='); app.commandLine.appendSwitch(k, v); }

// ---------------------------------------------------------------- où sont la passerelle et son Node
function findRoot(){ if (process.env.SF_ROOT) return process.env.SF_ROOT; let d = __dirname; for (let i = 0; i < 6; i++){ if (fs.existsSync(path.join(d, 'serveur.js'))) return d; d = path.dirname(d); } return __dirname; }
const ROOT = findRoot();
const NODE = process.env.SF_NODE || [path.join(ROOT, 'node.exe'), path.join(ROOT, 'node')].find(f => fs.existsSync(f)) || 'node';
const ICON = (WIN ? ['icon.ico', 'icon.png'] : ['icon.png']).map(n => path.join(ROOT, n)).find(f => fs.existsSync(f));
const UD = () => app.getPath('userData'), LOGF = () => path.join(UD(), 'passerelle.log');
let DOCS = ''; try { DOCS = app.getPath('documents'); } catch (_){ }          /* le vrai dossier Documents (même déplacé dans OneDrive) : la passerelle y range « StageFactory » (dossier de données) */
let win = null, gw = null, base = '', quitting = false, lastDir = '';

const probe = port => new Promise(ok => { const r = http.get({ host: '127.0.0.1', port, path: '/__onex', timeout: 700 }, q => { let d = ''; q.on('data', c => d += c); q.on('end', () => ok(d === 'onex')); }); r.on('error', () => ok(false)); r.on('timeout', () => { r.destroy(); ok(false); }); });
const getJson = p => new Promise(ok => { const r = http.get(base + p, { timeout: 3000 }, q => { let d = ''; q.on('data', c => d += c); q.on('end', () => { try { ok(JSON.parse(d)); } catch (_){ ok(null); } }); }); r.on('error', () => ok(null)); r.on('timeout', () => { r.destroy(); ok(null); }); });

// ---------------------------------------------------------------- passerelle : celle qui tourne déjà, sinon on lance la nôtre
async function gateway(){
  for (const p of PORTS) if (await probe(p)) return 'http://localhost:' + p;            // déjà lancée (ancienne fenêtre encore ouverte, par exemple) : on s'y branche
  return new Promise((ok, ko) => {
    let log; try { fs.mkdirSync(UD(), { recursive: true }); log = fs.createWriteStream(LOGF(), { flags: 'w' }); } catch (_){ }
    let out = '', done = false; const fin = (f, v) => { if (!done){ done = true; clearTimeout(t); f(v); } };
    try { gw = spawn(NODE, ['serveur.js', '--no-open', '--coque'], { cwd: ROOT, stdio: ['pipe', 'pipe', 'pipe'], windowsHide: true, env: Object.assign({}, process.env, DOCS ? { SF_DOCS: DOCS } : {}) }); } catch (e){ return ko(new Error('Node introuvable (' + NODE + ') : ' + e.message)); }
    const t = setTimeout(() => fin(ko, new Error('La passerelle n\'a pas démarré en 20 secondes.\n\n' + out.slice(-600))), 20000);
    const on = d => { const s = d.toString(); out += s; if (log) log.write(s); const m = /Adresse : (http:\/\/localhost:\d+)/.exec(out); if (m) fin(ok, m[1]); };
    gw.stdout.on('data', on); gw.stderr.on('data', on);
    gw.on('error', e => fin(ko, new Error('Impossible de lancer la passerelle (' + NODE + ') : ' + e.message)));
    gw.on('exit', code => { const mine = gw; gw = null; if (!done) return fin(ko, new Error('La passerelle s\'est arrêtée au démarrage (code ' + code + ').\n\n' + out.slice(-600)));
      if (quitting || !mine) return; dialog.showMessageBox(win || undefined, { type: 'error', title: 'StageFactory', message: 'La passerelle locale s\'est arrêtée.', detail: 'Sans elle : plus de DMX, de NDI, de connecteur Claude ni de bibliothèques en ligne. Ton projet reste sauvegardé automatiquement.\n\nJournal : ' + LOGF(), buttons: ['Relancer StageFactory', 'Quitter'], cancelId: 1, noLink: true })
        .then(r => { quitting = true; if (r.response === 0) app.relaunch(); app.exit(0); }); });
  });
}
function stopGateway(){ if (!gw) return; const g = gw; gw = null; try { g.stdin.end(); } catch (_){ } setTimeout(() => { try { g.kill(); } catch (_){ } }, 400); }

// ---------------------------------------------------------------- fenêtre
const STF = () => path.join(UD(), 'fenetre.json');
const readState = () => { try { return JSON.parse(fs.readFileSync(STF(), 'utf8')); } catch (_){ return {}; } };
function saveState(){ if (!win || win.isDestroyed()) return; try { const b = win.getNormalBounds(); fs.writeFileSync(STF(), JSON.stringify({ x: b.x, y: b.y, w: b.width, h: b.height, max: win.isMaximized(), full: win.isFullScreen() })); } catch (_){ } }
const toast = (msg, err) => { if (win && !win.isDestroyed()) win.webContents.executeJavaScript('try{window.STAGE&&window.STAGE.toast&&window.STAGE.toast(' + JSON.stringify(msg) + ',' + (err ? 'true' : 'false') + ')}catch(_){}').catch(() => {}); };
const local = u => { try { const x = new URL(u); return x.origin === new URL(base).origin; } catch (_){ return false; } };
const outside = u => { if ((/^https?:\/\//i.test(u) && !local(u)) || /^mailto:[^\s]{3,}$/i.test(u)) shell.openExternal(u).catch(() => {}); };          /* 4.79 : mailto, pour envoyer le fichier de retour */

function wire(w){
  const wc = w.webContents;
  // fenêtres ouvertes par le logiciel (vue 3D sur un autre écran, rapports à imprimer) : permises ; les liens vers l'extérieur partent dans le navigateur de l'ordinateur
  wc.setWindowOpenHandler(({ url }) => { if (!url || url === 'about:blank' || local(url)) return { action: 'allow', overrideBrowserWindowOptions: { autoHideMenuBar: true, backgroundColor: '#000000', icon: ICON, webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true, backgroundThrottling: false } } }; outside(url); return { action: 'deny' }; });
  wc.on('did-create-window', child => { if (!MAC) child.setMenu(null); wire(child); });
  wc.on('will-navigate', (e, url) => { if (!local(url)){ e.preventDefault(); outside(url); } });
  wc.on('before-input-event', (e, k) => { if (k.type !== 'keyDown') return;
    if (k.key === 'F12' || (k.key.toLowerCase() === 'i' && k.shift && (k.control || k.meta) && !k.alt)){ wc.toggleDevTools(); e.preventDefault(); }
    else if (k.key === 'F11' && !MAC){ w.setFullScreen(!w.isFullScreen()); e.preventDefault(); } });
}
function createWindow(url){
  const s = readState();
  win = new BrowserWindow({ width: s.w || 1600, height: s.h || 1000, x: s.x, y: s.y, minWidth: 900, minHeight: 560, show: false, backgroundColor: '#15171c', title: 'StageFactory', icon: ICON, autoHideMenuBar: true,
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: true, backgroundThrottling: false, spellcheck: false } });   // backgroundThrottling : la prévisualisation continue quand la console lumière est au premier plan
  if (!MAC) win.setMenu(null);
  if (s.max !== false) win.maximize();
  win.once('ready-to-show', () => { win.show(); if (s.full) win.setFullScreen(true); });
  setTimeout(() => { if (win && !win.isDestroyed() && !win.isVisible()) win.show(); }, 4000);
  wire(win);
  const wc = win.webContents;
  // la page demande confirmation avant de se fermer (beforeunload) : Electron bloquerait la fermeture sans rien dire
  wc.on('will-prevent-unload', e => { const r = dialog.showMessageBoxSync(win, { type: 'question', title: 'StageFactory', message: 'Quitter StageFactory ?', detail: 'Le projet est sauvegardé automatiquement, mais un changement en cours peut ne pas l\'être encore.', buttons: ['Quitter', 'Rester'], defaultId: 1, cancelId: 1, noLink: true }); if (r === 0) e.preventDefault(); });
  wc.on('render-process-gone', (e, d) => { if (quitting || d.reason === 'clean-exit') return; dialog.showMessageBox(win, { type: 'error', title: 'StageFactory', message: 'L\'affichage s\'est arrêté (' + d.reason + ').', detail: 'Le projet est sauvegardé automatiquement : il revient au rechargement.', buttons: ['Recharger', 'Quitter'], cancelId: 1, noLink: true }).then(r => { if (r.response === 0) wc.reload(); else app.quit(); }); });
  wc.on('did-fail-load', (e, code, desc, u, main) => { if (!main || quitting || code === -3) return; dialog.showMessageBox(win, { type: 'error', title: 'StageFactory', message: 'La page du logiciel ne s\'ouvre pas.', detail: desc + ' (' + code + ')\n' + u + '\n\nJournal : ' + LOGF(), buttons: ['Réessayer', 'Quitter'], cancelId: 1, noLink: true }).then(r => { if (r.response === 0) wc.loadURL(base + '/'); else app.quit(); }); });
  win.on('close', saveState);
  win.on('closed', () => { win = null; });
  win.loadURL(url);
}

// ---------------------------------------------------------------- droits de la page, partage d'écran, enregistrements
function setupSession(){
  const ses = session.defaultSession, OK = new Set(['media', 'fullscreen', 'pointerLock', 'clipboard-read', 'clipboard-sanitized-write', 'window-management', 'display-capture', 'mediaKeySystem', 'speaker-selection', 'keyboardLock']);
  ses.setPermissionRequestHandler((wc, perm, cb, det) => cb(OK.has(perm) && local((det && det.requestingUrl) || wc.getURL())));
  ses.setPermissionCheckHandler((wc, perm, origin) => OK.has(perm) && (local(origin || '') || origin === 'null' || !origin));
  // « Source en direct : écran » (getDisplayMedia) : Electron n'a pas la fenêtre de choix de Chrome
  ses.setDisplayMediaRequestHandler(async (req, cb) => {
    try { const src = (await desktopCapturer.getSources({ types: ['screen', 'window'], thumbnailSize: { width: 0, height: 0 } })).filter(s => s.name && s.name !== 'StageFactory').slice(0, 9);
      if (!src.length) return cb({});
      const r = await dialog.showMessageBox(win || undefined, { type: 'question', title: 'StageFactory', message: 'Quelle image envoyer dans StageFactory ?', detail: 'Un écran entier, ou la fenêtre d\'un autre logiciel.', buttons: [...src.map(s => s.name.slice(0, 40)), 'Annuler'], cancelId: src.length, noLink: true });
      if (r.response >= src.length) return cb({}); cb({ video: src[r.response] });
    } catch (_){ try { cb({}); } catch (__){ } }
  }, { useSystemPicker: true });
  // exports (projet, PDF, zip, images) : « Enregistrer sous », dans le dernier dossier utilisé
  ses.on('will-download', (e, item) => {
    if (process.env.SF_TEST_DL) item.setSavePath(path.join(process.env.SF_TEST_DL, item.getFilename()));                 // essais : pas de fenêtre de choix
    else item.setSaveDialogOptions({ title: 'Enregistrer', defaultPath: path.join(lastDir || app.getPath('downloads'), item.getFilename()) });
    item.once('done', (ev, state) => { if (state === 'completed'){ const f = item.getSavePath(); lastDir = path.dirname(f); toast('Enregistré : ' + f); } else if (state === 'interrupted') toast('L\'enregistrement a échoué.', true); });
  });
}
ipcMain.on('sf-coque-info', e => { e.returnValue = { version: app.getVersion(), moteur: MOTEUR, essai: process.argv.some(a => /^--remote-debugging-port/.test(String(a))) }; });          /* essai : fenêtre pilotée par un outil d'essai (pas de carte de départ par défaut) */
ipcMain.on('sf-moteur', (e, v) => { if (!MOTEURS.includes(v)) return; try { fs.mkdirSync(app.getPath('userData'), { recursive: true }); fs.writeFileSync(MOTF(), JSON.stringify({ angle: v })); } catch (err){ console.error(err); return; } if (process.env.SF_NORELANCE) return; quitting = true; app.relaunch(); app.exit(0); });
ipcMain.on('sf-edit', (e, c) => { if (['copy', 'paste', 'cut', 'selectAll', 'undo', 'redo'].includes(c)) try { e.sender[c](); } catch (_){ } });

// ---------------------------------------------------------------- ouvrir un projet par double-clic (4.79)
// Un fichier .sfproj peut arriver de trois façons : en argument au lancement (double-clic sous Windows), en argument d'un second lancement
// (le logiciel tourne déjà : on reçoit ses arguments ici), ou par l'événement « open-file » de macOS. On le lit ici et on le remet à la page,
// qui l'ouvre comme un fichier déposé. La page dit quand elle est prête (« sf-pret ») ; un fichier arrivé avant attend.
const fichierDe = argv => (argv || []).slice(1).find(a => typeof a === 'string' && !a.startsWith('-') && /\.sfproj$/i.test(a)) || '';
let aOuvrir = fichierDe(process.argv), pagePrete = false;
function donner(){ if (!aOuvrir || !win || !pagePrete) return; const f = aOuvrir; aOuvrir = '';
  try { const st = fs.statSync(f); if (!st.isFile() || st.size > 400e6) return; win.webContents.send('sf-ouvrir', { nom: path.basename(f), b64: fs.readFileSync(f).toString('base64') }); } catch (_){ } }
ipcMain.on('sf-pret', e => { if (win && e.sender === win.webContents){ pagePrete = true; donner(); } });
app.on('open-file', (e, f) => { e.preventDefault(); if (/\.sfproj$/i.test(f || '')){ aOuvrir = f; donner(); } });

// ---------------------------------------------------------------- démarrage
if (!app.requestSingleInstanceLock()){ app.quit(); }
else {
  app.on('second-instance', (e, argv) => { if (win){ if (win.isMinimized()) win.restore(); win.show(); win.focus(); } const f = fichierDe(argv); if (f){ aOuvrir = f; donner(); } });
  app.on('before-quit', () => { quitting = true; });
  app.on('window-all-closed', () => { quitting = true; app.quit(); });
  app.on('quit', stopGateway);
  process.on('exit', () => { if (gw) try { gw.kill(); } catch (_){ } });
  app.whenReady().then(async () => {
    if (MAC && ICON && app.dock) try { app.dock.setIcon(ICON); } catch (_){ }
    /* 4.82.0 (Benjamin, 2.12.2026 : « impossible de copier la clé API dans l'assistant, le cmd v ne fonctionne pas ») : sur Mac, Cmd + C / V / X / A dans un champ de saisie
       n'existent QUE par les rôles d'un menu Édition. Sans lui, rien ne se colle nulle part. La page reçoit la touche d'abord : quand elle s'en sert (copier un objet, annuler), elle l'arrête et le menu ne fait rien. */
    const EDITION = { label: 'Édition', submenu: [{ role: 'undo', label: 'Annuler' }, { role: 'redo', label: 'Rétablir' }, { type: 'separator' }, { role: 'cut', label: 'Couper' }, { role: 'copy', label: 'Copier' }, { role: 'paste', label: 'Coller' }, { role: 'selectAll', label: 'Tout sélectionner' }] };
    Menu.setApplicationMenu(MAC ? Menu.buildFromTemplate([{ role: 'appMenu' }, EDITION, { role: 'windowMenu' }]) : null);   // pas de menu : toutes les touches vont au logiciel (Alt + chiffre, Ctrl + N…)
    setupSession();
    try { base = await gateway(); }
    catch (e){ dialog.showMessageBoxSync({ type: 'error', title: 'StageFactory', message: 'StageFactory ne peut pas démarrer.', detail: String(e.message || e) + '\n\nDossier : ' + ROOT + (WIN ? '\n\nEn attendant : menu Démarrer → « StageFactory (dans Chrome) ».' : ''), buttons: ['Fermer'] }); quitting = true; return app.exit(1); }
    const st = await getJson('/api/migr/status');
    createWindow(base + (st && st.need ? '/api/migr/page?in=1' : '/'));
  });
}
