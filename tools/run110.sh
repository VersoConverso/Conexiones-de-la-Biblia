#!/bin/bash
# uso: run110.sh DIR_DE_PRUEBA DIR_DE_CAPTURAS   (sirve un clon de main, /tmp/repo, con el index de prueba; puerto 8805)
T=$1; O=$2; P=8805; mkdir -p $O
rm -rf /tmp/srv$P && cp -r /tmp/repo /tmp/srv$P && rm -rf /tmp/srv$P/.git
python3 $T/mk_t110.py $T/index.html /tmp/srv$P/t.html
cp $T/index.html /tmp/srv$P/index.html
(cd /tmp/srv$P && python3 -m http.server $P >/dev/null 2>&1 &) ; sleep 1
python3 $T/shot110.py $O || true
pkill -f "http.server $P" || true
