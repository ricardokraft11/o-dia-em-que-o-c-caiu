#!/bin/sh
# motores.sh webkit|firefox|chromium 390|1440 [foto]: serve a pasta só nesta máquina (127.0.0.1) e corre motores.mjs
cd "$(dirname "$0")/.." || exit 1
python3 -m http.server 8931 --bind 127.0.0.1 >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
PAGINA_URL=http://127.0.0.1:8931/index.html MOTOR=$1 nice -n 10 timeout ${LIMITE:-58} node montagem/motores.mjs "$2" $3
