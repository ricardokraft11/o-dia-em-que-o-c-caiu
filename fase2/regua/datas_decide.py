#!/usr/bin/env python3
"""Segunda peneira das datas, posta depois de ver datas_prova.csv: só pode tirar mudanças, nunca acrescentar.
O número de páginas que a busca diz existir conta capturas repetidas e palavras em menus; por isso o peso acerta em média mas falha em alguns casos. Uma data nova só vale se, além das quatro regras de datas_novas.py:
  5. a coleta reproduz o acervo: nas janelas em que há trechos dos dois, a parte da palavra nova é a mesma dentro do acaso (qui-quadrado, p >= 0,01, nas janelas com 5 trechos ou mais de cada);
  6. a data não depende do peso: o degrau procurado com todos os trechos a valer 1, sem exigir os 35% e 65% (que sem peso não querem dizer nada), cai num intervalo que toca o novo.
Saída: dados/datas_segunda_peneira.csv (todas as trocas) e dados/datas_apertadas.csv (as que valem)."""
from datas_novas import *
def chi_p(x, k):
    """Cauda do qui-quadrado (Wilson-Hilferty)."""
    if not k: return 1
    z = ((x / k) ** (1 / 3) - (1 - 2 / (9 * k))) / math.sqrt(2 / (9 * k)); return .5 * math.erfc(z / math.sqrt(2))
def concorda(O, N, par, casa):
    J = {k: (de, ate) for b in NB for k, de, ate in b.execute('SELECT DISTINCT k,de,ate FROM q WHERE par=? AND casa=?', (par, casa))}; x = n = no = 0; ob = es = 0
    for k, (de, ate) in J.items():
        o = [t[1] == 'b' for t in O if de <= t[0] <= ate]; m = [t for t in N if t[3] == k]
        if len(o) < 5 or len(m) < 5: continue
        w = sum(t[2] for t in m); q = sum(t[2] for t in m if t[1] == 'b') / w; ef = w * w / sum(t[2] ** 2 for t in m); c = (sum(o) + q * ef) / (len(o) + ef); v = max(c * (1 - c), .01) * (1 / len(o) + 1 / ef)
        x += (sum(o) / len(o) - q) ** 2 / v; n += 1; no += len(o); ob += sum(o); es += q * len(o)
    return x, n, no, ob, es
def limpa(X, u, w):
    """A regra limpo() de exporta_pagina.py, com o acervo e a coleta juntos (a coleta com peso): até 1% da nova antes, 90% depois e 90% nos primeiros 10 trechos depois."""
    s = serie_de(X); d = sorted((x for x in X if x[0] >= w), key=lambda x: x[0]); k = d[9][0] if len(d) >= 10 else '9'; p = [x for x in d if x[0] <= k]
    return share(s, '0', u)[0] <= .01 and share(s, w, '9')[0] >= .9 and len(p) >= 10 and sum(x[1] == 'b' for x in p) / len(p) >= .9
def duas(r):
    O, N = junta(r['par'], r['casa'])
    if not N: return r, None, None, None
    X = O + [(t, l, 1, p) for t, l, w, p in N]; a = ajusta(serie_de(X), K); return r, concorda(O, N, r['par'], r['casa']), a, bool(r['junto_dia']) and limpa(O + escala(N), r['junto_vespera'], r['junto_dia'])
if __name__ == '__main__':
    T = list(csv.DictReader(open(f'{AQUI}/dados/datas_todas.csv', encoding='utf8'))); P = {(r['par'], r['casa']): r for r in csv.DictReader(open(f'{AQUI}/dados/datas_apertadas_proposta.csv', encoding='utf8'))}
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(duas, T, chunksize=4))
    L = []; A = []
    for r, c, a, li in R:
        if c is None: continue
        x, n, no, ob, es = c; p = chi_p(x, n); ok5 = n > 0 and p >= .01; ok6 = bool(a and r['junto_de'] and toca(r['junto_de'], r['junto_ate'], a['de'], a['ate'])); v = r['muda'] == 'sim' and ok5 and ok6
        L.append(dict(par=r['par'], casa=r['casa'], jornal=r['jornal'], antes_de=r['antes_de'], antes_ate=r['antes_ate'], antes_dias=r['antes_dias'], junto_de=r['junto_de'], junto_ate=r['junto_ate'], junto_dias=r['junto_dias'], janelas=n, trechos_acervo=no, novas_no_acervo=ob, novas_que_a_coleta_previa='%.1f' % es, p='%.4f' % p, sem_peso_de=a['de'] if a else '', sem_peso_ate=a['ate'] if a else '', regra5='sim' if ok5 else 'não', regra6='sim' if ok6 else 'não', vale='sim' if v else 'não', motivo_antes=r['motivo']))
        if v: A.append({**P[r['par'], r['casa']], 'limpa': 'sim' if li else 'não'})
    grava_csv('datas_segunda_peneira.csv', L); grava_csv('datas_apertadas.csv', A)
    for l in sorted(L, key=lambda l: (l['motivo_antes'], l['vale'])): print(l['vale'], l['par'], l['casa'], '|', l['antes_de'], l['antes_ate'], l['antes_dias'], '| junto', l['junto_de'], l['junto_ate'], l['junto_dias'], '| jan', l['janelas'], 'acervo', l['trechos_acervo'], 'novas', l['novas_no_acervo'], 'previstas', l['novas_que_a_coleta_previa'], 'p', l['p'], '| sem peso', l['sem_peso_de'], l['sem_peso_ate'], '| 5', l['regra5'], '6', l['regra6'], '|', l['motivo_antes'])
    print(collections.Counter((l['motivo_antes'] or 'passava', l['regra5'], l['regra6']) for l in L), len(A), 'valem')
