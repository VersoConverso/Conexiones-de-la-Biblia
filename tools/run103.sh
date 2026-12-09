#!/bin/bash
# uso: run103.sh DIR_DE_PRUEBA DIR_DE_CAPTURAS   (sirve un clon de main con t.html = index + gancho de pruebas)
set -e
T=$1; O=$2; mkdir -p $O
rm -rf /tmp/srv103 && cp -r /home/user/conexiones-de-la-biblia /tmp/srv103 && rm -rf /tmp/srv103/.git
python3 $T/mk_t.py $T/index.html /tmp/srv103/t.html
cp $T/index.html /tmp/srv103/index.html
(cd /tmp/srv103 && python3 -m http.server 8797 >/dev/null 2>&1 &) ; sleep 1
python3 -I $T/${3:-shot103.py} $O
pkill -f "http.server 8797" || true
