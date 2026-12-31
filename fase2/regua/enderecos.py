#!/usr/bin/env python3
"""Cada endereço de cada casa do estudo principal é mesmo dessa casa? Compara, por semestre, a grafia de cada endereço com a do resto da casa, e refaz a virada sem ele.
Só lê (deriva.sqlite). Saída: dados/enderecos_semestre.csv, dados/enderecos.csv"""
import collections, csv, os, sqlite3, sys, urllib.parse
A = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(A)); sys.path.insert(0, f'{R}/analise')
from viradas_final import *
B = sqlite3.connect(f'file:{sys.argv[1] if len(sys.argv) > 1 else R + "/dados/bruto/deriva.sqlite"}?mode=ro', uri=True)
def host(u): h = urllib.parse.urlsplit(u).netloc.split(':')[0].lower(); return h[4:] if h.startswith('www.') else h
S = collections.defaultdict(lambda: [0, 0, 0]); T = collections.defaultdict(lambda: [0, 0, 0, '9', '0'])
for c, u, ts, a, n in B.execute('SELECT casa,url,ts,a,n FROM pg'):
    h = host(u); k = c, h, ts[:4] + ('-1' if ts[4:6] <= '06' else '-2'); s = S[k]; s[0] += 1; s[1] += a; s[2] += n; t = T[c, h]; t[0] += 1; t[1] += a; t[2] += n; t[3] = min(t[3], ts[:8]); t[4] = max(t[4], ts[:8])
O = []; F = collections.defaultdict(list)
for (c, h, y), (p, a, n) in sorted(S.items()):
    o = [sum(v[i] for (c2, h2, y2), v in S.items() if c2 == c and y2 == y and h2 != h) for i in (1, 2)]; q = lambda a, n: n / (a + n) if a + n >= 20 else None; x, z = q(a, n), q(*o)
    O.append(dict(casa=c, endereco=h, semestre=y, paginas=p, antigas=a, novas=n, parte_nova='' if x is None else '%.3f' % x, resto_antigas=o[0], resto_novas=o[1], parte_nova_resto='' if z is None else '%.3f' % z, diferenca='' if x is None or z is None else '%.3f' % (x - z)))
    if x is not None and z is not None and abs(x - z) >= .25: F[c, h].append(f'{y}: {round(100 * x)}% de {a + n} contra {round(100 * z)}% de {sum(o)}')
def grava_csv(n, L):
    with open(f'{A}/dados/{n}', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0].keys()); w.writeheader(); w.writerows(L)
grava_csv('enderecos_semestre.csv', O)
W = {r['casa']: r for r in csv.DictReader(open(f'{R}/dados/tabelas/viradas.csv', encoding='utf8'))}; L = []
for (c, h), (p, a, n, d1, d2) in sorted(T.items(), key=lambda x: (x[0][0], -x[1][0])):
    w = W.get(c, {}); v0, v1 = w.get('ultima_captura_anterior'), w.get('primeira_captura_nova'); an = dn = ta = td = 0
    if v1:
        i, j = mais(v1, -270), mais(v1, 270)
        for c2, u, ts, x, y in B.execute('SELECT casa,url,ts,a,n FROM pg WHERE casa=? AND ts>=? AND ts<=?', (c, i, j + '9')):
            t = ts[:8] >= v1; ta += (x + y) * (not t); td += (x + y) * t
            if host(u) == h: an += (x + y) * (not t); dn += (x + y) * t
    L.append(dict(casa=c, nome=CASAS[c][0], endereco=h, paginas=p, antigas=a, novas=n, de=d1, ate=d2, virada=v1 or '', parte_do_lado_antigo='%.2f' % (an / ta) if ta else '', parte_do_lado_novo='%.2f' % (dn / td) if td else '', semestres_diferentes=' | '.join(F.get((c, h), []))))
grava_csv('enderecos.csv', L)
for l in L:
    if l['semestres_diferentes'] or (l['virada'] and abs(float(l['parte_do_lado_antigo'] or 0) - float(l['parte_do_lado_novo'] or 0)) >= .5): print(l['casa'], l['endereco'], l['paginas'], l['de'], l['ate'], 'virada', l['virada'], 'lados', l['parte_do_lado_antigo'], l['parte_do_lado_novo'], '|', l['semestres_diferentes'][:400])
print(len(T), 'endereços em', len({c for c, _ in T}), 'casas')
