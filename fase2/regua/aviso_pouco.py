#!/usr/bin/env python3
"""Quando é que há pouco material na busca? Erro contra o acervo por escalão de páginas encontradas (soma das duas palavras, por jornal e ano). Saída: dados/aviso_pouco.csv"""
import csv, os, statistics as st
A = os.path.dirname(os.path.abspath(__file__)); L = list(csv.DictReader(open(f'{A}/dados/api_comparacao.csv', encoding='utf8'))); S = []
MENU = {'champions', 'covid', 'clima', 'ciberataque', 'ligaeuropa', 'penalti', 'qatar', 'hacker', 'belarus', 'chequia'}
for nome, X in (('todos os pares', L), ('só os pares escolhidos', [l for l in L if l['par'] not in MENU])):
    for a, b in ((20, 200), (200, 1000), (1000, 5000), (5000, 20000), (20000, 10**9), (20, 10**9)):
        e = sorted(abs(float(l['erro'])) for l in X if a <= int(l['api_A']) + int(l['api_B']) < b); v = [(float(l['api_parte_B']) > .5) == (float(l['trechos_parte_B']) > .5) for l in X if a <= int(l['api_A']) + int(l['api_B']) < b]
        if e: S.append(dict(pares=nome, paginas_de=a, paginas_ate=b if b < 10**9 else '', casos=len(e), erro_mediano='%.3f' % st.median(e), erro_p90='%.3f' % e[int(.9 * (len(e) - 1))], erro_maximo='%.3f' % e[-1], dentro_de_10_pontos='%.2f' % (sum(x <= .1 for x in e) / len(e)), mesma_palavra_vence='%.2f' % (sum(v) / len(v))))
with open(f'{A}/dados/aviso_pouco.csv', 'w', newline='', encoding='utf8') as h: w = csv.DictWriter(h, S[0].keys()); w.writeheader(); w.writerows(S); h.flush(); os.fsync(h.fileno())
for s in S: print(*s.values())
