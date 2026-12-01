// Module « Lecteur DWG (LibreDWG) » pour StageFactory.
//
// Ce module et la bibliothèque LibreDWG qu'il embarque (dossiers dist/ et wasm/) sont distribués sous la licence publique générale GNU,
// version 3 (GPL-3.0) : voir le fichier COPYING. Tu peux le redistribuer et le modifier selon cette licence. Il est fourni SANS AUCUNE GARANTIE.
// Sources : ce fichier est sa propre source ; LibreDWG : https://www.gnu.org/software/libredwg/ ; sa version WebAssembly : https://github.com/mlightcad/libredwg-web
//
// Il est livré avec StageFactory, rangé à part dans son dossier (plugins/dwg-libredwg) ; le logiciel le charge au premier plan DWG. Il pose window.SF_DWG.read(bytes, kind),
// qui lit un plan DWG (ou DXF binaire) et rend le format simple que StageFactory sait dessiner : { units, entities, blocks, layers, skipped }.
let moteur = null;
const PT = (p) => [p?.x ?? 0, p?.y ?? 0];
function simple(e) {
  const layer = e.layer || "0";
  switch (e.type) {
    case "LINE": return { t: "line", layer, a: PT(e.startPoint), b: PT(e.endPoint) };
    case "LWPOLYLINE": case "POLYLINE2D": case "POLYLINE3D": case "POLYLINE": return { t: "poly", layer, pts: (e.vertices || []).map((v) => [v.x, v.y, v.bulge || 0]), closed: !!((e.flag ?? 0) & 1) };
    case "CIRCLE": return { t: "circle", layer, c: PT(e.center), r: e.radius };
    case "ARC": return { t: "arc", layer, c: PT(e.center), r: e.radius, a0: e.startAngle, a1: e.endAngle };
    case "ELLIPSE": return { t: "ellipse", layer, c: PT(e.center), major: PT(e.majorAxisEndPoint), ratio: e.axisRatio, a0: e.startAngle, a1: e.endAngle };
    case "SPLINE": return { t: "spline", layer, fit: (e.fitPoints || []).map(PT), control: (e.controlPoints || []).map(PT), knots: e.knots || [], degree: e.degree || 3, closed: !!((e.flag ?? 0) & 1) };
    case "TEXT": case "ATTRIB": return e.text ? { t: "text", layer, at: PT(e.startPoint), h: e.textHeight || 0, rot: e.rotation || 0, s: String(e.text) } : null;
    case "MTEXT": return e.text ? { t: "text", layer, at: PT(e.insertionPoint), h: e.textHeight || 0, rot: e.rotation || 0, s: String(e.text), m: true } : null;
    case "INSERT": return { t: "insert", layer, name: e.name, at: PT(e.insertionPoint), sx: e.xScale ?? 1, sy: e.yScale ?? 1, rot: e.rotation || 0 };
    case "DIMENSION": return e.name ? { t: "insert", layer, name: e.name, at: [0, 0], sx: 1, sy: 1, rot: 0 } : null;
    case "SOLID": case "3DFACE": case "TRACE": return { t: "poly", layer, pts: [e.corner1, e.corner2, e.corner4 ?? e.corner3, e.corner3].filter(Boolean).map((p) => [p.x, p.y, 0]), closed: true };
    default: return null;
  }
}
async function read(bytes, kind = "dwg") {
  if (!moteur) moteur = (async () => { const base = new URL("./", import.meta.url).href, m = await import(base + "dist/libredwg-web.js"); return { m, L: await m.LibreDwg.create(base + "wasm") }; })()
    .catch((e) => { moteur = null; throw new Error("Le lecteur DWG n'a pas pu démarrer (" + (e?.message || "fichier manquant") + "). Vérifie que le dossier du module est complet (dist et wasm)."); });
  const { m, L } = await moteur, buf = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
  const dwg = L.dwg_read_data(buf, kind === "dxf" ? m.Dwg_File_Type.DXF : m.Dwg_File_Type.DWG);
  if (!dwg) throw new Error("Ce fichier n'a pas pu être lu comme un dessin " + (kind === "dxf" ? "DXF" : "DWG") + ".");
  let db; try { db = L.convert(dwg); } finally { try { L.dwg_free(dwg); } catch { /* déjà libéré */ } }
  const records = db.tables?.BLOCK_RECORD?.entries ?? [], blocks = {}, skipped = {};
  const conv = (list) => list.map((e) => { const s = simple(e); if (!s) skipped[e.type] = (skipped[e.type] || 0) + 1; return s; }).filter(Boolean);
  let model = null;
  for (const b of records) { const ents = conv(b.entities || []); if (/^\*model_space$/i.test(b.name)) model = ents; else if (!/^\*paper_space/i.test(b.name)) blocks[b.name] = { base: PT(b.basePoint), ents }; }
  return { units: db.header?.INSUNITS ?? 0, entities: model ?? conv(db.entities || []), blocks, layers: (db.tables?.LAYER?.entries ?? []).map((l) => ({ name: l.name, off: !!(l.off || l.frozen) })), skipped };
}
export async function activate(api) {
  window.SF_DWG = { read, licence: "GPL-3.0", version: "1.0.0" };
}
