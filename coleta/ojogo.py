#!/usr/bin/env python3
"""O Jogo antes de julho de 2012: a busca não devolve texto; pede-se o texto extraído de uma captura da página inicial por quinzena (2010-2012)."""
import json, sys, time
from rede import *
def capturas():
    o = {}
    for a in ('ojogo.pt', 'ojogo.sapo.pt'):
        for i in json.loads(guardado(u_versoes(a, '20050101', '20261231235959', 10000))[1])['response_items']:
            if '20100101' <= i['tstamp'][:8] <= '20120731': o.setdefault(i['tstamp'][:8], (i['originalURL'], i['tstamp']))
    return o
def escolhe(o):
    v = []; u = ''
    for d in sorted(o):
        q = d[:6] + ('a' if d[6:] < '16' else 'b')
        if q != u: v.append(o[d]); u = q
    return v
if __name__ == '__main__':
    o = capturas(); v = escolhe(o); print(len(o), 'dias', len(v), 'escolhidos', sorted(o)[:3], sorted(o)[-3:], flush=True)
    if len(sys.argv) > 1:
        for x in v: e, c = pega(u_texto(*x)); print(time.strftime('%H:%M:%S'), x, e, len(c), flush=True)
        print('FIM', flush=True)
