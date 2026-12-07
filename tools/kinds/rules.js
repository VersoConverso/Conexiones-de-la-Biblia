'use strict';
/* Clases: 0 temática, 1 eco verbal, 2 paralelo, 3 cita (NT con fórmula de cita ↔ AT). F: filas de feats.tsv. */
const P = {
  Q_LCS: 8, Q_NSH: 2, Q_REL: 0.8, Q_COV: 0.35, Q_LCS_HI: 12,
  PAR_LCS: 18, PAR_COV: 0.45, PAR_NSH: 4, PAR_LONG: 30, PAR_LONG_COV: 0.3, PAR_RUN: 15,
  ECO_BAG: 12, ECO_NSH: 3, ECO_BAG2: 14, ECO_M3: 8.5, ECO_RUN: 6,
};
function classifyAll(F) {
  const best = new Map();
  for (const f of F) if (f.qv >= 0 && !(best.get(f.qv) >= f.ql)) best.set(f.qv, f.ql);
  return F.map((f) => {
    if (f.same !== 0) return 0;
    if (f.qv >= 0 && f.ql >= P.Q_REL * best.get(f.qv) &&
        ((f.qn >= 2 && f.ql >= 8 && (f.qc >= 0.3 || f.ql >= 12)) || (f.qn >= 2 && f.ql >= 4.5 && f.qc >= 0.35))) return 3;
    /* casi las mismas palabras: entre AT y NT es una cita aunque no lleve fórmula; en el mismo testamento, un paralelo */
    if ((f.lcs >= P.PAR_LCS && f.cov >= P.PAR_COV && f.nsh >= P.PAR_NSH) || (f.lcs >= P.PAR_LONG && f.cov >= P.PAR_LONG_COV && f.nsh >= 5) || (f.rs >= P.PAR_RUN && f.rn >= 5 && f.nsh >= 3 && f.cov >= 0.4)) return f.test === 'ON' ? 3 : 2;
    if (f.m3c >= P.ECO_M3 || f.rs >= P.ECO_RUN || (f.nsh >= P.ECO_NSH && f.bag >= P.ECO_BAG) || (f.nsh >= 2 && f.bag >= P.ECO_BAG2)) return 1;
    return 0;
  });
}
module.exports = { P, classifyAll };
