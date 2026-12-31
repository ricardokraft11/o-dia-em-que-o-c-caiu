#!/usr/bin/env python3
"""A mesma manchete em listas diferentes tem vizinhas diferentes e conta mais de uma vez. Quanto pesa isso?
Contagem dura: no mesmo jornal e na mesma forma, juntam-se todos os trechos que tenham iguais as 2 palavras de antes OU as 2 de depois. Cada grupo conta 1, na primeira captura.
Saída: dados/dedup_forte.csv (cada par, antes e depois, nas duas contagens) e, para os achados, os recortes citados."""
from base_regua import *
from vereditos_lista import ORDEM
TOK = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:-[A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*")
def grupos(L):
    """L: (casa, lado, ts, forma, trecho). Devolve [(ts, casa, lado)] com um por grupo."""
    P = list(range(len(L)))
    def r(i):
        while P[i] != i: P[i] = P[P[i]]; i = P[i]
        return i
    V = {}
    for i, (c, l, ts, f, t) in enumerate(L):
        k = t.find('«' + f + '»'); e = TOK.findall(t[:k].lower())[-2:]; d = TOK.findall(t[k + len(f) + 2:].lower())[:2]
        for lado, w in (('e', e), ('d', d)):
            if len(w) < 2: continue
            q = (c, l, lado, *w); j = V.setdefault(q, i)
            a, b = r(i), r(j)
            if a != b: P[max(a, b)] = min(a, b)
    m = {}
    for i, x in enumerate(L): k = r(i); m[k] = min(m.get(k, x[2]), x[2])
    return [(m[i], L[i][0], L[i][1]) for i in m]
def le(par, onde='1', v=()): return C.execute(f"SELECT casa,lado,ts1,forma,trecho FROM t WHERE par=? AND conta=1 AND lado<>'c' AND casa IN ({IMP}) AND {onde} ORDER BY ts1", (par, *v)).fetchall()
def conta(G, a, b, casas=None): x = [g for g in G if a <= g[0][:len(a)] and g[0][:len(b)] <= b and (casas is None or g[1] in casas)]; n = len(x); k = sum(g[2] == 'b' for g in x); return n, k
if __name__ == '__main__':
    R = {r['par']: r for r in csv.DictReader(open(f'{AQUI}/dados/robustez.csv', encoding='utf8'))}; S = []
    def linha(nome, par, G, T, per):
        for q, a, b in per:
            n, k = conta(G, a, b); n0, k0 = conta(T, a, b); w = wilson(k, n) if n else (0, 0)
            S.append(dict(recorte=nome, par=par, periodo=q, de=a, ate=b, trechos=n0, B=k0, parte_B='%.3f' % (k0 / n0) if n0 else '', duros=n, B_duros=k, parte_B_dura='%.3f' % (k / n) if n else '', wilson_dura='%.3f a %.3f' % tuple(w)))
    for p in ORDEM:
        L = le(p); G = grupos(L); T = [(x[2], x[0], x[1]) for x in L]; r = R[p]
        linha('todos', p, G, T, [('antes', *r['antes'].split('-')), ('depois', *r['depois'].split('-'))])
        if p == 'daesh':
            for c, a, b in (('sicn', '20151114', '20151121'), ('cm', '20151126', '20151128'), ('expresso', '20151207', '20151208')):
                g = [x for x in G if x[1] == c]; t = [x for x in T if x[1] == c]; linha(NOME[c], p, g, t, [('antes', '2014', a), ('depois', b, '2026')])
            linha('todos', p, G, T, [('até 13/11/2015', '2014', '20151113'), ('14/11/2015 a 2016', '20151114', '2016')])
        if p == 'holanda': linha('todos', p, G, T, [(y, y, y) for y in ('2019', '2020', '2021')])
        if p == 'pedofilia':
            L = le(p, "(trecho LIKE '%igreja%' OR trecho LIKE '%papa %' OR trecho LIKE '%padre%' OR trecho LIKE '%bispo%' OR trecho LIKE '%vaticano%')"); linha('Igreja (aprox.)', p, grupos(L), [(x[2], x[0], x[1]) for x in L], [('antes', '2006', '2010'), ('depois', '2022', '2024')])
    grava_csv('dedup_forte.csv', S)
    for s in S: print('%-16s %-14s %-18s %5d %6s | %5d %6s %s' % (s['recorte'], s['par'], s['periodo'], s['trechos'], s['parte_B'], s['duros'], s['parte_B_dura'], s['wilson_dura']))
