"""Ensaio: que maneira de perguntar traz mais trechos que contam? 2 casos x 2 palavras x 3 maneiras = 12 pedidos."""
from datas_base import *
import time
for par, casa, de, ate in (('daesh', 'sicn', '20151001', '20151231'), ('holanda', 'dn', '20201001', '20201231')):
    for nome, kw in (('sem dedup', {}), ('dedup normal', dict(dedup=2)), ('com nome do jornal', dict(extra=TERMO.get(casa, CASAS[casa][0])))):
        for l in (0, 1):
            u = pedido(par, casa, l, de, ate, **kw); t0 = time.time(); e, c = pega(u); N = json.loads(c)['estimated_nr_results'] if e == 200 else None
            T, np = le(par, [u]); v = [x for x in T if x['conta'] and x['lado'] == 'ab'[l]]; m = collections.Counter(x['motivo'] or 'conta' for x in T); tp = collections.Counter(x['tipo'] for x in v)
            print(par, casa, nome, FORMA[par][l], 'existem', N, 'vieram', np, 'contam', len(v), dict(m), dict(tp), 'dias', len({x['ts1'][:8] for x in v}), '%.1fs %dKB' % (time.time() - t0, len(c) // 1024), flush=True)
