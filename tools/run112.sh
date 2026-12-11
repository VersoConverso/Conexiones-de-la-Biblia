#!/bin/bash
# uso: run112.sh DIR_DE_PRUEBA DIR_DE_CAPTURAS   (clon de main en /tmp/repo; puerto 8812)
T=$1; O=$2; P=8812; mkdir -p $O
pkill -f "http.server $P" ; sleep 0.3
rm -rf /tmp/srv$P && cp -r /tmp/repo /tmp/srv$P && rm -rf /tmp/srv$P/.git
python3 $T/mk_t112.py $T/index.html /tmp/srv$P/t.html
cp $T/index.html /tmp/srv$P/index.html
(cd /tmp/srv$P && python3 -m http.server $P >/dev/null 2>&1 &) ; sleep 1
python3 $T/shot112.py $O $P || true
pkill -f "http.server $P" || true
