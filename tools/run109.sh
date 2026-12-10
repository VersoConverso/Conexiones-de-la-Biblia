#!/bin/bash
# uso: run109.sh DIR_DE_PRUEBA DIR_DE_CAPTURAS [script] [puerto] [t.html] [mk_t]   (sirve un clon de main, /tmp/repo, con el index de prueba)
set -e
T=$1; O=$2; S=${3:-shot109.py}; P=${4:-8803}; H=${5:-t109.html}; M=${6:-mk_t109.py}; mkdir -p $O
rm -rf /tmp/srv$P && cp -r /tmp/repo /tmp/srv$P && rm -rf /tmp/srv$P/.git
python3 $T/$M $T/index.html /tmp/srv$P/$H
cp $T/index.html /tmp/srv$P/index.html
(cd /tmp/srv$P && python3 -m http.server $P >/dev/null 2>&1 &) ; sleep 1
python3 $T/$S $O || true
pkill -f "http.server $P" || true
