'use strict';
/* Lectura de los datos locales (refs.bin, refs-cap.bin, rv1909.txt) para scripts de verificación. */
const fs = require('fs');
const W = '../build/';
const src = fs.readFileSync(W + 'index.html', 'utf8');
const BOOKS = eval('(' + /const BOOKS = (\[[\s\S]*?\n\]);/.exec(src)[1] + ')');
const bin = fs.readFileSync(W + 'data/refs.bin'), dv = new DataView(bin.buffer, bin.byteOffset, bin.byteLength);
const NCH = 1189, n = dv.getUint32(8, true), cv = new Uint8Array(bin.buffer, bin.byteOffset + 12, NCH);
let off = 12 + NCH; off += (4 - off % 4) % 4;
const u16 = (o, k) => { const a = new Uint16Array(k); for (let i = 0; i < k; i++) a[i] = dv.getUint16(o + 2 * i, true); return a; };
const rf = u16(off, n); off += 2 * n; const rt = u16(off, n); off += 2 * n; const rv = u16(off, n); off += 2 * n;
const rr = new Uint8Array(bin.buffer, bin.byteOffset + off, n);
const cb = fs.readFileSync(W + 'data/refs-cap.bin'), cd = new DataView(cb.buffer, cb.byteOffset, cb.byteLength), nq = cd.getUint32(8, true);
const cu16 = (o, k) => { const a = new Uint16Array(k); for (let i = 0; i < k; i++) a[i] = cd.getUint16(o + 2 * i, true); return a; };
const qf = cu16(12, nq), qt = cu16(12 + 2 * nq, nq), qv = cu16(12 + 4 * nq, nq), qr = new Uint8Array(cb.buffer, cb.byteOffset + 12 + 6 * nq, nq);
const chapStart = new Uint32Array(NCH + 1); for (let c = 0; c < NCH; c++) chapStart[c + 1] = chapStart[c] + cv[c];
const TOTAL = chapStart[NCH];
const bookFirst = []; { let c = 0; for (let b = 0; b < BOOKS.length; b++) { bookFirst[b] = c; c += BOOKS[b][4]; } }
const vid = (b, ch, v) => chapStart[bookFirst[b] + ch - 1] + v - 1;
const bi = (name) => BOOKS.findIndex((x) => x[0] === name);
const lines = fs.readFileSync(W + 'data/rv1909.txt', 'utf8').split('\n');
module.exports = { BOOKS, n, rf, rt, rv, rr, nq, qf, qt, qv, qr, chapStart, TOTAL, vid, bi, lines, bookFirst };
