#!/usr/bin/env python3
"""A segunda coleta desmente alguma data que está na página? Só pode enfraquecer um veredito.
O peso exagera as palavras que estão em menus (a busca conta cada captura) e, sem peso, tudo puxa para metade (cada palavra traz no máximo 100 páginas por pedido). A parte verdadeira fica entre as duas contas.
Uma data está desmentida quando, juntando acervo e coleta, a parte da palavra nova falha do MESMO lado com as duas contas: mais de 35% antes do intervalo, ou menos de 65% depois dele, com 20 trechos novos ou mais desse lado, e quando esse limite fica fora do intervalo de 95% (Wilson) da conta mais favorável à data. Só se olha para os meses em que houve coleta.
Desmentida a data, a troca só continua dita se o acervo a mostrar fora desses meses: 8 trechos ou mais, com 35% ou menos antes da coleta (se falhou antes) ou 65% ou mais depois dela (se falhou depois). Senão o jornal volta às outras regras de exporta_pagina.py.
Quando a troca vista só nos trechos novos cai toda antes ou toda depois do intervalo da página, com peso e sem peso, as duas coletas não se tocam: o intervalo passa a cobrir as duas (colunas novo_de e novo_ate).
Saída: dados/datas_desmentidas.csv (todas as trocas com data na página; colunas desmentida e ainda_trocou)."""
from datas_novas import *
def olha(r):
    O, N = junta(r['par'], r['casa'])
    if not N: return r, None
    J = [x for b in NB for x in b.execute('SELECT DISTINCT de,ate FROM q WHERE par=? AND casa=?', (r['par'], r['casa']))]; ini, fim = min(j[0] for j in J), max(j[1] for j in J); fora = [[x[1] == 'b' for x in O if x[0] < ini], [x[1] == 'b' for x in O if x[0] > fim]]; O = [x for x in O if ini <= x[0] <= fim]; E = escala(N); U = [(t, l, 1, p) for t, l, w, p in N]
    def q(X, a, b): s = [x for x in X if a <= x[0] <= b]; w = sum(x[2] for x in s); return sum(x[2] for x in s if x[1] == 'b') / w if w else None
    antes = ('0', soma(r['antes_de'], -1)); dep = (soma(r['antes_ate'], 1), '9'); n = lambda X, k: sum(k[0] <= x[0] <= k[1] for x in X)
    return r, dict(ini=ini, fim=fim, n_antes_da_coleta=len(fora[0]), nova_antes_da_coleta=sum(fora[0]) / len(fora[0]) if fora[0] else None, n_depois_da_coleta=len(fora[1]), nova_depois_da_coleta=sum(fora[1]) / len(fora[1]) if fora[1] else None, **{f'{nome}_{m}': v for nome, k in (('antes', antes), ('depois', dep)) for m, v in dict(n_acervo=n(O, k), n_novos=n(N, k), acervo=q(O, *k), peso=q(O + E, *k), sempeso=q(O + U, *k)).items()})
def wilson(p, n, z=1.96): c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return c - h, c + h
def soma(d, k): return (D.date(int(d[:4]), int(d[4:6]), int(d[6:8])) + D.timedelta(k)).strftime('%Y%m%d')
if __name__ == '__main__':
    V = {}
    for p in ORDEM:
        for j in json.load(open(f'{AQUI}/copias/2026-12-23-etapa3/palavras_dados/{p}.json', encoding='utf8'))['jornais']: V[p, j['casa']] = j['veredito']
    T = [r for r in csv.DictReader(open(f'{AQUI}/dados/datas_todas.csv', encoding='utf8')) if V[r['par'], r['casa']]['tipo'] in ('datado', 'intervalo')]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(olha, T, chunksize=4))
    L = []; f = lambda v: '' if v is None else '%.3f' % v if isinstance(v, float) else v
    for r, m in R:
        if m is None: print(r['par'], r['casa'], V[r['par'], r['casa']]['texto'], '| sem coleta'); continue
        na, nd = m['antes_n_novos'] + m['antes_n_acervo'], m['depois_n_novos'] + m['depois_n_acervo']; ma = m['antes_n_novos'] >= 20 and wilson(min(m['antes_peso'], m['antes_sempeso']), na)[0] > .35; md = m['depois_n_novos'] >= 20 and wilson(max(m['depois_peso'], m['depois_sempeso']), nd)[1] < .65
        fa = m['n_antes_da_coleta'] >= 8 and m['nova_antes_da_coleta'] <= .35; fd = m['n_depois_da_coleta'] >= 8 and m['nova_depois_da_coleta'] >= .65
        i, j = r['antes_de'], r['antes_ate']; P = [(r[k + '_de'], r[k + '_ate']) for k in ('novos', 'sem_peso') if r[k + '_de']]; longe = not (ma or md) and r['novos_de'] and (all(b < i for a, b in P) or all(a > j for a, b in P)); novo = (min(i, r['novos_de']), max(j, r['novos_ate'])) if longe else ('', '')
        L.append(dict(par=r['par'], casa=r['casa'], jornal=r['jornal'], tipo=V[r['par'], r['casa']]['tipo'], texto=V[r['par'], r['casa']]['texto'], intervalo_de=r['antes_de'], intervalo_ate=r['antes_ate'], **{k: f(v) for k, v in m.items()}, desmentida='antes e depois' if ma and md else 'antes' if ma else 'depois' if md else 'não se tocam' if longe else '', novo_de=novo[0], novo_ate=novo[1], ainda_trocou='' if not (ma or md) else 'sim' if (fa or not ma) and (fd or not md) else 'não'))
    grava_csv('datas_desmentidas.csv', L)
    for l in sorted(L, key=lambda l: l['desmentida'] == ''): print(l['desmentida'] or 'ok', '|', l['par'], l['casa'], '|', l['texto'], '| antes: acervo', l['antes_acervo'], l['antes_n_acervo'], 'peso', l['antes_peso'], 'sem', l['antes_sempeso'], 'n', l['antes_n_novos'], '| depois: acervo', l['depois_acervo'], l['depois_n_acervo'], 'peso', l['depois_peso'], 'sem', l['depois_sempeso'], 'n', l['depois_n_novos'], *(('| fora: antes', l['nova_antes_da_coleta'], l['n_antes_da_coleta'], 'depois', l['nova_depois_da_coleta'], l['n_depois_da_coleta'], 'ainda trocou:', l['ainda_trocou']) if l['ainda_trocou'] else ('| passa a', l['novo_de'], l['novo_ate']) if l['novo_de'] else ()))
