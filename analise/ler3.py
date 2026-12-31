#!/usr/bin/env python3
"""Mostra, numa busca de coleta/buscas3.py, as frases com «acordo ortográfico» (sem repetir)."""
from comum import *; import buscas3
def ler(k, filtro=None, n=40, m1=160, m2=220):
    r = rede.guardado(buscas3.u(k)); v = set()
    if not r or r[0] != 200: print('##', k, 'sem resposta'); return
    for i in sorted(json.loads(r[1])['response_items'], key=lambda i: i['tstamp']):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', i.get('snippet') or '')))
        for m in re.finditer(r'(?i)acordo ortogr', t):
            f = t[max(0, m.start() - m1):m.end() + m2]; c = re.sub(r'\W', '', f[m1-40:m1+60]).lower()
            if c in v or (filtro and not re.search(filtro, f, re.I)): continue
            v.add(c); print(' ', i['tstamp'][:12], (i.get('title') or '')[:50], '|', f, '|', i['originalURL'][:110])
            if len(v) >= n: return
if __name__ == '__main__': ler(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, int(sys.argv[3]) if len(sys.argv) > 3 else 40)
