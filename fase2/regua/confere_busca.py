#!/usr/bin/env python3
"""Segunda via de conferência, para as ligações cujo texto extraído deu 404: pergunta à busca pela mesma captura (jornal, segundo exato) e lê o que ela devolve.
Guarda também a ligação que o próprio Arquivo.pt dá para a captura (linkToArchive). Só muda as linhas ainda não conferidas de dados/provas.csv."""
import csv, html, json, os, re
from rede_regua import *
from casas import CASAS
n = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s or ''))).strip().lower()
F = f'{AQUI}/dados/provas.csv'; L = list(csv.DictReader(open(F, encoding='utf8')))
for l in L:
    if l.get('conferida') == 'sim': continue
    chave = max(re.findall(r'[\wÀ-ÿ]+', l['citacao']), key=len)
    u = busca('"%s"' % chave, [h for h in CASAS[l['casa']][2] if '/' not in h], maxItems=50, timeline=None, dedupValue=-1, snippetMaxLength=100000, **{'from': l['ts'], 'to': l['ts'], 'fields': 'originalURL,tstamp,snippet,linkToArchive'})
    e, c = pega(u); I = json.loads(c)['response_items'] if e == 200 else []
    a = [i for i in I if i['tstamp'] == l['ts'] and n(l['citacao']) in n(i.get('snippet'))]
    if a: b = ([i for i in a if i['originalURL'] == l['url']] or a)[0]; l['conferida'], l['como'], l['ligacao'] = 'sim', 'busca pela mesma captura', b['linkToArchive']
    else: l['conferida'], l['como'] = 'não', f'nem texto nem busca ({e}, {len(I)} respostas)'
    print(l['conferida'], l['casa'], l['ts'], l['citacao'], '|', l['ligacao'], flush=True)
with open(F + '.tmp', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0].keys()); w.writeheader(); w.writerows(L); f.flush(); os.fsync(f.fileno())
os.replace(F + '.tmp', F)
