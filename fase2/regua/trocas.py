#!/usr/bin/env python3
"""Para cada par e casa: proporção por ano e a data da troca, com o cálculo do estudo (um degrau binomial, cada dia pesa no máximo 40 trechos,
vizinhança de 270 dias, intervalo de 95% por reamostragem dos dias, alargado até à captura seguinte).
Saída: dados/anos.csv (par, casa, ano, A, B) e dados/trocas.csv. uso: trocas.py [pares|-] [reamostragens] [nome_da_saida]"""
from base_regua import *
from concurrent.futures import ProcessPoolExecutor
MIN_TOTAL, MIN_LADO = 20, 8
def ajusta(s, k):
    g = degrau(s)
    if not g: return None
    w = [x for x in s if mais(g[1], -270) <= x[0] <= mais(g[1], 270)]; lados = [sum(x[1] + x[2] for x in w if (x[0] < g[1]) == q) for q in (True, False)]
    g2 = degrau(w) if len(w) > 6 and min(lados) >= 5 else None
    # a vizinhança só afina o dia: se nela o degrau for fraco, fica o da série inteira
    if g2 and g2[3] - g2[2] >= .5 * (g[3] - g[2]): g = g2
    else: w = s
    r = random.Random(1); V = []; H = []
    for _ in range(k):
        q = degrau(sorted(r.choice(w) for _ in w))
        if q: V.append(q[0]); H.append(q[1])
    V.sort(); H.sort(); lo = mais(V[int(.025 * len(V))], 1) if V else mais(g[0], 1); hi = H[int(.975 * len(H)) - 1] if H else g[1]
    return dict(vespera=g[0], dia=g[1], de=min(lo, mais(g[0], 1)), ate=max(hi, g[1]))
def uma(x):
    par, casa, k = x; s = serie(par, casa); A = sum(v[1] for v in s); B = sum(v[2] for v in s)
    an = collections.OrderedDict()
    for d, a, b in s: z = an.setdefault(d[:4], [0, 0]); z[0] += a; z[1] += b
    r = dict(par=par, casa=casa, A=A, B=B, dias=len(s), anos=an, sit='pouco material', g=None)
    if A + B < MIN_TOTAL: return r
    best = None
    for sentido, S in (('A para B', s), ('B para A', [(d, b, a) for d, a, b in s])):
        g = degrau(S)
        if not g: continue
        pa, na = share(S, '0', g[0]); pd, nd = share(S, g[1], '9')
        if na >= MIN_LADO and nd >= MIN_LADO and pa <= .35 and pd >= .65 and pd - pa >= .5 and (best is None or pd - pa > best[1]): best = (sentido, pd - pa, S)
    if best:
        g = ajusta(best[2], k); S = best[2]; pa, na = share(S, '0', g['vespera']); pd, nd = share(S, g['dia'], '9')
        if na >= MIN_LADO and nd >= MIN_LADO:
            r.update(g=g, sentido=best[0], antes=pa, n_antes=na, depois=pd, n_depois=nd)
            i = (dia(g['ate']) - dia(g['de'])).days; r['largura'] = i
            r['sit'] = 'trocou' if i <= 731 else 'trocou, data incerta'
            return r
    p = B / (A + B); r['sit'] = 'sempre A' if p <= .1 else 'quase sempre A' if p <= .25 else 'sempre B' if p >= .9 else 'quase sempre B' if p >= .75 else 'usa as duas'
    return r
if __name__ == '__main__':
    so = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != '-' else list(PAR); k = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(uma, [(p, c, k) for p in so for c in NOME], chunksize=20))
    L = []; Y = []
    for r in R:
        if not r['A'] + r['B']: continue
        g = r['g'] or {}; f = lambda x: '' if x is None else '%.3f' % x
        for y, (a, b) in r['anos'].items(): Y.append(dict(par=r['par'], casa=r['casa'], jornal=NOME[r['casa']], ano=y, A=a, B=b, parte_B='%.3f' % (b / (a + b))))
        L.append(dict(par=r['par'], casa=r['casa'], jornal=NOME[r['casa']], trechos_A=r['A'], trechos_B=r['B'], situacao=r['sit'], sentido=r.get('sentido', ''), ultima_captura_antes=g.get('vespera', ''), primeira_captura_depois=g.get('dia', ''),
            intervalo_de=g.get('de', ''), intervalo_ate=g.get('ate', ''), largura_dias=r.get('largura', ''), parte_nova_antes=f(r.get('antes')), trechos_antes=r.get('n_antes', ''), parte_nova_depois=f(r.get('depois')), trechos_depois=r.get('n_depois', ''),
            parte_B_por_ano=' '.join('%s:%d%%(%d)' % (y[2:], round(100 * b / (a + b)), a + b) for y, (a, b) in r['anos'].items() if a + b >= 5)))
    suf = '_' + sys.argv[3] if len(sys.argv) > 3 else '' if so == list(PAR) else '_parcial'
    grava_csv(f'trocas{suf}.csv', L); grava_csv(f'anos{suf}.csv', Y)
    c = collections.defaultdict(collections.Counter)
    for l in L: c[l['par']][l['situacao']] += 1
    for p in so: print('%-14s' % p, dict(c[p]))
