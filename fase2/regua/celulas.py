#!/usr/bin/env python3
"""Quantas casas da grelha jornal x ano têm material para uma cor? Saída: dados/celulas.csv (serve só para o desenho)."""
from base_regua import *
from vereditos_lista import ORDEM
A = collections.defaultdict(dict); L = []
for r in csv.DictReader(open(f'{AQUI}/dados/anos_final.csv', encoding='utf8')): A[r['par']][r['casa'], r['ano']] = int(r['A']) + int(r['B'])
for p in ORDEM:
    d = A[p]; j = len({c for c, _ in d}); t = j * 21; n = sum(v >= 5 for v in d.values()); an = collections.Counter()
    for (c, y), v in d.items(): an[y] += v
    L.append(dict(par=p, jornais=j, celulas=t, com_5_ou_mais=n, parte='%.2f' % (n / t), anos_com_20_ou_mais_todos_juntos=sum(v >= 20 for v in an.values()), trechos=sum(d.values())))
grava_csv('celulas.csv', L); print(min(l['parte'] for l in L), max(l['parte'] for l in L), sorted(l['parte'] for l in L)[12], max(l['trechos'] for l in L), min(l['trechos'] for l in L))
