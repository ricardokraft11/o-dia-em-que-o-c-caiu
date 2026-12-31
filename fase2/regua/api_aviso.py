#!/usr/bin/env python3
"""Palavra livre: dá para avisar, só com o que a API devolve, que a contagem está inchada por menus?
Um pedido por forma traz a contagem por ano E até 100 excertos. Em cada excerto vê-se se a forma está em frase (vizinha em minúscula).
uso: api_aviso.py corre | tabela     Saída: dados/api_aviso.csv"""
import collections, csv, html, json, os, re, sys, time
from rede_regua import *
from casas import CASAS
from api_pares import FORMAS
PARES = ['kiev', 'holanda', 'qatar', 'birmania', 'daesh', 'drone', 'hacker', 'clima', 'covid', 'champions', 'blogue', 'incendios', 'penalti', 'fakenews']; CS = ['publico', 'dn', 'jn', 'record', 'rr', 'observador']
W = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:-[A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*")
def url(p, l, c): return busca('"%s"' % FORMAS[p][l], [h for h in CASAS[c][2] if '/' not in h], maxItems=100, snippetMaxLength=300, dedupField='url', dedupValue=1, fields='title,originalURL,tstamp,snippet')
def frase(sn, forma):
    """(em frase, visto) nas ocorrências da forma dentro do excerto."""
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', sn))); f = n = 0
    for m in re.finditer(r'(?<![\w-])' + re.escape(forma) + r'(?![\w-])', t, re.I):
        e = W.findall(t[max(0, m.start() - 60):m.start()]); d = W.findall(t[m.end():m.end() + 60]); n += 1
        f += bool((e and e[-1][0].islower()) or (d and d[0][0].islower()))
    return f, n
if __name__ == '__main__':
    T = [(p, c, l) for p in PARES for c in CS for l in (0, 1)]
    if sys.argv[1] == 'corre':
        F = [x for x in T if falta(url(x[0], x[2], x[1]))]; print('faltam', len(F), flush=True)
        for k, (p, c, l) in enumerate(F): r = conta(url(p, l, c)); print(time.strftime('%H:%M:%S'), k + 1, p, c, l, r and (r[0], len(r[2]['response_items'])), flush=True)
    L = []
    for p, c, l in T:
        g = rede.guardado(url(p, l, c))
        if not g: continue
        j = json.loads(g[1]); f = n = 0; vistos = collections.Counter()
        for i in j['response_items']: a, b = frase(i.get('snippet') or '', FORMAS[p][l]); f += a; n += b
        L.append(dict(par=p, casa=c, forma=FORMAS[p][l], lado='ab'[l], capturas=j['estimated_nr_results'], excertos=len(j['response_items']), ocorrencias_vistas=n, em_frase=f, parte_em_frase='%.3f' % (f / n) if n else ''))
    with open(f'{AQUI}/dados/api_aviso.csv', 'w', newline='', encoding='utf8') as h: w = csv.DictWriter(h, L[0].keys()); w.writeheader(); w.writerows(L); h.flush(); os.fsync(h.fileno())
    print('FIM linhas', len(L), flush=True)
