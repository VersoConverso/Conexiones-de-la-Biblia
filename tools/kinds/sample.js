'use strict';
/* node sample.js <expr JS sobre f> <n> [semilla] — muestra conexiones que cumplen la condición, con sus textos */
const fs = require('fs');
const D = require('../refs_io.js');
const { lines, TOTAL, BOOKS, bookFirst, chapStart } = D;
const rows = fs.readFileSync('feats.tsv', 'utf8').trim().split('\n'); const H = rows[0].split('\t');
const F = rows.slice(1).map((l) => { const a = l.split('\t'); const o = {}; H.forEach((h, k) => { o[h] = isNaN(+a[k]) || h === 'test' || h === 'same' ? a[k] : +a[k]; }); return o; });
const NCH = 1189; const vb = new Uint8Array(TOTAL), vc = new Uint16Array(TOTAL);
{ let b = 0; for (let c = 0; c < NCH; c++) { while (b + 1 < BOOKS.length && bookFirst[b + 1] <= c) b++; for (let v = chapStart[c]; v < chapStart[c + 1]; v++) { vb[v] = b; vc[v] = c; } } }
const lab = (v, x = 0) => { const b = vb[v], c = vc[v], ch = c - bookFirst[b] + 1, vv = v - chapStart[c] + 1; return BOOKS[b][0] + ' ' + ch + ':' + vv + (x ? '-' + (vv + x) : ''); };
const row = (v) => { let s = v; while (s > 0 && !lines[s] && v - s < 14) s--; return lines[s]; };
const cond = new Function('f', 'return (' + process.argv[2] + ');');
const N = +(process.argv[3] || 10); let seed = +(process.argv[4] || 7);
const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const hits = F.filter((f) => f.same === 0 || f.same === '0' ? cond(f) : false);
console.log('coinciden', hits.length);
for (let k = 0; k < Math.min(N, hits.length); k++) {
  const f = hits[Math.floor(rnd() * hits.length)];
  console.log(`\n[${f.test}] ${lab(f.f)} ↔ ${lab(f.t, f.r)}  votos ${f.votes} | lcs ${f.lcs} cov ${f.cov} bag ${f.bag} nsh ${f.nsh} m3 ${f.m3} run ${f.rn}/${f.rs} form ${f.form}`);
  console.log('  A: ' + row(f.f).slice(0, 170));
  let bt = ''; for (let v = f.t; v <= Math.min(f.t + f.r, f.t + 2); v++) bt += row(v) + ' '; console.log('  B: ' + bt.slice(0, 170));
}
