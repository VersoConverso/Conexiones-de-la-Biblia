'use strict';
/* node samp2.js <clase 0-3> <n> [semilla] [filtro extra] */
const L = require('./load.js'); const { classifyAll } = require('./rules.js');
const F = L.load(); const C = classifyAll(F);
const k = +process.argv[2], N = +(process.argv[3] || 10); let seed = +(process.argv[4] || 11);
const extra = process.argv[5] ? new Function('f', 'return (' + process.argv[5] + ');') : () => true;
const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const idx = []; F.forEach((f, i) => { if (C[i] === k && extra(f)) idx.push(i); });
console.log('total', idx.length);
const cut = (s, m) => (s.length > m ? s.slice(0, m) + '…' : s);
for (let j = 0; j < Math.min(N, idx.length); j++) { const f = F[idx[Math.floor(rnd() * idx.length)]];
  console.log(`\n${L.lab(f.f)} ↔ ${L.lab(f.t, f.r)} v${f.votes} lcs ${f.lcs} cov ${f.cov} bag ${f.bag} nsh ${f.nsh} m3 ${f.m3} run ${f.rn}/${f.rs} f${f.form}`);
  console.log('  A: ' + cut(L.row(f.f), 150)); let bt = ''; for (let v = f.t; v <= Math.min(f.t + f.r, f.t + 2); v++) bt += L.row(v) + ' '; console.log('  B: ' + cut(bt, 150)); }
