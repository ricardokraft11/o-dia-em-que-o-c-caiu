#!/usr/bin/env python3
"""Lê as buscas de adoção/recusa (coleta/buscas2.py) e mostra as frases em que a casa e o Acordo aparecem juntos."""
from comum import *; import buscas2
CH = re.compile(r'(adop?t|aplica|passa(m|rá|ram|r)? a|segu(e|ir|em)|recus|rejeit|não vai|continua|mantém|manter|escrev|grafia|ortografia)', re.I)
for k in sys.argv[1:] or buscas2.Q:
    r = rede.guardado(buscas2.u(k))
    if not r or r[0] != 200: print('##', k, 'sem resposta'); continue
    print('##', k, buscas2.Q[k]); v = set()
    for i in json.loads(r[1])['response_items']:
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', i.get('snippet') or '')))
        for m in re.finditer(r'[Aa]cordo [Oo]rtogr', t):
            f = t[max(0, m.start() - 130):m.end() + 130]
            if not CH.search(f) or f[60:140] in v: continue
            v.add(f[60:140]); print(' ', i['tstamp'][:8], (i.get('title') or '')[:60], '|', f, '|', i['originalURL'][:90]); break
