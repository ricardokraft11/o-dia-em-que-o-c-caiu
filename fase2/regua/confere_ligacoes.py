#!/usr/bin/env python3
"""Confere as ligações citadas, sem abrir /wayback (vedado a programas): pede o texto extraído da mesma captura e procura a citação letra a letra.
Entrada: dados/provas.csv (par, casa, momento, ts, url, citacao). Acrescenta: conferida (sim/não), como."""
import csv, os, re, html, sys
from rede_regua import *
n = lambda s: re.sub(r'\s+', ' ', html.unescape(s)).strip()
F = f'{AQUI}/dados/provas.csv'; L = list(csv.DictReader(open(F, encoding='utf8')))
for l in L:
    ok = 'não'; como = ''
    for u in dict.fromkeys((l['url'], l['url'].replace('https://', 'http://'), re.sub(r'^https?://(?!www\.)', 'http://www.', l['url']), re.sub(r'^https?://(?!www\.)', 'https://www.', l['url']))):
        e, c = pega(rede.u_texto(u, l['ts'])); t = n((c or b'').decode('utf8', 'replace'))
        if e == 200 and len(t) > 100:
            como = 'texto extraído da mesma captura'; ok = 'sim' if n(l['citacao']).lower() in t.lower() else 'não'; break
        como = f'sem texto extraído ({e})'
    l['conferida'], l['como'] = ok, como; print(ok, l['par'], l['casa'], l['momento'], l['ts'], l['citacao'][:70], '|', como, flush=True)
with open(F + '.tmp', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0].keys()); w.writeheader(); w.writerows(L); f.flush(); os.fsync(f.fileno())
os.replace(F + '.tmp', F)
