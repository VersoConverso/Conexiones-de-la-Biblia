'use strict';
/* Coincidencia textual entre dos pasajes de la RV1909 (solo para construir los datos; la página únicamente muestra el resultado).
   Palabras: tramos de letras o números, en minúsculas y sin acentos («Jehová» = «jehova», «á» = «a»).
   Peso de una palabra = ln(filas del texto / filas que la contienen): «y», «de», «el» pesan casi 0; «desamparado» pesa mucho.
   Para cada conexión se busca el tramo común más pesado entre las palabras seguidas (mínimo 3) y se guarda cuántas son y dónde empieza. */
const WORD = /[\p{L}\p{N}]+/gu;
const words = (s) => (s.match(WORD) || []).map((w) => w.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''));
/* A y B: arreglos de números de palabra; idf: peso por número de palabra. Devuelve { s: peso, n: palabras seguidas, a: inicio en A } */
function run(A, B, idf) {
  let best = { s: 0, n: 0, a: 0 };
  let ps = new Float64Array(B.length + 1), cs = new Float64Array(B.length + 1), pl = new Int32Array(B.length + 1), cl = new Int32Array(B.length + 1);
  for (let i = 1; i <= A.length; i++) {
    for (let j = 1; j <= B.length; j++) {
      if (A[i - 1] === B[j - 1]) {
        const L = pl[j - 1] + 1, s = ps[j - 1] + idf[A[i - 1]];
        cs[j] = s; cl[j] = L;
        if (L >= 3 && s > best.s + 1e-9) best = { s, n: L, a: i - L };
      } else { cs[j] = 0; cl[j] = 0; }
    }
    let t = ps; ps = cs; cs = t; t = pl; pl = cl; cl = t;
    cs.fill(0); cl.fill(0);
  }
  return best;
}
/* 0 = tema (sin coincidencia notable), 1 = frase compartida, 2 = texto paralelo */
const PAR = { n: 4, s: 20 }, FRA = { n: 3, s: 12 };
const klass = (r) => (r.n >= PAR.n && r.s >= PAR.s ? 2 : r.n >= FRA.n && r.s >= FRA.s ? 1 : 0);
module.exports = { WORD, words, run, klass, PAR, FRA };
