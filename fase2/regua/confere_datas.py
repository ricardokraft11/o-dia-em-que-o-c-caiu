#!/usr/bin/env python3
"""Confere a coleta das datas sem pedir nada: cada pedido da fila original está guardado, com estado 200, JSON que se lê, dentro das datas e do jornal pedidos?
A fila é a do lançamento (14h07 de 23/12/2026): sai de dados/antes_leitura2/trocas_final.csv, não do trocas_final.csv de agora. Saída: dados/datas_coleta.csv (uma linha por pedido)."""
import collections, sys, urllib.parse
from datas_base import *
import coleta_datas as cd
_o = cd.AQUI; ORIG = f'{AQUI}/dados/antes_leitura2/trocas_final.csv'
import importlib.util, datas_base
_s = importlib.util.spec_from_file_location('casas_antes', f'{AQUI}/../../copias/2026-12-23-jeconomico/coleta/casas.py'); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); CASAS_ANTES = _m.CASAS      # a lista de endereços por jornal que estava em uso às 14h07
def pedido_original(*a, **k):
    g = datas_base.CASAS; datas_base.CASAS = CASAS_ANTES
    try: return pedido(*a, **k)
    finally: datas_base.CASAS = g
def fila_original():
    cd.AQUI = '/dev/null'      # não se usa o caminho de agora
    R = [r for r in csv.DictReader(open(ORIG, encoding='utf8')) if r['par'] not in cd.FORA_PARES and r['situacao'].startswith('trocou') and r['sentido'] == 'A para B']
    for r in R: r['boa'] = int(r['largura_dias']) <= 62
    R.sort(key=lambda r: (not (r['boa'] and r['par'] == 'daesh' and r['casa'] in ('sicn', 'cm')), not r['boa'], cd.PRIMEIRO.index(r['par']) if r['par'] in cd.PRIMEIRO else 99, int(r['largura_dias']))); cd.AQUI = _o; return R
if __name__ == '__main__':
    R = fila_original(); v = {}; L = []; c = collections.Counter()
    for r in R:
        for (a, b), i in ((j, i) for j in janelas(r['intervalo_de'], r['intervalo_ate']) for i in (0, 1)):
            u = pedido_original(r['par'], r['casa'], i, a, b, dedup=2)
            if u in v: c['pedido igual ao de outra troca'] += 1; continue
            v[u] = 1; g = do_estudo(u) or rede.guardado(u)
            if not g: c['falta'] += 1; print('FALTA', u[:200]); continue
            x = dict(par=r['par'], casa=r['casa'], lado='AB'[i], de=a, ate=b, estado=g[0], bytes=len(g[1]), paginas=0, distintas=0, fora_do_jornal=0, fora_das_datas=0, sem_texto=0, cheio=0)
            if g[0] == 200:
                try: it = json.loads(g[1])['response_items']
                except Exception as e: c['JSON que não se lê'] += 1; print('JSON', u[:160], e); it = []
                h = [q for q in CASAS_ANTES[r['casa']][2] if '/' not in q]; dono = lambda w: any((s := urllib.parse.urlsplit(w).netloc.split(':')[0].lower().removeprefix('www.')) == q or s.endswith('.' + q) for q in h)
                x.update(paginas=len(it), distintas=len({(k['originalURL'], k['tstamp']) for k in it}), fora_do_jornal=sum(not dono(k['originalURL']) for k in it), fora_das_datas=sum(not a <= k['tstamp'][:8] <= b for k in it), sem_texto=sum(not k.get('snippet') for k in it), cheio=int(len(it) >= 100))
            c[f'estado {g[0]}'] += 1; c['vazia'] += not x['paginas']; c['cheia (100)'] += x['cheio']; c['páginas'] += x['paginas']; c['repetidas na mesma resposta'] += x['paginas'] - x['distintas']; c['fora do jornal'] += x['fora_do_jornal']; c['fora das datas'] += x['fora_das_datas']; c['sem texto'] += x['sem_texto']; L.append(x)
    print('trocas', len(R), 'pedidos diferentes', len(v)); print(dict(c))
    with open(f'{AQUI}/dados/datas_coleta.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0]); w.writeheader(); w.writerows(L); f.flush(); os.fsync(f.fileno())
