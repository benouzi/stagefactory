// Structures scéniques : des assemblages de ponts posés en une fois (portique, gril sur tours, pont suspendu, ligne de totems).
// Chaque pont créé est un vrai support du projet : il porte des appareils et entre dans le calcul des charges comme les autres.
// Rien n'est inventé sur la résistance : charges admissibles et capacités des tours restent « inconnues » tant qu'elles ne sont pas saisies.
import { evenPoints, type RigPoint, type Support, type Vec2 } from "./model";
import { seriesFields, seriesOf } from "./trussLib";

export type StructureType = "portique" | "gril" | "suspendu" | "totems" | "travees" | "u" | "cadre" | "croix" | "serie";
export interface StructureSpec { type: StructureType; name?: string; x: number; y: number; rotDeg: number; lengthMm: number; depthMm: number; heightMm: number; sectionMm: number; kgPerM: number; count: number; series?: string;
  /** 4.83 — travées d'un gril (2 à 8) ; accroche des structures qui la laissent choisir ; porte-à-faux d'un portique, à chaque bout ; hauteur de chaque pont d'une série */
  bays?: number; mode?: "tours" | "moteurs"; overMm?: number; heights?: number[];
  /** 4.87 — sens des ponts intermédiaires d'un gril à travées : "fl" de la face au lointain (départ ; travées côte à côte de jardin à cour), "jc" de jardin à cour (travées l'une derrière l'autre) */
  bayDir?: "fl" | "jc" }
export const STRUCTURES: { key: StructureType; label: string; note: string }[] = [
  { key: "portique", label: "Portique", note: "Un pont posé sur deux tours : face, contre, arche d'entrée, pont de fond." },
  { key: "gril", label: "Gril sur quatre tours", note: "Un cadre de quatre ponts sur quatre tours d'angle : scène couverte, stand, plateau sans accroche." },
  { key: "suspendu", label: "Pont suspendu", note: "Un pont levé par des moteurs répartis, quand la salle offre des points d'accroche." },
  { key: "totems", label: "Ligne de totems", note: "Des tours verticales alignées, pour des projecteurs latéraux ou un fond lumineux." },
  { key: "travees", label: "Gril à plusieurs travées", note: "Un cadre et des ponts intermédiaires, de la face au lointain ou de jardin à cour : sur quatre tours ou suspendu." },
  { key: "u", label: "Pont en U", note: "Un pont de fond et deux retours vers la face : sur quatre tours ou suspendu." },
  { key: "cadre", label: "Pont en carré", note: "Un cadre de quatre ponts suspendu à des moteurs." },
  { key: "croix", label: "Pont en croix", note: "Quatre bras qui se rejoignent au centre : suspendu, ou sur cinq tours." },
  { key: "serie", label: "Ponts en série", note: "Plusieurs ponts parallèles de la face au lointain, chacun à sa hauteur : suspendus, ou en portiques." },
];
/** Ce que chaque structure laisse régler (la fenêtre et l'assistant s'en servent). */
export const STRUCT_OPTS: Record<StructureType, { depth?: boolean; count?: string; bays?: boolean; bayDir?: boolean; mode?: boolean; over?: boolean; heights?: boolean }> = {
  portique: { over: true }, gril: { depth: true }, suspendu: { count: "Moteurs" }, totems: { count: "Nombre de totems" },
  travees: { depth: true, bays: true, bayDir: true, mode: true }, u: { depth: true, mode: true }, cadre: { depth: true }, croix: { depth: true, mode: true }, serie: { depth: true, count: "Nombre de ponts", mode: true, heights: true },
};
export const SECTIONS = [290, 400, 520];
export const DEFAULT_SPEC: StructureSpec = { type: "portique", x: 0, y: 3000, rotDeg: 0, lengthMm: 8000, depthMm: 6000, heightMm: 5000, sectionMm: 290, kgPerM: 8, count: 4 };
export type NewSupport = Omit<Support, "id">;
export interface StructurePlan { supports: NewSupport[]; totems: { pos: Vec2; hMm: number; sectionMm: number }[]; towers: Vec2[]; notes: string[]; /** des ponts indépendants (série) : pas une seule structure boulonnée */ loose?: boolean }

const rot = (p: Vec2, c: Vec2, deg: number): Vec2 => { const a = (deg * Math.PI) / 180, dx = p.x - c.x, dy = p.y - c.y; return { x: Math.round(c.x + dx * Math.cos(a) - dy * Math.sin(a)), y: Math.round(c.y + dx * Math.sin(a) + dy * Math.cos(a)) }; };
const legs = (L: number): RigPoint[] => [0, L].map((alongMm, i) => ({ id: "leg" + i + Math.random().toString(36).slice(2, 8), alongMm, capacityKg: null, kind: "fixed" as const, leg: true }));

/** Ce que la structure va créer. Pur calcul : rien n'est posé ici. */
export function planStructure(s: StructureSpec): StructurePlan {
  const c = { x: s.x, y: s.y }, L = Math.max(1000, s.lengthMm), D = Math.max(1000, s.depthMm), H = Math.max(500, s.heightMm), name = (s.name || "").trim(), out: StructurePlan = { supports: [], totems: [], towers: [], notes: [] };
  const truss = (label: string, a: Vec2, b: Vec2, points: RigPoint[], zMm = H): NewSupport => { const A = rot(a, c, s.rotDeg), B = rot(b, c, s.rotDeg), flip = !(A.x < B.x || (A.x === B.x && A.y <= B.y)), [p, q] = flip ? [B, A] : [A, B];
    if (flip) { const Lt = Math.hypot(b.x - a.x, b.y - a.y); for (const pt of points) pt.alongMm = Math.round(Lt - pt.alongMm); points.reverse(); }          // les points sont donnés de a vers b : ils suivent quand le pont est retourné
    return { kind: "truss", name: label, a: p, b: q, zMm, houseNo: null, allowableKg: null, kgPerM: Math.max(0, s.kgPerM), points, sectionMm: s.sectionMm, ...(seriesOf(s.series) ? seriesFields(s.series, Math.hypot(q.x - p.x, q.y - p.y)) : {}) }; };
  if (s.type === "portique") {
    const ov = Math.max(0, Math.min(L / 2 - 500, Math.round(s.overMm || 0))), lg = legs(L); lg[0].alongMm = ov; lg[1].alongMm = L - ov;
    out.supports.push(truss(name || "Portique", { x: c.x - L / 2, y: c.y }, { x: c.x + L / 2, y: c.y }, lg));
    out.towers.push(rot({ x: c.x - L / 2 + ov, y: c.y }, c, s.rotDeg), rot({ x: c.x + L / 2 - ov, y: c.y }, c, s.rotDeg));
    out.notes.push("Le pont repose sur ses deux tours : leur capacité et la charge admissible du pont sont à saisir d'après le fabricant.");
    if (ov) out.notes.push(`Porte-à-faux de ${String(ov / 1000).replace(".", ",")} m à chaque bout : une charge au-delà d'une tour soulage l'autre. « Rigging et charges » le calcule ; la tenue du pont en porte-à-faux reste à valider d'après le fabricant.`);
  } else if (s.type === "gril") {
    const n = name || "Gril", x0 = c.x - L / 2, x1 = c.x + L / 2, y0 = c.y - D / 2, y1 = c.y + D / 2;
    out.supports.push(truss(n + " · face", { x: x0, y: y0 }, { x: x1, y: y0 }, legs(L)), truss(n + " · lointain", { x: x0, y: y1 }, { x: x1, y: y1 }, legs(L)), truss(n + " · jardin", { x: x0, y: y0 }, { x: x0, y: y1 }, legs(D)), truss(n + " · cour", { x: x1, y: y0 }, { x: x1, y: y1 }, legs(D)));
    for (const p of [{ x: x0, y: y0 }, { x: x1, y: y0 }, { x: x0, y: y1 }, { x: x1, y: y1 }]) out.towers.push(rot(p, c, s.rotDeg));
    out.notes.push("Chaque tour d'angle porte deux ponts : sa charge réelle est la somme des deux réactions affichées à cet angle dans « Rigging et charges ».", "Le calcul traite chaque pont séparément ; il ne vérifie ni les tours, ni les angles, ni la tenue au vent ou au renversement.");
  } else if (s.type === "suspendu") {
    const sup = truss(name || "Pont suspendu", { x: c.x - L / 2, y: c.y }, { x: c.x + L / 2, y: c.y }, evenPoints(L, Math.max(2, Math.min(12, Math.round(s.count))), "hoist")); out.supports.push(sup);
    out.notes.push("Les moteurs sont répartis régulièrement : règle leur position et leur capacité dans l'inspecteur du pont.");
  } else if (s.type === "travees" || s.type === "u" || s.type === "cadre" || s.type === "croix") {
    const hung = s.type === "cadre" || s.mode === "moteurs", x0 = c.x - L / 2, x1 = c.x + L / 2, y0 = c.y - D / 2, y1 = c.y + D / 2, pts = (len: number) => (hung ? evenPoints(len, 2, "hoist") : legs(len)), tw = (p: Vec2) => { if (!hung) out.towers.push(rot(p, c, s.rotDeg)); };
    if (s.type === "croix") {
      const n = name || "Croix";
      out.supports.push(truss(n + " · jardin", { x: x0, y: c.y }, { x: c.x, y: c.y }, pts(L / 2)), truss(n + " · cour", { x: c.x, y: c.y }, { x: x1, y: c.y }, pts(L / 2)), truss(n + " · face", { x: c.x, y: y0 }, { x: c.x, y: c.y }, pts(D / 2)), truss(n + " · lointain", { x: c.x, y: c.y }, { x: c.x, y: y1 }, pts(D / 2)));
      for (const p of [{ x: x0, y: c.y }, { x: x1, y: c.y }, { x: c.x, y: y0 }, { x: c.x, y: y1 }, { x: c.x, y: c.y }]) tw(p);
      out.notes.push(hung ? "Deux moteurs par bras, pour que chaque bras se calcule seul : déplace-les ou retire-en dans l'inspecteur selon ton accroche réelle." : "Cinq tours : une au bout de chaque bras et une au centre, qui porte les quatre bras.");
    } else {
      const n = name || (s.type === "u" ? "Pont en U" : s.type === "cadre" ? "Carré" : "Gril");
      if (s.type !== "u") out.supports.push(truss(n + " · face", { x: x0, y: y0 }, { x: x1, y: y0 }, pts(L)));
      out.supports.push(truss(n + " · lointain", { x: x0, y: y1 }, { x: x1, y: y1 }, pts(L)), truss(n + " · jardin", { x: x0, y: y0 }, { x: x0, y: y1 }, pts(D)), truss(n + " · cour", { x: x1, y: y0 }, { x: x1, y: y1 }, pts(D)));
      for (const p of [{ x: x0, y: y0 }, { x: x1, y: y0 }, { x: x0, y: y1 }, { x: x1, y: y1 }]) tw(p);
      if (s.type === "travees") {
        const nb = Math.max(2, Math.min(8, Math.round(s.bays || 2)));
        const jc = s.bayDir === "jc";          // 4.87 : les ponts intermédiaires vont de jardin à cour (numérotés de la face au lointain) au lieu de la face au lointain (numérotés de jardin à cour)
        for (let i = 1; i < nb; i++) {
          if (jc) { const y = Math.round(y0 + (D * i) / nb); out.supports.push(truss(n + " · travée " + i, { x: x0, y }, { x: x1, y }, hung ? evenPoints(L, 2, "hoist") : [])); }
          else { const x = Math.round(x0 + (L * i) / nb); out.supports.push(truss(n + " · travée " + i, { x, y: y0 }, { x, y: y1 }, hung ? evenPoints(D, 2, "hoist") : [])); } }
        out.notes.push(hung ? "Chaque pont a ses deux moteurs, répartis régulièrement : règle leur position et leur capacité dans l'inspecteur." : `Les ponts intermédiaires s'appuient sur les ponts ${jc ? "de jardin et de cour" : "de face et du lointain"} par des tés : ils n'ont pas d'appui à eux, et le calcul ne reporte pas leur charge sur ces deux ponts. À vérifier à la main, ou ajoute-leur des pieds ou des moteurs.`);
      } else if (hung) out.notes.push("Deux moteurs par pont, répartis régulièrement : règle leur position et leur capacité dans l'inspecteur.");
      if (s.type === "u" && !hung) out.notes.push("Quatre tours : deux aux angles du fond, deux au bout des retours.");
    }
    out.notes.push("Le calcul traite chaque pont séparément ; il ne vérifie ni les angles, ni les tours, ni la tenue au vent ou au renversement.");
  } else if (s.type === "serie") {
    const nb = Math.max(2, Math.min(8, Math.round(s.count || 3))), hung = s.mode !== "tours", n = name || (hung ? "Pont" : "Portique"); out.loose = true;
    for (let i = 0; i < nb; i++) { const y = Math.round(c.y - D / 2 + (D * i) / (nb - 1)), z = Math.max(500, Math.round((s.heights && s.heights[i]) || H));
      out.supports.push(truss(n + " " + (i + 1), { x: c.x - L / 2, y }, { x: c.x + L / 2, y }, hung ? evenPoints(L, Math.max(2, Math.round(L / 3500)), "hoist") : legs(L), z));
      if (!hung) out.towers.push(rot({ x: c.x - L / 2, y }, c, s.rotDeg), rot({ x: c.x + L / 2, y }, c, s.rotDeg)); }
    out.notes.push("Le pont 1 est le plus près de la face, le dernier le plus au lointain. Chaque pont est indépendant : il se règle et se déplace seul.", hung ? "Les moteurs sont répartis régulièrement : règle leur position et leur capacité dans l'inspecteur de chaque pont." : "Chaque pont repose sur ses deux tours : capacités et charges admissibles à saisir d'après le fabricant.");
  } else {
    const n = Math.max(1, Math.min(24, Math.round(s.count)));
    const tsec = seriesOf(s.series)?.sectionMm ?? s.sectionMm; void tsec;
    for (let i = 0; i < n; i++) out.totems.push({ pos: rot({ x: n === 1 ? c.x : c.x - L / 2 + (L * i) / (n - 1), y: c.y }, c, s.rotDeg), hMm: H, sectionMm: s.sectionMm });
    out.notes.push("Un totem est un élément de décor : il n'entre pas dans le calcul des charges. Vérifie sa stabilité (embase, lest) d'après le fabricant.");
  }
  return out;
}
/** Longueur totale de pont et poids propre, pour l'aperçu. */
export function structureTotals(p: StructurePlan): { trussM: number; ownKg: number } {
  let m = 0, kg = 0; for (const s of p.supports) { const L = Math.hypot(s.b.x - s.a.x, s.b.y - s.a.y) / 1000; m += L; kg += L * s.kgPerM; } return { trussM: m, ownKg: kg };
}
