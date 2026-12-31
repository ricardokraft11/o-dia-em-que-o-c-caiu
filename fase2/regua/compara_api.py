#!/usr/bin/env python3
"""A API serve? Compara, por par, casa e ano, a parte da forma B segundo a busca do Arquivo.pt (capturas) com três medidas do acervo local:
 trechos que contam (a nossa medida), páginas com a forma em frase, páginas com a forma em qualquer sítio (o que a API vê).
Só entram células com 20 ou mais de cada lado da comparação. Saída: dados/api_comparacao.csv e dados/api_comparacao_pares.csv"""
from base_regua import *
import statistics as st
MINL, MINA = 20, 20
api = collections.defaultdict(lambda: [0, 0])
for l in csv.DictReader(open(f'{AQUI}/dados/api_contagens.csv', encoding='utf8')): api[l['par'], l['casa'], l['ano']][l['lado'] == 'b'] += int(l['capturas'])
feitos = {(p, c) for p, c, _ in api}
loc = collections.defaultdict(lambda: [0, 0]); pf = collections.defaultdict(lambda: [0, 0]); pt = collections.defaultdict(lambda: [0, 0])
from api_pares import FORMAS      # só conta a mesma forma escrita que se pediu à API (na A Bola, «penalty» é outra forma)
for p, c, y, l, f, n in C.execute("SELECT par,casa,substr(ts1,1,4),lado,forma,count(*) FROM t WHERE conta=1 AND lado<>'c' GROUP BY 1,2,3,4,5"):
    if p in FORMAS and f.lower() == FORMAS[p][l == 'b'].lower(): loc[p, c, y][l == 'b'] += n
for p, c, y, a, b, af, bf in C.execute("SELECT par,casa,substr(ts,1,4),sum(a>0),sum(b>0),sum(af>0),sum(bf>0) FROM p GROUP BY 1,2,3"): pt[p, c, y] = [a, b]; pf[p, c, y] = [af, bf]
q = lambda v: v[1] / sum(v) if sum(v) else None
L = []
for (p, c, y), v in sorted(api.items()):
    if sum(v) < MINA or sum(loc[p, c, y]) < MINL: continue
    L.append(dict(par=p, casa=c, ano=y, api_A=v[0], api_B=v[1], api_parte_B='%.3f' % q(v), trechos_A=loc[p, c, y][0], trechos_B=loc[p, c, y][1], trechos_parte_B='%.3f' % q(loc[p, c, y]), erro='%.3f' % (q(v) - q(loc[p, c, y])),
        paginas_parte_B='%.3f' % q(pt[p, c, y]) if sum(pt[p, c, y]) else '', paginas_frase_parte_B='%.3f' % q(pf[p, c, y]) if sum(pf[p, c, y]) else ''))
grava_csv('api_comparacao.csv', L)
def resumo(X, nome):
    e = [abs(float(x['erro'])) for x in X]; b = [float(x['erro']) for x in X]; s = sorted(e)
    m = [(float(x['api_parte_B']) > .5) == (float(x['trechos_parte_B']) > .5) for x in X]
    ep = [abs(float(x['api_parte_B']) - float(x['paginas_parte_B'])) for x in X if x['paginas_parte_B']]
    # erro que o próprio acervo local tem por ser amostra (metade do intervalo de 95%)
    am = [(lambda w: (w[1] - w[0]) / 2)(wilson(int(x['trechos_B']), int(x['trechos_A']) + int(x['trechos_B']))) for x in X]
    return dict(par=nome, celulas=len(X), erro_mediano='%.3f' % st.median(e), erro_p90='%.3f' % s[int(.9 * (len(s) - 1))], erro_maximo='%.3f' % s[-1], vies='%.3f' % st.mean(b), dentro_de_10_pontos='%.2f' % (sum(x <= .1 for x in e) / len(e)), mesma_forma_vence='%.2f' % (sum(m) / len(m)), erro_mediano_contra_paginas='%.3f' % (st.median(ep) if ep else -1), incerteza_da_amostra_local='%.3f' % st.median(am))
R = [resumo([x for x in L if x['par'] == p], p) for p in dict.fromkeys(x['par'] for x in L)]
R.sort(key=lambda r: float(r['erro_mediano'])); R.append(resumo(L, 'TODOS'))
grava_csv('api_comparacao_pares.csv', R)
for r in R: print(' '.join(f'{k}={v}' for k, v in r.items()))
