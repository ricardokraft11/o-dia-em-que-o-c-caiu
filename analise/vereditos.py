#!/usr/bin/env python3
"""Vereditos da leitura, uma a uma, das 200 ocorrências de dados/tabelas/amostra_200.csv (sorteio com semente fixa; ver amostra.py).
Todas as 200 são palavras portuguesas do par certo e na grafia registada. As listas abaixo marcam o que NÃO é texto corrido da redação."""
from comum import *; import csv
ETIQUETA = {1, 14, 22, 43, 101, 114, 119, 122, 127, 130, 145, 147, 151, 153, 154, 176, 181, 187, 195, 200}   # rótulo de secção, etiqueta ou estado ("Atualidade", "Redação", "Em atualização")
LEITOR = {36, 83}                                                                                        # comentário de leitor
CITACAO = {90, 173, 168}                                                                                 # palavra dentro de citação
ERRO = set()                                                                                             # par errado, nome próprio, língua estrangeira
p = f'{R}/dados/tabelas/amostra_200.csv'; L = list(csv.DictReader(open(p, encoding='utf8')))
for r in L: n = int(r['n']); r['veredito'] = 'erro' if n in ERRO else 'certo'; r['observacao'] = 'etiqueta ou rótulo' if n in ETIQUETA else 'comentário de leitor' if n in LEITOR else 'citação' if n in CITACAO else ''
with open(p + '.tmp', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0].keys()); w.writeheader(); w.writerows(L); f.flush(); os.fsync(f.fileno())
os.replace(p + '.tmp', p); print(collections.Counter((r['grafia'], r['veredito'], r['observacao']) for r in L)); print('limite inferior de 95%% da precisão: %.3f' % (.025 ** (1 / 200)))
