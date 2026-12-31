#!/usr/bin/env python3
"""Páginas do estudo principal que estavam na casa errada, por endereço: quantas e quantos trechos (consoante: antigos, novos) traziam. Lê a cópia anterior à correção. Saída: copias/2026-12-23-jeconomico/enderecos_corrigidos.csv e a tabela de MUDOU.md."""
import collections, csv, os, sqlite3, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); K = f'{R}/copias/2026-12-23-jeconomico'; sys.path.insert(0, f'{R}/coleta')
from casas import casa_certa
D = sqlite3.connect('file:' + next(p for p in (f'{K}/dados/bruto/deriva.sqlite', f'{K}/bruto/deriva.sqlite', f'{K}/dados/deriva.sqlite') if os.path.exists(p)) + '?mode=ro', uri=True)
S = collections.defaultdict(lambda: dict(paginas=0, com_palavras=0, a=0, n=0, de='9', ate='0'))
for casa, url, ts, a, n, tit in D.execute('SELECT casa,url,ts,a,n,titulo FROM pg'):
    c = casa_certa(casa, url, ts, tit)
    if c == casa: continue
    h = url.split('://', 1)[-1].split('/', 1)[0].split(':')[0].lower(); h = h[4:] if h.startswith('www.') else h
    e = next((x for x in ('semanarioeconomico.com', 'sic.sapo.pt', 'sabado.pt', 'oje.pt', 'diarioeconomico.com') if h == x or h.endswith('.' + x)), h)
    s = S[e, casa, c or '']; s['paginas'] += 1; s['com_palavras'] += (a or 0) + (n or 0) > 0; s['a'] += a or 0; s['n'] += n or 0; s['de'] = min(s['de'], ts[:8]); s['ate'] = max(s['ate'], ts[:8])
L = [dict(endereco=e, casa_antes=x, casa_agora=c or 'nenhuma', **s) for (e, x, c), s in sorted(S.items(), key=lambda i: -i[1]['paginas'])]
with open(f'{K}/enderecos_corrigidos.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, list(L[0])); w.writeheader(); w.writerows(L)
for l in L: print(l)
