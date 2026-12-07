'use strict';
/* Calcula rasgos de coincidencia textual (RV1909) para cada conexión y los guarda en feats.tsv */
const fs = require('fs');
const D = require('../refs_io.js');
const T = require('./tok.js');
const { n, rf, rt, rv, rr, nq, qf, qt, qv, qr, lines, TOTAL, BOOKS, bookFirst, chapStart } = D;
const NCH = 1189;
const verseBook = new Uint8Array(TOTAL);
{ let b = 0; for (let c = 0; c < NCH; c++) { while (b + 1 < BOOKS.length && bookFirst[b + 1] <= c) b++; for (let v = chapStart[c]; v < chapStart[c + 1]; v++) verseBook[v] = b; } }
const rowStart = new Int32Array(TOTAL);
for (let v = 0; v < TOTAL; v++) { let s = v; while (s > 0 && !lines[s] && v - s < 14) s--; rowStart[v] = s; }
const dict = new Map(), id = (w) => { let k = dict.get(w); if (k === undefined) { k = dict.size; dict.set(w, k); } return k; };
const toks = new Array(TOTAL).fill(null), normTxt = new Array(TOTAL).fill('');
for (let i = 0; i < TOTAL; i++) if (lines[i]) { const ws = T.words(lines[i]); normTxt[i] = ' ' + ws.join(' ') + ' '; toks[i] = Int32Array.from(ws.map((w) => id(T.stem(w)))); }
let R = 0; const df = new Map();
for (let i = 0; i < TOTAL; i++) if (toks[i]) { R++; for (const k of new Set(toks[i])) df.set(k, (df.get(k) || 0) + 1); }
const idf = new Float64Array(dict.size); for (const [k, d] of df) idf[k] = Math.log(R / d);
const g2 = (A, i) => A[i] * 16384 + A[i + 1], g3 = (A, i) => (A[i] * 16384 + A[i + 1]) * 16384 + A[i + 2];
const df2 = new Map(), df3 = new Map();
for (let i = 0; i < TOTAL; i++) if (toks[i]) { const A = toks[i], s2 = new Set(), s3 = new Set();
  for (let j = 0; j + 1 < A.length; j++) s2.add(g2(A, j)); for (let j = 0; j + 2 < A.length; j++) s3.add(g3(A, j));
  for (const g of s2) df2.set(g, (df2.get(g) || 0) + 1); for (const g of s3) df3.set(g, (df3.get(g) || 0) + 1); }
const BASE = +(process.env.BASE || 1.0), CONTENT = 3.0;
const w = idf.map((x) => Math.max(0, x - BASE));
/* fórmulas de cita (texto normalizado) en el versículo del NT o en el anterior */
const FORM_END = [' dijo dios', ' dice dios', ' dice el senor'];   /* pueden cerrar una cita: solo cuentan dentro del mismo versículo */
const FORM = [' esta escrito ', ' estaba escrito', ' escrito esta ', ' fue escrito ', ' como esta escrito', ' segun esta escrito', ' lo que esta escrito', ' lo escrito ', ' escritura', ' profetizo ',
  ' se cumpliese ', ' se cumplio ', ' se cumple ', ' fue dicho ', ' lo dicho ', ' el dicho que ', ' dicho por ', ' la profecia ', ' por el profeta', ' por los profetas', ' en los profetas', ' en el profeta',
  ' el profeta isaias', ' isaias dice', ' dice isaias', ' isaias clama', ' david dice', ' dice david', ' david mismo dice', ' moises dijo', ' moises dice', ' dice moises', ' libro de los salmos', ' en el salmo',
  ' habeis leido', ' leisteis', ' dice el espiritu santo', ' el espiritu santo dice', ' en cierto lugar', ' como dice', ' porque dice', ' otra vez dice', ' dice tambien', ' dice en oseas', ' porque el dijo '];
/* fórmula en el lado del NT: cualquier versículo del rango (hasta 6) o el anterior a su inicio */
const hasForm = (v, x) => { let t = v > 0 ? normTxt[rowStart[v - 1]] : ''; for (let i = v; i <= Math.min(TOTAL - 1, v + Math.min(x, 6)); i++) t += normTxt[rowStart[i]]; return FORM.some((f) => t.includes(f)) ? 1 : 0; };
/* rasgos entre A (fila) y B (secuencia de palabras de 1 a 3 filas) */
const lcsW = (A, B) => { const m = B.length; let p = new Float64Array(m + 1), c = new Float64Array(m + 1);
  for (let i = 0; i < A.length; i++) { const a = A[i], wa = w[a]; c[0] = 0; for (let j = 1; j <= m; j++) { const x = p[j] > c[j - 1] ? p[j] : c[j - 1]; c[j] = a === B[j - 1] ? Math.max(x, p[j - 1] + wa) : x; } const t = p; p = c; c = t; }
  return p[m]; };
const runW = (A, B) => { const m = B.length; let ps = new Float64Array(m + 1), cs = new Float64Array(m + 1), pl = new Int32Array(m + 1), cl = new Int32Array(m + 1); let bs = 0, bn = 0;
  for (let i = 0; i < A.length; i++) { for (let j = 1; j <= m; j++) { if (A[i] === B[j - 1]) { cl[j] = pl[j - 1] + 1; cs[j] = ps[j - 1] + w[A[i]]; if (cl[j] >= 3 && cs[j] > bs) { bs = cs[j]; bn = cl[j]; } } else { cl[j] = 0; cs[j] = 0; } } let t = ps; ps = cs; cs = t; t = pl; pl = cl; cl = t; }
  return [bn, bs]; };
function feats(fv, tv, x) {
  const sa = rowStart[fv], A = toks[sa];
  const rows = []; let last = -1;
  for (let v = tv; v <= Math.min(TOTAL - 1, tv + x); v++) { const s = rowStart[v]; if (s !== last && toks[s]) { rows.push(s); last = s; } }
  if (!A || !rows.length) return null;
  if (rows.includes(sa)) return 'same';
  const setA = new Set(A);
  let best = { lcs: 0, bag: 0, nsh: 0, mx: 0, rn: 0, rs: 0, cov: 0, wa: 0, wb: 0, m2: 0, m3: 0, m3c: 0 };
  let wa = 0; for (const k of A) wa += w[k];
  const a2 = new Set(), a3 = new Set(); for (let j = 0; j + 1 < A.length; j++) a2.add(g2(A, j)); for (let j = 0; j + 2 < A.length; j++) a3.add(g3(A, j));
  const K = Math.min(3, rows.length);
  for (let i = 0; i + K <= rows.length || (i === 0 && rows.length < K); i++) {
    const win = rows.slice(i, i + K); let B = []; for (const s of win) B = B.concat(Array.from(toks[s]));
    const l = lcsW(A, B); const [rn, rs] = runW(A, B);
    let bag = 0, nsh = 0, mx = 0; for (const k of new Set(B)) if (setA.has(k)) { bag += w[k]; if (idf[k] >= CONTENT) nsh++; if (idf[k] > mx) mx = idf[k]; }
    let wb = 0; for (const k of B) wb += w[k];
    const cov = l / Math.max(1e-9, Math.min(wa, wb));
    for (let j = 0; j + 1 < B.length; j++) { const g = g2(B, j); if (a2.has(g)) { const x = Math.log(R / df2.get(g)); if (x > best.m2) best.m2 = x; } }
    for (let j = 0; j + 2 < B.length; j++) { const g = g3(B, j); if (a3.has(g)) { const x = Math.log(R / df3.get(g)); if (x > best.m3) best.m3 = x; if (x > best.m3c && (idf[B[j]] >= CONTENT) + (idf[B[j + 1]] >= CONTENT) + (idf[B[j + 2]] >= CONTENT) >= 2) best.m3c = x; } }
    if (l > best.lcs) { best.lcs = l; best.cov = cov; best.wa = wa; best.wb = wb; } if (bag > best.bag) { best.bag = bag; best.nsh = nsh; } if (mx > best.mx) best.mx = mx; if (rs > best.rs) { best.rs = rs; best.rn = rn; }
    if (rows.length <= K) break;
  }
  return best;
}
/* Texto citado en cada versículo del NT:
   - si el versículo anterior trae una fórmula y termina en «:», todo el versículo;
   - si no, lo que sigue al primer «:» que tenga antes una fórmula («como está escrito: …»);
   - si solo hay «dice el Señor», «dijo Dios» o «dice Dios» (pueden ir en medio o al final de la cita), todo el versículo. */
const nz = (t) => ' ' + T.words(t).join(' ') + ' ';
const qStart = new Int32Array(TOTAL).fill(-1);
for (let v = 0; v < TOTAL; v++) {
  if (verseBook[v] < 39) continue;
  const s0 = rowStart[v]; if (!toks[s0]) continue;
  const raw = lines[s0];
  if (v > 0 && rowStart[v - 1] !== s0) { const pr = lines[rowStart[v - 1]] || ''; if (/:\s*$/.test(pr) && FORM.some((f) => nz(pr).includes(f))) { qStart[v] = 0; continue; } }
  let k = -1;
  for (let ci = raw.indexOf(':'); ci >= 0; ci = raw.indexOf(':', ci + 1)) { const before = nz(raw.slice(0, ci)); if (FORM.some((f) => before.includes(f))) { k = T.words(raw.slice(0, ci)).length; break; } }
  if (k >= 0 && k < toks[s0].length) qStart[v] = k;
  else if (FORM_END.some((f) => normTxt[s0].includes(f))) qStart[v] = 0;
}
const formV = []; for (let v = 0; v < TOTAL; v++) if (qStart[v] >= 0) formV.push(v);
fs.writeFileSync('formv.json', JSON.stringify(formV));
/* coincidencia entre el texto citado (después de la fórmula) y el lado del AT */
function quoteFeat(ntS, ntE, otV, otX) {
  const rowsB = []; let last = -1;
  for (let v = otV; v <= Math.min(TOTAL - 1, otV + otX); v++) { const s = rowStart[v]; if (s !== last && toks[s]) { rowsB.push(s); last = s; } }
  let best = null;
  for (let v = ntS; v <= ntE; v++) { if (qStart[v] < 0) continue; const A = toks[rowStart[v]].slice(qStart[v]); if (A.length < 2) continue;
    let wa = 0; for (const k of A) wa += w[k]; const setA = new Set(A);
    const K = Math.min(3, rowsB.length);
    for (let i = 0; i + K <= rowsB.length; i++) { let B = []; for (const s of rowsB.slice(i, i + K)) B = B.concat(Array.from(toks[s]));
      let wb = 0; for (const k of B) wb += w[k];
      const l = lcsW(A, B); let nsh = 0; for (const k of new Set(B)) if (setA.has(k) && idf[k] >= CONTENT) nsh++;
      const cov = l / Math.max(1e-9, Math.min(wa, wb));
      if (!best || l > best.l) best = { v, l, nsh, cov };
      if (rowsB.length <= K) break; } }
  return best;
}
const out = ['set\ti\tf\tt\tr\tvotes\ttest\tsame\tlcs\tbag\tnsh\tmx\trn\trs\tform\tcov\twa\twb\tm2\tm3\tqv\tql\tqn\tqc\tm3c'];
const t0 = Date.now();
for (const [set, N, F, Tt, V, Rr] of [[0, n, rf, rt, rv, rr], [1, nq, qf, qt, qv, qr]]) {
  for (let i = 0; i < N; i++) {
    const fv = F[i], tv = Tt[i], ntA = verseBook[fv] >= 39, ntB = verseBook[tv] >= 39, test = ntA && ntB ? 'NN' : !ntA && !ntB ? 'OO' : 'ON';
    const r = feats(fv, tv, Rr[i]);
    const form = test === 'ON' ? (ntA ? hasForm(fv, 0) : hasForm(tv, Rr[i])) : 0;
    if (r === null) { out.push([set, i, fv, tv, Rr[i], V[i], test, 'x', 0, 0, 0, 0, 0, 0, form, 0, 0, 0, 0, 0, -1, 0, 0, 0, 0].join('\t')); continue; }
    if (r === 'same') { out.push([set, i, fv, tv, Rr[i], V[i], test, 1, 0, 0, 0, 0, 0, 0, form, 0, 0, 0, 0, 0, -1, 0, 0, 0, 0].join('\t')); continue; }
    out.push([set, i, fv, tv, Rr[i], V[i], test, 0, r.lcs.toFixed(2), r.bag.toFixed(2), r.nsh, r.mx.toFixed(2), r.rn, r.rs.toFixed(2), form, r.cov.toFixed(3), r.wa.toFixed(2), r.wb.toFixed(2), r.m2.toFixed(2), r.m3.toFixed(2), ...(() => { if (test !== 'ON') return [-1, 0, 0, 0];
      const q = ntA ? (Rr[i] <= 4 ? quoteFeat(fv, fv, tv, Rr[i]) : null) : (Rr[i] <= 3 ? quoteFeat(tv, tv + Rr[i], fv, 0) : null);
      return q ? [q.v, q.l.toFixed(2), q.nsh, q.cov.toFixed(3)] : [-1, 0, 0, 0]; })(), r.m3c.toFixed(2)].join('\t'));
  }
}
fs.writeFileSync(process.env.OUT || 'feats.tsv', out.join('\n') + '\n');
console.log('filas con texto', R, 'raíces', dict.size, 'ms', Date.now() - t0, 'BASE', BASE);
/* raíces frecuentes (idf < CONTENT): la página las ignora al resaltar */
const common = [...dict.entries()].filter(([s, k]) => idf[k] < CONTENT).map(([s]) => s).sort();
fs.writeFileSync('common.json', JSON.stringify({ R, CONTENT, BASE, common }));
console.log('raíces frecuentes', common.length);
