#!/bin/sh
# Refaz tudo a partir das respostas guardadas. Uso: sh final.sh [espera]  (com "espera", aguarda antes o fim dos pedidos extra)
cd "$(dirname "$0")"
[ "$1" = espera ] && while ! python3 ../coleta/fila.py plano | grep -q '^extra .*faltam 0$'; do sleep 20; done
echo inicio $(date +%H:%M:%S)
while python3 extrai.py 50 | tee /dev/stderr | grep -qv '^respostas 0 '; do :; done
python3 deriva.py > deriva.log 2>&1 || exit 1
echo deriva $(date +%H:%M:%S)
python3 egipto.py 60 & python3 notas.py 60 & wait
python3 viradas_final.py > viradas.log 2>&1 || exit 1
echo viradas $(date +%H:%M:%S)
(python3 sensibilidade.py > sensibilidade.log 2>&1; python3 provas.py grava > provas.log 2>&1) &
(python3 palavras.py > palavras.log 2>&1; python3 meses.py > meses.log 2>&1; python3 restos_casas.py > restos_casas.log 2>&1; python3 restos_site.py > restos_site.log 2>&1; python3 jogo.py > jogo.log 2>&1) & wait
python3 gera_site.py > gera_site.log 2>&1
echo fim $(date +%H:%M:%S)
