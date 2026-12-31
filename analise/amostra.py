#!/usr/bin/env python3
"""Amostra aleatória de 200 ocorrências da medida principal (100 na grafia anterior, 100 na nova), com contexto largo, para leitura uma a uma.
Saída: dados/tabelas/amostra_200.csv (o veredito é preenchido à mão em analise/vereditos.py)."""
from comum import *; import csv
def sorteia(n=100, sem=20261223):
    r = random.Random(sem); o = []
    for est in 'an':
        L = DV.execute("SELECT o.casa,o.est,o.chave,o.forma,o.ts1,o.url,o.tipo,o.data,o.trecho,p.resp FROM oc o JOIN pg p ON p.casa=o.casa AND p.ts=o.ts1 AND p.url=o.url WHERE o.classe='consoante' AND o.fixo=0 AND o.est=? ORDER BY o.h,o.casa,o.ts1", (est,)).fetchall()
        L = [x for x in L if x[6] != 'artigo' or (x[7] and (dia(x[4]) - dia(x[7])).days <= 30)]
        print(est, 'universo', len(L)); o += r.sample(L, n)
    return o
if __name__ == '__main__':
    A = sorteia(); A = sorted(enumerate(A, 1), key=lambda x: x[1][9]); O = []
    for k, (casa, est, ch, f, ts, u, tp, dt, tr, rid) in A:
        t = texto(rid, u, ts); a, _, d = re.split('[«»]', tr)[:3]
        m = re.search(r'[^A-Za-zÀ-ÿ]+'.join(re.escape(x) for x in TOK.findall(a)[-3:] + [f] + TOK.findall(d)[:3]), t)
        i = t.find(f, m.start()) if m else -1
        O.append([k, casa, est, ch, f, ts, tp, dt, t[max(0, i - 160):i] + '«' + f + '»' + t[i + len(f):i + 140] if m else tr, u, liga(u, ts)])
    O.sort()
    with open(f'{R}/dados/tabelas/amostra_200.csv', 'w', newline='', encoding='utf8') as g:
        w = csv.writer(g); w.writerow('n casa grafia palavra_anterior forma instante tipo_de_pagina data_declarada contexto endereco ligacao'.split()); w.writerows(O); g.flush(); os.fsync(g.fileno())
