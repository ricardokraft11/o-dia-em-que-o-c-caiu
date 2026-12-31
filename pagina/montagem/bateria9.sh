#!/bin/sh
# bateria9.sh: depois dos dados corrigidos. Letras, conferidor posto à prova e todos os ensaios, um navegador de cada vez, cada um até um minuto. Saída em provas/corrigida/bateria.txt
cd "$(dirname "$0")/.." || exit 1; S=provas/corrigida/bateria.txt; : > "$S"
r(){ echo "== $* $(date +%H:%M:%S)" >> "$S"; nice -n 15 timeout 90 "$@" >> "$S" 2>&1 || echo "SAIU COM ERRO" >> "$S"; sync "$S"; }
(cd montagem && nice -n 15 python3 fontes.py) >> "$S" 2>&1
for q in peso toque teclas quieto semjs larguras; do r node montagem/ensaio2.mjs $q; done
for q in casas uso quieto semjs; do r node montagem/ensaio.mjs $q; done
for q in nunca rearma barra quadrados jogo; do r node montagem/ensaio3.mjs $q; done
for w in 390 1440; do r node montagem/ensaio4.mjs vira $w; r node montagem/ensaio4.mjs publico $w; done
for q in quieto semjs metodo; do r node montagem/ensaio4.mjs $q; done
for m in firefox webkit; do for w in 390 1440; do r sh montagem/motores.sh $m $w; done; done
echo FIM >> "$S"
