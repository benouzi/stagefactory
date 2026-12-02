// Émetteur de test : Art-Net et sACN, comme le ferait une console.
//   node send_dmx.js artnet|sacn|poll UNIVERS '{"1":255,…}'
//   4.80 — pour les essais sACN : DMX_TO=adresse (défaut 127.0.0.1 ; une adresse de groupe 239.255.x.y envoie en multicast), DMX_PORT=port,
//   node send_dmx.js annonce 0 '[21,22]'   une annonce d'univers (E1.31-2016, « universe discovery ») ; DMX_NOM=nom de l'émetteur
//   node send_dmx.js sync 1 '{}'           une trame de synchronisation
const dgram = require('dgram'), s = dgram.createSocket({ type: 'udp4', reuseAddr: true });
const [,, proto, uni, json] = process.argv, vals = JSON.parse(json || '{}'), data = Buffer.alloc(512); if (!Array.isArray(vals)) for (const [k, v] of Object.entries(vals)) data[+k - 1] = v;
const NOM = process.env.DMX_NOM || 'grandMA3 test', racine = (p, vec) => { p.writeUInt16BE(0x0010, 0); p.write('ASC-E1.17\0\0\0', 4, 'latin1'); p.writeUInt16BE(0x7000 | (p.length - 16), 16); p.writeUInt32BE(vec, 18); Buffer.from('5374616765466163746f727920746573', 'hex').copy(p, 22); };
let p;
if (proto === 'artnet'){ p = Buffer.alloc(530); p.write('Art-Net\0', 0, 'latin1'); p.writeUInt16LE(0x5000, 8); p.writeUInt16BE(14, 10); p[14] = uni & 255; p[15] = uni >> 8; p.writeUInt16BE(512, 16); data.copy(p, 18); }
else if (proto === 'poll'){ p = Buffer.alloc(14); p.write('Art-Net\0', 0, 'latin1'); p.writeUInt16LE(0x2000, 8); p.writeUInt16BE(14, 10); }
else if (proto === 'annonce'){ const L = vals.map(Number); p = Buffer.alloc(120 + 2 * L.length); racine(p, 8); p.writeUInt16BE(0x7000 | (p.length - 38), 38); p.writeUInt32BE(2, 40); p.write(NOM, 44, 'utf8'); p.writeUInt16BE(0x7000 | (p.length - 112), 112); p.writeUInt32BE(1, 114); p[118] = 0; p[119] = 0; L.forEach((u, i) => p.writeUInt16BE(u, 120 + 2 * i)); }
else if (proto === 'sync'){ p = Buffer.alloc(49); racine(p, 8); p.writeUInt16BE(0x7000 | 11, 38); p.writeUInt32BE(1, 40); p[44] = 1; p.writeUInt16BE(+uni, 45); }
else { p = Buffer.alloc(638); racine(p, 4); p.writeUInt16BE(0x7000 | 600, 38); p.writeUInt32BE(2, 40); p.write(NOM, 44, 'utf8'); p[108] = 100; p.writeUInt16BE(+uni, 113); p.writeUInt16BE(0x7000 | 523, 115); p[117] = 2; p[118] = 0xa1; p.writeUInt16BE(1, 121); p.writeUInt16BE(513, 123); p[125] = 0; data.copy(p, 126); }
if (proto === 'poll'){ s.on('message', m => { console.log('reply', m.length, m.readUInt16LE(8).toString(16), m.toString('latin1', 26, 37)); s.close(); }); s.bind(6454 + 0, () => {}); }
const SACN = proto === 'sacn' || proto === 'annonce' || proto === 'sync', port = +process.env.DMX_PORT || (SACN ? 5568 : 6454), to = process.env.DMX_TO || '127.0.0.1', multi = /^(22[4-9]|23\d)\./.test(to);
const go = () => { let n = 0; const t = setInterval(() => { s.send(p, port, to); if (++n >= (proto === 'poll' ? 1 : 12)){ clearInterval(t); if (proto !== 'poll') setTimeout(() => s.close(), 100); else setTimeout(() => { try { s.close(); } catch (_){} }, 800); } }, 40); };
if (multi) s.bind(() => { try { s.setMulticastLoopback(true); s.setMulticastTTL(1); if (process.env.DMX_IF) s.setMulticastInterface(process.env.DMX_IF); } catch (_){ } go(); }); else go();
