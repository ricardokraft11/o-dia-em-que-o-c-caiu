#!/usr/bin/env python3
"""Buscas dirigidas (ficam fora da base estatística: usam snippetMaxLength diferente de 0).
1) anúncios: páginas de cada casa que falam do Acordo Ortográfico; 2) fato/facto e hipercorreções, por expressão."""
import json, sys, time
from rede import *
from casas import CASAS
from fila import PRIM, SEG, ALVO
def alvo(c): return ALVO.get(c, ','.join(CASAS[c][2]))
def anuncio(c, de='20080101', ate='20161231235959', q='"Acordo Ortográfico"', n=100):
    return u_busca(q=q, siteSearch=alvo(c), **{'from': de, 'to': ate}, maxItems=n, dedupValue=1, dedupField='url', snippetMaxLength=100000, fields='title,originalURL,tstamp,snippet')
EXPR = ['"fato consumado"','"fato é"','"fato histórico"','"fato político"','"fato novo"','"fato inédito"']   # o índice ignora de/o/que/pelo
def expr(c, q, de='20060101', ate='20261231235959', n=200):
    k = dict(q=q, maxItems=n, dedupValue=1, dedupField='url', snippetMaxLength=700, timeline='true', fields='title,originalURL,tstamp,collection,snippet'); k.update({'from': de, 'to': ate})
    if c: k['siteSearch'] = alvo(c)
    return u_busca(**k)
HIP = ['contato','contatos','impato','impatos','convição','convições','fição','compato','intato','adeto','adetos','corrução','corruto','batérias','rétil','invito','erução','interrução','núcias','egício','oção','oções','frição','sução','eucalito','patos','ténico','fatual','rato','abruto','inteletual','inteletuais','caráter','carater','aministia','sutil','súdito','anistia']
def fato(c): return expr(c, 'fato', de='20100101', ate='20161231235959', n=500)
def lista():
    for c in PRIM: yield 'anuncio', c, anuncio(c)
    for c in PRIM: yield 'fato', c, fato(c)
    for q in EXPR: yield 'fato', q, expr(None, q, n=200)
    for h in HIP: yield 'hiper', h, expr(None, '"%s"' % h, de='20090101', n=100)
    for c in SEG: yield 'anuncio', c, anuncio(c)
if __name__ == '__main__':
    for t, c, u in lista():
        if guardado(u) or not reserva(u): continue
        e, b = pega(u)
        try: d = json.loads(b); print(time.strftime('%H:%M:%S'), t, c, e, d.get('estimated_nr_results'), len(d['response_items']), flush=True)
        except Exception as x: print(t, c, e, repr(x)[:80], flush=True)
    print('FIM', flush=True)
