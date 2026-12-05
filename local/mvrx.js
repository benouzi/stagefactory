// StageFactory — MVR-xchange (DIN SPEC 15801:2023-12, « TCP Mode ») : envoyer le MVR du projet à grandMA3, Vectorworks, Capture… par le réseau. 4.96, 5.12.2026.
// Benjamin, 5.12.2026 : « fais 3 et 4 j'ai envie d'essayer ça » (3 = « Envoyer à grandMA3 » par MVR-xchange).
// Lu le 5.12.2026 : la norme (github.com/mvrdevelopment/spec, mvr-spec.md, « TCP Mode of protocol », tableaux 65 à 75) ; gdtf-share.com/help/developers/recipes/mvr_xchange_docs ;
// l'aide grandMA3 2.0 (Menu → In & Out → MVR : Enable, Interface, Group « Default », onglets Services et Files, Request) ; et, pour les usages réels que la norme ne tranche pas,
// le code de BlenderDMX (client libre qui échange avec grandMA3) : identifiants en MAJUSCULES, un MVR_REQUEST reçoit directement un paquet de type 1 (le fichier), un seul paquet par message.
// Trois morceaux, sans aucune dépendance :
//   1. mDNS (UDP 5353, 224.0.0.251) : on annonce « <poste>.<groupe>._mvrxchange._tcp.local » (PTR depuis le service ET depuis le sous-service du groupe, SRV, TXT StationName / StationUUID, A),
//      on répond aux questions, et on écoute les autres postes ;
//   2. un serveur TCP : MVR_JOIN → MVR_JOIN_RET (avec nos fichiers), MVR_COMMIT → MVR_COMMIT_RET, MVR_REQUEST → le fichier, MVR_LEAVE → MVR_LEAVE_RET ;
//   3. un client TCP : MVR_JOIN vers chaque poste du groupe, puis MVR_COMMIT quand on envoie un fichier. Chaque échange est une connexion courte.
// Essayé par Benjamin contre grandMA3 onPC 2.5.1.1 le 5.12.2026 : marche depuis la 4.97.4 (annonce mDNS à sa façon, voir recMA). Aucun grandMA3 ici : L'essai tools/t213.py le fait parler à un poste écrit avec python-zeroconf (la bibliothèque de découverte de BlenderDMX).
'use strict';
const dgram = require('dgram'), net = require('net'), os = require('os'), crypto = require('crypto');
const MADDR = '224.0.0.251', MPORT = +process.env.MVRX_MDNS_PORT || 5353, SVC = '_mvrxchange._tcp.local', MAGIC = 778682;
const X = { on: false, group: 'Default', name: '', uuid: '', port: 0, host: '', srv: null, socks: [], mdnsErr: '', tcpErr: '', stations: new Map(), commits: [], remote: [], log: [], timers: [], seq: 0 };
const jl = s => { X.log.push(new Date().toLocaleTimeString('fr-CH') + '  ' + s); if (X.log.length > 400) X.log.splice(0, X.log.length - 400); };
const up = u => String(u || '').toUpperCase(), lab = s => String(s || '').replace(/[.\s]+/g, '-').replace(/[^\w\-]/g, '').slice(0, 40) || 'poste';
const ifs = () => { const l = Object.values(os.networkInterfaces()).flat().filter(i => i && i.family === 'IPv4' && !i.internal).map(i => i.address); return l.length ? l : ['127.0.0.1']; };

// ------------------------------------------------------------------ mDNS : écrire et lire un message DNS (RFC 1035, RFC 6762)
const nameBuf = n => Buffer.concat([...String(n).replace(/\.$/, '').split('.').map(l => { const b = Buffer.from(l, 'utf8').subarray(0, 63); return Buffer.concat([Buffer.from([b.length]), b]); }), Buffer.from([0])]);
function rr(name, type, data, ttl, flush){ const h = Buffer.alloc(10); h.writeUInt16BE(type, 0); h.writeUInt16BE(flush ? 0x8001 : 1, 2); h.writeUInt32BE(ttl, 4); h.writeUInt16BE(data.length, 8); return Buffer.concat([nameBuf(name), h, data]); }
const txtBuf = o => Buffer.concat(Object.entries(o).map(([k, v]) => { const b = Buffer.from(k + '=' + v, 'utf8').subarray(0, 255); return Buffer.concat([Buffer.from([b.length]), b]); }));
function msg(flags, qs, ans, id){ const h = Buffer.alloc(12); h.writeUInt16BE(id || 0, 0); h.writeUInt16BE(flags, 2); h.writeUInt16BE(qs.length, 4); h.writeUInt16BE(ans.length, 6); return Buffer.concat([h, ...qs, ...ans]); }
const question = (n, type) => { const t = Buffer.alloc(4); t.writeUInt16BE(type, 0); t.writeUInt16BE(1, 2); return Buffer.concat([nameBuf(n), t]); };
function readName(b, o){ const out = []; let jumped = false, end = o, n = 0; while (o < b.length && n++ < 64){ const l = b[o]; if (!l){ o++; break; } if ((l & 0xc0) === 0xc0){ if (o + 1 >= b.length) break; if (!jumped) end = o + 2; jumped = true; o = ((l & 0x3f) << 8) | b[o + 1]; continue; } out.push(b.toString('utf8', o + 1, o + 1 + l)); o += 1 + l; }
  return [out.join('.'), jumped ? end : o]; }
function parse(b){ if (b.length < 12) return null; const m = { id: b.readUInt16BE(0), resp: !!(b[2] & 0x80), qs: [], rrs: [] }, nq = b.readUInt16BE(4), nr = b.readUInt16BE(6) + b.readUInt16BE(8) + b.readUInt16BE(10); let o = 12;
  try { for (let i = 0; i < nq; i++){ const [n, p] = readName(b, o); m.qs.push({ name: n, type: b.readUInt16BE(p), qu: !!(b.readUInt16BE(p + 2) & 0x8000) }); o = p + 4; }
    for (let i = 0; i < nr; i++){ const [n, p] = readName(b, o), type = b.readUInt16BE(p), ttl = b.readUInt32BE(p + 4), len = b.readUInt16BE(p + 8), d = p + 10, r = { name: n, type, ttl }; o = d + len; if (o > b.length) break;
      if (type === 12) r.ptr = readName(b, d)[0]; else if (type === 33){ r.port = b.readUInt16BE(d + 4); r.target = readName(b, d + 6)[0]; } else if (type === 1 && len === 4) r.ip = [...b.subarray(d, d + 4)].join('.');
      else if (type === 16){ r.txt = {}; let q = d; while (q < d + len){ const l = b[q], s = b.toString('utf8', q + 1, q + 1 + l), k = s.indexOf('='); if (k > 0) r.txt[s.slice(0, k)] = s.slice(k + 1); q += 1 + l; } }
      m.rrs.push(r); } } catch (_){ }
  return m; }
/* 4.97.2 : le « sous-service » de la norme peut se demander de trois façons ; on répond aux trois (grandMA3 2.5.1 ne listait pas StageFactory dans son onglet Services) */
const subs = () => [grpSvc(), `${lab(X.group)}._sub.${SVC}`, `_${lab(X.group)}._sub.${SVC}`];
const inst = () => `${lab(X.name)}.${lab(X.group)}.${SVC}`, grpSvc = () => `${lab(X.group)}.${SVC}`;
/* tout ce que nous annonçons, pour une carte réseau donnée (l'adresse A est celle de cette carte) */
/* 4.97.3 — la forme de l'annonce est celle de grandMA3 2.5.1.1, relevée dans le journal de Benjamin le 5.12.2026 à 19 h 32 :
     PTR Default._mvrxchange._tcp.local → DESKTOP-7DVO1T9-gMA3.Default._mvrxchange._tcp.local | A Default._mvrxchange._tcp.local
     | SRV Default._mvrxchange._tcp.local → Default._mvrxchange._tcp.local:42424 | TXT Default._mvrxchange._tcp.local { StationName=… ; StationUUID=… }
   Le port, le nom et l'identifiant sont donc rangés sous le NOM DU GROUPE (« <groupe>._mvrxchange._tcp.local »), que tous les postes du groupe partagent, et la cible du SRV est ce même nom.
   grandMA3 ne posait que cette question-là (PTR sur le nom du groupe) et ne suivait pas notre PTR vers « <poste>.<groupe>… » : il ne nous listait pas, « On Stations » restait vide.
   Ces enregistrements partagés partent SANS le bit « vider le cache » (sinon chaque poste effacerait ceux des autres). L'ancienne forme (tout sous « <poste>.<groupe>… ») reste annoncée à côté. */
/* 4.97.4 : deux paquets. Le premier (recMA) ne contient QUE les quatre lignes de grandMA3, dans son ordre (PTR, A, SRV, TXT) : avec la 4.97.3 il entendait nos questions mais ne prenait pas
   notre annonce, où ces lignes étaient mêlées à d'autres. Le second (recRest) porte le reste, pour les autres logiciels (BlenderDMX, Perastage…). */
function recMA(ip, ttl0){ const T = ttl0 === 0 ? 0 : 4500, t = ttl0 === 0 ? 0 : 120, g = grpSvc(), srv = Buffer.alloc(6); srv.writeUInt16BE(X.port, 4);
  return [rr(g, 12, nameBuf(inst()), T), rr(g, 1, Buffer.from(ip.split('.').map(Number)), t), rr(g, 33, Buffer.concat([srv, nameBuf(g)]), t), rr(g, 16, txtBuf({ StationName: X.name, StationUUID: X.uuid }), T)]; }
function recRest(ip, ttl0){ const T = ttl0 === 0 ? 0 : 4500, t = ttl0 === 0 ? 0 : 120, i = inst(), g = grpSvc(), srv = Buffer.alloc(6); srv.writeUInt16BE(X.port, 4);
  return [rr('_services._dns-sd._udp.local', 12, nameBuf(SVC), T), rr(SVC, 12, nameBuf(g), T), ...subs().slice(1).map(n => rr(n, 12, nameBuf(i), T)),
    rr(i, 33, Buffer.concat([srv, nameBuf(X.host)]), t, true), rr(i, 16, txtBuf({ StationName: X.name, StationUUID: X.uuid }), T, true), rr(X.host, 1, Buffer.from(ip.split('.').map(Number)), t, true)]; }
const records = (ip, ttl0) => [...recMA(ip, ttl0), ...recRest(ip, ttl0)];
const QID = 0x5346, seenQ = new Set(), seenA = new Set(), TN = { 1: 'A', 12: 'PTR', 16: 'TXT', 28: 'AAAA', 33: 'SRV', 47: 'NSEC', 255: 'ANY' };
const sendOn = (s, buf) => { try { s.sock.send(buf, MPORT, MADDR, () => { }); } catch (_){ } };
const announce = ttl0 => { for (const s of X.socks){ sendOn(s, msg(0x8400, [], recMA(s.ip, ttl0))); sendOn(s, msg(0x8400, [], recRest(s.ip, ttl0))); } }, ask = () => { for (const s of X.socks) sendOn(s, msg(0, [question(SVC, 12), question(grpSvc(), 12)], [], QID)); };
function onMdns(b, from, s){ const m = parse(b); if (!m) return;
  if (!m.resp){ if (m.id === QID) return;          /* notre propre question, revenue par la carte */
    const mine = new Set([SVC, ...subs(), inst(), X.host, '_services._dns-sd._udp.local'].map(n => n.toLowerCase())), hit = m.qs.filter(q => mine.has(q.name.toLowerCase()));
    /* journal : chaque question différente sur MVR-xchange, une fois — c'est ainsi qu'on sait ce que l'autre logiciel cherche */
    for (const q of m.qs) if (/_mvrxchange/i.test(q.name)){ const k = `${from.address}:${from.port} ${q.name} ${q.type} ${q.qu}`; if (!seenQ.has(k) && seenQ.size < 40){ seenQ.add(k); jl(`mDNS, question de ${from.address}:${from.port} : ${q.name} (${TN[q.type] || q.type}${q.qu ? ', réponse directe demandée' : ''})${mine.has(q.name.toLowerCase()) ? '' : ' — nous n\'y répondons pas'}.`); } }
    if (!hit.length) return; sendOn(s, msg(0x8400, [], recMA(s.ip))); if (hit.some(q => q.name.toLowerCase() !== grpSvc().toLowerCase())) sendOn(s, msg(0x8400, [], recRest(s.ip)));
    /* 4.97.2 : une question venue d'un autre port que 5353 (résolveur « à l'ancienne ») n'écoute que la réponse qu'on lui renvoie à lui, avec son identifiant et sa question (RFC 6762, § 6.7) */
    if (from.port !== MPORT){ try { s.sock.send(msg(0x8400, hit.map(q => question(q.name, q.type)), hit.every(q => q.name.toLowerCase() === grpSvc().toLowerCase()) ? recMA(s.ip) : records(s.ip), m.id), from.port, from.address, () => { }); } catch (_){ } }
    return; }
  /* journal : ce qu'un autre poste annonce, mot pour mot, une fois par annonce différente */
  { const mx = m.rrs.filter(r => /_mvrxchange/i.test(r.name) || (r.ptr && /_mvrxchange/i.test(r.ptr))); if (mx.length && !mx.some(r => r.type === 16 && r.txt && up(r.txt.StationUUID) === X.uuid) ){
      const t = mx.filter(r => r.ttl !== 0).map(r => r.type === 12 ? `PTR ${r.name} → ${r.ptr}` : r.type === 33 ? `SRV ${r.name} → ${r.target}:${r.port}` : r.type === 16 ? `TXT ${r.name} { ${Object.entries(r.txt || {}).map(([k, v]) => k + '=' + v).join(' ; ')} }` : `${TN[r.type] || r.type} ${r.name}`).join(' | ');
      if (t && !seenA.has(t) && seenA.size < 20){ seenA.add(t); jl(`mDNS, annonce de ${from.address}:${from.port} : ${t}`); jl(`mDNS, paquet brut (${b.length} octets ; questions ${b.readUInt16BE(4)}, réponses ${b.readUInt16BE(6)}, autorité ${b.readUInt16BE(8)}, supplément ${b.readUInt16BE(10)} ; durées ${mx.map(r => r.ttl).join(',')}) : ${b.subarray(0, 700).toString('hex')}`); } } }
  /* une réponse : on recolle PTR → SRV / TXT → A. Un poste = une instance « quelquechose.<groupe>._mvrxchange._tcp.local » (ou « <groupe>._mvrxchange… », comme BlenderDMX) */
  const low = SVC.toLowerCase(), names = new Set(); for (const r of m.rrs){ if (r.type === 12 && r.ptr && r.ptr.toLowerCase().endsWith('.' + low)) names.add(r.ptr); if ((r.type === 33 || r.type === 16) && r.name.toLowerCase().endsWith('.' + low)) names.add(r.name); }
  for (const n of names){ const same = r => r.name.toLowerCase() === n.toLowerCase(), srv = m.rrs.find(r => r.type === 33 && same(r)), txt = m.rrs.find(r => r.type === 16 && same(r)), gone = m.rrs.some(r => (r.type === 12 ? r.ptr === n : same(r)) && r.ttl === 0);
    const key = n.toLowerCase(), tu = up(txt && txt.txt && txt.txt.StationUUID); let st = tu ? X.stations.get(tu) : [...X.stations.values()].find(q => q.inst === key && (!q.ip || q.ip === from.address));          /* 4.97.3 : chez grandMA3 le nom est celui du groupe, commun à tous ses postes */
    if (gone){ if (st){ X.stations.delete(st.uuid); jl(`${st.name} (${st.group}) a quitté le réseau.`); } continue; }
    const uuid = tu || (st && st.uuid); if (!uuid || uuid === X.uuid) continue;          /* sans identifiant, on ne peut rien lui envoyer ; le nôtre : on s'entend soi-même */
    const pre = n.slice(0, n.length - SVC.length - 1).split('.'), group = pre[pre.length - 1], a = srv && m.rrs.find(r => r.type === 1 && r.name.toLowerCase() === String(srv.target).toLowerCase());
    if (!st){ st = { uuid, inst: key, name: '', group, ip: '', port: 0, provider: '', joined: false, err: '', seen: 0, files: [] }; X.stations.set(uuid, st); }
    if (txt && txt.txt.StationName) st.name = txt.txt.StationName; if (!st.name) st.name = pre[0]; st.group = group; if (srv){ st.port = srv.port; st.ip = (a && a.ip) || from.address; } st.seen = Date.now();
    if (!st.known && st.port){ st.known = true; jl(`Poste vu sur le réseau : « ${st.name} », groupe « ${st.group} », ${st.ip}:${st.port}.`); if (sameGroup(st)) join(st); } } }
const sameGroup = st => st.group.toLowerCase() === lab(X.group).toLowerCase();
function mdnsStart(){ X.mdnsErr = ''; for (const ip of ifs()){ const sock = dgram.createSocket({ type: 'udp4', reuseAddr: true }), s = { ip, sock };
    sock.on('error', e => { if (!X.mdnsErr) X.mdnsErr = e.code === 'EADDRINUSE' ? `le port ${MPORT} (mDNS) est tenu par un autre logiciel qui ne le partage pas` : e.message; jl('mDNS, carte ' + ip + ' : ' + (e.code || e.message)); try { sock.close(); } catch (_){ } X.socks = X.socks.filter(q => q !== s); });
    sock.on('message', (b, from) => { try { onMdns(b, from, s); } catch (_){ } });
    sock.bind(MPORT, () => { try { sock.addMembership(MADDR, ip); sock.setMulticastInterface(ip); sock.setMulticastTTL(255); sock.setMulticastLoopback(true); } catch (e){ jl('mDNS, carte ' + ip + ' : ' + e.message); } sendOn(s, msg(0x8400, [], recMA(ip))); sendOn(s, msg(0x8400, [], recRest(ip))); sendOn(s, msg(0, [question(SVC, 12), question(grpSvc(), 12)], [], QID)); });
    X.socks.push(s); } }

// ------------------------------------------------------------------ paquets MVR-xchange : en-tête de 28 octets (5 × uint32 + uint64, gros-boutiste), puis la charge
function packet(payload, type){ const body = type === 1 ? payload : Buffer.from(JSON.stringify(payload), 'utf8'), h = Buffer.alloc(28); h.writeUInt32BE(MAGIC, 0); h.writeUInt32BE(1, 4); h.writeUInt32BE(0, 8); h.writeUInt32BE(1, 12); h.writeUInt32BE(type ? 1 : 0, 16); h.writeBigUInt64BE(BigInt(body.length), 20); return Buffer.concat([h, body]); }
/* lit les paquets d'une connexion, l'un après l'autre ; cb({ json } | { file } | { bad }) */
function reader(sock, cb, max){ let buf = Buffer.alloc(0); sock.on('data', d => { buf = Buffer.concat([buf, d]); for (;;){ if (buf.length < 28) return; if (buf.readUInt32BE(0) !== MAGIC){ cb({ bad: 'en-tête inconnu' }); return sock.destroy(); }
      const type = buf.readUInt32BE(16), len = Number(buf.readBigUInt64BE(20)); if (len > (max || 3e8)){ cb({ bad: 'paquet trop gros' }); return sock.destroy(); } if (buf.length < 28 + len) return;
      const body = buf.subarray(28, 28 + len); buf = buf.subarray(28 + len); if (type === 1) cb({ file: Buffer.from(body) }); else { let j = null; try { j = JSON.parse(body.toString('utf8')); } catch (_){ } cb(j ? { json: j } : { bad: 'JSON illisible' }); } } }); }
const commitMsg = (c, forU) => ({ Type: 'MVR_COMMIT', verMajor: 1, verMinor: 6, FileSize: c.bytes.length, FileUUID: c.uuid, StationUUID: X.uuid, ForStationsUUID: forU ? [forU] : [], Comment: c.comment, FileName: c.name });
const me = () => ({ Provider: 'StageFactory', StationName: X.name, StationUUID: X.uuid, verMajor: 1, verMinor: 6, Commits: X.commits.map(c => commitMsg(c)) });
const noteRemote = (st, list) => { for (const c of Array.isArray(list) ? list : []){ const u = up(c && c.FileUUID); if (!u || X.remote.some(q => q.uuid === u)) continue; X.remote.push({ uuid: u, station: st ? st.name : up(c.StationUUID), name: String(c.FileName || ''), comment: String(c.Comment || ''), size: +c.FileSize || 0, t: Date.now() }); if (X.remote.length > 50) X.remote.shift(); } };
const stOf = u => X.stations.get(up(u)), who = (u, sock) => { const st = stOf(u); return st ? `« ${st.name} »` : (sock.remoteAddress || '').replace(/^::ffff:/, ''); };

function tcpStart(done){ X.tcpErr = ''; const srv = net.createServer(sock => { sock.setTimeout(20000, () => sock.destroy()); sock.on('error', () => { }); const ip = (sock.remoteAddress || '').replace(/^::ffff:/, '');
    let lu = false; sock.on('close', () => { if (!lu) jl(`Connexion de ${ip} fermée sans aucun message lisible.`); });
    reader(sock, p => { lu = true; if (p.bad) return jl(`Reçu de ${ip} : ${p.bad}.`); if (p.file) return; const j = p.json, T = j.Type, send = (o, type) => { try { sock.write(packet(o, type)); } catch (_){ } };
      if (T === 'MVR_JOIN'){ const u = up(j.StationUUID); let st = stOf(u); if (!st && u && u !== X.uuid){ st = { uuid: u, inst: '', name: String(j.StationName || ip), group: lab(X.group), ip, port: 0, provider: '', joined: false, err: '', seen: Date.now(), files: [], known: true }; X.stations.set(u, st); }
        if (st){ st.joined = true; st.err = ''; st.provider = String(j.Provider || st.provider); if (j.StationName) st.name = String(j.StationName); st.seen = Date.now(); noteRemote(st, j.Commits || j.Files); }
        jl(`${who(u, sock)} nous a rejoints (MVR_JOIN${j.Provider ? ', ' + j.Provider : ''}).`); return send({ Type: 'MVR_JOIN_RET', OK: true, Message: '', ...me() }); }
      if (T === 'MVR_LEAVE'){ const u = j.FromStationUUID || j.StationUUID, st = stOf(u); if (st) st.joined = false; jl(`${who(u, sock)} a quitté le groupe (MVR_LEAVE).`); return send({ Type: 'MVR_LEAVE_RET', OK: true, Message: '' }); }
      if (T === 'MVR_COMMIT'){ noteRemote(stOf(j.StationUUID), [j]); jl(`${who(j.StationUUID, sock)} annonce un fichier : ${j.FileName || j.FileUUID}${j.Comment ? ' — ' + j.Comment : ''}.`); return send({ Type: 'MVR_COMMIT_RET', OK: true, Message: '' }); }
      if (T === 'MVR_REQUEST'){ const u = up(j.FileUUID), c = u ? X.commits.find(q => q.uuid === u) : X.commits[X.commits.length - 1], from = [...X.stations.values()].find(q => q.ip === ip);
        if (!c){ jl(`${from ? '« ' + from.name + ' »' : ip} demande un fichier que nous n'avons pas (${u || 'le dernier'}).`); return send({ Type: 'MVR_REQUEST_RET', OK: false, Message: 'The MVR is not available on this client' }); }
        c.asked.push({ by: from ? from.name : ip, t: Date.now() }); jl(`${from ? '« ' + from.name + ' »' : ip} a demandé « ${c.name} » : fichier envoyé (${c.bytes.length} octets).`); return send(c.bytes, 1); }
      if (T === 'MVR_NEW_SESSION_HOST') return send({ Type: 'MVR_NEW_SESSION_HOST_RET', OK: false, Message: 'not supported' });
      jl(`Reçu de ${ip} : message « ${String(T).slice(0, 40)} » ignoré.`); }, 4e6); });
  srv.on('error', e => { X.tcpErr = e.message; jl('Serveur MVR-xchange : ' + e.message); done && done(); done = null; });
  srv.listen(+process.env.MVRX_TCP_PORT || 0, '0.0.0.0', () => { X.port = srv.address().port; done && done(); done = null; }); X.srv = srv; }
/* un échange court avec un poste : on envoie un message, on attend sa réponse */
function talk(st, o){ return new Promise(ok => { let fini = false; const end = r => { if (fini) return; fini = true; try { sock.destroy(); } catch (_){ } ok(r); };
    const sock = net.connect({ host: st.ip, port: st.port, timeout: 6000 }, () => sock.write(packet(o))); sock.on('timeout', () => end({ err: 'pas de réponse en 6 s' })); sock.on('error', e => end({ err: e.code === 'ECONNREFUSED' ? 'connexion refusée' : e.code === 'EHOSTUNREACH' || e.code === 'ENETUNREACH' ? 'poste injoignable' : e.message })); sock.on('close', () => end({ err: 'connexion fermée sans réponse' }));
    reader(sock, p => end(p.bad ? { err: p.bad } : p.json ? { json: p.json } : { err: 'réponse inattendue' }), 4e6); }); }
async function join(st){ if (!X.on || !st.port || st.joining) return; st.joining = true; const r = await talk(st, { Type: 'MVR_JOIN', ...me() }); st.joining = false;
  if (r.json && r.json.Type === 'MVR_JOIN_RET' && r.json.OK !== false){ st.joined = true; st.err = ''; st.provider = String(r.json.Provider || st.provider || ''); if (r.json.StationName) st.name = String(r.json.StationName); noteRemote(st, r.json.Commits || r.json.Files); jl(`Groupe rejoint auprès de « ${st.name} »${st.provider ? ' (' + st.provider + ')' : ''}.`); }
  else { st.joined = false; st.err = r.err || (r.json && r.json.Message) || 'refusé'; jl(`« ${st.name} » n'a pas accepté notre arrivée : ${st.err}.`); } }

// ------------------------------------------------------------------ ce que la passerelle appelle
function start(o){ const group = String((o && o.group) || 'Default').trim().slice(0, 40) || 'Default', name = String((o && o.name) || '').trim().slice(0, 60) || ('StageFactory ' + os.hostname()), uuid = up((o && o.uuid) || crypto.randomUUID());
  return new Promise(ok => { const go = () => { X.on = true; X.group = group; X.name = name; X.uuid = uuid; X.host = `sf-${uuid.slice(0, 8).toLowerCase()}.local`; X.stations.clear(); X.remote = []; seenQ.clear(); seenA.clear();
      tcpStart(() => { if (X.tcpErr){ X.on = false; return ok(state()); } mdnsStart(); jl(`MVR-xchange en marche : « ${X.name} », groupe « ${X.group} », port ${X.port}, carte(s) ${ifs().join(', ')}.`); jl(`Notre annonce mDNS : PTR ${grpSvc()} → ${inst()} | A ${grpSvc()} | SRV ${grpSvc()} → ${grpSvc()}:${X.port} | TXT ${grpSvc()} { StationName=${X.name} ; StationUUID=${X.uuid} }`);
        X.timers = [setInterval(ask, 10000), setInterval(() => announce(), 30000), setInterval(() => { const now = Date.now(); for (const st of X.stations.values()){ if (st.inst && now - st.seen > 45000){ X.stations.delete(st.uuid); jl(`« ${st.name} » ne répond plus : retiré de la liste.`); } else if (!st.joined && sameGroup(st) && st.port && now - (st.tried || 0) > 15000){ st.tried = now; join(st); } } }, 5000)]; X.timers.forEach(t => t.unref && t.unref());
        setTimeout(() => ok(state()), 150); }); };
    if (X.on) stop().then(go); else go(); }); }
async function stop(){ if (!X.on) return state(); X.on = false; X.timers.forEach(clearInterval); X.timers = [];
  await Promise.all([...X.stations.values()].filter(s => s.joined && s.port).map(s => talk(s, { Type: 'MVR_LEAVE', FromStationUUID: X.uuid, StationUUID: X.uuid })));
  announce(0); await new Promise(r => setTimeout(r, 80)); for (const s of X.socks){ try { s.sock.close(); } catch (_){ } } X.socks = []; if (X.srv){ try { X.srv.close(); } catch (_){ } X.srv = null; } X.stations.clear(); X.port = 0; jl('MVR-xchange arrêté.'); return state(); }
/* un nouveau fichier : on le garde (les 5 derniers), et on l'annonce à chaque poste du groupe. Le poste le demande ensuite lui-même (MVR_REQUEST) : c'est à l'utilisateur de la console de le décider. */
async function commit(bytes, name, comment){ if (!X.on) return { error: 'MVR-xchange n\'est pas en marche.' }; if (!bytes || bytes.length < 22 || bytes.readUInt32LE(0) !== 0x04034b50) return { error: 'Ce n\'est pas un fichier MVR.' };
  const c = { uuid: up(crypto.randomUUID()), name: String(name || 'projet.mvr').replace(/[\\/:*?"<>|]/g, '_').slice(0, 120), comment: String(comment || '').slice(0, 300), bytes, t: Date.now(), asked: [], told: [] }; X.commits.push(c); if (X.commits.length > 5) X.commits.shift();
  const L = [...X.stations.values()].filter(s => sameGroup(s) && s.port); jl(`Fichier « ${c.name} » (${bytes.length} octets) : annonce à ${L.length} poste(s) du groupe « ${X.group} ».`);
  for (const st of L){ if (!st.joined) await join(st); const r = await talk(st, commitMsg(c, st.uuid)), okk = !!(r.json && r.json.Type === 'MVR_COMMIT_RET' && r.json.OK !== false); c.told.push({ uuid: st.uuid, name: st.name, ok: okk, err: okk ? '' : r.err || (r.json && r.json.Message) || 'refusé' }); jl(okk ? `« ${st.name} » a reçu l'annonce.` : `« ${st.name} » n'a pas pris l'annonce : ${c.told[c.told.length - 1].err}.`); }
  return { ok: true, commit: pub(c) }; }
const pub = c => ({ uuid: c.uuid, name: c.name, comment: c.comment, size: c.bytes.length, t: c.t, told: c.told, asked: c.asked });
function state(){ return { on: X.on, group: X.group, name: X.name, uuid: X.uuid, port: X.port, ifaces: X.on ? ifs() : [], mdnsErr: X.mdnsErr, tcpErr: X.tcpErr, inst: X.on ? inst() : '',
    stations: [...X.stations.values()].filter(s => s.port || s.joined).map(s => ({ uuid: s.uuid, name: s.name, group: s.group, ip: s.ip, port: s.port, provider: s.provider, joined: s.joined, err: s.err, same: sameGroup(s) })), commits: X.commits.map(pub), remote: X.remote, log: X.log.slice(-200) }; }
module.exports = { start, stop, commit, state, join: u => { const st = stOf(u); return st ? join(st).then(state) : Promise.resolve(state()); }, _packet: packet, _parse: parse };
