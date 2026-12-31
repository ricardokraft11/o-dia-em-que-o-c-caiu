#!/usr/bin/env python3
"""Os números soltos citados em ACHADOS-REGUA.md que não estão noutra tabela, e quem continua com a forma antiga (só jornais com 8 ou mais trechos no período recente).
Saída: dados/numeros_achados.csv e dados/ficam_com_a.csv"""
from base_regua import *
from vereditos_lista import ORDEM
B = f"par=? AND conta=1 AND lado<>'c' AND casa IN ({IMP})"; L = []
def soma(nome, par, onde='1', *v):
    a, b = C.execute(f"SELECT sum(lado='a'),sum(lado='b') FROM t WHERE {B} AND {onde}", (par, *v)).fetchone(); a = a or 0; b = b or 0
    w = wilson(b, a + b) if a + b else (0, 0)
    L.append(dict(numero=nome, par=par, A=a, B=b, parte_B='%.4f' % (b / (a + b)) if a + b else '', wilson='%.3f a %.3f' % tuple(w))); return a, b
def anos(par, casa=None, de=2006, ate=2026):
    for y in range(de, ate + 1):
        o = "substr(ts1,1,4)=?" + (" AND casa=?" if casa else ''); soma(f"{NOME[casa] if casa else 'todos'} {y}", par, o, *((str(y), casa) if casa else (str(y),)))
soma('até 13/11/2015', 'daesh', "ts1<'20151114'"); soma('14/11/2015 a fim de 2016', 'daesh', "ts1>='20151114' AND ts1<'2017'")
for c in ('rr', 'tvi', 'aeiou', 'lusa', 'rtp', 'jn'): soma(f'{NOME[c]}, todos os anos', 'daesh', 'casa=?', c); soma(f'{NOME[c]}, desde 14/11/2015', 'daesh', "casa=? AND ts1>='20151114'", c)
for c in ('sicn', 'cm', 'expresso', 'tsf', 'publico'): soma(f'{NOME[c]}, 2018 em diante', 'daesh', "casa=? AND ts1>='2018'", c)
anos('holanda', None, 2015, 2024); soma('Record, 2020 em diante', 'holanda', "casa='record' AND ts1>='2020'"); soma('Record, todos os anos', 'holanda', "casa='record'")
anos('neerlandes', None, 2019, 2024); soma('Kyiv sem o Notícias ao Minuto, 2022 a 2024', 'kiev', "casa<>'nm' AND ts1>='2022' AND ts1<'2025'"); soma('Notícias ao Minuto, 2022 a 2024', 'kiev', "casa='nm' AND ts1>='2022' AND ts1<'2025'")
anos('pedofilia', None, 2006, 2024); anos('deficientes', None, 2006, 2024); anos('colaboradores', None, 2008, 2024); anos('crise_clima', None, 2015, 2024)
for p, c in (('penalty', 'abola'), ('derbi', 'abola'), ('internet', 'rtp'), ('internet', 'publico'), ('internet', 'rr')): anos(p, c, 2006, 2024)
grava_csv('numeros_achados.csv', L)
R = {r['par']: r for r in csv.DictReader(open(f'{AQUI}/dados/robustez.csv', encoding='utf8'))}; F = []
for p in ORDEM:
    y0 = R[p]['depois'][:4]
    for c, a, b in C.execute(f"SELECT casa,sum(lado='a'),sum(lado='b') FROM t WHERE {B} AND ts1>=? GROUP BY 1", (p, y0)):
        if a + b >= 8: F.append(dict(par=p, casa=c, jornal=NOME[c], desde=y0, A=a, B=b, parte_B='%.3f' % (b / (a + b)), leitura='fica com a antiga' if b / (a + b) <= .1 else 'quase sempre a antiga' if b / (a + b) <= .25 else 'usa a nova' if b / (a + b) >= .75 else 'usa as duas'))
grava_csv('ficam_com_a.csv', F)
for l in L:
    if l['A'] + l['B'] and not l['numero'][:5].isdigit(): print(l['par'], l['numero'], l['A'], l['B'], l['parte_B'], l['wilson'])
k = collections.defaultdict(list)
for f in F: k[f['par'], f['leitura']].append(f['jornal'])
for (p, q), v in k.items(): print(p, '|', q, len(v), '|', '; '.join(v) if q != 'usa a nova' or len(v) < 6 else '')
