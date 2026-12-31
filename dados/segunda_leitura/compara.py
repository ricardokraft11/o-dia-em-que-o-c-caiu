#!/usr/bin/env python3
"""Concordância entre a primeira e a segunda leitura. Grava comparacao.md, segunda_leitura.csv e discordancias.csv. Não altera nada mais."""
import csv, glob, json, os, sys
from collections import Counter, defaultdict
D = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))) + '/dados/segunda_leitura/'
DE = {'texto da redação': 'RED', 'opinião, coluna ou blogue de autor': 'OPI', 'texto de autor convidado ou parceiro': 'CON', 'comentário de leitor': 'LEI', 'agência': 'AGE', 'autor ou texto brasileiro': 'BRA', 'citação ou documento transcrito': 'CIT',
      'vídeo ou legenda de imagem': 'VID', 'PÚBLICO na Escola (projeto para escolas)': 'ESC', 'texto de serviço do sítio (privacidade, assinaturas, ficha técnica)': 'SER', 'publicidade ou conteúdo comercial': 'PUB', 'agenda, sinopse ou programação': 'AGN',
      'nome próprio ou título de obra': 'NOM', 'sátira ou texto sobre o Acordo': 'AO', 'erro de medida': 'ERR', 'não se consegue dizer': 'IND',
      'opinião ou crónica': 'OPI', 'blogue': 'BLO', 'texto fixo do sítio': 'FIX', 'nome próprio': 'NOM', 'documento ou discurso do Estado': 'EST', 'outro (agenda, citação, documento)': 'OUT', 'outra': 'OUT'}
def le(p):
    r = {}
    for f in sorted(glob.glob(D + f'respostas/{p}_*.tsv')):
        for l in open(f, encoding='utf8'):
            c = [x.strip() for x in l.rstrip('\n').split('\t')]
            if len(c) >= 2 and c[0][:1] == p and c[0][1:].isdigit(): r[int(c[0][1:])] = c[1:]
    return r
def kappa(par):
    n = len(par); po = sum(a == b for a, b in par) / n; A = Counter(a for a, _ in par); B = Counter(b for _, b in par); pe = sum(A[k] * B[k] for k in A) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else 1
out = ['# Segunda leitura: comparação', '']; tudo = []; disc = []
G = json.load(open(D + 'gabarito/A.json')); R = le('A'); t = defaultdict(Counter)
for i, g in enumerate(G, 1):
    if i in R: t[g['origem']][R[i][0].upper()] += 1; tudo.append(['A', i, g['origem'], g['certo'], R[i][0].upper(), (R[i][1] if len(R[i]) > 1 else ''), (R[i][2] if len(R[i]) > 2 else '')])
    if i in R and g['certo'] != R[i][0].upper(): disc.append(tudo[-1])
out += [f'## A: o caso é válido? ({len(R)} de {len(G)} lidos)', '| Grupo | S | N | D |', '|---|---|---|---|'] + [f"| {k} | {t[k]['S']} | {t[k]['N']} | {t[k]['D']} |" for k in t] + ['']
for p, nome in (('B', 'Público e P3'), ('C', 'restos das outras casas')):
    G = json.load(open(D + f'gabarito/{p}.json')); R = le(p); par = []; conf = Counter()
    for i, g in enumerate(G, 1):
        if i not in R: continue
        a, b = DE[g['origem']], R[i][0].upper(); par.append((a, b)); conf[(a, b)] += 1; l = [p, i, '', a, b, (R[i][1] if len(R[i]) > 1 else ''), (R[i][2] if len(R[i]) > 2 else '')]; tudo.append(l)
        if a != b: disc.append(l)
    if not par: continue
    po, k = kappa(par); sem = [(a, b) for a, b in par if 'IND' not in (a, b)]; po2, k2 = kappa(sem); red = [(a == 'RED', b == 'RED') for a, b in par]; po3, k3 = kappa(red)
    out += [f'## {p}: quem escreveu? {nome} ({len(par)} de {len(G)} lidos)', f'- Concordância bruta {100*po:.1f}%; kappa de Cohen {k:.2f}.', f'- Sem os indecidíveis de qualquer dos lados: {100*po2:.1f}% de {len(sem)}; kappa {k2:.2f}.',
            f'- Só a pergunta "é da redação?": {100*po3:.1f}%; kappa {k3:.2f}. Primeira leitura: {sum(a for a,_ in red)}; segunda: {sum(b for _,b in red)}; as duas: {sum(a and b for a,b in red)}.', '', '| Primeira | Segunda | Casos |', '|---|---|---|'] + [f'| {a} | {b} | {n} |' for (a, b), n in conf.most_common() if a != b][:25] + ['']
open(D + 'comparacao.md', 'w', encoding='utf8').write('\n'.join(out) + '\n')
for f, L in (('segunda_leitura.csv', tudo), ('discordancias.csv', disc)):
    w = csv.writer(open(D + f, 'w', encoding='utf8', newline='')); w.writerow(['pacote', 'n', 'grupo', 'primeira', 'segunda', 'tipo_ou_confianca', 'nota']); w.writerows(L)
print('\n'.join(out))
