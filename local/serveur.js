// StageFactory (ex-Onex Previz) : serveur local et passerelle DMX (Art-Net + sACN). Aucune dépendance : Node.js suffit.
'use strict';
const http = require('http'), fs = require('fs'), path = require('path'), dgram = require('dgram'), crypto = require('crypto'), os = require('os'), { exec } = require('child_process');
const ROOT = path.join(__dirname, 'app'), PORT0 = +process.env.PORT || 8765, NOOPEN = process.argv.includes('--no-open'), APPMODE = process.argv.includes('--app'), COQUE = process.argv.includes('--coque');   /* --coque : lancé par la fenêtre StageFactory (local/coque/main.js), qui affiche l'application elle-même */
const ART_PORT = +process.env.ARTNET_PORT || 6454, SACN_PORT = +process.env.SACN_PORT || 5568;
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.wasm': 'application/wasm', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml' };
const log = (...a) => console.log(new Date().toLocaleTimeString(), ...a);

// ------------------------------------------------------------------ pages
// ---------------------------------------------------------------- bibliothèques de projecteurs : dossier Titan (.d4) et GDTF Share
const https = require('https'), GDTF_BASE = process.env.GDTF_BASE || 'https://gdtf-share.com/apis/public/', LIBS = { titan: null, cookies: '', gdtf: null };
const jsonOut = (res, code, o) => { res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(JSON.stringify(o)); };
function titanScan(){
  if (LIBS.titan) return LIBS.titan; const pf = [process.env.TITAN_LIB, process.env['ProgramFiles'] && path.join(process.env['ProgramFiles'], 'Avolites', 'Titan', 'FixtureLibrary'), process.env['ProgramFiles(x86)'] && path.join(process.env['ProgramFiles(x86)'], 'Avolites', 'Titan', 'FixtureLibrary'), path.join(os.homedir(), 'Documents', 'Titan', 'Personalities')].filter(Boolean);
  const files = {}, dirs = []; for (const d of pf){ let l; try { l = fs.readdirSync(d); } catch (_){ continue; } dirs.push(d); for (const n of l) if (/\.d4$/i.test(n) && !files[n]) files[n] = path.join(d, n); }
  return LIBS.titan = { dirs, files };
}
/* la connexion à GDTF Share. Le service a deux façons connues de recevoir les identifiants : en JSON (sa documentation) ou en formulaire (ce que fait le client libre BlenderDMX). Si la première est refusée, on essaie la seconde. */
async function gdtfLogin(cred){ LIBS.cookies = ''; LIBS.gdtf = null; let r = await gdtfReq('POST', 'login.php', cred), j = {}; try { j = JSON.parse(r.buf.toString()); } catch (_){ }
  if (!(r.code === 200 && j.result)){ LIBS.cookies = ''; const r2 = await gdtfReq('POST', 'login.php', cred, true); let j2 = {}; try { j2 = JSON.parse(r2.buf.toString()); } catch (_){ } if (r2.code === 200 && j2.result){ r = r2; j = j2; } }
  if (r.code === 200 && j.result){ if (SHARE.state === 'login'){ SHARE.state = 'pause'; SHARE.msg = ''; }          /* 4.105 : reconnecté après une session expirée en plein téléchargement → il ne reste qu'à « Reprendre » */
    return { ok: true, notice: j.notice || '' }; } LIBS.cookies = ''; return { ok: false, error: j.error || ('réponse ' + r.code) }; }
/* pas (ou plus) de session, et des identifiants mémorisés : on se reconnecte sans rien demander. Rend true si la session est rouverte. */
async function gdtfAuto(){ const c = cfgRead(); if (!(c.gdtfUser && c.gdtfPass)) return false; try { return (await gdtfLogin({ user: c.gdtfUser, password: c.gdtfPass })).ok; } catch (_){ return false; } }
function gdtfReq(method, file, body, form){ return new Promise((ok, ko) => { const u = new URL(file, GDTF_BASE), lib = u.protocol === 'http:' ? http : https, data = body ? Buffer.from(form ? new URLSearchParams(body).toString() : JSON.stringify(body)) : null;
  const r = lib.request(u, { method, timeout: 30000, headers: { 'User-Agent': 'StageFactory', ...(LIBS.cookies ? { Cookie: LIBS.cookies } : {}), ...(data ? { 'Content-Type': form ? 'application/x-www-form-urlencoded' : 'application/json', 'Content-Length': data.length } : {}) } }, q => { const ch = []; q.on('data', c => ch.push(c)); q.on('end', () => { const sc = q.headers['set-cookie']; if (sc) LIBS.cookies = sc.map(c => c.split(';')[0]).join('; '); ok({ code: q.statusCode, type: q.headers['content-type'] || '', buf: Buffer.concat(ch) }); }); });
  r.on('timeout', () => r.destroy(new Error('délai dépassé'))); r.on('error', ko); if (data) r.write(data); r.end(); }); }
// ---------------------------------------------------------------- assistant IA : la clé API de l'utilisateur reste sur cet ordinateur, la page ne la revoit jamais
// le dossier de réglages garde le nom d'Onex Previz : la clé API et le connecteur déjà en place restent valables
const CFG_FILE = path.join(process.env.APPDATA || path.join(os.homedir(), '.config'), 'OnexPreviz', 'config.json'), AI_BASE = process.env.AI_BASE || 'https://api.anthropic.com/v1/messages', AI_MODEL = 'claude-sonnet-5-5';
const cfgRead = () => { try { return JSON.parse(fs.readFileSync(CFG_FILE, 'utf8')); } catch (_){ return {}; } }, cfgWrite = c => { fs.mkdirSync(path.dirname(CFG_FILE), { recursive: true }); fs.writeFileSync(CFG_FILE, JSON.stringify(c), { mode: 0o600 }); };
const bodyOf = req => new Promise(ok => { const ch = []; let n = 0; req.on('data', c => { n += c.length; if (n < 6e7) ch.push(c); });   // large : le créateur de salle envoie des pages de plans en image
  req.on('end', () => { try { ok(JSON.parse(Buffer.concat(ch).toString() || '{}')); } catch (_){ ok({}); } }); });
// ---------------------------------------------------------------- 4.91 : console Avolites Titan, par son API web (http://<console>:4430/titan/…)
// La page ne peut pas parler à la console elle-même (autre origine). La passerelle relaie, et seulement cela : port de l'API, chemin /titan/, adresse IPv4 écrite en chiffres (ou localhost).
// Les appels sont faits l'un après l'autre, dans l'ordre donné : le patch de Titan se fait en plusieurs réglages successifs.
const TITAN_PORT = +process.env.TITAN_PORT || 4430;
/* 4.93 : deux API chez Avolites. 4430 = le service web à part (WebAPIService) ; 4431 = l'API que Titan Go porte lui-même, désactivée d'origine (Titan Go.dll.config, webapi.enabled / webapi.port).
   Chez Benjamin (Titan Go 19.2) le service du 4430 répond « Titan is unavailable » alors que Titan tourne : la fenêtre laisse choisir le port. Ports admis : 4430 à 4439. TITAN_PORT_4431 sert aux essais. */
const titanPort = p => p === 4430 ? TITAN_PORT : p === 4431 && process.env.TITAN_PORT_4431 ? +process.env.TITAN_PORT_4431 : p;
function titanRoute(req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  if (req.method !== 'POST') return jsonOut(res, 405, { error: 'POST attendu' });
  bodyOf(req).then(async b => { const host = String(b.host || '').trim(), calls = Array.isArray(b.calls) ? b.calls.slice(0, 60) : [];
    const port = b.port == null ? 4430 : Math.round(+b.port); if (!(port >= 4430 && port <= 4439)) return jsonOut(res, 200, { error: 'Port de l\'API de Titan : entre 4430 et 4439 (4430 d\'origine, 4431 pour l\'API de Titan Go).' });
    const ip = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/.exec(host); if (ip && !ip.slice(1).every(n => +n <= 255)) return jsonOut(res, 200, { error: `« ${host} » n'est pas une adresse IP : chaque nombre va de 0 à 255 (${ip.slice(1).filter(n => +n > 255).join(', ')} est trop grand).` });
    if (host !== 'localhost' && !(ip && ip.slice(1).every(n => +n <= 255))) return jsonOut(res, 200, { error: 'Adresse de la console : une adresse IP en chiffres (par exemple 192.168.1.30), ou localhost.' });
    const out = []; for (const c of calls){ const pth = String(c.path || ''), m = c.m === 'POST' ? 'POST' : 'GET'; if (!/^\/titan\/[\w\-./%?&=+,:~!*'()@]*$/.test(pth) || pth.length > 2000){ out.push({ err: 'chemin refusé' }); if (b.stop) break; continue; }
      const t0 = Date.now(), r = await new Promise(ok => { const data = m === 'POST' ? Buffer.from(String(c.body ?? '')) : null;
        const q = http.request({ host: host === 'localhost' ? '127.0.0.1' : host, port: titanPort(port), path: pth, method: m, timeout: 8000, headers: data ? { 'Content-Type': 'application/json', 'Content-Length': data.length } : {} }, rs => { const ch = []; let n = 0; rs.on('data', d => { n += d.length; if (n < 4e6) ch.push(d); }); rs.on('end', () => ok({ status: rs.statusCode, body: Buffer.concat(ch).toString('utf8') })); rs.on('error', e => ok({ err: e.message })); });
        q.on('timeout', () => q.destroy(new Error('pas de réponse en 8 s'))); q.on('error', e => ok({ err: e.code === 'ECONNREFUSED' ? 'connexion refusée (Titan lancé ? bonne adresse ?)' : e.code === 'EHOSTUNREACH' || e.code === 'ENETUNREACH' ? 'console injoignable sur le réseau' : e.message })); if (data) q.write(data); q.end(); });
      /* le corps complet sert à compter (liste des poignées) ; on n'en renvoie qu'un extrait, avec le nombre d'identifiants qu'il contient */
      const body = r.body || ''; out.push({ status: r.status, err: r.err, ms: Date.now() - t0, len: body.length, ids: (body.match(/"titanId"/g) || []).length, body: body.slice(0, 1500) }); if (b.stop && (r.err || !(r.status >= 200 && r.status < 300))) break; }
    jsonOut(res, 200, { port, results: out }); }); }
/* 4.92 — premier essai réel (Benjamin, Titan Go 19.2, 5.12.2026) : « Titan is unavailable — unable to connect to the Titan engine ». Pour comprendre SUR SON POSTE, en lecture seule :
   - Titan (le moteur) tourne-t-il ? Processus « Titan.exe » (forum Avolites : le moteur apparaît sous ce nom dans le gestionnaire des tâches) ;
   - depuis Titan 19, l'API web du port 4430 est un service à part, réglé par Program Files\Avolites\WebAPI\<version>\WebAPIService.dll.config : webapi.enabled, webapi.port, webapi.pre19Compatibility
     (relevé sur un poste Titan 19.2 par l'auteur d'un outil tiers, github.com/thomasshepley/SLAPP ; notes de version 19.2 citées : « Older call types can now be accessed by setting 'pre19Compatibility' to true in the config file »).
   Rien n'est modifié : on lit, on dit. TITAN_AVO_DIR et TITAN_DIAG_PROCS servent aux essais. */
function titanDiag(req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  /* 4.93 : tous les fichiers de réglage d'Avolites qui parlent de l'API (clé « webapi.… »), sur deux niveaux de dossiers : WebAPI\<version>\WebAPIService.dll.config (le service du 4430)
     ET Titan Go\Titan Go.dll.config (l'API propre de Titan Go, port 4431, relevée par un utilisateur de Titan Go : note.com/chic_liger5247, « Titan×AI Experiment Log #05 »). TITAN_AVO_DIR sert aux essais. */
  const out = { win: process.platform === 'win32', cfg: [], engine: null, procs: [] }, roots = process.env.TITAN_AVO_DIR ? [process.env.TITAN_AVO_DIR] : [process.env['ProgramFiles'], process.env['ProgramFiles(x86)']].filter(Boolean).map(b => path.join(b, 'Avolites'));
  const scan = (d, depth) => { let l = []; try { l = fs.readdirSync(d, { withFileTypes: true }); } catch (_){ return; } for (const e of l){ const fp = path.join(d, e.name); if (e.isDirectory()){ if (depth < 2) scan(fp, depth + 1); continue; } if (!/\.(dll|exe)\.config$/i.test(e.name) || out.cfg.length >= 12) continue; let t; try { if (fs.statSync(fp).size > 400000) continue; t = fs.readFileSync(fp, 'utf8'); } catch (_){ continue; } if (!/key="webapi\./i.test(t)) continue;
      const k = n => { const m = new RegExp('key="' + n.replace(/\./g, '\\.') + '"\\s+value="([^"]*)"', 'i').exec(t); return m ? m[1] : null; }; out.cfg.push({ file: fp, ver: path.basename(d), name: e.name, svc: /webapiservice/i.test(e.name), enabled: k('webapi.enabled'), port: k('webapi.port'), pre19: k('webapi.pre19Compatibility') }); } };
  for (const r of roots) scan(r, 0);
  const done = names => { if (names){ out.engine = names.some(n => /^Titan\.exe$/i.test(n)); out.procs = [...new Set(names.filter(n => /titan|avolites|webapi/i.test(n)))].slice(0, 20); } jsonOut(res, 200, out); };
  if (process.env.TITAN_DIAG_PROCS != null){ let v = process.env.TITAN_DIAG_PROCS; if (v[0] === '@'){ try { v = fs.readFileSync(v.slice(1), 'utf8').trim(); } catch (_){ v = ''; } } return done(v.split(',').filter(Boolean)); }
  if (!out.win) return done(null);
  exec('tasklist /FO CSV /NH', { timeout: 7000, windowsHide: true }, (e, so) => done(e ? null : String(so).split(/\r?\n/).map(l => (l.split('","')[0] || '').replace(/"/g, '')).filter(Boolean)));
}
function aiRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  const c = cfgRead();
  if (p === '/api/ai/status') return jsonOut(res, 200, { hasKey: !!c.aiKey, model: c.aiModel || AI_MODEL, tail: c.aiKey ? c.aiKey.slice(-4) : '' });
  if (p === '/api/ai/key' && req.method === 'POST') return void bodyOf(req).then(b => { const k = String(b.key || '').trim(); if (b.clear){ delete c.aiKey; } else if (k){ if (!/^[\w\-]{20,300}$/.test(k)) return jsonOut(res, 200, { ok: false, error: 'Cette clé n\'a pas la forme attendue.' }); c.aiKey = k; } if (b.model) c.aiModel = String(b.model).trim().slice(0, 80); try { cfgWrite(c); } catch (e){ return jsonOut(res, 200, { ok: false, error: 'Écriture impossible : ' + e.message }); } jsonOut(res, 200, { ok: true, hasKey: !!c.aiKey, model: c.aiModel || AI_MODEL }); });
  /* 4.90 (Benjamin, 4.12.2026 : « pourquoi je ne peux pas choisir le modèle pour l'assistant IA ? ») : la liste des modèles que CETTE clé peut utiliser, demandée à Anthropic
     (GET /v1/models, platform.claude.com/docs/en/api/models/list). Rien n'est inscrit en dur : les modèles changent, le logiciel montre ceux que l'API annonce. */
  if (p === '/api/ai/models'){ if (!c.aiKey) return jsonOut(res, 200, { error: 'Aucune clé API enregistrée.', code: 'no_key' });
    const u = new URL(/\/messages\/?$/.test(AI_BASE) ? AI_BASE.replace(/\/messages\/?$/, '/models') : AI_BASE.replace(/\/?$/, '/models')); u.searchParams.set('limit', '100'); const lib = u.protocol === 'http:' ? http : https;
    const r = lib.request(u, { method: 'GET', timeout: 20000, headers: { 'x-api-key': c.aiKey, 'anthropic-version': '2023-06-01' } }, q => { const ch = []; q.on('data', d => ch.push(d)); q.on('end', () => { let j = null; try { j = JSON.parse(Buffer.concat(ch).toString()); } catch (_){ }
      if (q.statusCode !== 200 || !j || !Array.isArray(j.data)) return jsonOut(res, 200, { error: (j && j.error && j.error.message) || ('réponse ' + q.statusCode), code: q.statusCode === 401 ? 'bad_key' : 'api' });
      jsonOut(res, 200, { current: c.aiModel || AI_MODEL, models: j.data.filter(m => m && typeof m.id === 'string' && m.lifecycle !== 'retired').map(m => ({ id: m.id, name: String(m.display_name || m.id), line: m.line || null, lifecycle: m.lifecycle || null, retires: m.retires_at || null, images: m.capabilities && m.capabilities.image_input ? m.capabilities.image_input.supported !== false : null })) }); }); });
    r.on('timeout', () => r.destroy(new Error('délai dépassé'))); r.on('error', e => jsonOut(res, 200, { error: 'Service injoignable : ' + e.message, code: 'network' })); return void r.end(); }
  if (p === '/api/ai/chat' && req.method === 'POST') return void bodyOf(req).then(b => { if (!c.aiKey) return jsonOut(res, 200, { error: 'Aucune clé API enregistrée.', code: 'no_key' });
    /* 4.89 (Benjamin, 4.12.2026, « Améliorer l'environnement » : « Invalid signature in thinking block. The block is bound to a different conversation »).
       Les modèles récents réfléchissent d'office et lient chaque bloc de réflexion à tout ce qui le précède dans l'échange. Or le créateur d'environnement allège les anciens messages
       (il retire les vieilles images des plans) : les réflexions suivantes ne correspondent plus, et l'API refusait TOUT l'échange. Remède documenté par Anthropic
       (platform.claude.com/docs/en/build-with-claude/preserved-thinking/fix-bound-to-a-different-conversation) : demander à l'API d'écarter elle-même ces blocs (« drop_block », en-tête bêta).
       Trois essais au plus : 1. avec ce réglage ; 2. si l'API refuse le réglage lui-même (modèle plus ancien choisi par l'utilisateur) : sans lui ;
       3. si elle refuse encore un bloc « lié à un autre échange » : sans aucun bloc de réflexion (l'autre remède documenté). */
    const base = { model: c.aiModel || AI_MODEL, max_tokens: Math.max(500, Math.min(16000, +b.max_tokens || 8000))          /* 4.83 : 2000 coupait la commande dès qu'il y avait beaucoup d'objets à poser (la page demande 16000) */, system: String(b.system || ''), messages: b.messages || [], tools: b.tools || [] }, u = new URL(AI_BASE), lib = u.protocol === 'http:' ? http : https;
    const noThink = ms => ms.map(m => (Array.isArray(m.content) ? { ...m, content: m.content.filter(x => !(x && (x.type === 'thinking' || x.type === 'redacted_thinking'))) } : m)).filter(m => !Array.isArray(m.content) || m.content.length);
    const BOUND = /bound to a different conversation/i, FIELD = /block_binding|prefix_mismatch_behavior|thinking-binding-controls|anthropic-beta|adaptive|thinking(\.type)?:|Extra inputs are not permitted/i;
    const call = step => { const bind = step === 0, body = { ...base, ...(bind ? { thinking: { type: 'adaptive', block_binding: { prefix_mismatch_behavior: 'drop_block' } } } : {}), ...(step === 2 ? { messages: noThink(base.messages) } : {}) }, data = Buffer.from(JSON.stringify(body));
      const r = lib.request(u, { method: 'POST', timeout: 300000, headers: { 'content-type': 'application/json', 'content-length': data.length, 'x-api-key': c.aiKey, 'anthropic-version': '2023-06-01', ...(bind ? { 'anthropic-beta': 'thinking-binding-controls-2026-08-01' } : {}) } }, q => { const ch = []; q.on('data', d => ch.push(d)); q.on('end', () => { let j = null; try { j = JSON.parse(Buffer.concat(ch).toString()); } catch (_){ }
        if (q.statusCode === 400 && j && j.error){ const msg = String(j.error.message || ''); if (step === 0 && !BOUND.test(msg) && FIELD.test(msg)) return call(1); if (step < 2 && BOUND.test(msg)) return call(2); }
        if (q.statusCode !== 200 || !j) return jsonOut(res, 200, { error: (j && j.error && j.error.message) || ('réponse ' + q.statusCode), code: q.statusCode === 401 ? 'bad_key' : q.statusCode === 404 ? 'bad_model' : q.statusCode === 429 ? 'rate_limited' : 'api' }); jsonOut(res, 200, { content: j.content || [], stop: j.stop_reason, usage: j.usage || null, ...(step ? { essai: step + 1 } : {}) }); }); });
      r.on('timeout', () => r.destroy(new Error('délai dépassé'))); r.on('error', e => jsonOut(res, 200, { error: 'Service injoignable : ' + e.message, code: 'network' })); r.write(data); r.end(); };
    call(0); });
  jsonOut(res, 404, { error: 'inconnu' });
}
// ---------------------------------------------------------------- rendu IA de la vue 3D : modèles d'image de Google (« Nano Banana »), clé Google gardée ici comme celle de l'assistant
const IMG_BASE = process.env.IMG_BASE || 'https://generativelanguage.googleapis.com/v1beta/models/', IMG_MODELS = ['gemini-3.1-flash-image', 'gemini-3-pro-image', 'gemini-3.1-flash-lite-image'], IMG_WAIT = +process.env.IMG_WAIT || 2500;
function imgRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  const c = cfgRead();
  if (p === '/api/img/status') return jsonOut(res, 200, { hasKey: !!c.imgKey, model: c.imgModel || IMG_MODELS[0], models: IMG_MODELS, tail: c.imgKey ? c.imgKey.slice(-4) : '' });
  if (p === '/api/img/key' && req.method === 'POST') return void bodyOf(req).then(b => { const k = String(b.key || '').trim(); if (b.clear){ delete c.imgKey; } else { if (!/^[\w\-.]{20,300}$/.test(k)) return jsonOut(res, 200, { ok: false, error: 'Cette clé n\'a pas la forme attendue.' }); c.imgKey = k; }
    try { cfgWrite(c); } catch (e){ return jsonOut(res, 200, { ok: false, error: 'Écriture impossible : ' + e.message }); } jsonOut(res, 200, { ok: true, hasKey: !!c.imgKey }); });
  if (p === '/api/img/gen' && req.method === 'POST') return void bodyOf(req).then(b => { if (!c.imgKey) return jsonOut(res, 200, { error: 'Aucune clé Google enregistrée.', code: 'no_key' });
    const model = String(b.model || c.imgModel || IMG_MODELS[0]).trim(); if (!/^[\w.\-]{3,80}$/.test(model)) return jsonOut(res, 200, { error: 'Nom de modèle invalide.', code: 'bad_model' });
    if (typeof b.image !== 'string' || !/^image\/(png|jpeg|webp)$/.test(b.mime || '') || !b.prompt) return jsonOut(res, 200, { error: 'Demande incomplète.', code: 'bad_request' });
    const data = Buffer.from(JSON.stringify({ contents: [{ parts: [{ text: String(b.prompt).slice(0, 6000) }, { inline_data: { mime_type: b.mime, data: b.image } }] }], generationConfig: { responseModalities: ['TEXT', 'IMAGE'] } }));
    // un appel à Google pour un modèle donné ; rend { sc, j } (sc = 0 : réseau)
    const call = (mdl, done) => { const u = new URL(IMG_BASE + encodeURIComponent(mdl) + ':generateContent'), lib = u.protocol === 'http:' ? http : https; let fin = false; const end = x => { if (!fin){ fin = true; done(x); } };
      const r = lib.request(u, { method: 'POST', timeout: 240000, headers: { 'content-type': 'application/json', 'content-length': data.length, 'x-goog-api-key': c.imgKey } }, q => { const ch = []; q.on('data', d => ch.push(d)); q.on('end', () => { let j = null; try { j = JSON.parse(Buffer.concat(ch).toString()); } catch (_){ } end({ sc: q.statusCode, j }); }); });
      r.on('timeout', () => r.destroy(new Error('délai dépassé'))); r.on('error', e => end({ sc: 0, net: e.message })); r.write(data); r.end(); };
    // Google surchargé (503, 500, 529) : on réessaie une fois le même modèle, puis les autres modèles de la liste, avant de renoncer
    const busy = x => x.sc === 503 || x.sc === 500 || x.sc === 529 || (x.j && x.j.error && /overloaded|high demand|unavailable/i.test(x.j.error.message || '')), plan = [model, model, ...IMG_MODELS.filter(m => m !== model)], tried = [];
    const step = i => call(plan[i], x => { const mdl = plan[i]; if (busy(x) && i + 1 < plan.length){ tried.push(mdl); return void setTimeout(() => step(i + 1), i === 0 ? IMG_WAIT : 400); }
      const j = x.j, sc = x.sc, m = (j && j.error && j.error.message) || (x.net ? x.net : 'réponse ' + sc), was = tried.length ? ' (essayé : ' + [...new Set([...tried, mdl])].join(', ') + ')' : '';
      if (sc === 0) return jsonOut(res, 200, { code: 'network', error: 'Google injoignable : ' + m + '. Vérifie la connexion Internet de cet ordinateur.' });
      if (sc !== 200 || !j){
        if (busy(x)) return jsonOut(res, 200, { code: 'busy', error: 'Les serveurs de Google sont surchargés en ce moment' + was + '. Ce n\'est ni ta clé ni le logiciel : réessaie dans quelques minutes.' });
        if (sc === 404) return jsonOut(res, 200, { code: 'bad_model', error: 'Google ne connaît pas (ou plus) le modèle « ' + mdl + ' » : choisis-en un autre dans la liste, ou tape le nom affiché dans Google AI Studio.' });
        if (sc === 429) return jsonOut(res, 200, { code: 'rate_limited', error: (/limit:\s*0|free.?tier|billing/i.test(m) ? 'Cette clé Google n\'a pas de quota pour les modèles d\'image : ils ne sont pas compris dans l\'offre gratuite. Active la facturation du projet dans Google AI Studio (Paramètres → Facturation), puis réessaie.' : 'Quota Google dépassé ou trop de demandes d\'un coup : attends une minute et réessaie.') + ' (' + String(m).slice(0, 220) + ')' });
        if (sc === 401 || sc === 403 || /api key not valid|API_KEY_INVALID|permission/i.test(m)) return jsonOut(res, 200, { code: 'bad_key', error: 'Google refuse cette clé : elle est fausse, supprimée, ou n\'a pas le droit d\'utiliser l\'API Gemini. « Oublier la clé Google », puis colle une clé neuve créée dans Google AI Studio. (' + String(m).slice(0, 220) + ')' });
        return jsonOut(res, 200, { code: 'api', error: 'Google a refusé la demande (' + sc + ') : ' + String(m).slice(0, 300) }); }
      const parts = (j.candidates && j.candidates[0] && j.candidates[0].content && j.candidates[0].content.parts) || [], im = parts.find(q => q.inlineData || q.inline_data), d = im && (im.inlineData || im.inline_data);
      if (!d) return jsonOut(res, 200, { code: 'no_image', error: 'Le modèle n\'a pas renvoyé d\'image' + ((parts.find(q => q.text) || {}).text ? ' : ' + String(parts.find(q => q.text).text).slice(0, 300) : (j.promptFeedback && j.promptFeedback.blockReason ? ' (demande bloquée : ' + j.promptFeedback.blockReason + ')' : (j.candidates && j.candidates[0] && j.candidates[0].finishReason ? ' (arrêt : ' + j.candidates[0].finishReason + ')' : '.'))) });
      if (mdl === model && model !== c.imgModel){ c.imgModel = model; try { cfgWrite(c); } catch (_){ } }          // on ne retient un nom de modèle que s'il a marché, et seulement celui qui a été demandé
      jsonOut(res, 200, { image: d.data, mime: d.mimeType || d.mime_type || 'image/png', model: mdl, fallback: mdl !== model ? model : undefined }); });
    step(0); });
  jsonOut(res, 404, { error: 'inconnu' });
}
// ---------------------------------------------------------------- connecteur Claude (MCP) : mcp.js dépose des appels d'outils, la fenêtre les exécute
const MCP = { q: [], wait: null, pend: new Map(), n: 0, lastPoll: 0, tools: null }, MCP_CACHE = path.join(path.dirname(CFG_FILE), 'mcp-tools.json');
const MCP_ATTENTE = +process.env.MCP_ATTENTE_MS || 25000;          /* durée d'une attente de travail ; MCP_ATTENTE_MS pour les essais (tools/t193.py) */
// une commande en file part dès que la fenêtre qui doit la recevoir attend du travail (elle vient de redemander, ou une autre fenêtre a pris le relais d'une fenêtre fermée)
function mcpServe(){ while (MCP.q && MCP.q.length){ const own = mcpOwner(), w = own && MCP.wins.get(own); if (!w || !w.res) return; const r = w.res; w.res = null; clearTimeout(w.t); w.seen = Date.now(); w.busy = true; jsonOut(r, 200, MCP.q.shift()); } }
setInterval(() => { try { mcpServe(); } catch (_){ } }, 1000).unref?.();
function mcpOwner(){ const now = Date.now(); let best = null, bf = -1; for (const [k, v] of (MCP.wins || new Map())){ if (v.gone || (!v.res && now - v.seen > (v.busy ? 90000 : 40000))) continue;          /* fenêtre fermée : sa connexion s'est coupée (gone), ou plus aucun signe depuis longtemps.
       4.81 : avant, une fenêtre sans attente en cours depuis 4 s passait pour fermée. Or une page occupée (gros projet, premier passage en mode spectacle, machine lente) met parfois plus de 4 s à redemander du travail :
       la commande partait alors dans l'autre fenêtre. Maintenant la fenêtre utilisée en dernier garde la commande tant que sa connexion n'a pas été coupée ; la commande l'attend. */ if (v.focus > bf || (v.focus === bf && v.res && !(best && MCP.wins.get(best).res))){ bf = v.focus; best = k; } } return best; }
function mcpRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  if (p === '/api/mcp/info') return jsonOut(res, 200, { node: process.execPath, script: path.join(__dirname, 'mcp.js'), window: Date.now() - MCP.lastPoll < 40000, tools: (MCP.tools || []).length, platform: process.platform });
  if (p === '/api/mcp/tools') return jsonOut(res, 200, { tools: MCP.tools || [] });
  if (p === '/api/mcp/register' && req.method === 'POST') return void bodyOf(req).then(b => { if (Array.isArray(b.tools)){ MCP.tools = b.tools; try { fs.mkdirSync(path.dirname(MCP_CACHE), { recursive: true }); fs.writeFileSync(MCP_CACHE, JSON.stringify(b.tools)); } catch (_){ } } jsonOut(res, 200, { ok: true }); });
  /* 4.70 : plusieurs fenêtres StageFactory ouvertes sur la même passerelle (par exemple la tienne et celle du navigateur de Claude). Avant, la commande partait à celle qui avait interrogé la dernière : au hasard. Maintenant chaque fenêtre s'annonce (w) avec l'heure de sa dernière utilisation (f) ; la commande va à la fenêtre utilisée en dernier. */
  if (p === '/api/mcp/focus'){ const q = new URL(req.url, 'http://x').searchParams, id = q.get('w') || '_', f = +q.get('f') || 0, w = MCP.wins && MCP.wins.get(id); if (!MCP.foc) MCP.foc = new Map(); MCP.foc.set(id, Math.max(MCP.foc.get(id) || 0, f)); if (w) w.focus = Math.max(w.focus, f); return jsonOut(res, 200, { ok: true }); }
  if (p === '/api/mcp/next'){ const q = new URL(req.url, 'http://x').searchParams, now = Date.now(), wid = q.get('w') || '_', foc = Math.max(+q.get('f') || 0, (MCP.foc && MCP.foc.get(wid)) || 0); MCP.lastPoll = now; if (!MCP.wins) MCP.wins = new Map(); for (const [k, v] of MCP.wins) if (now - v.seen > 40000 && !v.res) MCP.wins.delete(k);
    const old = MCP.wins.get(wid); if (old && old.res){ try { jsonOut(old.res, 200, {}); } catch (_){ } clearTimeout(old.t); } const w = { seen: now, focus: foc, res: null, t: null }; MCP.wins.set(wid, w);
    if (MCP.q.length && (mcpOwner() || wid) === wid){ w.busy = true; return jsonOut(res, 200, MCP.q.shift()); }
    w.res = res; w.t = setTimeout(() => { if (w.res === res){ w.res = null; w.seen = Date.now(); MCP.lastPoll = Date.now(); jsonOut(res, 200, {}); } }, MCP_ATTENTE); const parti = () => { if (w.res === res){ clearTimeout(w.t); w.res = null; w.gone = Date.now(); mcpServe(); } }; req.on('close', parti); res.on('close', parti); return; }          /* parti : la page a coupé pendant l'attente (fenêtre fermée ou rechargée) */
  if (p === '/api/mcp/result' && req.method === 'POST') return void bodyOf(req).then(b => { const h = MCP.pend.get(b.id); if (h){ MCP.pend.delete(b.id); clearTimeout(h.t); jsonOut(h.res, 200, b.error ? { error: String(b.error) } : { result: b.result }); } jsonOut(res, 200, { ok: true }); });
  if (p === '/api/mcp/call' && req.method === 'POST') return void bodyOf(req).then(async b => { let own = mcpOwner();
    /* aucune fenêtre à l'écoute : si le logiciel vient d'être lancé (la page met quelques secondes à se brancher) ou si une fenêtre répondait il y a peu (page rechargée), on l'attend jusqu'à 25 s au lieu de répondre « fenêtre fermée » (4.84 : 10 s ne suffisaient pas toujours — mesuré : la page se branche 10 à 12 s après son chargement sur une machine lente) */
    if (!own && Date.now() - MCP.lastPoll > 40000 && ((!MCP.lastPoll && process.uptime() < 180) || Date.now() - MCP.lastPoll < 180000)){ const t0 = Date.now(); while (!own && Date.now() - t0 < 25000 && Date.now() - MCP.lastPoll > 40000){ await new Promise(r => setTimeout(r, 250)); own = mcpOwner(); } }
    if (!own && Date.now() - MCP.lastPoll > 40000) return jsonOut(res, 200, { error: 'fenêtre fermée', code: 'no_window' });
    const job = { id: 'm' + (++MCP.n), name: String(b.name || ''), args: b.args || {} }; MCP.pend.set(job.id, { res, t: setTimeout(() => { if (MCP.pend.delete(job.id)) jsonOut(res, 200, { error: 'StageFactory n\'a pas répondu à temps.' }); }, 80000) });
    { const w = own && MCP.wins.get(own); if (w && w.res){ const r = w.res; w.res = null; clearTimeout(w.t); w.seen = Date.now(); w.busy = true; jsonOut(r, 200, job); } else MCP.q.push(job); } });
  jsonOut(res, 404, { error: 'inconnu' });
}
// ---------------------------------------------------------------- salles enregistrées (dimensions, perches, matériel fixe, parc) : un fichier du dossier de réglages
const VEN_FILE = path.join(path.dirname(CFG_FILE), 'venues.json');
function venueRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  if (req.method === 'GET'){ let v = {}; try { v = JSON.parse(fs.readFileSync(VEN_FILE, 'utf8')); } catch (_){ } return jsonOut(res, 200, { venues: v && typeof v === 'object' ? v : {} }); }
  if (req.method === 'POST') return void bodyOf(req).then(b => { if (!b.venues || typeof b.venues !== 'object') return jsonOut(res, 200, { ok: false, error: 'contenu attendu : venues' });
    try { fs.mkdirSync(path.dirname(VEN_FILE), { recursive: true }); const tmp = VEN_FILE + '.tmp'; fs.writeFileSync(tmp, JSON.stringify(b.venues)); try { if (fs.existsSync(VEN_FILE)) fs.copyFileSync(VEN_FILE, VEN_FILE + '.bak'); } catch (_){ } fs.renameSync(tmp, VEN_FILE); jsonOut(res, 200, { ok: true }); } catch (e){ jsonOut(res, 200, { ok: false, error: e.message }); } });
  jsonOut(res, 404, { error: 'inconnu' });
}
/* ---------------------------------------------------------------- 4.105 : la bibliothèque GDTF Share en local
   Benjamin, 6.12.2026 : « ça serait super de tout télécharger une bonne fois pour toutes et de tout avoir en local, une option pour faire ça dans StageFactory ».
   Dossier <données>/gdtf-share : un fichier par appareil (sa DERNIÈRE révision), rangé par fabricant, « Appareil [rid].gdtf », et index.json = la liste telle que GDTF Share la donne + ce qui est sur le disque.
   Une fiche à la fois, avec une courte pause entre deux : la documentation de l'API demande de ménager leurs serveurs. Pause et reprise ; relancer ne prend que le nouveau et le modifié, et retire la révision
   remplacée. Une fiche que GDTF Share ne liste plus reste sur le disque. Rien n'est jamais téléchargé deux fois. */
const SHARE = { state: 'idle', done: 0, total: 0, bytesDone: 0, bytesTotal: 0, cur: '', errs: [], idx: null, dirty: 0, stop: false, msg: '', todo: [], net: 0, plan: null }, SHARE_GAP = Math.max(0, parseInt(process.env.SF_SHARE_GAP ?? '250') || 0);
const shareGo = b => b >= 1e9 ? (b / 1e9).toFixed(1).replace('.', ',') + ' Go' : Math.max(1, Math.round(b / 1e6)) + ' Mo';
/* 4.107 (GDTF lot A) : contrôle de conformité de TOUTE la bibliothèque locale, par la machine. Chaque fiche du dossier est lue selon la norme (app/gdtfnorm.js, le même lecteur que la page) ;
   le bilan dit combien sont lisibles, quels attributs les fiches utilisent le plus sans que le logiciel les pilote encore, quelles parties de la norme elles contiennent. Une ligne par fiche dans controle-gdtf.csv. */
const AUDIT = { state: 'idle', done: 0, total: 0, res: null, error: '' };
let GNORM = null; const gnorm = () => GNORM || (GNORM = require(fs.existsSync(path.join(__dirname, 'app', 'gdtfnorm.js')) ? path.join(__dirname, 'app', 'gdtfnorm.js') : path.join(__dirname, '..', 'app', 'gdtfnorm.js')));
async function shareAudit(){ AUDIT.state = 'run'; AUDIT.done = 0; AUDIT.total = 0; AUDIT.error = '';
  try { const N = gnorm(), D = shareDir(), files = []; for (const d of fs.readdirSync(D, { withFileTypes: true })) if (d.isDirectory()) for (const f of fs.readdirSync(path.join(D, d.name))) if (/\.gdtf$/i.test(f)) files.push(path.join(d.name, f));
    AUDIT.total = files.length; const bad = [], nd = {}, ny = {}, rows = [], cell = v => '"' + String(v).replace(/"/g, '""') + '"'; let anom = 0, multi = 0, full = 0;
    for (const rel of files){ try { const R = N.report(N.read(N.xmlOfZip(fs.readFileSync(path.join(D, rel))))); if (R.issues.length) anom++; if (R.modes.some(m => m.lamps > 1)) multi++; if (!R.notDrawn && !R.notyet.length) full++;
        for (const a of R.attrs) if (!a.drawn) nd[a.attr] = (nd[a.attr] || 0) + 1; for (const q of R.notyet) ny[q.label] = (ny[q.label] || 0) + 1;
        rows.push([R.maker, R.name, rel, R.version, R.modes.length, Math.max(0, ...R.modes.map(m => m.channels)), Math.max(0, ...R.modes.map(m => m.lamps)), R.drawn, R.notDrawn, R.attrs.filter(a => !a.drawn).map(a => a.attr).join(' '), R.notyet.map(q => q.label).join(', '), R.issues.length].map(cell).join(';'));
      } catch (e){ bad.push({ file: rel, why: e.message }); rows.push(['', '', rel, '', '', '', '', '', '', '', 'ILLISIBLE : ' + e.message, ''].map(cell).join(';')); }
      AUDIT.done++; if (AUDIT.done % 5 === 0) await new Promise(r => setImmediate(r)); }
    const top = o => Object.entries(o).sort((a, b) => b[1] - a[1]).map(([k, n]) => ({ k, n })), csv = path.join(D, 'controle-gdtf.csv');
    fs.writeFileSync(csv, '\ufeff' + ['Fabricant', 'Appareil', 'Fichier', 'GDTF', 'Modes', 'Canaux (mode le plus long)', 'Lampes', 'Attributs pilotés et dessinés', 'Attributs pas encore pilotés', 'Lesquels', 'Dans la fiche, pas encore pris en charge', 'Anomalies'].map(cell).join(';') + '\r\n' + rows.join('\r\n') + '\r\n');
    AUDIT.res = { at: Date.now(), n: files.length, bad: bad.slice(0, 30), badN: bad.length, anom, multi, full, notDrawn: top(nd).slice(0, 25), notDrawnN: Object.keys(nd).length, notyet: top(ny), csv };
    try { fs.writeFileSync(path.join(D, 'controle-gdtf.json'), JSON.stringify(AUDIT.res)); } catch (_){ }
  } catch (e){ AUDIT.error = e.message; }
  AUDIT.state = 'idle'; }
const shareDir = () => { const d = path.join(dataDir(), 'gdtf-share'); fs.mkdirSync(d, { recursive: true }); return d; };
/* une fiche = un appareil (son identifiant GDTF, sinon marque + nom) chez UN déposant : la fiche du fabricant d'un côté, celle de chaque utilisateur de l'autre. Sans cela, la copie retouchée qu'un utilisateur
   dépose avec le même identifiant d'appareil prendrait la place de la fiche du fabricant dès qu'elle est plus récente. */
const shareKey = e => (e.id || e.m + '|' + e.f) + '|' + (/^manuf/i.test(e.up || '') ? 'M' : 'U:' + (e.cr || ''));
const shareName = s => { const n = String(s || '').replace(/[\\/:*?"<>|\x00-\x1f]/g, ' ').replace(/\s+/g, ' ').slice(0, 70).replace(/^[ .]+|[ .]+$/g, '') || 'sans nom'; return /^(con|prn|aux|nul|com\d|lpt\d)$/i.test(n) ? '_' + n : n; };          /* noms que Windows refuse pour un dossier */
const shareFree = () => { if (process.env.SF_SHARE_FREE) return +process.env.SF_SHARE_FREE; try { const s = fs.statfsSync(shareDir()); return Number(s.bavail) * Number(s.bsize); } catch (_){ return null; } };
function shareIdx(){ if (SHARE.idx) return SHARE.idx; let j = null; const D = shareDir(); try { j = JSON.parse(fs.readFileSync(path.join(D, 'index.json'), 'utf8')); } catch (_){ }
  const idx = j && typeof j === 'object' && j.have && Array.isArray(j.list) ? j : { v: 1, at: 0, list: [], have: {} }; for (const k of Object.keys(idx.have)){ const h = idx.have[k]; if (!h || !h.file || !fs.existsSync(path.join(D, h.file))) delete idx.have[k]; }          /* un fichier retiré à la main n'est plus compté */
  /* À l'inverse, des fiches peuvent être sur le disque sans être dans l'index (logiciel arrêté net avant l'enregistrement de l'index, index perdu) : on les repère à leur numéro « [rid] » ; sharePlan les
     reprend telles quelles au lieu de les redemander à GDTF Share. Un reste de téléchargement interrompu (.part) est retiré. */
  SHARE.orph = {}; try { const known = new Set(Object.values(idx.have).map(h => String(h.file).replace(/\\/g, '/')));
    for (const d of fs.readdirSync(D, { withFileTypes: true })){ if (!d.isDirectory()) continue;
      for (const f of fs.readdirSync(path.join(D, d.name))){ const rel = path.join(d.name, f); if (/\.part$/.test(f)){ try { fs.unlinkSync(path.join(D, rel)); } catch (_){ } continue; }
        const m = /\[(\d+)\]\.gdtf$/.exec(f); if (m && !known.has(rel.replace(/\\/g, '/'))) SHARE.orph[m[1]] = rel; } } } catch (_){ }
  return SHARE.idx = idx; }
const sharePk = f => { try { const fd = fs.openSync(f, 'r'), b = Buffer.alloc(2); fs.readSync(fd, b, 0, 2, 0); fs.closeSync(fd); return b[0] === 0x50 && b[1] === 0x4b; } catch (_){ return false; } };
function shareSave(){ const f = path.join(shareDir(), 'index.json'); fs.writeFileSync(f + '.tmp', JSON.stringify(SHARE.idx)); fs.renameSync(f + '.tmp', f); SHARE.dirty = 0; SHARE.saved = Date.now(); }
// la dernière révision de chaque appareil (GDTF Share liste toutes les révisions) : la plus récemment modifiée, puis le plus grand numéro
function shareLatest(list){ const m = new Map(); for (const e of list){ const k = shareKey(e), o = m.get(k); if (!o || (e.mod || 0) > (o.mod || 0) || ((e.mod || 0) === (o.mod || 0) && e.rid > o.rid)) m.set(k, e); } return m; }
function sharePlan(){ const idx = shareIdx(), lat = shareLatest(LIBS.gdtf || idx.list || []); let bytes = 0, have = 0, haveBytes = 0, todoBytes = 0; const todo = [];
  for (const [k, e] of lat){ bytes += e.sz || 0; let h = idx.have[k];
    if (!(h && h.rid === e.rid) && SHARE.orph && SHARE.orph[e.rid]){ const rel = SHARE.orph[e.rid], abs = path.join(shareDir(), rel); delete SHARE.orph[e.rid]; let sz = 0; try { sz = fs.statSync(abs).size; } catch (_){ }          /* déjà sur le disque, inconnue de l'index : reprise */
      if (sz >= 100 && sharePk(abs)){ if (h && h.file !== rel) try { fs.unlinkSync(path.join(shareDir(), h.file)); } catch (_){ } h = idx.have[k] = { rid: e.rid, file: rel, sz, mod: e.mod || 0 }; SHARE.dirty++; } }
    if (h && h.rid === e.rid){ have++; haveBytes += h.sz || 0; } else { todo.push(e); todoBytes += e.sz || 0; } }
  if (SHARE.dirty && SHARE.state !== 'run') try { shareSave(); } catch (_){ }
  let disk = 0, diskBytes = 0; for (const k in idx.have){ disk++; diskBytes += idx.have[k].sz || 0; }
  return SHARE.plan = { n: lat.size, bytes, have, haveBytes, todo, todoBytes, disk, diskBytes }; }
function shareStatus(){ if (!DISK_ON) return { on: false }; const run = SHARE.state === 'run', pl = run && SHARE.plan ? SHARE.plan : sharePlan(), idx = shareIdx();
  return { on: true, dir: shareDir(), online: !!LIBS.gdtf, at: idx.at || 0, state: SHARE.state, msg: SHARE.msg, n: pl.n, bytes: pl.bytes, have: run ? pl.have + SHARE.done - SHARE.errs.length : pl.have, haveBytes: run ? pl.haveBytes + SHARE.bytesDone : pl.haveBytes, disk: pl.disk, diskBytes: pl.diskBytes,
    todo: run ? SHARE.total - SHARE.done : pl.todo.length, todoBytes: run ? Math.max(0, SHARE.bytesTotal - SHARE.bytesDone) : pl.todoBytes, done: SHARE.done, total: SHARE.total, bytesDone: SHARE.bytesDone, cur: SHARE.cur, errN: SHARE.errs.length, errs: SHARE.errs.slice(-5), free: shareFree() }; }
// ce qui est sur ce poste, sous la forme de la liste en ligne (pour chercher et ajouter hors connexion)
function shareLocalList(){ if (!DISK_ON) return []; let idx; try { idx = shareIdx(); } catch (_){ return []; } const out = []; for (const e of idx.list){ const h = idx.have[shareKey(e)]; if (h && h.rid === e.rid) out.push(e); } return out; }
function shareFileOf(rid){ if (!DISK_ON) return null; try { const idx = shareIdx(), D = shareDir(); for (const k in idx.have) if (idx.have[k].rid === rid){ const f = path.join(D, idx.have[k].file); return fs.existsSync(f) ? f : null; } } catch (_){ } return null; }
async function gdtfList(){ const lst = async () => { const r = await gdtfReq('GET', 'getList.php'); let j = {}; try { j = JSON.parse(r.buf.toString()); } catch (_){ } return { r, j, bad: r.code !== 200 || !j.result || !Array.isArray(j.list) }; };
  let o = LIBS.cookies ? await lst() : { bad: true, r: { code: 401 }, j: {} }; if (o.bad && (o.r.code === 401 || o.r.code === 403 || !LIBS.cookies) && await gdtfAuto()) o = await lst(); const r = o.r, j = o.j; if (o.bad) return { ok: false, login: r.code === 401 || !LIBS.cookies, error: j.error || ('réponse ' + r.code) };
  LIBS.gdtf = j.list.map(e => ({ rid: e.rid, m: e.manufacturer || '', f: e.fixture || '', rev: e.revision || '', up: e.uploader || '', mod: e.lastModified || 0, modes: Array.isArray(e.modes) ? e.modes.map(m => [m.name, m.dmxfootprint]) : [], id: e.uuid || '', sz: +e.filesize || 0, cr: e.creator || '' }));
  if (DISK_ON) try { const idx = shareIdx(); idx.list = LIBS.gdtf; idx.at = Date.now(); if (Object.keys(idx.have).length) shareSave(); } catch (_){ }          /* la liste est gardée avec la bibliothèque locale : c'est elle qui sert hors connexion */
  return { ok: true }; }
async function shareRun(){ const idx = shareIdx(), D = shareDir(), list = SHARE.todo.slice(); SHARE.state = 'run'; SHARE.stop = false;
  try { for (const e of list){ if (SHARE.stop) break; SHARE.cur = (e.m + ' — ' + e.f).trim(); let r;
      try { r = await gdtfReq('GET', 'downloadFile.php?rid=' + e.rid); if ((r.code === 401 || r.code === 403) && await gdtfAuto()) r = await gdtfReq('GET', 'downloadFile.php?rid=' + e.rid); } catch (x){ r = { code: 0, err: x.message, buf: Buffer.alloc(0), type: '' }; }
      if (r.code === 401 || r.code === 403){ LIBS.cookies = ''; LIBS.gdtf = null; SHARE.state = 'login'; SHARE.msg = 'La session GDTF Share a expiré : reconnecte-toi, puis « Reprendre ».'; break; }
      if (r.code === 200 && !/json/.test(r.type) && r.buf.length >= 100 && r.buf[0] === 0x50 && r.buf[1] === 0x4b){ SHARE.net = 0; const k = shareKey(e), sub = shareName(e.m), rel = path.join(sub, shareName(e.f) + ' [' + e.rid + '].gdtf');
        try { fs.mkdirSync(path.join(D, sub), { recursive: true }); fs.writeFileSync(path.join(D, rel + '.part'), r.buf); fs.renameSync(path.join(D, rel + '.part'), path.join(D, rel)); }
        catch (x){ try { fs.unlinkSync(path.join(D, rel + '.part')); } catch (_){ }          /* une fiche qui ne s'écrit pas (nom refusé, droits) ne bloque pas les autres ; disque plein : on s'arrête là, proprement */
          if (x.code === 'ENOSPC'){ SHARE.state = 'pause'; SHARE.msg = 'Le disque est plein : libère de la place, puis « Reprendre ».'; break; }
          SHARE.errs.push({ rid: e.rid, n: SHARE.cur, why: 'écriture impossible (' + (x.code || x.message) + ')' }); SHARE.done++; continue; }
        const old = idx.have[k]; if (old && old.file !== rel) try { fs.unlinkSync(path.join(D, old.file)); } catch (_){ }
        idx.have[k] = { rid: e.rid, file: rel, sz: r.buf.length, mod: e.mod || 0 }; SHARE.bytesDone += r.buf.length; if (++SHARE.dirty >= 25 || Date.now() - (SHARE.saved || 0) > 5000) shareSave(); }          /* l'index suit de près : logiciel fermé en plein téléchargement, presque rien n'est à reprendre */
      else { SHARE.errs.push({ rid: e.rid, n: SHARE.cur, why: r.err || (r.code === 200 ? 'fichier illisible' : 'réponse ' + r.code) }); if (r.code === 0 && ++SHARE.net >= 3){ SHARE.done++; SHARE.state = 'pause'; SHARE.msg = 'GDTF Share ne répond plus : vérifie la connexion, puis « Reprendre ».'; break; } }
      SHARE.done++; if (SHARE_GAP) await new Promise(z => setTimeout(z, SHARE_GAP)); }
  } catch (x){ SHARE.state = 'pause'; SHARE.msg = 'Téléchargement arrêté : ' + x.message; }
  try { shareSave(); } catch (x){ SHARE.msg = SHARE.msg || 'Index de la bibliothèque non enregistré : ' + x.message; }
  SHARE.cur = ''; if (SHARE.state === 'run') SHARE.state = SHARE.stop && SHARE.done < SHARE.total ? 'pause' : 'done'; SHARE.plan = null; }
function libRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  const q = new URL(req.url, 'http://x').searchParams;
  if (p === '/api/lib/titan/list'){ if (q.get('refresh')) LIBS.titan = null; const t = titanScan(); return jsonOut(res, 200, { dirs: t.dirs, files: Object.keys(t.files).sort((a, b) => a.localeCompare(b)) }); }
  if (p === '/api/lib/titan/get'){ const f = titanScan().files[q.get('f') || '']; if (!f) return jsonOut(res, 404, { error: 'fichier inconnu' }); return fs.readFile(f, (e, d) => { if (e) return jsonOut(res, 500, { error: e.message }); res.writeHead(200, { 'Content-Type': 'application/xml' }); res.end(d); }); }
  /* 4.95 — Benjamin, 5.12.2026 : « il faudrait pouvoir se rappeler du mot de passe et identifiant GDTF Share car je dois le retaper à chaque fois ».
     Si l'utilisateur coche « Se souvenir », l'identifiant et le mot de passe sont gardés dans le fichier de réglages de la passerelle (config.json du compte de l'ordinateur, là où est déjà la clé de l'assistant).
     Le mot de passe ne revient JAMAIS vers la page : elle demande « connecte-toi avec ce qui est mémorisé », et la passerelle le fait. Session expirée : la passerelle se reconnecte toute seule, une fois. */
  if (p === '/api/lib/gdtf/saved') { const c = cfgRead(); return jsonOut(res, 200, { user: c.gdtfUser || '', has: !!(c.gdtfUser && c.gdtfPass) }); }
  if (p === '/api/lib/gdtf/forget' && req.method === 'POST'){ const c = cfgRead(); delete c.gdtfUser; delete c.gdtfPass; try { cfgWrite(c); } catch (e){ return jsonOut(res, 200, { ok: false, error: e.message }); } return jsonOut(res, 200, { ok: true }); }
  if (p === '/api/lib/gdtf/login' && req.method === 'POST'){ const ch = []; req.on('data', c => ch.push(c)); return req.on('end', async () => { try { const b = JSON.parse(Buffer.concat(ch).toString() || '{}'), c = cfgRead();
      if (b.saved && !(c.gdtfUser && c.gdtfPass)) return jsonOut(res, 200, { ok: false, error: 'aucun identifiant mémorisé', none: true });
      const cred = b.saved ? { user: c.gdtfUser, password: c.gdtfPass } : { user: String(b.user || ''), password: String(b.password || '') }, r = await gdtfLogin(cred);
      if (r.ok && !b.saved){ let warn = ''; const c2 = cfgRead(); if (b.keep){ c2.gdtfUser = cred.user; c2.gdtfPass = cred.password; } else { delete c2.gdtfUser; delete c2.gdtfPass; } try { cfgWrite(c2); } catch (e){ warn = 'Connecté, mais les identifiants n\'ont pas pu être mémorisés : ' + e.message; } r.kept = !!b.keep && !warn; if (warn) r.warn = warn; }
      if (!r.ok && b.saved) r.user = c.gdtfUser;
      jsonOut(res, 200, r); } catch (e){ jsonOut(res, 200, { ok: false, error: 'GDTF Share injoignable : ' + e.message }); } }); }
  /* 4.105 : la liste passe par gdtfList (elle sert aussi à la bibliothèque locale). Sans session ni réseau, s'il y a des fiches sur ce poste, c'est elles qu'on rend (offline) : la recherche marche hors connexion. */
  if (p === '/api/lib/gdtf/list') return void (async () => { let o; try { o = LIBS.gdtf && !q.get('refresh') ? { ok: true } : await gdtfList(); } catch (e){ o = { ok: false, error: 'GDTF Share injoignable : ' + e.message }; }
      if (o.ok) return jsonOut(res, 200, { ok: true, list: LIBS.gdtf }); const loc = q.get('online') ? [] : shareLocalList(); if (loc.length) return jsonOut(res, 200, { ok: true, offline: true, at: shareIdx().at || 0, why: o.login ? '' : o.error, list: loc }); jsonOut(res, 200, o); })();
  if (p === '/api/lib/gdtf/local') return void (() => { try { jsonOut(res, 200, shareStatus()); } catch (e){ jsonOut(res, 200, { on: false, error: e.message }); } })();
  if (p === '/api/lib/gdtf/local/audit'){ if (req.method === 'POST' && AUDIT.state !== 'run') shareAudit(); return jsonOut(res, 200, { ok: true, state: AUDIT.state, done: AUDIT.done, total: AUDIT.total, res: AUDIT.res, error: AUDIT.error || '' }); }
  if (p === '/api/lib/gdtf/local/pause' && req.method === 'POST'){ if (SHARE.state === 'run') SHARE.stop = true; return jsonOut(res, 200, { ok: true }); }
  if (p === '/api/lib/gdtf/local/start' && req.method === 'POST') return void bodyOf(req).then(async b => { try { b = b || {}; if (!DISK_ON) return jsonOut(res, 200, { ok: false, error: 'Le dossier de données de StageFactory est désactivé sur ce poste.' }); if (SHARE.state === 'run') return jsonOut(res, 200, { ok: true, already: true });
      if (!LIBS.gdtf || b.refresh){ const o = await gdtfList(); if (!o.ok) return jsonOut(res, 200, o); }
      const pl = sharePlan(), free = shareFree(); if (!pl.todo.length){ Object.assign(SHARE, { state: 'done', done: 0, total: 0, cur: '', msg: '' }); return jsonOut(res, 200, { ok: true, rien: true }); }
      if (free != null && free < pl.todoBytes + 3e8 && !b.force) return jsonOut(res, 200, { ok: false, place: true, error: 'Pas assez de place sur le disque : il faut ' + shareGo(pl.todoBytes) + ', il reste ' + shareGo(free) + '.' });
      Object.assign(SHARE, { todo: pl.todo, total: pl.todo.length, done: 0, bytesDone: 0, bytesTotal: pl.todoBytes, errs: [], net: 0, msg: '' }); shareRun(); jsonOut(res, 200, { ok: true, total: SHARE.total }); } catch (e){ jsonOut(res, 200, { ok: false, error: e.message }); } }).catch(e => jsonOut(res, 200, { ok: false, error: e.message }));
  if (p === '/api/lib/gdtf/get') return void (async () => { try { const rid = parseInt(q.get('rid')); if (!(rid > 0)) return jsonOut(res, 400, { error: 'rid manquant' }); { const lf = shareFileOf(rid); if (lf){ res.writeHead(200, { 'Content-Type': 'application/octet-stream', 'X-SF-Local': '1' }); return res.end(fs.readFileSync(lf)); } }          /* 4.105 : déjà sur ce poste → lue du disque, sans réseau */
      let r = await gdtfReq('GET', 'downloadFile.php?rid=' + rid); if ((r.code === 401 || r.code === 403) && await gdtfAuto()) r = await gdtfReq('GET', 'downloadFile.php?rid=' + rid); if (r.code === 401 || r.code === 403){ LIBS.cookies = ''; LIBS.gdtf = null; return jsonOut(res, 401, { error: 'session GDTF Share expirée', login: true }); } if (r.code !== 200 || /json/.test(r.type) || r.buf.length < 100) return jsonOut(res, 502, { error: 'téléchargement refusé (' + r.code + ')' }); res.writeHead(200, { 'Content-Type': 'application/octet-stream' }); res.end(r.buf); } catch (e){ jsonOut(res, 502, { error: e.message }); } })();
  jsonOut(res, 404, { error: 'inconnu' });
}
// ------------------------------------------------------------------ 4.96 : MVR-xchange (voir mvrx.js) — le MVR du projet annoncé sur le réseau à grandMA3, Vectorworks, Capture…
// Rien n'écoute tant que la fenêtre « Envoyer à grandMA3 » ne l'a pas mis en marche. L'identifiant du poste est gardé (la norme le veut stable d'un lancement à l'autre).
let MVRX = null; const mvrxMod = () => { if (MVRX === null){ try { MVRX = require('./mvrx.js'); } catch (e){ MVRX = false; } } return MVRX; };
function mvrxRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  const M = mvrxMod(); if (!M) return jsonOut(res, 200, { error: 'MVR-xchange absent de cette installation.' });
  if (p === '/api/mvrx/state') return jsonOut(res, 200, M.state());
  if (req.method !== 'POST') return jsonOut(res, 405, { error: 'POST attendu' });
  if (p === '/api/mvrx/start') return void bodyOf(req).then(async b => { const c = cfgRead(); if (!c.mvrxUuid){ c.mvrxUuid = crypto.randomUUID().toUpperCase(); try { cfgWrite(c); } catch (_){ } } jsonOut(res, 200, await M.start({ group: b.group, name: b.name, uuid: c.mvrxUuid })); });
  if (p === '/api/mvrx/stop') return void M.stop().then(s => jsonOut(res, 200, s));
  if (p === '/api/mvrx/join') return void bodyOf(req).then(async b => jsonOut(res, 200, await M.join(b.uuid)));
  if (p === '/api/mvrx/commit'){ const q = new URL(req.url, 'http://x').searchParams; return void rawBody(req).then(async buf => { if (!buf) return jsonOut(res, 200, { error: 'fichier trop gros' }); const r = await M.commit(buf, q.get('name'), q.get('comment')); jsonOut(res, 200, { ...r, state: M.state() }); }); }
  jsonOut(res, 404, { error: 'inconnu' }); }
// ------------------------------------------------------------------ 4.97 : OSC sortant — des commandes texte vers une console (grandMA3 : adresse /cmd, un argument chaîne = la ligne de commande).
// La page ne peut pas envoyer d'UDP : la passerelle le fait, et seulement cela. { host, port, msgs: [{ addr, s }] } ; hôte = IPv4 d'un réseau privé ou de ce poste ; 200 messages au plus par demande.
// UDP : aucune réponse n'existe. « envoyé » veut dire « parti de ce poste », pas « reçu ni accepté par la console ».
let oscS = null; const oscStr = t => { const b = Buffer.from(String(t), 'utf8'); return Buffer.concat([b, Buffer.alloc(4 - b.length % 4)]); };
function oscRoute(req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  if (req.method !== 'POST') return jsonOut(res, 405, { error: 'POST attendu' });
  bodyOf(req).then(b => { const host = String(b.host || '').trim(), port = Math.round(+b.port), msgs = Array.isArray(b.msgs) ? b.msgs.slice(0, 200) : [], gap = Math.max(0, Math.min(250, Math.round(+b.gap) || 0));          /* 4.103 : gap = millisecondes entre deux messages */
    const ip = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/.exec(host); if (!ip || !ip.slice(1).every(n => +n <= 255)) return jsonOut(res, 200, { error: 'Adresse de la console : une adresse IP en chiffres (par exemple 192.168.1.30, ou 127.0.0.1 pour ce poste).' });
    if (!/^(10\.|127\.|2\.|169\.254\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(host)) return jsonOut(res, 200, { error: 'Adresse hors réseau local : refusée.' });
    if (!(port >= 1024 && port <= 65535)) return jsonOut(res, 200, { error: 'Port OSC : entre 1024 et 65535 (grandMA3 : 8000 d\'origine).' });
    if (!oscS){ oscS = dgram.createSocket('udp4'); oscS.on('error', () => { }); oscS.unref(); }
    let n = 0, refus = 0, left = 0; const fin = () => { if (--left <= 0) jsonOut(res, 200, { ok: true, n, refus }); };
    const L = msgs.filter(m => { const okk = m && /^\/[\w\-\/]{1,80}$/.test(String(m.addr)) && typeof m.s === 'string' && m.s.length <= 600 && !/[\0\r\n]/.test(m.s); if (!okk) refus++; return okk; }); left = L.length; if (!left) return jsonOut(res, 200, { ok: true, n: 0, refus });
    /* 4.103 : un show entier part en plusieurs centaines de commandes ; en rafale, la console pourrait en perdre (UDP) ou les traiter dans le désordre. Avec « gap », elles partent une par une, dans l'ordre. */
    if (gap){ let i = 0; const next = () => { if (i >= L.length) return jsonOut(res, 200, { ok: true, n, refus }); const m = L[i++]; oscS.send(Buffer.concat([oscStr(m.addr), oscStr(',s'), oscStr(m.s)]), port, host, e => { if (!e) n++; setTimeout(next, gap); }); }; return next(); }
    for (const m of L) oscS.send(Buffer.concat([oscStr(m.addr), oscStr(',s'), oscStr(m.s)]), port, host, e => { if (!e) n++; fin(); }); }); }
// 4.104 : OSC ENTRANT — ce que la console renvoie (grandMA3 : « Send Command » renvoie les commandes de sa ligne de commande, « Send » signale ses exécuteurs). La passerelle écoute un port UDP
// et garde les 500 derniers messages ; la page vient les lire (/api/osc/inbox?since=N). Rien n'écoute tant que la fenêtre « Lien grandMA3 » ne l'a pas demandé. Seules les adresses du réseau local sont lues.
let oscIn = null; const OSCIN = { port: 0, n: 0, buf: [], err: '' };
function oscDecode(d){ try { let o = 0; const str = () => { const e = d.indexOf(0, o); if (e < 0) throw 0; const v = d.toString('utf8', o, e); o = (Math.floor(e / 4) + 1) * 4; return v; };
    const addr = str(); if (addr[0] !== '/') return null; if (o >= d.length) return { addr, types: '', args: [] }; const tt = str(); if (tt[0] !== ',') return null; const args = [];
    for (const t of tt.slice(1)){ if (t === 's') args.push(str()); else if (t === 'i'){ args.push(d.readInt32BE(o)); o += 4; } else if (t === 'f'){ args.push(Math.round(d.readFloatBE(o) * 1e4) / 1e4); o += 4; } else if (t === 'd'){ args.push(d.readDoubleBE(o)); o += 8; } else if (t === 'T') args.push(true); else if (t === 'F') args.push(false); else if (t === 'N' || t === 'I') args.push(null); else if (t === 'h' || t === 't'){ o += 8; args.push(null); } else if (t === 'b'){ const n = d.readInt32BE(o); o += 4 + Math.ceil(n / 4) * 4; args.push(null); } else return null; }
    return { addr, types: tt.slice(1), args }; } catch (_){ return null; } }
function oscInRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  if (p === '/api/osc/inbox'){ const since = +new URL(req.url, 'http://x').searchParams.get('since') || 0; return jsonOut(res, 200, { on: !!oscIn, port: OSCIN.port, err: OSCIN.err, n: OSCIN.n, msgs: OSCIN.buf.filter(m => m.n > since) }); }
  if (req.method !== 'POST') return jsonOut(res, 405, { error: 'POST attendu' });
  bodyOf(req).then(b => { const stop = () => { if (oscIn){ try { oscIn.close(); } catch (_){ } oscIn = null; } OSCIN.port = 0; };
    if (!b.on){ stop(); return jsonOut(res, 200, { on: false }); }
    const port = Math.round(+b.port); if (!(port >= 1024 && port <= 65535)) return jsonOut(res, 200, { error: 'Port d\'écoute : entre 1024 et 65535.' });
    if (oscIn && OSCIN.port === port) return jsonOut(res, 200, { on: true, port, n: OSCIN.n });
    stop(); OSCIN.err = ''; const sk = dgram.createSocket('udp4'); let done = false;
    sk.on('error', e => { OSCIN.err = e.code === 'EADDRINUSE' ? 'Le port ' + port + ' est déjà pris par un autre programme de ce poste (grandMA3 l\'ouvre lui-même s\'il reçoit sur cette ligne : choisis un autre port pour le retour).' : String(e.message || e); if (oscIn === sk){ oscIn = null; OSCIN.port = 0; } try { sk.close(); } catch (_){ } if (!done){ done = true; jsonOut(res, 200, { error: OSCIN.err }); } });
    sk.on('message', (d, r) => { if (!/^(10\.|127\.|2\.|169\.254\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(r.address)) return; const m = oscDecode(d); OSCIN.buf.push({ n: ++OSCIN.n, t: Date.now(), from: r.address + ':' + r.port, ...(m || { addr: '', types: '?', args: [], raw: d.toString('hex').slice(0, 240) }) }); if (OSCIN.buf.length > 500) OSCIN.buf.splice(0, OSCIN.buf.length - 500); });
    sk.bind(port, '0.0.0.0', () => { oscIn = sk; OSCIN.port = port; if (!done){ done = true; jsonOut(res, 200, { on: true, port, n: OSCIN.n }); } }); }); }
// 4.99 : « Tester » le port OSC (Benjamin, 5.12.2026 : la commande est bonne tapée à la main, tous les réglages OSC de grandMA3 sont bons, et rien n'arrive — sans aucun retour possible en UDP).
// { host, port } → 1. qui écoute sur ce port UDP de CE poste (Windows : Get-NetUDPEndpoint + nom du programme ; ailleurs, ou si PowerShell ne répond pas : on essaie de prendre le port nous-mêmes,
// « pris » = quelqu'un écoute) ; 2. un message d'essai « /stagefactory/essai » part vers host:port : avec « Echo Input » sur Yes, grandMA3 l'écrit dans son System Monitor. Lecture seule, rien n'est changé sur le poste.
function oscProbe(req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  if (req.method !== 'POST') return jsonOut(res, 405, { error: 'POST attendu' });
  bodyOf(req).then(async b => { const host = String(b.host || '').trim(), port = Math.round(+b.port);
    if (!/^(\d{1,3}\.){3}\d{1,3}$/.test(host) || !/^(10\.|127\.|2\.|169\.254\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(host)) return jsonOut(res, 200, { error: 'Adresse de la console : une adresse IP du réseau local, en chiffres.' });
    if (!(port >= 1024 && port <= 65535)) return jsonOut(res, 200, { error: 'Port OSC : entre 1024 et 65535.' });
    const mine = ['127.0.0.1', ...Object.values(os.networkInterfaces()).flat().filter(i => i && i.family === 'IPv4').map(i => i.address)], local = host.startsWith('127.') || mine.includes(host), out = { ok: true, host, port, local, listeners: null, how: '', busy: null };
    if (local){
      if (process.platform === 'win32' && !process.env.SF_NO_PS){ await new Promise(done => exec(`powershell -NoProfile -NonInteractive -Command "Get-NetUDPEndpoint -LocalPort ${port} -ErrorAction SilentlyContinue | ForEach-Object { $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue; Write-Output ($_.LocalAddress + '|' + $_.OwningProcess + '|' + $p.ProcessName) }"`, { timeout: 8000, windowsHide: true }, (e, so) => { if (!e){ out.how = 'windows'; out.listeners = String(so || '').split(/\r?\n/).map(l => l.trim().split('|')).filter(l => l.length === 3 && l[0]).map(l => ({ addr: l[0], pid: +l[1] || 0, name: l[2] || '' })); } done(); })); }
      if (!out.listeners){ out.how = 'essai'; const tryBind = a => new Promise(done => { const s = dgram.createSocket('udp4'); s.once('error', e => { try { s.close(); } catch (_){ } done(e.code === 'EADDRINUSE' ? 'pris' : 'erreur'); }); s.bind(port, a, () => { s.close(() => done('libre')); }); }); const r = [await tryBind(host), await tryBind('0.0.0.0')]; out.busy = r.includes('pris'); } }
    if (!oscS){ oscS = dgram.createSocket('udp4'); oscS.on('error', () => { }); oscS.unref(); }
    oscS.send(Buffer.concat([oscStr('/stagefactory/essai'), oscStr(',s'), oscStr('Essai StageFactory ' + new Date().toLocaleTimeString('fr-CH'))]), port, host, e => { out.sent = !e; jsonOut(res, 200, out); }); }); }
// ------------------------------------------------------------------ NDI (récepteur natif, voir ndi.js)
// /api/ndi/status · /api/ndi/sources?wait=ms · /api/ndi/frame?src=NOM&after=N&w=LARGEUR&bw=low|high → image RGBA brute (en-têtes X-W, X-H, X-Seq), 204 si rien de neuf
let NDI = null; const ndiMod = () => { if (NDI === null){ try { NDI = require('./ndi.js'); } catch (e){ NDI = { status: () => ({ ok: false, err: 'récepteur NDI absent de cette installation : ' + e.message }), sources: async () => ({ ok: false, err: e.message, sources: [] }), frame: async () => ({ err: e.message }) }; } } return NDI; };
function ndiRoute(p, req, res){ const q = new URL(req.url, 'http://x').searchParams, N = ndiMod();
  if (p === '/api/ndi/status') return jsonOut(res, 200, N.status());
  if (p === '/api/ndi/sources') return void N.sources(Math.max(0, Math.min(5000, +q.get('wait') || 0))).then(r => jsonOut(res, 200, r)).catch(e => jsonOut(res, 200, { ok: false, err: e.message, sources: [] }));
  if (p === '/api/ndi/frame'){ const src = q.get('src') || ''; if (!src) return jsonOut(res, 400, { err: 'source manquante' }); const w = Math.max(0, Math.min(3840, +q.get('w') || 0));
    return void N.frame(src, +q.get('after') || 0, q.get('bw') === 'low' ? 'low' : 'high', w).then(r => { if (r.err) return jsonOut(res, 502, { err: r.err }); if (r.none){ res.writeHead(204, { 'X-Age': String(r.age), 'Cache-Control': 'no-store' }); return res.end(); }
      const f = r.r; res.writeHead(200, { 'Content-Type': 'application/octet-stream', 'Content-Length': f.buf.length, 'X-W': f.w, 'X-H': f.h, 'X-Seq': f.seq, 'X-Src-W': f.sw, 'X-Src-H': f.sh, 'X-Fps': f.fps, 'Cache-Control': 'no-store' }); res.end(f.buf); }).catch(e => jsonOut(res, 502, { err: e.message })); }
  jsonOut(res, 404, { err: 'inconnu' }); }
// ---------------------------------------------------------------- reprise des réglages de l'ancienne fenêtre (Chrome / Edge) vers la fenêtre StageFactory
// Le projet en cours, les dispositions, les favoris, les fiches GDTF et les plans sont gardés PAR LE NAVIGATEUR (localStorage « onex.* », IndexedDB « stagefactory », « stagefactory-gdtf »).
// La fenêtre StageFactory a son propre stockage, vide au départ : la page migr.html, ouverte une fois dans l'ancien navigateur, envoie tout ici ; la même page, dans la nouvelle fenêtre, le reprend.
const MIG = { ls: null, recs: [], done: false, browser: '', t: 0 };
const diskHas = () => { try { return DISK_ON && fs.readdirSync(path.join(dataDir(), 'reglages')).some(n => n.endsWith('.txt')); } catch (_){ return false; } };          /* le dossier de données a déjà des réglages : rien à reprendre du navigateur au premier lancement */
function migrRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  const c = cfgRead(), base = 'http://localhost:' + server.address().port;
  if (p === '/api/migr/page') return void fs.readFile(path.join(__dirname, 'migr.html'), (e, d) => { if (e){ res.writeHead(404); return res.end('Introuvable'); } res.writeHead(200, { 'Content-Type': MIME['.html'], 'Cache-Control': 'no-store' }); res.end(d); });
  if (p === '/api/migr/status') return jsonOut(res, 200, { need: COQUE && !(c.coque && c.coque.migr) && !diskHas(), etat: (c.coque && c.coque.migr) || '', recu: MIG.done, cles: MIG.ls ? Object.keys(MIG.ls).length : 0, fichiers: MIG.recs.length, navigateur: MIG.browser, coque: COQUE });
  if (p === '/api/migr/open' && req.method === 'POST'){ MIG.ls = null; MIG.recs = []; MIG.done = false; MIG.t = Date.now(); MIG.browser = openUI(base + '/api/migr/page?out=1', 'chrome') || ''; return jsonOut(res, 200, { ok: !!MIG.browser, navigateur: MIG.browser }); }
  if (p === '/api/migr/put' && req.method === 'POST') return void bodyOf(req).then(b => { if (b.ls && typeof b.ls === 'object') MIG.ls = b.ls; if (b.rec && typeof b.rec === 'object') MIG.recs.push(b.rec); if (b.done) MIG.done = true; jsonOut(res, 200, { ok: true }); });
  if (p === '/api/migr/get'){ const i = +new URL(req.url, 'http://x').searchParams.get('i'); return jsonOut(res, 200, i < 0 ? { ls: MIG.ls || {}, n: MIG.recs.length } : { rec: MIG.recs[i] || null }); }
  if (p === '/api/migr/mark' && req.method === 'POST') return void bodyOf(req).then(b => { c.coque = { migr: b.migr === 'faite' ? 'faite' : 'refusee', le: new Date().toISOString().slice(0, 10) }; try { cfgWrite(c); } catch (e){ return jsonOut(res, 200, { ok: false, error: e.message }); } MIG.ls = null; MIG.recs = []; jsonOut(res, 200, { ok: true }); });
  jsonOut(res, 404, { error: 'inconnu' });
}
// ---------------------------------------------------------------- dossier de données : projet en cours, réglages, fiches GDTF, plans et sauvegardes datées dans un DOSSIER de l'ordinateur
// Avant la 4.72 tout cela n'était gardé que par le navigateur (localStorage « onex.* », IndexedDB) : lié à un profil et à un port, invisible, sans sauvegarde.
// La page garde son fonctionnement (lecture immédiate dans le navigateur) ; app/disque.js recopie ici chaque écriture et relit tout d'ici au démarrage.
// Actif pour le logiciel installé (--app ou --coque), ou avec SF_DATA=<dossier>. SF_DATA=off : jamais (essais).
const DISK_ON = process.env.SF_DATA !== 'off' && (APPMODE || COQUE || !!process.env.SF_DATA);
let DATA = '';
function dataDir(){ if (DATA) return DATA; const c = cfgRead(); DATA = (process.env.SF_DATA && process.env.SF_DATA !== 'off' ? process.env.SF_DATA : '') || c.dossier || process.env.SF_DOCS && path.join(process.env.SF_DOCS, 'StageFactory') || path.join(os.homedir(), 'Documents', 'StageFactory');
  for (const d of ['', 'reglages', 'projets', 'sauvegardes', 'fiches-gdtf', 'plans']) fs.mkdirSync(path.join(DATA, d), { recursive: true });
  if (!process.env.SF_DATA && c.dossier !== DATA){ c.dossier = DATA; try { cfgWrite(c); } catch (_){ } }          /* noté une fois : la fenêtre StageFactory et l'ancienne fenêtre (Chrome) lisent le même dossier */
  const lm = path.join(DATA, 'LISEZMOI.txt'); if (!fs.existsSync(lm)) try { fs.writeFileSync(lm, 'STAGEFACTORY - DOSSIER DE DONNEES\r\n\r\nprojets\\       les projets enregistres par Ctrl+S (un fichier .json par projet, ouvrable par Fichier > Ouvrir)\r\nsauvegardes\\   copies datees du projet en cours, faites toutes seules (au plus une toutes les 10 minutes)\r\nreglages\\      le projet en cours et les reglages du logiciel (dispositions, favoris, modeles...)\r\nfiches-gdtf\\   les fiches GDTF importees ou attachees\r\nplans\\         les plans de salle importes\r\n\r\nPour changer d\'ordinateur : copier tout ce dossier au meme endroit sur l\'autre poste.\r\nNe pas modifier le contenu de reglages\\ pendant que StageFactory est ouvert.\r\n'); } catch (_){ }
  return DATA; }
const fenc = k => encodeURIComponent(k).replace(/\*/g, '%2A').slice(0, 180), fdec = n => { try { return decodeURIComponent(n); } catch (_){ return null; } };
const fname = n => { let t = String(n || '').replace(/[<>:"/\\|?*\u0000-\u001f]/g, '-').replace(/\s+/g, ' ').replace(/^[ .]+|[ .]+$/g, '').slice(0, 80) || 'Sans titre'; if (/^(con|prn|aux|nul|com\d|lpt\d)$/i.test(t)) t = '_' + t; return t; };
const wAtomic = (f, data) => { const tmp = f + '.tmp' + process.pid; fs.writeFileSync(tmp, data); try { fs.renameSync(tmp, f); } catch (_){ /* Windows : le fichier d'arrivée peut être tenu un instant par un antivirus ou par la synchronisation de OneDrive ; on écrit alors dedans directement */ try { fs.writeFileSync(f, data); } finally { try { fs.unlinkSync(tmp); } catch (__){ } } } };
const rawBody = req => new Promise(ok => { const ch = []; let n = 0; req.on('data', c => { n += c.length; if (n < 2e8) ch.push(c); }); req.on('end', () => ok(n < 2e8 ? Buffer.concat(ch) : null)); });
const BK = { last: 0, hash: '' }, stampOf = d => { const p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}_${p(d.getHours())}h${p(d.getMinutes())}`; };
// sauvegarde datée du projet en cours : au plus une toutes les 10 min, seulement s'il a changé et s'il n'est pas vide ; force = tout de suite (avant une reprise, avant d'écraser un projet enregistré)
function backup(txt, force, why){ try { const now = Date.now(); if (!txt || (!force && now - BK.last < 600000)) return ''; let d; try { d = JSON.parse(txt); if (typeof d === 'string'){ txt = d; d = JSON.parse(txt); } } catch (_){ return ''; } /* le réglage « onex.show » est le projet sérialisé puis re-sérialisé par le magasin de réglages : on écrit le projet lui-même, lisible par Fichier > Ouvrir */ if (!d || !Array.isArray(d.objs)) return ''; if (!d.objs.length && !(d.cues || []).length && !(d.shapes || []).length && !(d.sups || []).length) return ''; const h = crypto.createHash('sha1').update(txt).digest('hex'); if (h === BK.hash) return '';
    const dir = path.join(dataDir(), 'sauvegardes'); if (!BK.hash){ const l = fs.readdirSync(dir).filter(n => n.endsWith('.json')).sort(); if (l.length){ try { if (crypto.createHash('sha1').update(fs.readFileSync(path.join(dir, l[l.length - 1]), 'utf8')).digest('hex') === h){ BK.hash = h; BK.last = now; return ''; } } catch (_){ } } }
    let f = stampOf(new Date()) + ' - ' + fname(d.name) + (why ? ' (' + why + ')' : '') + '.json', i = 2; while (fs.existsSync(path.join(dir, f))) f = f.replace(/( #\d+)?\.json$/, ' #' + (i++) + '.json'); wAtomic(path.join(dir, f), txt); BK.hash = h; BK.last = now; prune(dir); return f; } catch (e){ log('Sauvegarde datée impossible :', e.message); return ''; } }
// on garde les 40 plus récentes, puis la dernière de chaque jour pendant 60 jours
function prune(dir){ try { const l = fs.readdirSync(dir).filter(n => /^\d{4}-\d\d-\d\d_\d\dh\d\d .*\.json$/.test(n)).sort().reverse(), seen = new Set(), lim = stampOf(new Date(Date.now() - 60 * 864e5)).slice(0, 10);
    l.forEach((n, i) => { if (i < 40) return; const day = n.slice(0, 10); if (day >= lim && !seen.has(day)){ seen.add(day); return; } try { fs.unlinkSync(path.join(dir, n)); } catch (_){ } }); } catch (_){ } }
const BLOB = { gdtf: ['fiches-gdtf', '.gdtf'], plans: ['plans', '.json'] };
function storeRoute(p, req, res){
  const o = req.headers.origin; if (o && !/^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return jsonOut(res, 403, { error: 'origine refusée' });
  if (!DISK_ON) return jsonOut(res, 200, { on: false });
  let D; try { D = dataDir(); } catch (e){ return jsonOut(res, 200, { on: false, error: 'Dossier de données inutilisable : ' + e.message }); }
  const q = new URL(req.url, 'http://x').searchParams, R = path.join(D, 'reglages');
  try {
    if (p === '/api/store/all'){ const keys = {}; for (const n of fs.readdirSync(R)){ if (!n.endsWith('.txt')) continue; const k = fdec(n.slice(0, -4)); if (k && k.startsWith('onex.')) try { keys[k] = fs.readFileSync(path.join(R, n), 'utf8'); } catch (_){ } } return jsonOut(res, 200, { on: true, dossier: D, vide: !Object.keys(keys).length, keys }); }
    if (p === '/api/store/set' && req.method === 'POST') return void bodyOf(req).then(b => { try { const set = b.set && typeof b.set === 'object' ? b.set : {}; let n = 0;
        for (const k in set){ if (!k.startsWith('onex.') || typeof set[k] !== 'string') continue; wAtomic(path.join(R, fenc(k) + '.txt'), set[k]); n++; if (k === 'onex.show') backup(set[k]); }
        for (const k of Array.isArray(b.del) ? b.del : []) if (typeof k === 'string' && k.startsWith('onex.')) try { fs.unlinkSync(path.join(R, fenc(k) + '.txt')); } catch (_){ }
        if (b.all) for (const f of fs.readdirSync(R)){ const k = f.endsWith('.txt') && fdec(f.slice(0, -4)); if (k && !(k in set)) try { fs.unlinkSync(path.join(R, f)); } catch (_){ } }          /* all : le contenu envoyé REMPLACE tout (après une reprise des réglages de l'ancienne fenêtre) */
        jsonOut(res, 200, { ok: true, n }); } catch (e){ jsonOut(res, 200, { ok: false, error: e.message }); } });
    if (p === '/api/store/blobs'){ const B = BLOB[q.get('b')]; if (!B) return jsonOut(res, 400, { error: 'inconnu' }); return jsonOut(res, 200, { ids: fs.readdirSync(path.join(D, B[0])).filter(n => n.endsWith(B[1])).map(n => fdec(n.slice(0, -B[1].length))).filter(Boolean) }); }
    if (p === '/api/store/blob'){ const B = BLOB[q.get('b')], id = q.get('id') || ''; if (!B || !id) return jsonOut(res, 400, { error: 'inconnu' }); const f = path.join(D, B[0], fenc(id) + B[1]);
      if (req.method === 'GET') return void fs.readFile(f, (e, d) => { if (e){ res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': 'application/octet-stream', 'Content-Length': d.length, 'Cache-Control': 'no-store' }); res.end(d); });
      if (req.method === 'DELETE'){ try { fs.unlinkSync(f); } catch (_){ } return jsonOut(res, 200, { ok: true }); }
      if (req.method === 'POST') return void rawBody(req).then(buf => { if (!buf) return jsonOut(res, 200, { ok: false, error: 'trop gros' }); try { wAtomic(f, buf); jsonOut(res, 200, { ok: true }); } catch (e){ jsonOut(res, 200, { ok: false, error: e.message }); } }); }
    /* 4.73 : image de la vue écrite dans le dossier de données (captures\<nom>.png), demandée par l'outil « capture_vue » du connecteur. Même nom = remplacée. */
    if (p === '/api/store/capture' && req.method === 'POST') return void rawBody(req).then(buf => { if (!buf || buf.length < 8 || buf.readUInt32BE(0) !== 0x89504e47) return jsonOut(res, 200, { ok: false, error: 'image refusée' }); try { const d = path.join(D, 'captures'); fs.mkdirSync(d, { recursive: true }); const f = path.join(d, fname(q.get('nom') || 'capture') + '.png'); wAtomic(f, buf); jsonOut(res, 200, { ok: true, fichier: f, dossier: d }); } catch (e){ jsonOut(res, 200, { ok: false, error: e.message }); } });
    // projets enregistrés (Ctrl+S) et sauvegardes datées
    if (p === '/api/store/liste'){ const ls = d => fs.readdirSync(path.join(D, d)).filter(n => n.endsWith('.json')).map(n => { const st = fs.statSync(path.join(D, d, n)); return { f: n, t: st.mtimeMs, o: st.size }; }).sort((a, b) => b.t - a.t); return jsonOut(res, 200, { dossier: D, projets: ls('projets'), sauvegardes: ls('sauvegardes').slice(0, 120) }); }
    if (p === '/api/store/projet' && req.method === 'POST') return void bodyOf(req).then(b => { try { if (typeof b.json !== 'string' || b.json.length < 2) return jsonOut(res, 200, { ok: false, error: 'projet vide' }); const f = path.join(D, 'projets', fname(b.nom) + '.json');
        let old = ''; if (fs.existsSync(f)){ try { const prev = JSON.parse(fs.readFileSync(f, 'utf8')); delete prev.gdtfFiles; delete prev.planData; old = backup(JSON.stringify(prev), true, 'avant enregistrement'); } catch (_){ } }          /* la version précédente du fichier part dans les sauvegardes datées (sans ses pièces lourdes) */
        wAtomic(f, b.json); jsonOut(res, 200, { ok: true, fichier: f, ancien: old }); } catch (e){ jsonOut(res, 200, { ok: false, error: e.message }); } });
    if (p === '/api/store/projet' && req.method === 'GET'){ const d = q.get('d') === 's' ? 'sauvegardes' : 'projets', n = q.get('f') ? path.basename(q.get('f')) : fname(q.get('nom')) + '.json', f = path.join(D, d, n); if (!n.endsWith('.json') || !fs.existsSync(f)) return jsonOut(res, 200, { ok: false, absent: true });
      return jsonOut(res, 200, { ok: true, fichier: f, t: fs.statSync(f).mtimeMs, json: fs.readFileSync(f, 'utf8') }); }
    if (p === '/api/store/sauver' && req.method === 'POST'){ let t = ''; try { t = fs.readFileSync(path.join(R, fenc('onex.show') + '.txt'), 'utf8'); } catch (_){ } return void bodyOf(req).then(b => jsonOut(res, 200, { ok: true, fichier: backup(typeof b.json === 'string' ? b.json : t, true, fname(b.motif || '').slice(0, 30)) })); }
    if (p === '/api/store/ouvrir' && req.method === 'POST') return void bodyOf(req).then(b => { const d = path.join(D, ['projets', 'sauvegardes'].includes(b.quoi) ? b.quoi : ''), W = process.platform === 'win32', M = process.platform === 'darwin';
      if (!process.env.SF_NO_OPEN) exec(W ? `explorer "${d}"` : M ? `open "${d}"` : `xdg-open "${d}"`, () => { }); jsonOut(res, 200, { ok: true, dossier: d }); });
  } catch (e){ return jsonOut(res, 200, { ok: false, error: e.message }); }
  jsonOut(res, 404, { error: 'inconnu' });
}
// 4.79 — la passerelle ne répond qu'à son propre nom. Une page web peut faire pointer un nom de domaine vers 127.0.0.1 pour parler à un service local
// (« DNS rebinding ») : sa demande arrive alors avec ce nom dans l'en-tête Host, et on la refuse. Un en-tête absent (outil en ligne de commande) passe.
const HOTE_OK = h => { h = String(h || '').toLowerCase().replace(/:\d+$/, ''); return !h || h === 'localhost' || h === '127.0.0.1' || h === '[::1]'; };
const MAJ = { j: null, t: 0 };
const server = http.createServer((req, res) => {
  if (!HOTE_OK(req.headers.host)){ res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' }); return res.end('hôte refusé'); }
  let p = decodeURIComponent(req.url.split('?')[0]); if (p === '/') p = '/index.html';
  if (p === '/__onex'){ res.writeHead(200, { 'Content-Type': 'text/plain' }); return res.end('onex'); }
  // 4.79 — nouvelle version ? L'adresse interrogée est celle d'alpha.json (« maj »), jamais une adresse donnée par la page. Réponse gardée six heures.
  if (p === '/api/maj'){ let u = ''; try { u = String(JSON.parse(fs.readFileSync(path.join(ROOT, 'alpha.json'), 'utf8')).maj || ''); } catch (_){ }
    if (!/^https?:\/\//i.test(u)) return jsonOut(res, 200, {});
    if (MAJ.j && Date.now() - MAJ.t < 6 * 3600e3) return jsonOut(res, 200, MAJ.j);
    let fini = false; const done = j => { if (fini) return; fini = true; if (j && j.version){ MAJ.j = j; MAJ.t = Date.now(); } jsonOut(res, 200, j || {}); };
    try { const rq = (/^https:/i.test(u) ? require('https') : http).get(u, { timeout: 5000, headers: { 'User-Agent': 'StageFactory' } }, r2 => { if (r2.statusCode !== 200){ r2.resume(); return done(null); } let b = ''; r2.setEncoding('utf8');
        r2.on('data', d => { b += d; if (b.length > 20000) rq.destroy(); }); r2.on('end', () => { try { const j = JSON.parse(b); done({ version: String(j.version || '').slice(0, 20), nom: String(j.nom || '').slice(0, 40), url: String(j.url || '').slice(0, 300), notes: String(j.notes || '').slice(0, 200) }); } catch (_){ done(null); } }); });
      rq.on('timeout', () => rq.destroy()); rq.on('error', () => done(null)); rq.on('close', () => done(null)); } catch (_){ done(null); }
    return; }
  /* 4.74.1 — sortie Art-Net (pixel mapping des barres LED) : { ip, u: [[univers, base64 de 512 octets], …] }. Réseaux privés et diffusion seulement. */
  // 4.76 — modules ajoutés par l'utilisateur : le dossier « plugins » du dossier de données. Liste, puis fichiers servis tels quels (lecture seule, noms simples).
  if (p === '/api/plugins'){ const out = { dossier: '', plugins: [] }; if (DISK_ON){ try { const dir = path.join(dataDir(), 'plugins'); fs.mkdirSync(dir, { recursive: true }); out.dossier = dir; const lm = path.join(dir, 'LISEZMOI.txt'); if (!fs.existsSync(lm)) fs.writeFileSync(lm, 'Modules de StageFactory\r\n\r\nDépose ici le dossier d\'un module (il contient un fichier plugin.json), puis ouvre le menu Outils > Modules dans StageFactory.\r\nLe module d\'exemple « LED by garageCube » est livré avec le logiciel : dossier app/plugins/led-garagecube de l\'installation.\r\nUn module est du code : n\'installe que ceux dont tu connais l\'auteur.\r\n'); for (const n of fs.readdirSync(dir)){ if (!/^[a-z0-9][a-z0-9_-]{1,60}$/i.test(n)) continue; try { const m = JSON.parse(fs.readFileSync(path.join(dir, n, 'plugin.json'), 'utf8')); out.plugins.push({ id: n, m }); } catch (_){ } } } catch (e){ out.erreur = String(e.message || e); } } return jsonOut(res, 200, out); }
  if (p.startsWith('/plugins-user/')){ const parts = p.slice(14).split('/').map(decodeURIComponent); if (!DISK_ON || parts.length < 2 || parts.some(x => !/^[\w][\w.\- ]*$/.test(x) || x.includes('..'))){ res.writeHead(404); return res.end(); } const f = path.join(dataDir(), 'plugins', ...parts); return void fs.readFile(f, (e, d) => { if (e){ res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' }); res.end(d); }); }
  if (p === '/api/artnet/out' && req.method === 'POST') return void rawBody(req).then(buf => { try { const j = JSON.parse(buf.toString('utf8')), ip = String(j.ip || '255.255.255.255');
      if (!/^(10\.|127\.|2\.|169\.254\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|255\.255\.255\.255$)/.test(ip) || !/^\d{1,3}(\.\d{1,3}){3}$/.test(ip)) return jsonOut(res, 200, { ok: false, error: 'adresse hors réseau local' });
      if (!artOutS){ artOutS = dgram.createSocket({ type: 'udp4', reuseAddr: true }); artOutS.on('error', () => { }); artOutS.bind(() => { try { artOutS.setBroadcast(true); } catch (_){ } }); }
      let n = 0; for (const [u, b64] of (j.u || []).slice(0, 64)){ const d = Buffer.from(String(b64), 'base64').subarray(0, 512), len = d.length + (d.length & 1), pk = Buffer.alloc(18 + len); pk.write('Art-Net\0', 0, 'latin1'); pk.writeUInt16LE(0x5000, 8); pk.writeUInt16BE(14, 10); pk[12] = artSeq = (artSeq % 255) + 1; pk[13] = 0; pk[14] = u & 0xff; pk[15] = (u >> 8) & 0x7f; pk.writeUInt16BE(len, 16); d.copy(pk, 18); artSent.set(u, pk.subarray(18).toString('latin1')); artSentT = Date.now(); artOutS.send(pk, ART_PORT, ip); n++; }
      jsonOut(res, 200, { ok: true, n }); } catch (e){ jsonOut(res, 200, { ok: false, error: 'demande illisible' }); } });
  if (p.startsWith('/api/lib/')) return libRoute(p, req, res);
  if (p === '/api/venues') return venueRoute(p, req, res);
  if (p.startsWith('/api/ai/')) return aiRoute(p, req, res);
  if (p === '/api/titan/call') return titanRoute(req, res);
  if (p === '/api/titan/diag') return titanDiag(req, res);
  if (p.startsWith('/api/mvrx/')) return mvrxRoute(p, req, res);
  if (p === '/api/osc/send') return oscRoute(req, res);
  if (p === '/api/osc/probe') return oscProbe(req, res);
  if (p === '/api/osc/listen' || p === '/api/osc/inbox') return oscInRoute(p, req, res);
  if (p.startsWith('/api/img/')) return imgRoute(p, req, res);
  if (p.startsWith('/api/mcp/')) return mcpRoute(p, req, res);
  if (p.startsWith('/api/ndi/')) return ndiRoute(p, req, res);
  if (p.startsWith('/api/migr/')) return migrRoute(p, req, res);
  if (p.startsWith('/api/store/')) return storeRoute(p, req, res);
  const f = path.normalize(path.join(ROOT, p)); if (!f.startsWith(ROOT)){ res.writeHead(403); return res.end(); }
  fs.readFile(f, (e, data) => { if (e){ res.writeHead(404); return res.end('Introuvable'); } res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-cache' }); res.end(data); });
});

// ------------------------------------------------------------------ WebSocket minimal (RFC 6455)
const clients = new Set(); let hadClient = false, quitT = 0;
function frame(data, binary){ const n = data.length, h = n < 126 ? Buffer.from([binary ? 0x82 : 0x81, n]) : n < 65536 ? Buffer.from([binary ? 0x82 : 0x81, 126, n >> 8, n & 255]) : null; return h ? Buffer.concat([h, data]) : null; }
const sendAll = (data, binary) => { const f = frame(data, binary); if (f) for (const c of clients) if (c.writable) c.write(f); };
server.on('upgrade', (req, sock) => {
  if (!HOTE_OK(req.headers.host)) return sock.destroy();
  if (req.url.split('?')[0] !== '/dmx' || !req.headers['sec-websocket-key']) return sock.destroy();
  const origin = req.headers.origin || ''; if (origin && !/^https?:\/\/(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/.test(origin)) return sock.destroy();      // seule la page locale peut se connecter
  const key = crypto.createHash('sha1').update(req.headers['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  sock.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + key + '\r\n\r\n');
  sock.setNoDelay(true); clients.add(sock); hadClient = true; clearTimeout(quitT); log('Application connectée.'); status();
  let buf = Buffer.alloc(0);
  sock.on('data', d => { buf = Buffer.concat([buf, d]);
    while (buf.length >= 2){ const op = buf[0] & 15, masked = buf[1] & 128; let n = buf[1] & 127, o = 2; if (n === 126){ if (buf.length < 4) return; n = buf.readUInt16BE(2); o = 4; } else if (n === 127){ return sock.destroy(); }
      const need = o + (masked ? 4 : 0) + n; if (buf.length < need) return; const mask = masked ? buf.subarray(o, o + 4) : null; o += masked ? 4 : 0; const pl = Buffer.from(buf.subarray(o, o + n)); if (mask) for (let i = 0; i < n; i++) pl[i] ^= mask[i & 3]; buf = buf.subarray(need);
      if (op === 8) return sock.end(); if (op === 9){ sock.write(Buffer.concat([Buffer.from([0x8a, pl.length]), pl])); continue; }
      if (op === 1){ try { onMessage(JSON.parse(pl.toString('utf8'))); } catch (_){} } else if (op === 2) onBinary(pl); } });
  const bye = () => { if (clients.delete(sock)) log('Application déconnectée.'); if (APPMODE && hadClient && !clients.size){ clearTimeout(quitT); quitT = setTimeout(() => { if (!clients.size){ log('Fenêtre fermée : arrêt.'); process.exit(0); } }, 12000); } }; sock.on('close', bye); sock.on('error', bye);
});

// ------------------------------------------------------------------ réception DMX
const cfg = { sacn: [1, 2, 3, 4], auto: [], artOff: 1 }, sources = new Map(), state = { artnet: { port: ART_PORT, ok: false, err: '' }, sacn: { port: SACN_PORT, ok: false, err: '', uni: [], groupes: 0, refus: 0, cartes: 0, rx: { data: 0, sync: 0, annonce: 0, autre: 0 }, annonces: [] } };
const last = new Map();
function push(universe, proto, data, rinfo, name){
  if (universe < 0 || universe > 63999) return; const k = rinfo.address + '/' + proto; let s = sources.get(k); if (!s){ s = { ip: rinfo.address, proto, name: name || '', n: 0 }; sources.set(k, s); log(`Source ${proto} : ${rinfo.address}${name ? ' (' + name + ')' : ''}`); status(); } s.n++; s.t = Date.now(); if (name) s.name = name;
  const out = Buffer.alloc(516); out[0] = 1; out[1] = universe & 255; out[2] = universe >> 8; out[3] = proto === 'sACN' ? 1 : 0; data.copy(out, 4, 0, Math.min(512, data.length));
  const prev = last.get(universe), now = Date.now(); if (prev && now - prev.t < 400 && prev.b.equals(out)) return; last.set(universe, { b: out, t: now }); sendAll(out, true);
}
const ifaces = () => Object.values(os.networkInterfaces()).flat().filter(i => i && i.family === 'IPv4' && !i.internal).map(i => i.address);
let artOutS = null, artSeq = 0, artSentT = 0; const artSent = new Map(), ownIp = a => a === '127.0.0.1' || Object.values(os.networkInterfaces()).some(l => (l || []).some(i => i.address === a));          // ce que la passerelle vient d'émettre : pour ne pas le reprendre en entrée (diffusion reçue par soi-même)
const art = dgram.createSocket({ type: 'udp4', reuseAddr: true });
art.on('error', e => { state.artnet.ok = false; state.artnet.err = e.code === 'EADDRINUSE' ? 'port déjà utilisé par un autre logiciel sur ce poste' : e.message; log('Art-Net :', state.artnet.err); status(); });
art.on('message', (m, r) => {
  if (m.length < 12 || m.toString('latin1', 0, 8) !== 'Art-Net\0') return; const op = m.readUInt16LE(8);
  if (op === 0x5000 && m.length >= 18){ const uni = (m[15] & 0x7f) << 8 | m[14], len = Math.min(512, m.readUInt16BE(16)); if (Date.now() - artSentT < 2000 && artSent.get(uni) === m.subarray(18, 18 + len).toString('latin1') && ownIp(r.address)) return; push(uni + cfg.artOff, 'Art-Net', m.subarray(18, 18 + len), r); }
  else if (op === 0x2000) pollReply(r);
});
function pollReply(r){                                                // la console nous voit comme un nœud Art-Net
  const ip = (ifaces()[0] || '127.0.0.1').split('.').map(Number), b = Buffer.alloc(239); b.write('Art-Net\0', 0, 'latin1'); b.writeUInt16LE(0x2100, 8); b.set(ip, 10); b.writeUInt16LE(0x1936, 14);
  b.write('StageFactory', 26, 'latin1'); b.write('StageFactory - previsualisation 3D', 44, 'latin1'); b.writeUInt16BE(1, 172); b[174] = 0x80; b[190] = 0; b[211] = 0;
  art.send(b, ART_PORT, r.address, () => {});
}
art.bind(ART_PORT, () => { state.artnet.ok = true; try { art.setBroadcast(true); } catch (_){} log('Art-Net à l\'écoute sur le port', ART_PORT); status(); });

// sACN (E1.31). Les consoles l'envoient presque toujours en multicast : une adresse de groupe par univers (239.255.haut.bas), qu'il faut demander au réseau, carte par carte.
// 4.80 — ce qui manquait (retour de Benjamin, 1.12 : « je reçois l'Art-Net mais pas le sACN », MadMapper en Wi-Fi vers StageFactory en câble) :
//  · l'abonnement ne se faisait qu'une fois, au lancement : si le réseau changeait ensuite (veille, Wi-Fi reconnecté, câble branché), plus rien n'arrivait jusqu'au redémarrage ;
//    il est maintenant refait dès que la liste des cartes change, et rafraîchi toutes les 30 s (certaines box oublient un abonnement que personne ne leur redemande) ;
//  · les univers écoutés suivent le projet (patch, modules) et les annonces des émetteurs (E1.31-2016, « universe discovery »), en plus de la liste saisie ;
//  · l'état dit ce qui arrive vraiment : trames de données, de synchronisation, d'annonce, et le reste.
const sacn = dgram.createSocket({ type: 'udp4', reuseAddr: true }); let joined = new Map(), sacnIf = '', sacnT = 0; const annonces = new Map(), GRP = u => `239.255.${u >> 8}.${u & 255}`, DISC = 64214, MAXU = 64;
sacn.on('error', e => { state.sacn.ok = false; state.sacn.err = e.code === 'EADDRINUSE' ? 'port déjà utilisé par un autre logiciel sur ce poste' : e.message; log('sACN :', state.sacn.err); status(); });
sacn.on('message', (m, r) => { const rx = state.sacn.rx;
  if (m.length < 49 || m.toString('latin1', 4, 13) !== 'ASC-E1.17'){ rx.autre++; return; } const root = m.readUInt32BE(18), fv = m.readUInt32BE(40);
  if (root === 8){                                                    // trames « étendues » : synchronisation (rien à faire : on affiche chaque trame dès qu'elle arrive) et annonce des univers d'un émetteur
    if (fv === 1){ rx.sync++; return; }
    if (fv === 2 && m.length >= 120 && m.readUInt32BE(114) === 1){ rx.annonce++; const name = m.toString('utf8', 44, 108).replace(/\0.*$/, ''), page = m[118], unis = []; for (let i = 120; i + 1 < m.length && unis.length < 512; i += 2){ const u = m.readUInt16BE(i); if (u >= 1 && u <= 63999) unis.push(u); }
      let a = annonces.get(r.address); if (!a || page === 0) a = { ip: r.address, name, unis: [] }; a.name = name; a.t = Date.now(); a.unis = [...new Set([...a.unis, ...unis])].sort((x, y) => x - y); const neuf = !annonces.has(r.address) || annonces.get(r.address).unis.join() !== a.unis.join(); annonces.set(r.address, a);
      if (neuf){ log(`sACN : ${r.address}${name ? ' (' + name + ')' : ''} annonce les univers ${a.unis.join(', ') || '—'}`); joinSacn(true); status(); } return; }
    rx.autre++; return; }
  if (m.length < 126 || root !== 4 || fv !== 2 || m[117] !== 2){ rx.autre++; return; } if (m[125] !== 0) return;          /* code de départ non nul : pas des niveaux DMX (RDM, texte…) */
  rx.data++; const uni = m.readUInt16BE(113), n = Math.min(512, m.readUInt16BE(123) - 1), name = m.toString('utf8', 44, 108).replace(/\0.*$/, ''); push(uni, 'sACN', m.subarray(126, 126 + n), r, name);
});
// les univers à écouter : la liste saisie, puis ceux du projet, puis ceux qu'annoncent les émetteurs — 64 au plus
function wantSacn(){ const now = Date.now(), out = []; for (const [k, a] of annonces) if (now - a.t > 45000) annonces.delete(k); for (const u of [...cfg.sacn, ...cfg.auto, ...[...annonces.values()].flatMap(a => a.unis)]) if (u >= 1 && u <= 63999 && !out.includes(u) && out.length < MAXU) out.push(u); return out; }
/* où s'abonner : sur chaque carte réseau du poste (une trame multicast n'est reçue que sur la carte où le groupe a été demandé) ; sans aucune carte — poste hors réseau —, sur la boucle locale et par défaut,
   pour un émetteur qui tourne sur ce même poste. Le nombre d'abonnements est compté : Linux n'en accorde que 20 par prise réseau. */
const sacnIfs = () => { const L = ifaces(); return L.length ? L : ['', '127.0.0.1']; };
function joinSacn(force){ if (!state.sacn.ok) return; const ifs = sacnIfs(), sig = ifs.join(), unis = wantSacn(), want = new Map(); for (const u of [...unis, DISC]) for (const a of ifs) want.set(u + '|' + a, [u, a]);
  const tout = force === 'tout' || sig !== sacnIf; sacnIf = sig; sacnT = Date.now(); let refus = 0;
  for (const [k, [u, a]] of joined) if (tout || !want.has(k)){ try { sacn.dropMembership(GRP(u), a || undefined); } catch (_){ } joined.delete(k); }          /* « tout » : on quitte et on redemande, ce qui renvoie l'abonnement au réseau */
  for (const [k, [u, a]] of want) if (!joined.has(k)){ try { sacn.addMembership(GRP(u), a || undefined); joined.set(k, [u, a]); } catch (e){ if (e && e.code === 'EADDRINUSE') joined.set(k, [u, a]); else if (a && a !== '127.0.0.1' && u !== DISC) refus++; } }          /* déjà abonné par une autre voie : c'est bon ; hors réseau, un refus sur la boucle locale ou par défaut est normal */
  const st = state.sacn, avant = st.uni.join() + '|' + st.cartes + '|' + st.refus; st.uni = unis.slice().sort((x, y) => x - y); st.cartes = ifs.filter(a => a && a !== '127.0.0.1').length; st.groupes = [...joined.values()].filter(([u]) => u !== DISC).length; st.refus = refus; st.annonces = [...annonces.values()].map(a => ({ ip: a.ip, name: a.name, unis: a.unis }));
  if (avant !== st.uni.join() + '|' + st.cartes + '|' + st.refus) log('sACN : univers écoutés', st.uni.join(', ') || '—', '· cartes réseau', ifs.filter(a => a && a !== '127.0.0.1').join(', ') || 'aucune', refus ? `· ${refus} abonnement(s) refusé(s) par le système` : ''); }
sacn.bind(SACN_PORT, () => { state.sacn.ok = true; log('sACN à l\'écoute sur le port', SACN_PORT); joinSacn(); status(); });
const SACN_REFAIRE = +process.env.SACN_REFAIRE_MS || 30000;          /* SACN_REFAIRE_MS : pour les essais (tools/t191.py), qui ne peuvent pas attendre 30 s */
setInterval(() => { if (!state.sacn.ok) return; const chg = sacnIfs().join() !== sacnIf; if (chg || Date.now() - sacnT > SACN_REFAIRE){ joinSacn(chg || 'tout'); state.sacn.refaits = (state.sacn.refaits || 0) + 1; if (chg) status(); } }, Math.min(3000, SACN_REFAIRE)).unref?.();

function parseList(s){ const out = new Set(); for (const part of String(s || '').split(/[;,\s]+/)){ const m = part.match(/^(\d+)(?:-(\d+))?$/); if (!m) continue; for (let u = +m[1]; u <= +(m[2] || m[1]) && out.size < 64; u++) if (u >= 1 && u <= 63999) out.add(u); } return [...out]; }
function onMessage(m){ if (m.t === 'cfg'){ const l = parseList(m.sacn), av = cfg.sacn.join() + '|' + cfg.artOff; if (l.length) cfg.sacn = l; if (Array.isArray(m.auto)) cfg.auto = [...new Set(m.auto.map(Number).filter(u => u >= 1 && u <= 63999))].slice(0, MAXU);          /* 4.80 : les univers dont le projet a besoin (patch, modules), envoyés par la page */
    if (m.artOff === 0 || m.artOff === 1) cfg.artOff = m.artOff; joinSacn(); if (av !== cfg.sacn.join() + '|' + cfg.artOff) log('Réglages : sACN', cfg.sacn.join(', '), '· Art-Net 0 → univers', cfg.artOff); status(); } }
// envoi (prévu pour la suite : piloter des consoles ou des projecteurs depuis l'application)
let seq = 1;
function onBinary(b){ if (b[0] !== 2 || b.length < 516 || !state.artnet.ok) return; const uni = (b[1] | b[2] << 8) - cfg.artOff; if (uni < 0) return;
  const p = Buffer.alloc(530); p.write('Art-Net\0', 0, 'latin1'); p.writeUInt16LE(0x5000, 8); p.writeUInt16BE(14, 10); p[12] = seq = seq % 255 + 1; p[14] = uni & 255; p[15] = uni >> 8; p.writeUInt16BE(512, 16); b.copy(p, 18, 4, 516); art.send(p, ART_PORT, process.env.ARTNET_TARGET || '255.255.255.255', () => {}); }
function status(){ const now = Date.now(); sendAll(Buffer.from(JSON.stringify({ t: 'status', version: 1, artnet: state.artnet, sacn: state.sacn, ifaces: ifaces(), cfg, sources: [...sources.values()].filter(s => now - s.t < 5000).map(s => ({ ip: s.ip, proto: s.proto, name: s.name })) })), false); }
setInterval(status, 1500);

// ------------------------------------------------------------------ démarrage
// ouvre l'application dans une fenêtre dédiée (Chrome ou Edge en mode application), sinon dans le navigateur par défaut
function openUI(url, force){
  if (NOOPEN && !force) return ''; const { spawn } = require('child_process'), W = process.platform === 'win32', M = process.platform === 'darwin';
  const fallback = () => { if (force === 'chrome') return ''; exec(W ? `start "" "${url}"` : M ? `open "${url}"` : `xdg-open "${url}"`, () => {}); return 'defaut'; };
  if (W){ const pf = [process.env['ProgramFiles'], process.env['ProgramFiles(x86)'], process.env['LOCALAPPDATA']].filter(Boolean), c = [];
    for (const d of pf){ c.push(path.join(d, 'Google', 'Chrome', 'Application', 'chrome.exe')); c.push(path.join(d, 'Microsoft', 'Edge', 'Application', 'msedge.exe')); }
    const exe = c.find(f => fs.existsSync(f)); if (!exe) return fallback();
    try { spawn(exe, ['--app=' + url, '--start-maximized'], { detached: true, stdio: 'ignore' }).unref(); return path.basename(exe); } catch (_){ return fallback(); } }
  else if (M){ const apps = ['Google Chrome', 'Microsoft Edge', 'Brave Browser', 'Chromium'], home = os.homedir(), a = apps.find(n => fs.existsSync(`/Applications/${n}.app`) || fs.existsSync(`${home}/Applications/${n}.app`));
    if (!a) return fallback(); exec(`open -na "${a}" --args --app="${url}" --window-position=0,0 --window-size=1280,800`, e => { if (e) fallback(); }); return a; }
  else return process.env.SF_OLD_BROWSER ? (spawn(process.env.SF_OLD_BROWSER, ['--app=' + url], { detached: true, stdio: 'ignore' }).unref(), 'essai') : fallback();   /* SF_OLD_BROWSER : pour les essais sous Linux */
}
function listen(port, tries){
  server.once('error', e => {
    if (e.code !== 'EADDRINUSE' || tries <= 0){ console.error('Impossible de démarrer :', e.message); process.exit(1); }
    http.get({ host: '127.0.0.1', port, path: '/__onex', timeout: 1500 }, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { if (d === 'onex'){ console.log('Déjà lancé : ouverture de la fenêtre.'); openUI('http://localhost:' + port); setTimeout(() => process.exit(0), 1500); } else listen(port + 1, tries - 1); }); }).on('error', () => listen(port + 1, tries - 1));
  });
  server.listen(port, '127.0.0.1', () => { const url = 'http://localhost:' + port; console.log('\n  StageFactory\n  Adresse : ' + url + '\n  Ce programme fait la passerelle DMX : il s\'arrête quand tu fermes la fenêtre de l\'application.\n');
    const a = ifaces(); if (a.length) console.log('  Adresse(s) réseau de ce poste, à viser depuis la console : ' + a.join(', ') + '\n'); openUI(url); });
}
/* lancé par la fenêtre StageFactory : elle tient notre entrée standard ; si elle disparaît (fermée, plantée, tuée), on s'arrête aussi */
if (COQUE){ const fin = () => { log('Fenêtre StageFactory fermée : arrêt.'); process.exit(0); }; process.stdin.on('end', fin); process.stdin.on('close', fin); process.stdin.on('error', fin); process.stdin.resume(); }
listen(PORT0, 10);
