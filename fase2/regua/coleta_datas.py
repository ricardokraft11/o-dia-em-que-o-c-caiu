#!/usr/bin/env python3
"""Coleta para apertar as datas das trocas (ORDEM-2.md, ponto 2). Só /textsearch, só pelo coleta/rede.py (1 pedido a cada 5 s entre todos os programas), retomável: o que está guardado não se repete.
Para cada troca: as duas palavras, em 12 janelas seguidas centradas no intervalo atual (trimestres; semestres quando o intervalo passa de três anos).
Primeiro as 6 trocas que já têm data boa, que servem de prova; depois as 92.
uso: coleta_datas.py plano | corre K N   (trabalhador K de N)"""
import time
from datas_base import *
PARA = f'{AQUI}/log/PAREI_DATAS'
FORA_PARES = {'ligaeuropa', 'ipma', 'aima'}; PRIMEIRO = ['daesh', 'holanda', 'pedofilia', 'deficientes', 'neerlandes', 'kiev']
def trocas():
    R = [r for r in csv.DictReader(open(f'{AQUI}/dados/trocas_final.csv', encoding='utf8')) if r['par'] not in FORA_PARES and r['situacao'].startswith('trocou') and r['sentido'] == 'A para B']
    for r in R: r['boa'] = int(r['largura_dias']) <= 62
    R.sort(key=lambda r: (not (r['boa'] and r['par'] == 'daesh' and r['casa'] in ('sicn', 'cm')), not r['boa'], PRIMEIRO.index(r['par']) if r['par'] in PRIMEIRO else 99, int(r['largura_dias']))); return R
def pedidos(r): return [pedido(r['par'], r['casa'], l, a, b, dedup=2) for a, b in janelas(r['intervalo_de'], r['intervalo_ate']) for l in (0, 1)]
def fila():
    v = set()
    for r in trocas():
        for u in pedidos(r):
            if u not in v: v.add(u); yield r, u
if __name__ == '__main__':
    F = list(fila())
    if sys.argv[1] == 'plano':
        R = trocas(); print('trocas', len(R), 'com data boa', sum(r['boa'] for r in R), 'pedidos', len(F), 'faltam', sum(falta(u) for _, u in F)); print([(r['par'], r['casa']) for r in R[:12]]); sys.exit()
    k, n = int(sys.argv[2]), int(sys.argv[3]); print(time.strftime('%H:%M:%S'), 'começa', k, 'de', n, 'faltam', sum(falta(u) for _, u in F), flush=True)
    for i, (r, u) in enumerate(F):
        if i % n != k or not falta(u): continue
        if os.path.exists(PARA): print('paro: o outro trabalhador foi recusado', flush=True); sys.exit(3)
        t0 = time.time()
        try: e, c = pega(u)
        except SystemExit as x: open(PARA, 'w').write(f'{time.ctime()} saída {x.code}\n'); raise
        print(time.strftime('%H:%M:%S'), i + 1, '/', len(F), r['par'], r['casa'], e, '%dKB %.1fs' % (len(c) // 1024, time.time() - t0), flush=True)
    print(time.strftime('%H:%M:%S'), 'FIM', k, flush=True)
