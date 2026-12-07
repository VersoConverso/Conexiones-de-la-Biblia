'use strict';
/* Tokenizador compartido (el mismo código va en la página). Palabras: tramos de letras o números, minúsculas, sin acentos.
   Raíz: sin la «s» final si la palabra tiene más de 4 letras, y luego las primeras 5 letras («llamarás» = «llamará» = «llama»). */
const WORD = /[\p{L}\p{N}]+/gu;
const norm = (w) => w.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const stem = (w) => { if (w.length > 4 && w.charCodeAt(w.length - 1) === 115) w = w.slice(0, -1); return w.length > 5 ? w.slice(0, 5) : w; };
const words = (s) => (s.match(WORD) || []).map(norm);
module.exports = { WORD, norm, stem, words };
