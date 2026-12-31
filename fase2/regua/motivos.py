#!/usr/bin/env python3
"""Quantos trechos saem por cada motivo, pela ordem em que as regras se aplicam (cada trecho conta num só motivo). Saída: dados/motivos.csv"""
from base_regua import *
from vereditos_lista import ORDEM
M = [('frase=0', 'Fora de frase'), ('ing=1', 'Em inglês'), ('fixo=1', 'Texto fixo'), ('datado=0', 'Sem data fiável'), ('fora=1', 'Não é o que o par compara'), ('duas=1', 'As duas formas na mesma janela'), ('coment=1', 'Comentário de leitor')]
caso = 'CASE ' + ' '.join(f"WHEN {c} THEN {i}" for i, (c, _) in enumerate(M)) + ' ELSE 99 END'; L = []
for nome, onde in (('113 pares', '1'), ('23 pares', f"par IN ({','.join(repr(p) for p in ORDEM)})")):
    D = dict(C.execute(f'SELECT {caso},count(*) FROM t WHERE {onde} GROUP BY 1')); n = sum(D.values()); assert D[99] == C.execute(f'SELECT sum(conta) FROM t WHERE {onde}').fetchone()[0]
    L.append(dict(conjunto=nome, motivo='encontrados', trechos=n)); L += [dict(conjunto=nome, motivo=m, trechos=D.get(i, 0)) for i, (_, m) in enumerate(M)]; L.append(dict(conjunto=nome, motivo='contam', trechos=D[99]))
L.append(dict(conjunto='23 pares', motivo='contam, nas duas formas e nos 27 órgãos', trechos=C.execute(f"SELECT count(*) FROM t WHERE conta=1 AND lado<>'c' AND casa IN ({IMP}) AND par IN ({','.join(repr(p) for p in ORDEM)})").fetchone()[0]))
grava_csv('motivos.csv', L); [print(*l.values(), sep=' | ') for l in L]
