'use strict';
const fs = require('fs');
const D = require('../refs_io.js');
const { TOTAL, BOOKS, bookFirst, chapStart } = D;
const NCH = 1189; const vb = new Uint8Array(TOTAL), vc = new Uint16Array(TOTAL);
{ let b = 0; for (let c = 0; c < NCH; c++) { while (b + 1 < BOOKS.length && bookFirst[b + 1] <= c) b++; for (let v = chapStart[c]; v < chapStart[c + 1]; v++) { vb[v] = b; vc[v] = c; } } }
function load(file) {
  const rows = fs.readFileSync(file || __dirname + '/feats.tsv', 'utf8').trim().split('\n'); const H = rows[0].split('\t');
  return rows.slice(1).map((l) => { const a = l.split('\t'); const o = {}; H.forEach((h, k) => { o[h] = (h === 'test') ? a[k] : (a[k] === 'x' ? -1 : +a[k]); }); o.ntA = vb[o.f] >= 39; return o; });
}
const lab = (v, x = 0) => { const b = vb[v], c = vc[v], ch = c - bookFirst[b] + 1, vv = v - chapStart[c] + 1; return BOOKS[b][0] + ' ' + ch + ':' + vv + (x ? '-' + (vv + x) : ''); };
const row = (v) => { const L = D.lines; let s = v; while (s > 0 && !L[s] && v - s < 14) s--; return L[s]; };
module.exports = { load, lab, row, D };
