'use strict';
/* Construye data/refs-tipo.bin (+ .b64.txt): para cada conexión con coincidencia textual notable, su clase y la frase compartida.
   Uso: node build_tipo.js <carpeta build>   (lee data/refs.bin, data/refs-cap.bin, data/rv1909.txt) */
const fs = require('fs');
const O = require('./overlap.js');
const W = (process.argv[2] || '../build').replace(/\/?$/, '/');
const NCH = 1189;

const bin = fs.readFileSync(W + 'data/refs.bin'), dv = new DataView(bin.buffer, bin.byteOffset, bin.byteLength);
if (dv.getUint32(0, true) !== 0x46455258) throw new Error('refs.bin');
const n1 = dv.getUint32(8, true), cv = new Uint8Array(bin.buffer, bin.byteOffset + 12, NCH);
let off = 12 + NCH; off += (4 - off % 4) % 4;
const u16 = (o, k) => { const a = new Uint16Array(k); for (let i = 0; i < k; i++) a[i] = dv.getUint16(o + 2 * i, true); return a; };
const rf = u16(off, n1); off += 2 * n1; const rt = u16(off, n1); off += 2 * n1; const rv = u16(off, n1); off += 2 * n1;
const rr = new Uint8Array(bin.buffer, bin.byteOffset + off, n1);

const cb = fs.readFileSync(W + 'data/refs-cap.bin'), cd = new DataView(cb.buffer, cb.byteOffset, cb.byteLength);
if (cd.getUint32(0, true) !== 0x43535258) throw new Error('refs-cap.bin');
const n2 = cd.getUint32(8, true); if (cb.length !== 12 + 7 * n2) throw new Error('tamaño refs-cap');
const cu16 = (o, k) => { const a = new Uint16Array(k); for (let i = 0; i < k; i++) a[i] = cd.getUint16(o + 2 * i, true); return a; };
const qf = cu16(12, n2), qt = cu16(12 + 2 * n2, n2), qv = cu16(12 + 4 * n2, n2), qr = new Uint8Array(cb.buffer, cb.byteOffset + 12 + 6 * n2, n2);

const lines = fs.readFileSync(W + 'data/rv1909.txt', 'utf8').split('\n');
let TOTAL = 0; for (let c = 0; c < NCH; c++) TOTAL += cv[c];
if (lines.length !== TOTAL) throw new Error('texto: ' + lines.length + ' filas, se esperaban ' + TOTAL);
/* fila de la RV1909 que contiene a cada versículo (igual que rowAt en la página: hasta 14 versículos hacia atrás) */
const rowStart = new Int32Array(TOTAL);
for (let v = 0; v < TOTAL; v++) { let s = v; while (s > 0 && !lines[s] && v - s < 14) s--; rowStart[v] = s; }
const dict = new Map(), ids = (w) => { let k = dict.get(w); if (k === undefined) { k = dict.size; dict.set(w, k); } return k; };
const toks = new Array(TOTAL).fill(null);
for (let i = 0; i < TOTAL; i++) if (lines[i]) toks[i] = O.words(lines[i]).map(ids);
let R = 0; const df = new Map();
for (let i = 0; i < TOTAL; i++) if (toks[i]) { R++; for (const k of new Set(toks[i])) df.set(k, (df.get(k) || 0) + 1); }
const idf = new Float64Array(dict.size); for (const [k, d] of df) idf[k] = Math.log(R / d);
const MAXROWS = 60;
const rowsOf = (v, x) => { const out = []; let last = -1; for (let i = v; i <= Math.min(TOTAL - 1, v + x); i++) { const s = rowStart[i]; if (s !== last && toks[s]) { out.push(s); last = s; if (out.length >= MAXROWS) break; } } return out; };
const seq = (rows) => { const w = []; for (const s of rows) for (const k of toks[s]) w.push(k); return w; };

function pass(f, t, r, n, label) {
  const out = []; const cnt = [0, 0, 0]; let sameRow = 0, longRange = 0, maxN = 0, maxA = 0;
  for (let i = 0; i < n; i++) {
    if (r[i] >= MAXROWS) longRange++;
    const A = rowsOf(f[i], 0), B = rowsOf(t[i], r[i]);
    if (!A.length || !B.length) { cnt[0]++; continue; }
    if (A.some((s) => B.includes(s))) { sameRow++; cnt[0]++; continue; }
    const res = O.run(seq(A), seq(B), idf), k = O.klass(res);
    cnt[k]++;
    if (k) {
      if (res.a > 255) throw new Error('inicio de frase fuera de rango en ' + label + ' #' + i);
      const nn = Math.min(res.n, 63); maxN = Math.max(maxN, res.n); maxA = Math.max(maxA, res.a);
      out.push([i, k | (nn << 2) | (res.a << 8)]);
    }
  }
  return { out, cnt, sameRow, longRange, maxN, maxA };
}
const t0 = Date.now();
const P1 = pass(rf, rt, rr, n1, 'refs'), P2 = pass(qf, qt, qr, n2, 'cap');
console.log('ms', Date.now() - t0);
console.log('entre capítulos  tema/frase/paralelo:', P1.cnt.join(' / '), '| misma fila:', P1.sameRow, '| rango >=' + MAXROWS + ':', P1.longRange, '| n máx:', P1.maxN);
console.log('mismo capítulo   tema/frase/paralelo:', P2.cnt.join(' / '), '| misma fila:', P2.sameRow, '| rango >=' + MAXROWS + ':', P2.longRange, '| n máx:', P2.maxN);

/* formato: "XTIP", u16 versión, u16 reservado, u32 e1, u32 e2, luego e1 × u32 (posición), e1 × u16 (clase|palabras<<2|inicio<<8), e2 × u32, e2 × u16 */
const e1 = P1.out.length, e2 = P2.out.length, buf = Buffer.alloc(16 + 6 * e1 + 6 * e2), bd = new DataView(buf.buffer, buf.byteOffset, buf.length);
bd.setUint32(0, 0x50495458, true); bd.setUint16(4, 1, true); bd.setUint16(6, 0, true); bd.setUint32(8, e1, true); bd.setUint32(12, e2, true);
let o = 16;
for (const P of [P1, P2]) { for (const [i] of P.out) { bd.setUint32(o, i, true); o += 4; } for (const [, v] of P.out) { bd.setUint16(o, v, true); o += 2; } }
if (o !== buf.length) throw new Error('longitud');
fs.writeFileSync(W + 'data/refs-tipo.bin', buf);
fs.writeFileSync(W + 'data/refs-tipo.b64.txt', buf.toString('base64'));
const by = (f, v, minV) => { const c = [0, 0, 0]; const m = new Map(f.out); return m; };
/* estadísticas para la página */
const stats = { totalRows: R, cross: { n: n1, tema: P1.cnt[0], frase: P1.cnt[1], paralelo: P1.cnt[2] }, same: { n: n2, tema: P2.cnt[0], frase: P2.cnt[1], paralelo: P2.cnt[2] }, bytes: buf.length, b64: Math.ceil(buf.length / 3) * 4 };
const hi = { cross: [0, 0, 0], same: [0, 0, 0] };
{ const m1 = new Map(P1.out), m2 = new Map(P2.out); let tot1 = 0, tot2 = 0;
  for (let i = 0; i < n1; i++) if (rv[i] >= 3) { tot1++; const k = m1.get(i); hi.cross[k ? k & 3 : 0]++; }
  for (let i = 0; i < n2; i++) if (qv[i] >= 3) { tot2++; const k = m2.get(i); hi.same[k ? k & 3 : 0]++; }
  stats.votes3 = { cross: { n: tot1, tema: hi.cross[0], frase: hi.cross[1], paralelo: hi.cross[2] }, same: { n: tot2, tema: hi.same[0], frase: hi.same[1], paralelo: hi.same[2] } }; }
stats.thresholds = { paralelo: O.PAR, frase: O.FRA, maxRows: MAXROWS };
fs.writeFileSync(W + '../scripts/tipo_stats.json', JSON.stringify(stats, null, 1));
console.log(JSON.stringify(stats));
