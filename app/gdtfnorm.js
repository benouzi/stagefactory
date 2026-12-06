// Lecture d'une fiche GDTF SELON LA NORME (GDTF 1.2, dépôt public mvrdevelopment/spec) — 4.107, chantier GDTF, lot A : le socle.
// Trois pièces, valables pour n'importe quelle fiche, sans cas particulier :
//   1. read(xml)      : toute la fiche gardée telle quelle (chaque élément, chaque attribut), rien n'est jeté ;
//   2. mode(M, i)     : l'arbre de géométrie du mode déplié (GeometryReference suivies), chaque lampe, et chaque canal DMX avec ses adresses réelles (décalages <Break>) ;
//   3. report(M)      : ce que le logiciel prend en charge dans cette fiche et ce qu'il ne prend pas encore — plus rien n'est ignoré en silence.
// Le fichier marche tel quel dans la page (import './gdtfnorm.js' → window.GDTFN) et dans la passerelle (require) : il n'a besoin ni du DOM ni d'une bibliothèque.
(function (G){
'use strict';
/* les éléments et les attributs que la norme définit (tableaux 2 à 73 de la spécification) : sert à dire ce qui, dans une fiche, est hors norme */
const SCHEMA = {"GDTF":["DataVersion"],"FixtureType":["Name","ShortName","LongName","Manufacturer","Description","FixtureTypeID","Thumbnail","ThumbnailOffsetX","ThumbnailOffsetY","RefFT","CanHaveChildren"],"ActivationGroup":["Name"],"FeatureGroup":["Name","Pretty"],"Feature":["Name"],"Attribute":["Name","Pretty","ActivationGroup","Feature","MainAttribute","PhysicalUnit","Color"],"SubPhysicalUnit":["Type","PhysicalUnit","PhysicalFrom","PhysicalTo"],"Wheel":["Name"],"Slot":["Name","Color","Filter","MediaFileName"],"Facet":["Color","Rotation"],"AnimationSystem":["P1","P2","P3","Radius"],"Emitter":["Name","Color","DominantWaveLength","DiodePart"],"Filter":["Name","Color"],"Measurement":["Physical","LuminousIntensity","Transmission","InterpolationTo"],"MeasurementPoint":["WaveLength","Energy"],"ColorSpace":["Name","Mode","Red","Green","Blue","WhitePoint"],"Gamut":["Name","Points"],"DMXProfile":["Name"],"Point":["DMXPercentage","CFC0","CFC1","CFC2","CFC3"],"CRIGroup":["ColorTemperature"],"CRI":["CES","ColorRenderingIndex"],"Connector":["Name","Type","DMXBreak","Gender","Length"],"OperatingTemperature":["Low","High"],"Weight":["Value"],"LegHeight":["Value"],"Model":["Name","Length","Width","Height","PrimitiveType","File","SVGOffsetX","SVGOffsetY","SVGSideOffsetX","SVGSideOffsetY","SVGFrontOffsetX","SVGFrontOffsetY"],"Geometry":["Name","Model","Position"],"Axis":["Name","Model","Position"],"FilterBeam":["Name","Model","Position"],"FilterColor":["Name","Model","Position"],"FilterGobo":["Name","Model","Position"],"FilterShaper":["Name","Model","Position"],"Beam":["Name","Model","Position","LampType","PowerConsumption","LuminousFlux","ColorTemperature","BeamAngle","FieldAngle","ThrowRatio","RectangleRatio","BeamRadius","BeamType","ColorRenderingIndex","EmitterSpectrum"],"MediaServerLayer":["Name","Model","Position"],"MediaServerCamera":["Name","Model","Position"],"MediaServerMaster":["Name","Model","Position"],"Display":["Name","Model","Position","Texture"],"Laser":["Name","Model","Position","ColorType","Color","OutputStrength","Emitter","BeamDiameter","BeamDivergenceMin","BeamDivergenceMax","ScanAnglePan","ScanAngleTilt","ScanSpeed"],"Protocol":["Name"],"GeometryReference":["Name","Position","Geometry","Model"],"Break":["DMXOffset","DMXBreak"],"WiringObject":["Name","Model","ConnectorType","Position","ComponentType","SignalType","PinCount","ElectricalPayLoad","VoltageRangeMax","VoltageRangeMin","FrequencyRangeMax","FrequencyRangeMin","MaxPayLoad","Voltage","SignalLayer","CosPhi","FuseCurrent","FuseRating","Orientation","WireGroup"],"PinPatch":["ToWiringObject","FromPin","ToPin"],"Inventory":["Name","Model","Position","Count"],"Structure":["Name","Model","Position","LinkedGeometry","StructureType","CrossSectionType","CrossSectionHeight","CrossSectionWallThickness","TrussCrossSection"],"Support":["Name","Model","Position","SupportType","RopeCrossSection","RopeOffset","CapacityX","CapacityY","CapacityZ","CapacityXX","CapacityYY","CapacityZZ","ResistanceX","ResistanceY","ResistanceZ","ResistanceXX","ResistanceYY","ResistanceZZ"],"Magnet":["Name","Model","Position"],"DMXMode":["Name","Description","Geometry"],"DMXChannel":["DMXBreak","Offset","InitialFunction","Highlight","Geometry"],"LogicalChannel":["Attribute","Snap","Master","MibFade","DMXChangeTimeLimit"],"ChannelFunction":["Name","Attribute","OriginalAttribute","DMXFrom","Default","PhysicalFrom","PhysicalTo","RealFade","RealAcceleration","Wheel","Emitter","Filter","ColorSpace","Gamut","ModeMaster","ModeFrom","ModeTo","DMXProfile","Min","Max","CustomName"],"ChannelSet":["Name","DMXFrom","PhysicalFrom","PhysicalTo","WheelSlotIndex"],"SubChannelSet":["Name","PhysicalFrom","PhysicalTo","SubPhysicalUnit","DMXProfile"],"Relation":["Name","Master","Follower","Type"],"FTMacro":["Name","ChannelFunction"],"MacroDMXStep":["Duration"],"MacroDMXValue":["Value","DMXChannel"],"Revision":["Text","Date","UserID","ModifiedBy"],"FTRDM":["ManufacturerID","DeviceModelID"],"SoftwareVersionID":["Value"],"DMXPersonality":["Value","DMXMode"],"Map":["Key","Value"],"AttributeDefinitions":[],"ActivationGroups":[],"FeatureGroups":[],"Attributes":[],"Wheels":[],"PhysicalDescriptions":[],"Emitters":[],"Filters":[],"AdditionalColorSpaces":[],"Gamuts":[],"DMXProfiles":[],"CRIs":[],"Connectors":[],"Properties":[],"Models":[],"Geometries":[],"DMXModes":[],"DMXChannels":[],"Relations":[],"FTMacros":[],"MacroDMX":[],"Revisions":[],"FTPresets":[],"FTPreset":[],"Protocols":[],"Art-Net":[],"sACN":[],"PosiStageNet":[],"OpenSoundControl":[],"CITP":[],"PowerConsumption":["Value","PowerFactor","Connector","VoltageLow","VoltageHigh","FrequencyLow","FrequencyHigh"]};
const GEO = ['Geometry', 'Axis', 'FilterBeam', 'FilterColor', 'FilterGobo', 'FilterShaper', 'Beam', 'MediaServerLayer', 'MediaServerCamera', 'MediaServerMaster', 'Display', 'GeometryReference', 'Laser', 'WiringObject', 'Inventory', 'Structure', 'Support', 'Magnet'];
/* ce que StageFactory pilote ET dessine aujourd'hui (la table de stage.js, parseGdtf) : à réunir avec le moteur de canaux au lot B */
const DRAWN = new Set(['Dimmer', 'Pan', 'Tilt', 'ColorAdd_R', 'ColorAdd_G', 'ColorAdd_B', 'ColorAdd_W', 'ColorAdd_A', 'ColorRGB_Red', 'ColorRGB_Green', 'ColorRGB_Blue', 'ColorSub_C', 'ColorSub_M', 'ColorSub_Y', 'Zoom', 'Shutter1', 'Gobo1', 'Gobo2', 'Gobo3', 'Gobo1Pos', 'Gobo2Pos', 'Color1', 'Color2', 'CTO', 'Iris', 'Prism1', 'Prism1Pos', 'ShaperRot', 'Focus1']);
const drawn = a => DRAWN.has(a) || /^Blade[1-4](A|B|Rot)$/.test(a);
/* les parties de la fiche que le logiciel ne prend pas encore en charge : nommées dans le rapport quand la fiche en contient */
const NOTYET = { Emitter: 'émetteurs (couleur réelle des sources)', Filter: 'filtres', ColorSpace: 'espace couleur', Gamut: 'gamuts', DMXProfile: 'courbes DMX', CRIGroup: 'indices de rendu des couleurs', Connector: 'connecteurs', Relation: 'relations entre canaux', FTMacro: 'macros', AnimationSystem: 'roues d\'animation', Laser: 'lasers', Display: 'écrans', MediaServerLayer: 'couches de serveur média', MediaServerCamera: 'caméras de serveur média', MediaServerMaster: 'maîtres de serveur média', WiringObject: 'câblage', Structure: 'structures', Support: 'supports', Magnet: 'points d\'accroche magnétiques', Inventory: 'inventaire', FilterBeam: 'filtres de faisceau', FilterColor: 'filtres de couleur', FilterGobo: 'filtres gobo', FilterShaper: 'couteaux (géométrie)', SubChannelSet: 'sous-jeux de valeurs', FTRDM: 'RDM', Map: 'tables Art-Net / sACN' };

/* ---------- XML : un petit lecteur suffisant pour description.xml (déclaration, commentaires, CDATA, entités), sans DOM ---------- */
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
const unesc = s => s.indexOf('&') < 0 ? s : s.replace(/&(#x[0-9a-fA-F]+|#\d+|\w+);/g, (m, e) => e[0] === '#' ? String.fromCodePoint(e[1] === 'x' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10)) : (ENT[e] !== undefined ? ENT[e] : m));
function parseXml(src){ const root = { t: '#doc', a: {}, c: [], p: null }; let cur = root, i = 0; const n = src.length, ATT = /([^\s=\/]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g;
  while (i < n){ const lt = src.indexOf('<', i); if (lt < 0) break; i = lt;
    if (src.startsWith('<!--', i)){ const e = src.indexOf('-->', i + 4); i = e < 0 ? n : e + 3; continue; }
    if (src.startsWith('<![CDATA[', i)){ const e = src.indexOf(']]>', i + 9); i = e < 0 ? n : e + 3; continue; }
    if (src[i + 1] === '?' || src[i + 1] === '!'){ const e = src.indexOf('>', i); i = e < 0 ? n : e + 1; continue; }
    if (src[i + 1] === '/'){ const e = src.indexOf('>', i); if (cur.p) cur = cur.p; i = e < 0 ? n : e + 1; continue; }
    /* une balise ouvrante : sa fin est le premier « > » hors guillemets */
    let j = i + 1, q = ''; for (; j < n; j++){ const ch = src[j]; if (q){ if (ch === q) q = ''; } else if (ch === '"' || ch === "'") q = ch; else if (ch === '>') break; }
    const body = src.slice(i + 1, j), self = body.endsWith('/'), m = /^([^\s\/>]+)/.exec(body); if (!m){ i = j + 1; continue; }
    const el = { t: m[1], a: {}, c: [], p: cur }; ATT.lastIndex = m[1].length; let am; const rest = self ? body.slice(0, -1) : body; while ((am = ATT.exec(rest))) el.a[am[1]] = unesc(am[2] !== undefined ? am[2] : am[3]);
    cur.c.push(el); if (!self) cur = el; i = j + 1; }
  return root; }
const kid = (el, t) => el ? el.c.find(c => c.t === t) || null : null, kids = (el, t) => el ? el.c.filter(c => c.t === t) : [];
const all = (el, t, out = []) => { if (!el) return out; for (const c of el.c){ if (c.t === t) out.push(c); all(c, t, out); } return out; };
const num = (v, d = 0) => { const x = parseFloat(v); return isFinite(x) ? x : d; };
/* DMXAddress : « 5 » ou « univers.adresse » */
const dmxAddr = v => { const s = String(v == null ? '' : v).trim(); if (!s) return 1; if (s.includes('.')){ const [u, a] = s.split('.').map(x => parseInt(x)); return ((u || 1) - 1) * 512 + (a || 1); } return parseInt(s) || 1; };

/* ---------- 1. la fiche entière ---------- */
function read(xmlText){ const doc = parseXml(String(xmlText)), gdtf = kid(doc, 'GDTF'), ft = kid(gdtf, 'FixtureType'); if (!ft) throw new Error('description.xml sans FixtureType');
  const geos = kid(ft, 'Geometries'), top = new Map(); if (geos) for (const g of geos.c) top.set(g.a.Name || '', g);
  const attrs = new Map(); for (const a of all(kid(ft, 'AttributeDefinitions'), 'Attribute')) attrs.set(a.a.Name || '', a);
  return { doc, gdtf, ft, top, attrs, version: gdtf.a.DataVersion || '', name: ft.a.LongName || ft.a.Name || '', maker: ft.a.Manufacturer || '', id: ft.a.FixtureTypeID || '', modes: kids(kid(ft, 'DMXModes'), 'DMXMode') }; }

/* ---------- 2. un mode : arbre déplié, lampes, canaux et adresses ---------- */
function mode(M, i){ const me = M.modes[i]; if (!me) return null; const issues = [], rootEl = M.top.get(me.a.Geometry || '');
  if (!rootEl) issues.push(me.a.Geometry ? 'le mode désigne un arbre de géométrie « ' + me.a.Geometry + ' » qui n\'existe pas' : 'le mode ne désigne aucun arbre de géométrie');
  /* arbre déplié : chaque nœud est une instance. Sous une GeometryReference, le sous-arbre de la géométrie de premier niveau désignée est recopié ; « refs » garde la chaîne des références traversées (leurs <Break> donnent les décalages DMX). */
  const insts = [], byName = new Map();
  const walk = (el, parent, refs, depth) => { const inst = { el, type: el.t, name: el.a.Name || '', parent, refs, kids: [] }; insts.push(inst); if (parent) parent.kids.push(inst); if (!byName.has(inst.name)) byName.set(inst.name, []); byName.get(inst.name).push(inst);
    if (el.t === 'GeometryReference'){ const tg = M.top.get(el.a.Geometry || ''); if (!tg) issues.push('la répétition « ' + inst.name + ' » désigne une géométrie « ' + (el.a.Geometry || '') + ' » qui n\'existe pas'); else if (depth < 8) walk(tg, inst, refs.concat([el]), depth + 1); return inst; }
    for (const c of el.c) if (GEO.includes(c.t)) walk(c, inst, refs, depth); return inst; };
  const tree = rootEl ? walk(rootEl, null, [], 0) : null, lamps = insts.filter(q => q.type === 'Beam');
  /* canaux : un DMXChannel vaut pour CHAQUE instance de la géométrie qu'il désigne. Adresse réelle = décalage du <Break> de la répétition (pour la plage DMX du canal) + Offset − 1.
     DMXBreak « Overwrite » : la plage et le décalage sont ceux du dernier <Break> de la répétition. Sans <Break> : pas de décalage. */
  const chans = [], foot = {}, used = new Map();
  for (const ch of kids(kid(me, 'DMXChannels'), 'DMXChannel')){ const lcs = kids(ch, 'LogicalChannel'), attr = lcs[0] ? (lcs[0].a.Attribute || '') : '', gname = ch.a.Geometry || '';
    const offs = /^none$/i.test(ch.a.Offset || '') ? [] : String(ch.a.Offset || '').split(',').map(v => parseInt(v)).filter(v => v > 0);
    let targets = byName.get(gname) || []; if (!targets.length){ if (tree){ issues.push('le canal ' + (attr || '?') + ' désigne une géométrie « ' + gname + ' » absente de l\'arbre du mode'); } targets = [null]; }
    for (const inst of targets){ let brk = /^overwrite$/i.test(ch.a.DMXBreak || '') ? 0 : (parseInt(ch.a.DMXBreak) || 1), shift = 0;
      for (const ref of inst ? inst.refs : []){ const bs = kids(ref, 'Break'); if (!bs.length) continue; let b = null; if (brk === 0){ b = bs[bs.length - 1]; brk = parseInt(b.a.DMXBreak) || 1; } else b = bs.find(q => (parseInt(q.a.DMXBreak) || 1) === brk) || null; if (b) shift += dmxAddr(b.a.DMXOffset) - 1; }
      if (brk === 0) brk = 1; const addrs = offs.map(o => o + shift);
      for (const a of addrs){ foot[brk] = Math.max(foot[brk] || 0, a); const k = brk + ':' + a; if (used.has(k) && used.get(k) !== ch) issues.push('adresse ' + a + (brk > 1 ? ' (plage ' + brk + ')' : '') + ' donnée à deux canaux'); used.set(k, ch); }
      chans.push({ el: ch, attr, attrs: lcs.map(l => l.a.Attribute || ''), geometry: gname, inst, brk, addrs, bytes: offs.length }); } }
  const breaks = Object.keys(foot).map(Number).sort((a, b) => a - b), total = breaks.reduce((s, b) => s + foot[b], 0);
  return { el: me, name: me.a.Name || 'Mode', geometry: me.a.Geometry || '', tree, insts, lamps, chans, foot, breaks, total, issues: [...new Set(issues)] }; }

/* ---------- 3. le rapport ---------- */
function outside(M){ const out = new Map(), seen = (k) => out.set(k, (out.get(k) || 0) + 1); const go = el => { for (const c of el.c){ const sc = SCHEMA[c.t]; if (!sc) seen('<' + c.t + '>'); else for (const a of Object.keys(c.a)) if (!sc.includes(a)) seen(c.t + ' ' + a); go(c); } }; go(M.doc); return [...out].map(([k, n]) => ({ k, n })); }
function report(M){ const modes = M.modes.map((_, i) => mode(M, i)), ch = new Map();
  for (const m of modes) for (const c of m.chans) for (const a of c.attrs){ if (!a) continue; const A = M.attrs.get(a); if (!ch.has(a)) ch.set(a, { attr: a, feature: A ? (A.a.Feature || '') : '', drawn: drawn(a), modes: new Set() }); ch.get(a).modes.add(m.name); }
  const attrs = [...ch.values()].map(q => ({ attr: q.attr, feature: q.feature, drawn: q.drawn, modes: q.modes.size })), notyet = [];
  for (const t of Object.keys(NOTYET)){ const n = all(M.ft, t).length; if (n) notyet.push({ node: t, label: NOTYET[t], n }); }
  const issues = []; modes.forEach(m => m.issues.forEach(s => issues.push(m.name + ' : ' + s)));
  const lc2 = modes.some(m => m.chans.some(c => c.attrs.length > 1)), mm = all(M.ft, 'ChannelFunction').some(f => f.a.ModeMaster), b3 = modes.some(m => m.chans.some(c => c.bytes > 2)), multi = modes.some(m => m.breaks.length > 1);
  const beams = all(M.ft, 'Beam'), btypes = [...new Set(beams.map(b => b.a.BeamType || 'Wash'))];
  return { name: M.name, maker: M.maker, id: M.id, version: M.version, modes: modes.map(m => ({ name: m.name, geometry: m.geometry, channels: m.total, breaks: m.breaks.map(b => [b, m.foot[b]]), lamps: m.lamps.length, issues: m.issues })),
    attrs, drawn: attrs.filter(a => a.drawn).length, notDrawn: attrs.filter(a => !a.drawn).length, notyet, outside: outside(M), issues,
    flags: { secondLogical: lc2, modeMaster: mm, bytes3: b3, multiBreak: multi, beamTypes: btypes } }; }
/* le rapport en clair, pour la fenêtre du logiciel */
function reportText(R){ const L = [], pl = (n, w) => n + ' ' + w + (n > 1 ? 's' : '');
  L.push((R.maker ? R.maker + ' — ' : '') + R.name + (R.version ? ' · GDTF ' + R.version : '')); L.push('');
  L.push('MODES'); for (const m of R.modes) L.push('  ' + m.name + ' : ' + pl(m.channels, 'canal').replace('canals', 'canaux') + (m.breaks.length > 1 ? ' (' + m.breaks.map(b => 'plage ' + b[0] + ' : ' + b[1]).join(', ') + ')' : '') + ', ' + pl(m.lamps, 'lampe') + (m.geometry ? ', arbre « ' + m.geometry + ' »' : ''));
  const d = R.attrs.filter(a => a.drawn).map(a => a.attr), nd = R.attrs.filter(a => !a.drawn).map(a => a.attr);
  L.push(''); L.push('PILOTÉ ET DESSINÉ (' + d.length + ')'); L.push('  ' + (d.join(', ') || 'rien'));
  L.push(''); L.push('LU, PAS ENCORE PILOTÉ (' + nd.length + ')'); L.push('  ' + (nd.join(', ') || 'rien'));
  if (R.notyet.length){ L.push(''); L.push('DANS LA FICHE, PAS ENCORE PRIS EN CHARGE'); for (const q of R.notyet) L.push('  ' + q.label + ' : ' + q.n); }
  const fl = []; if (R.flags.secondLogical) fl.push('des canaux à plusieurs fonctions logiques (seule la première est pilotée)'); if (R.flags.modeMaster) fl.push('des fonctions qui dépendent d\'un autre canal'); if (R.flags.bytes3) fl.push('des canaux sur plus de 16 bits'); if (R.flags.multiBreak) fl.push('plusieurs plages d\'adresses DMX (elles sont mises bout à bout)');
  if (fl.length){ L.push(''); L.push('À SAVOIR'); for (const q of fl) L.push('  ' + q); }
  if (R.issues.length){ L.push(''); L.push('ANOMALIES DE LA FICHE (' + R.issues.length + ')'); for (const q of R.issues.slice(0, 40)) L.push('  ' + q); if (R.issues.length > 40) L.push('  … et ' + (R.issues.length - 40) + ' autres'); }
  if (R.outside.length){ L.push(''); L.push('HORS NORME GDTF 1.2 (gardé tel quel)'); L.push('  ' + R.outside.slice(0, 30).map(q => q.k + (q.n > 1 ? ' ×' + q.n : '')).join(', ') + (R.outside.length > 30 ? ' …' : '')); }
  return L.join('\n'); }

/* ---------- passerelle seulement : description.xml d'un fichier .gdtf (zip), sans bibliothèque ---------- */
function xmlOfZip(buf){ const zlib = require('zlib'); let e = buf.length - 22; for (; e >= 0 && e > buf.length - 66000; e--) if (buf.readUInt32LE(e) === 0x06054b50) break; if (e < 0 || buf.readUInt32LE(e) !== 0x06054b50) throw new Error('ce n\'est pas un fichier GDTF (zip illisible)');
  const cnt = buf.readUInt16LE(e + 10); let p = buf.readUInt32LE(e + 16);
  for (let k = 0; k < cnt && p + 46 <= buf.length; k++){ if (buf.readUInt32LE(p) !== 0x02014b50) break; const meth = buf.readUInt16LE(p + 10), csz = buf.readUInt32LE(p + 20), nl = buf.readUInt16LE(p + 28), xl = buf.readUInt16LE(p + 30), cl = buf.readUInt16LE(p + 32), off = buf.readUInt32LE(p + 42), name = buf.toString('utf8', p + 46, p + 46 + nl);
    if (/^description\.xml$/i.test(name)){ const ln = buf.readUInt16LE(off + 26), lx = buf.readUInt16LE(off + 28), d = buf.subarray(off + 30 + ln + lx, off + 30 + ln + lx + csz); return (meth === 0 ? d : zlib.inflateRawSync(d)).toString('utf8'); }
    p += 46 + nl + xl + cl; }
  throw new Error('description.xml introuvable dans la fiche'); }

const API = { SCHEMA, parseXml, read, mode, report, reportText, drawn, xmlOfZip };
if (typeof module !== 'undefined' && module.exports) module.exports = API; else G.GDTFN = API;
})(typeof globalThis !== 'undefined' ? globalThis : this);
