"""Quantos trechos há de cada forma, por par, só na imprensa. Saída: dados/pares_volume.csv"""
from base_regua import *
L = []
for p in P:
    r = {l: n for l, n in C.execute(f"SELECT lado,count(*) FROM t WHERE par=? AND conta=1 AND casa IN ({IMP}) GROUP BY 1", (p['id'],))}
    an = collections.defaultdict(lambda: [0, 0])
    for y, l, n in C.execute(f"SELECT substr(ts1,1,4),lado,count(*) FROM t WHERE par=? AND conta=1 AND lado<>'c' AND casa IN ({IMP}) GROUP BY 1,2", (p['id'],)): an[y][l == 'b'] += n
    cs = collections.Counter(); cs.update({c: n for c, n in C.execute(f"SELECT casa,count(*) FROM t WHERE par=? AND conta=1 AND lado<>'c' AND casa IN ({IMP}) GROUP BY 1", (p['id'],))})
    L.append(dict(par=p['id'], grupo=p['grupo'], A=p['A'], B=p['B'], C=p['C'] or '', trechos_A=r.get('a', 0), trechos_B=r.get('b', 0), trechos_C=r.get('c', 0), casas_com_30=sum(n >= 30 for n in cs.values()), por_ano=' '.join('%s:%d%%(%d)' % (y[2:], round(100 * b / (a + b)), a + b) for y, (a, b) in sorted(an.items()))))
grava_csv('pares_volume.csv', L)
for l in L: print('%-14s %-22s %-26s %6d %6d %5d casas30=%2d %s' % (l['par'], l['A'][:22], l['B'][:26], l['trechos_A'], l['trechos_B'], l['trechos_C'], l['casas_com_30'], l['por_ano']))
