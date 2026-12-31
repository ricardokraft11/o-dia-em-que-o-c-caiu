#!/usr/bin/env python3
"""Tabela das viradas: dados/tabelas/viradas.csv (texto do dia) + data em que o texto fixo (menus) virou."""
from comum import *; import csv
def mensal(s):
    m = collections.OrderedDict()
    for k, a, n in s: x = m.setdefault(k[:6], [0, 0]); x[0] += a; x[1] += n
    return m
def uma(casa):
    s = serie(casa); cap = serie(casa, ('capa', 'secao'))
    if sum(a + n for _, a, n in cap) > 300: s = cap; base = 'capas'
    else: base = 'capas+artigos'
    if len(s) < 6: return None
    g = degrau(s); m = mensal(s)
    if not g: return dict(casa=casa, base=base, dias=len(s), situacao='sem virada', mensal=m)
    # aperta o ajuste numa janela de +-270 dias em redor do primeiro degrau (evita que anos distantes mandem)
    w = [x for x in s if mais(g[1], -270) <= x[0] <= mais(g[1], 270)]
    g2 = degrau(w) if len(w) > 8 else None; g = g2 or g; ic = boot(w if g2 else s)
    antes, na = share(s, mais(g[1], -60), g[0]); dep, nd = share(s, g[1], mais(g[1], 60))
    return dict(casa=casa, base=base, dias=len(s), vespera=g[0], dia=g[1], ic=ic, antes=antes, n_antes=na, depois=dep, n_depois=nd, situacao='', mensal=m)
if __name__ == '__main__':
    for c in sys.argv[1:] or [r[0] for r in DV.execute('SELECT DISTINCT casa FROM pg')]:
        v = uma(c)
        if not v: print(c, 'poucos dados'); continue
        a = {}
        for k, (x, y) in v['mensal'].items(): z = a.setdefault(k[:4], [0, 0]); z[0] += x; z[1] += y
        print(f"{c:11} {v['base'][:5]} d={v['dias']}", v.get('vespera'), '->', v.get('dia'), 'IC', v.get('ic'), 'antes %s/%s depois %s/%s' % (None if v.get('antes') is None else round(v['antes'], 2), v.get('n_antes'), None if v.get('depois') is None else round(v['depois'], 2), v.get('n_depois')), ' '.join(f"{y[2:]}:{round(100*q/(p+q))}" for y, (p, q) in sorted(a.items()) if p + q > 9))
