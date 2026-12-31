#!/usr/bin/env python3
"""Os achados aparecem também na segunda fonte? Parte da segunda palavra por jornal, antes e depois, na busca do Arquivo.pt (capturas) e no acervo (trechos).
Na busca só há uma forma escrita de cada lado (api_pares.FORMAS), no acervo há todas. Saída: dados/achados_api.csv"""
from base_regua import *
import statistics as st
api = collections.defaultdict(lambda: [0, 0])
for l in csv.DictReader(open(f'{AQUI}/dados/api_contagens.csv', encoding='utf8')): api[l['par'], l['casa'], l['ano']][l['lado'] == 'b'] += int(l['capturas'])
loc = collections.defaultdict(lambda: [0, 0])
for l in csv.DictReader(open(f'{AQUI}/dados/anos_final.csv', encoding='utf8')): loc[l['par'], l['casa'], l['ano']][0] += int(l['A']); loc[l['par'], l['casa'], l['ano']][1] += int(l['B'])
R = {r['par']: r for r in csv.DictReader(open(f'{AQUI}/dados/robustez.csv', encoding='utf8'))}; S = []
from vereditos_lista import ORDEM
for p in ORDEM:
    cs = sorted({c for q, c, _ in api if q == p})
    if not cs: continue
    a0, a1 = R[p]['antes'].split('-'); d0, d1 = R[p]['depois'].split('-')
    def soma(D, c, x, y): v = [D[p, c, str(k)] for k in range(int(x), int(y) + 1) if (p, c, str(k)) in D]; return sum(i[0] for i in v), sum(i[1] for i in v)
    for c in cs:
        z = dict(par=p, casa=c, jornal=NOME[c], antes=R[p]['antes'], depois=R[p]['depois'])
        for n, D in (('busca', api), ('acervo', loc)):
            for m, x, y in (('antes', a0, a1), ('depois', d0, d1)): A, B = soma(D, c, x, y); z[f'{n}_{m}_n'] = A + B; z[f'{n}_{m}'] = '%.3f' % (B / (A + B)) if A + B >= 20 else ''
        S.append(z)
grava_csv('achados_api.csv', S)
for p in dict.fromkeys(s['par'] for s in S):
    X = [s for s in S if s['par'] == p and s['busca_antes'] and s['busca_depois']]
    if X: print('%-13s jornais %2d, sobem na busca %2d; mediana dos jornais %.3f -> %.3f' % (p, len(X), sum(float(s['busca_depois']) > float(s['busca_antes']) for s in X), st.median(float(s['busca_antes']) for s in X), st.median(float(s['busca_depois']) for s in X)), '|', '; '.join(f"{s['casa']} {float(s['busca_antes']):.2f}>{float(s['busca_depois']):.2f}" for s in X))
Y = [dict(par=p, casa=c, jornal=NOME[c], ano=y, busca_n=sum(v), busca='%.4f' % (v[1] / sum(v)), acervo_n=sum(loc.get((p, c, y), (0, 0))), acervo='%.3f' % (loc[p, c, y][1] / sum(loc[p, c, y])) if sum(loc.get((p, c, y), (0, 0))) else '') for (p, c, y), v in sorted(api.items()) if p in ('daesh', 'holanda', 'pedofilia', 'deficientes') and '2006' <= y <= '2026' and sum(v)]
grava_csv('achados_api_anos.csv', Y)
