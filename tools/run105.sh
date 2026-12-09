#!/bin/bash
# uso: run105.sh DIR_DE_PRUEBA DIR_DE_CAPTURAS   (sirve un clon de main con t.html = index + gancho de pruebas)
set -e
T=$1; O=$2; mkdir -p $O
rm -rf /tmp/srv105 && cp -r /home/user/conexiones-de-la-biblia /tmp/srv105 && rm -rf /tmp/srv105/.git
python3 $T/mk_t.py $T/index.html /tmp/srv105/t.html
cp $T/index.html /tmp/srv105/index.html
(cd /tmp/srv105 && python3 -m http.server 8798 >/dev/null 2>&1 &) ; sleep 1
python3 $T/${3:-shot105.py} $O
pkill -f "http.server 8798" || true
