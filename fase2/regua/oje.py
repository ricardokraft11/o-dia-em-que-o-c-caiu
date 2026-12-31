#!/usr/bin/env python3
"""Pedidos para apertar a data do Jornal Económico: só oje.pt, só /textsearch, 1 a cada 5 s pelo coleta/rede.py, no máximo 24 no total. Guarda em respostas_regua.sqlite; em 403 ou 429 o cliente pára tudo.
uso: oje.py pede PALAVRA DE ATE [PALAVRA DE ATE …] | conta"""
import time
from datas_base import *
MAX = 24; REG = f'{AQUI}/log/oje_pedidos.txt'
def url(q, a, b, n=100): return rede.u_busca(**{'q': q, 'siteSearch': 'oje.pt', 'from': a, 'to': b + '235959', 'maxItems': n, 'dedupValue': 100, 'snippetMaxLength': 0, 'fields': 'title,originalURL,tstamp,snippet'})
def feitos(): return open(REG).read().split('\n')[:-1] if os.path.exists(REG) else []
if __name__ == '__main__':
    if sys.argv[1] == 'conta': print(len(feitos()), 'pedidos feitos'); sys.exit()
    P = sys.argv[2:]
    for q, a, b in zip(P[::3], P[1::3], P[2::3]):
        u = url(q, a, b)
        if falta(u):
            assert len(feitos()) < MAX, 'limite de 24 pedidos'
            with open(REG, 'a') as f: f.write(u + '\n'); f.flush(); os.fsync(f.fileno())
        e, c = pega(u); j = json.loads(c) if e == 200 else {}; I = j.get('response_items', []); d = collections.Counter(i['tstamp'][:8] for i in I); print(time.strftime('%H:%M:%S'), q, a, b, 'estado', e, 'existem', j.get('estimated_nr_results'), 'vieram', len(I), dict(sorted(d.items())), len({i['originalURL'] for i in I}), 'endereços', flush=True)
    print(len(feitos()), 'pedidos feitos de', MAX)
