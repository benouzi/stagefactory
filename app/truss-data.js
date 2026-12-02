// Compléments à la bibliothèque de ponts de ScenoFactory (sceno-core.js) : nouvelles gammes, poids manquants, longueur réelle des coins, cubes d'angle.
// Règle inchangée : chaque valeur vient d'une page du fabricant ou d'un catalogue cité dans « source » ; une valeur non trouvée reste null (« inconnu »), jamais estimée.
// shape : 'tri' (triangulaire, 3 membrures), 'ladder' (échelle, 2 membrures) ; absent = carré.
// box : cube d'angle de la gamme, poids selon le nombre de départs montés.
const P = 'prolyte.com, fiche produit de la gamme (tableau « Standard available lengths and codes »), relevé le 25.11.2026', CAT = 'catalogue Prolyte, pages « Corners » et « Box corners » (copie paperclip.rcs.ac.uk/images/9/9d/H30V_Data.pdf), relevé le 25.11.2026';
const two = n => [[`${n}-C001`, 45], [`${n}-C002`, 60], [`${n}-C003`, 90], [`${n}-C004`, 120], [`${n}-C005`, 135]].map(([code, a]) => ({ code, label: `coin 2 départs ${a}°`, ways: 2, angleDeg: a, kg: null }));
const NEW = [
  { id: 'prolyte-h30d', maker: 'Prolyte', name: 'H30D', shape: 'tri', sectionMm: 287, tube: 'triangulaire, membrures 48 × 3 mm, diagonales 16 × 2 mm, raccord CCS6 (287 × 255 mm hors tout)', stepMm: 250,
    lengths: [[250, 2.0], [290, 2.9], [500, 3.13], [710, 3.9], [750, 4.1], [1000, 5.1], [1500, 7.4], [2000, 9.27], [2500, 11.39], [3000, 13.51], [4000, 17.75]], corners: two('H30D'), cornerArmMm: 500,
    source: P + ' ; longueur des coins : ' + CAT, url: 'https://prolyte.com/products/aluminium-truss/triangular-truss/h30d-l100-triangle-30-length-100-cm-48x3', checked: '2026-11-25' },
  { id: 'prolyte-x30d', maker: 'Prolyte', name: 'X30D', shape: 'tri', sectionMm: 290, tube: 'triangulaire, membrures 51 × 2 mm, diagonales 16 × 2 mm, raccord CCS6', stepMm: 250,
    lengths: [[250, 1.9], [290, 2.0], [500, 2.7], [710, 3.5], [750, 3.7], [1000, 4.4], [1500, 6.1], [2000, 7.9], [2500, 9.5], [3000, 11.1], [4000, 14.5]], corners: two('X30D'), cornerArmMm: 500,
    source: P + ' ; longueur des coins : ' + CAT, url: 'https://prolyte.com/products/aluminium-truss/triangular-truss/x30d-triangular-truss-length', checked: '2026-11-25' },
  { id: 'prolyte-h40d', maker: 'Prolyte', name: 'H40D', shape: 'tri', sectionMm: 387, tube: 'triangulaire, membrures 48 × 3 mm, raccord CCS6', stepMm: 250,
    lengths: [[250, 2.35], [500, 3.3], [750, 4.34], [810, 4.7], [1000, 5.7], [1500, 8.1], [2000, 10.2], [2500, 13.1], [3000, 15.1], [3500, 17.4], [4000, 20.0]], corners: two('H40D'), cornerArmMm: 600,
    source: P + ' ; longueur des coins : ' + CAT, url: 'https://prolyte.com/products/aluminium-truss/triangular-truss/h40d-l100-triangle-40-length-100-cm-48x3', checked: '2026-11-25' },
  { id: 'prolyte-h30l', maker: 'Prolyte', name: 'H30L', shape: 'ladder', sectionMm: 287, tube: 'échelle, membrures 48 × 3 mm, diagonales 16 × 2 mm, raccord CCS6', stepMm: 250,
    lengths: [[250, 1.1], [290, 1.2], [500, 1.8], [750, 2.4], [1000, 3.1], [1500, 4.4], [2000, 5.6], [2500, 7.0], [3000, 8.2], [4000, 11.0]], corners: [{ code: 'H30L-C003', label: 'coin 2 départs 90°', ways: 2, angleDeg: 90, kg: null }], cornerArmMm: null,
    source: P + ' (longueur prise par un coin d’échelle non relevée)', url: 'https://prolyte.com/products/aluminium-truss/ladder-truss/h30l-l100-ladder-30-length-100-cm-48x3', checked: '2026-11-25' },
  { id: 'prolyte-x30l', maker: 'Prolyte', name: 'X30L', shape: 'ladder', sectionMm: 290, tube: 'échelle, membrures 51 × 2 mm, diagonales 16 × 2 mm, raccord CCS6', stepMm: 250,
    lengths: [[250, 1.03], [290, 1.09], [500, 1.5], [710, 1.91], [750, 1.97], [1000, 2.47], [1500, 3.44], [2000, 4.4], [2500, 5.36], [3000, 6.33], [4000, 8.25]], corners: [{ code: 'X30L-C003', label: 'coin 2 départs 90°', ways: 2, angleDeg: 90, kg: null }], cornerArmMm: null,
    source: P + ' (longueur prise par un coin d’échelle non relevée)', url: 'https://www.prolyte.com/products/aluminium-truss/ladder-truss/x30l-l100-ladder-30-length-100-cm', checked: '2026-11-25' },
  { id: 'prolyte-h40l', maker: 'Prolyte', name: 'H40L', shape: 'ladder', sectionMm: 387, tube: 'échelle, membrures 48 × 3 mm, raccord CCS6', stepMm: 250,
    lengths: [[250, 1.2], [500, 1.9], [750, 2.6], [810, 2.73], [1000, 3.3], [1500, 4.7], [2000, 5.9], [2500, 7.3], [3000, 8.7], [4000, null]], corners: [{ code: 'H40L-C003', label: 'coin 2 départs 90°', ways: 2, angleDeg: 90, kg: null }], cornerArmMm: null,
    source: P + ' (poids de l’élément de 4 m non relevé)', url: 'https://prolyte.com/products/aluminium-truss/ladder-truss/h40l-l100-ladder-40-length-100-cm-48x3', checked: '2026-11-25' },
];
// corrections et compléments des gammes déjà présentes
const PATCH = {
  'prolyte-h30v': { box: { code: 'BOX-30V', kg: { 2: 12.2, 3: 13.5, 4: 14.8, 5: 16.1, 6: 17.4 } }, source2: 'cube d’angle : ' + CAT },
  'prolyte-x30v': { lengths: [[250, 2.7], [290, 2.8], [500, 3.8], [710, 4.8], [750, 4.9], [1000, 6.0], [1500, 8.3], [2000, 10.7], [2500, 12.8], [3000, 15.4], [4000, 20.0]], box: { code: 'BOX-30V', kg: { 2: 12.2, 3: 13.5, 4: 14.8, 5: 16.1, 6: 17.4 } }, source2: 'poids de toutes les longueurs : ' + P + ' ; cube d’angle : ' + CAT },
  'prolyte-h40v': { cornerArmMm: 600, box: { code: 'BOX-40V', kg: { 2: 14.1, 3: 15.4, 4: 16.7, 5: 18.0, 6: 19.3 } }, source2: 'longueur des coins (600 mm) et cube d’angle : ' + CAT },
  'global-f34': { cornerKg: { 'F34 C30': 11.5 }, source2: 'coin 3 départs C30 : fiche thomann « Global Truss F34C30 90° Corner », relevé le 25.11.2026' },
};
// ---------------------------------------------------------------- cercles (4.82 — décision de Benjamin du 2.12.2026 : « on n'invente pas des objets non existants, il faut se référer au catalogue des marques »)
// Un cercle n'existe ici que tel qu'un catalogue le propose. Deux cas :
//  - « pieces » : un cercle vendu en éléments fixes (code, angle de l'élément, nombre d'éléments) ;
//  - « decoupe » : un cercle fabriqué à la commande, découpé selon la règle du fabricant (Prolyte) — admis par Benjamin, à condition d'afficher la règle à la création.
// kg : poids d'UN élément, lu au catalogue du fabricant, sinon null (« inconnu », jamais estimé). loads : charges admissibles du catalogue, par diamètre et nombre de points de suspension.
const CS_P = 'prolyte.com, page « Circular Truss » et fiche du cercle H30V-R200-4 (« H30V Circular truss - Allowable Loading »), relevé le 2.12.2026 (tableau lu deux fois, valeurs identiques)';
const CS_G = 'références et angles relevés chez des revendeurs (thomann.de, musicstore.de) le 2.12.2026 — à confirmer au catalogue Global Truss ; poids vus chez Thomann (non repris : source revendeur, et deux fiches incohérentes) : Ø 2 m 17,3 kg, Ø 3 m 13,7 kg, Ø 4 m 18,3 kg, Ø 6 m (45°) 16,0 kg par élément';
export const CIRCLE_RULE = { maker: 'Prolyte', maxSegMm: 5000, recoMm: [3000, 4000], even: true,
  text: 'Règle Prolyte pour un cercle à la découpe : aucun segment de plus de 5 m, des segments de 3 à 4 m conseillés, un nombre pair de segments. Les raccords sont compris dans les découpes.', source: CS_P };
// charges admissibles Prolyte H30V : [charge répartie kg/m, charge ponctuelle kg] par nombre de points de suspension. Valables seulement si les points sont régulièrement espacés, avec une charge dans chaque travée,
// le cercle à l'horizontale ; valeurs Eurocode (× 0,85 pour BS 7905-2, ANSI E1.2 ou CWA 15902-2). Diagonales du dessus ou du dessous manquantes : valeurs non valables.
const H30V_LOADS = { 4000: { 3: [188, 575], 4: [305, 757], 6: [547, 1001], 8: [786, 1133], 10: [1019, 1209] }, 6000: { 3: [102, 443], 4: [175, 617], 6: [336, 880], 8: [498, 1041], 10: [656, 1139] }, 8000: { 3: [63, 359], 4: [115, 519], 6: [233, 784], 8: [356, 962], 10: [476, 1077] },
  10000: { 3: [43, 302], 4: [81, 448], 6: [174, 707], 8: [271, 894], 10: [369, 1021] }, 12000: { 3: [30, 259], 4: [60, 393], 6: [135, 643], 8: [216, 835], 10: [297, 970] }, 14000: { 3: [22, 227], 4: [46, 350], 6: [108, 590], 8: [177, 783], 10: [247, 924] } };
export const CIRCLE_LOAD_NOTE = 'Charges du catalogue Prolyte : valables seulement avec des points de suspension régulièrement espacés et une charge dans chaque travée, cercle à l\'horizontale. Valeurs Eurocode ; × 0,85 pour BS 7905-2, ANSI E1.2 ou CWA 15902-2.';
const gf = (r, deg, n) => ({ dMm: r * 20, mode: 'pieces', code: `F34R${r / 10}-${deg}`, segDeg: deg, cuts: n, kg: null });
export const CIRCLES = [
  // Prolyte : un seul cercle standard par gamme au catalogue (rayon 200 cm en 4 pièces) ; les autres diamètres à la découpe. Diamètres proposés : ceux du tableau de charges (H30V).
  { series: 'prolyte-h30v', source: CS_P, items: [{ dMm: 4000, mode: 'pieces', code: 'H30V-R200-4', segDeg: 90, cuts: 4, kg: null }, ...[4000, 6000, 8000, 10000, 12000, 14000].map(dMm => ({ dMm, mode: 'decoupe', kg: null }))], loads: H30V_LOADS, suspensions: [3, 4, 6, 8, 10] },
  { series: 'prolyte-h30d', source: CS_P, items: [{ dMm: 4000, mode: 'pieces', code: 'H30D-R200-4', segDeg: 90, cuts: 4, kg: null }], loads: null, suspensions: [3, 4, 6, 8, 10] },
  { series: 'prolyte-h30l', source: CS_P, items: [{ dMm: 4000, mode: 'pieces', code: 'H30L-R200-4', segDeg: 90, cuts: 4, kg: null }], loads: null, suspensions: [3, 4, 6, 8, 10] },
  { series: 'prolyte-x30v', source: CS_P, items: [{ dMm: 4000, mode: 'pieces', code: 'X30V-R200-4', segDeg: 90, cuts: 4, kg: null }], loads: null, suspensions: [3, 4, 6, 8, 10] },
  { series: 'prolyte-x30d', source: CS_P + ' (la fiche X30D a son propre tableau de charges, pas encore relevé)', items: [{ dMm: 4000, mode: 'pieces', code: 'X30D-R200-4', segDeg: 90, cuts: 4, kg: null }], loads: null, suspensions: [3, 4, 6, 8, 10] },
  // Global Truss F34 : éléments fixes. Charges : pas de tableau relevé → inconnues.
  { series: 'global-f34', source: CS_G, items: [gf(100, 180, 2), gf(150, 90, 4), gf(200, 90, 4), gf(250, 45, 8), gf(300, 45, 8), gf(300, 30, 12), gf(350, 45, 8), gf(400, 45, 8), gf(500, 30, 12)], loads: null, suspensions: [3, 4, 6, 8] },
  // Eurotruss FD34 : références vues chez un revendeur (FD34-C0300P4, C0500P4, C0800P8) ; la gamme droite FD34 n'est pas dans la bibliothèque → pas proposé pour l'instant.
];
// les découpes permises pour un cercle « à la découpe » : nombre pair, segments d'au plus 5 m (longueur prise sur l'axe du pont) ; reco = dans la plage conseillée
export function circleCuts(dMm){ const out = []; for (let n = 2; n <= 24; n += 2){ const seg = Math.PI * dMm / n; if (seg > CIRCLE_RULE.maxSegMm) continue; if (seg < 1000) break; out.push({ cuts: n, segMm: Math.round(seg), reco: seg >= CIRCLE_RULE.recoMm[0] && seg <= CIRCLE_RULE.recoMm[1] }); } return out; }
export function extendTruss(C){ const L = C.TRUSS_LIB;
  for (const [id, p] of Object.entries(PATCH)){ const se = L.find(x => x.id === id); if (!se || se._ext) continue; se._ext = true; if (p.lengths) se.lengths = p.lengths; if (p.cornerArmMm != null) se.cornerArmMm = p.cornerArmMm; if (p.box) se.box = p.box; if (p.cornerKg) for (const c of se.corners) if (p.cornerKg[c.code] != null) c.kg = p.cornerKg[c.code]; if (p.source2) se.source += ' ; ' + p.source2; }
  for (const se of NEW) if (!L.some(x => x.id === se.id)) L.push(se);
  return L; }
