'use strict';
/* Escribe data/refs-clase.bin y .b64.txt: clase de cada conexión (0 temática, 1 eco verbal, 2 paralelo, 3 cita), 2 bits por conexión.
   Formato: "XCLS", u16 versión 1, u16 0, u32 n1 (entre capítulos), u32 n2 (mismo capítulo), luego ceil((n1+n2)/4) bytes; la conexión j usa los bits 2*(j%4) del byte j>>2. */
const fs = require('fs');
const L = require('./load.js'); const { classifyAll, P } = require('./rules.js'); const K = require('./known.js');
const W = '../build/data/';
const F = L.load(); const C = classifyAll(F);
const n1 = L.D.n, n2 = L.D.nq;
if (F.length !== n1 + n2) throw new Error('filas ' + F.length);
F.forEach((f, j) => { if (f.set !== (j < n1 ? 0 : 1) || f.i !== (j < n1 ? j : j - n1)) throw new Error('orden ' + j); });
const nb = Math.ceil((n1 + n2) / 4), buf = Buffer.alloc(16 + nb), dv = new DataView(buf.buffer, buf.byteOffset, buf.length);
dv.setUint32(0, 0x534c4358, true); dv.setUint16(4, 1, true); dv.setUint16(6, 0, true); dv.setUint32(8, n1, true); dv.setUint32(12, n2, true);
C.forEach((k, j) => { buf[16 + (j >> 2)] |= k << (2 * (j & 3)); });
fs.writeFileSync(W + 'refs-clase.bin', buf);
fs.writeFileSync(W + 'refs-clase.b64.txt', buf.toString('base64'));
const cnt = (pred) => { const c = [0, 0, 0, 0]; F.forEach((f, j) => { if (pred(f)) c[C[j]]++; }); return c; };
const known = {};
{ const { rf, rt, rr, vid, bi } = L.D; const pv = (t) => { const m = /^(.+) (\d+):(\d+)$/.exec(t); return vid(bi(m[1]), +m[2], +m[3]); };
  for (const [name, list] of [['citas', K.CITAS], ['paralelos', K.PARAL]]) { const c = [0, 0, 0, 0]; let tot = 0;
    for (const [x, y] of list) { const a = pv(x), b = pv(y); let best = -1; for (let i = 0; i < n1; i++) if ((rf[i] === a && b >= rt[i] && b <= rt[i] + rr[i]) || (rf[i] === b && a >= rt[i] && a <= rt[i] + rr[i])) best = Math.max(best, C[i]); if (best >= 0) { tot++; c[best]++; } }
    known[name] = { n: tot, porClase: c }; } }
const stats = { cross: cnt((f) => f.set === 0), same: cnt((f) => f.set === 1), cross3: cnt((f) => f.set === 0 && f.votes >= 3), same3: cnt((f) => f.set === 1 && f.votes >= 3),
  formulas: require(__dirname + '/formv.json').length, rows: require(__dirname + '/common.json').R, common: require(__dirname + '/common.json').common, P, known, bytes: buf.length, b64: Math.ceil(buf.length / 3) * 4 };
fs.writeFileSync('clase_stats.json', JSON.stringify(stats, null, 1));
console.log(JSON.stringify({ ...stats, common: stats.common.length }));
