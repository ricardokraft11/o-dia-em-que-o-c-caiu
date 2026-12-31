#!/usr/bin/env python3
"""Aperta as datas das trocas com a coleta de datas. Os trechos novos servem SÓ para a data: não entram nos anos nem nos traços.
Peso: a busca devolve no máximo 100 páginas por pedido. Cada trecho novo vale (páginas que existem / páginas devolvidas) do pedido de onde veio, e em cada janela os pesos são reduzidos para somarem o número de trechos lidos.
Os trechos do acervo valem 1. Um trecho que já estava no acervo não se conta outra vez: só pode recuar a data da primeira captura.
A conta é a de trocas.py, sem mudança: um degrau, no máximo 40 trechos por dia, 95% por reamostragem dos dias, alargado até à captura seguinte.
Uma data só muda se (regras fixadas antes de ver os resultados):
  1. com tudo junto continua a haver troca pelos critérios de sempre (35% ou menos antes, 65% ou mais depois, 50 pontos, 8 trechos de cada lado);
  2. há 15 trechos ou mais de cada lado;
  3. só com os trechos novos, a troca cai num intervalo que toca o de antes;
  4. o intervalo novo é mais curto.
Saída: dados/datas_prova.csv, dados/datas_todas.csv e dados/datas_apertadas_proposta.csv (as que passam estas quatro regras; datas_decide.py faz a segunda peneira e escreve datas_apertadas.csv, que exporta_pagina.py lê)."""
from base_regua import *
from trocas import ajusta, MIN_TOTAL, MIN_LADO
from vereditos_lista import ORDEM
from concurrent.futures import ProcessPoolExecutor
K = 400; DE = {'mpox': '20220101'}
NB = [sqlite3.connect(f'file:{AQUI}/dados/bruto/datas_{k}.sqlite?mode=ro', uri=True) for k in (0, 1)]
def junta(par, casa):
    """Trechos do acervo e da coleta: listas de (dia, lado, peso, janela)."""
    O = {(l, h): [t, c] for l, h, t, c in C.execute("SELECT lado,h,substr(ts1,1,8),conta FROM t WHERE par=? AND casa=? AND lado<>'c'", (par, casa))}; N = []
    for b in NB:
        for l, h, t, p, w in b.execute("SELECT lado,h,substr(ts1,1,8),pedido,peso FROM n WHERE par=? AND casa=? AND motivo=''", (par, casa)):
            o = O.get((l, h))
            if o is None: N.append((t, l, w, p))
            elif o[1] and t < o[0]: o[0] = t
    d0 = DE.get(par, '0'); return [(t, l, 1, None) for (l, h), (t, c) in O.items() if c and t >= d0], [x for x in N if x[0] >= d0]
def escala(N):
    s = collections.defaultdict(lambda: [0, 0])
    for t, l, w, p in N: s[p][0] += 1; s[p][1] += w
    return [(t, l, w * s[p][0] / s[p][1], p) for t, l, w, p in N]
def serie_de(X):
    d = collections.defaultdict(lambda: [0, 0])
    for t, l, w, p in X: d[t][l == 'b'] += w
    return sorted((k, *v) for k, v in d.items())
def mede(X):
    """A decisão de trocas.uma sobre estes trechos. Os mínimos contam trechos, não pesos."""
    if len(X) < MIN_TOTAL: return None
    s = serie_de(X); g = degrau(s); lados = lambda g: (sum(x[0] <= g[0] for x in X), sum(x[0] >= g[1] for x in X))
    if not g: return None
    pa, pd = share(s, '0', g[0])[0], share(s, g[1], '9')[0]
    if min(lados(g)) < MIN_LADO or pa > .35 or pd < .65 or pd - pa < .5: return None
    a = ajusta(s, K); v = (a['vespera'], a['dia']); na, nd = lados(v)
    if min(na, nd) < MIN_LADO: return None
    return dict(vespera=v[0], dia=v[1], de=a['de'], ate=a['ate'], dias=(dia(a['ate']) - dia(a['de'])).days, antes=share(s, '0', v[0])[0], depois=share(s, v[1], '9')[0], na=na, nd=nd)
def uma(r):
    par, casa = r['par'], r['casa']; O, N = junta(par, casa); E = escala(N); return r, len(O), len(N), mede(E), mede(O + E), mede([(t, l, 1, p) for t, l, w, p in N])
def toca(a, b, c, d): return a <= d and c <= b
def prova_peso():
    """Janela a janela, a parte da palavra nova segundo a coleta contra a do acervo (que não foi escolhida por palavra)."""
    J = {}
    for b in NB:
        for p, c, k, de, ate in b.execute('SELECT DISTINCT par,casa,k,de,ate FROM q'): J[p, c, k] = (de, ate)
    P = collections.defaultdict(list); [P[p, c].append(k) for p, c, k in J]; L = []
    for (p, c), ks in P.items():
        if p not in ORDEM: continue
        O, N = junta(p, c)
        for k in ks:
            de, ate = J[p, c, k]; o = [x for x in O if de <= x[0] <= ate]; n = [x for x in N if x[3] == k]
            if len(o) >= 15 and len(n) >= 15: q = lambda X, w: sum(x[2] if w else 1 for x in X if x[1] == 'b') / sum(x[2] if w else 1 for x in X); L.append(dict(par=p, casa=c, de=de, ate=ate, trechos_acervo=len(o), trechos_coleta=len(n), nova_acervo='%.3f' % q(o, 0), nova_coleta_com_peso='%.3f' % q(n, 1), nova_coleta_sem_peso='%.3f' % q(n, 0)))
    grava_csv('datas_prova.csv', L); e = lambda k: sorted(abs(float(l['nova_acervo']) - float(l[k])) for l in L); m = lambda v: (round(v[len(v) // 2], 3), round(v[int(.9 * len(v))], 3))
    print('janelas comparadas', len(L), '| erro mediano e de 9 em 10, com peso', m(e('nova_coleta_com_peso')), '| sem peso', m(e('nova_coleta_sem_peso')))
if __name__ == '__main__':
    prova_peso(); T = [r for r in csv.DictReader(open(f'{AQUI}/dados/trocas_final.csv', encoding='utf8')) if r['par'] in ORDEM and r['situacao'].startswith('trocou') and r['sentido'] == 'A para B']
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(uma, T, chunksize=4))
    L = []; A = []; f = lambda g: (g['de'], g['ate'], g['dias']) if g else ('', '', '')
    for r, no, nn, so, tudo, semp in R:
        i, j, w = r['intervalo_de'], r['intervalo_ate'], int(r['largura_dias'])
        m = 'sem coleta para este caso' if not nn else 'com tudo junto deixa de haver troca clara' if not tudo else 'menos de 15 trechos de um lado' if min(tudo['na'], tudo['nd']) < 15 else 'só com os novos não há troca clara' if not so else 'as duas coletas não se tocam' if not toca(i, j, so['de'], so['ate']) else 'não aperta' if tudo['dias'] >= w else ''
        L.append(dict(par=r['par'], casa=r['casa'], jornal=r['jornal'], trechos_acervo=no, trechos_novos=nn, antes_de=i, antes_ate=j, antes_dias=w, novos_de=f(so)[0], novos_ate=f(so)[1], novos_dias=f(so)[2], junto_de=f(tudo)[0], junto_ate=f(tudo)[1], junto_dias=f(tudo)[2], junto_vespera=tudo['vespera'] if tudo else '', junto_dia=tudo['dia'] if tudo else '', nova_antes='%.3f' % tudo['antes'] if tudo else '', trechos_antes=tudo['na'] if tudo else '', nova_depois='%.3f' % tudo['depois'] if tudo else '', trechos_depois=tudo['nd'] if tudo else '', sem_peso_de=f(semp)[0], sem_peso_ate=f(semp)[1], muda='não' if m else 'sim', motivo=m))
        if not m: A.append(dict(par=r['par'], casa=r['casa'], jornal=r['jornal'], ultima_captura_antes=tudo['vespera'], primeira_captura_depois=tudo['dia'], intervalo_de=tudo['de'], intervalo_ate=tudo['ate'], largura_dias=tudo['dias'], trechos_antes=tudo['na'], trechos_depois=tudo['nd'], parte_nova_antes='%.3f' % tudo['antes'], parte_nova_depois='%.3f' % tudo['depois']))
    grava_csv('datas_todas.csv', L); grava_csv('datas_apertadas_proposta.csv', A)
    for l in L: print(l['par'], l['casa'], '|', l['trechos_acervo'], '+', l['trechos_novos'], '|', l['antes_de'], l['antes_ate'], l['antes_dias'], '| novos', l['novos_de'], l['novos_ate'], l['novos_dias'], '| junto', l['junto_de'], l['junto_ate'], l['junto_dias'], '|', l['motivo'] or 'MUDA')
    print(len(L), 'trocas;', collections.Counter(l['motivo'] or 'muda' for l in L))
