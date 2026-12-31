#!/usr/bin/env python3
"""Monta os pacotes da segunda leitura, sem o veredito da primeira. O gabarito fica em gabarito/ (o leitor não pode abrir)."""
import csv, json, os, random, re
R = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))) + ''; T = R + '/dados/tabelas/'; D = R + '/dados/segunda_leitura/'
os.makedirs(D + 'gabarito', exist_ok=True); rd = lambda n: list(csv.DictReader(open(T + n, encoding='utf8'))); S = random.Random(1911)
def limpa(t): return re.sub(r'\s+', ' ', t).strip()
def marca(ctx, pal):
    if '«' + pal + '»' in ctx: return ctx.replace('«' + pal + '»', '[[' + pal + ']]', 1)
    i = [m.start() for m in re.finditer(re.escape(pal), ctx)]
    if not i: return ctx
    k = min(i, key=lambda x: abs(x - len(ctx) / 2)); return ctx[:k] + '[[' + pal + ']]' + ctx[k + len(pal):]
# A: 200 da amostra + 44 controlos (nomes próprios, erros de medida, etiquetas de grafia trocadas)
A = []
for x in rd('amostra_200.csv'): A.append(dict(ctx=limpa(marca(x['contexto'], x['forma'])), rotulo={'a': 'anterior', 'n': 'nova'}[x['grafia']], palavra=x['palavra_anterior'], url=x['ligacao'], g=dict(origem='amostra', n=x['n'], certo='S')))
P = rd('publico_lidos.csv'); nomes = [x for x in P if x['origem'] in ('nome próprio ou título de obra', 'erro de medida')]; S.shuffle(nomes)
for x in nomes[:28]: A.append(dict(ctx=limpa(marca(x['contexto'], x['palavra'])), rotulo='nova', palavra=x['palavra'], url=x['url'], g=dict(origem='controlo-nome', certo='N')))
troca = S.sample([x for x in A if x['g']['origem'] == 'amostra'], 16)
for x in troca: A.append(dict(ctx=x['ctx'], rotulo='nova' if x['rotulo'] == 'anterior' else 'anterior', palavra=x['palavra'], url=x['url'], g=dict(origem='controlo-etiqueta', certo='N')))
S.shuffle(A)
# B: Público e P3
B = [dict(ctx=limpa(marca(x['contexto'], x['palavra'])), casa=x['casa'], data=x['instante'][:8], url=x['url'], g=dict(origem=x['origem'], id=x['id'])) for x in P]; S.shuffle(B)
# C: restos das casas que mudaram + Expresso 2011
C = [dict(ctx=limpa(marca(x['contexto'], x['palavra'])), casa=x['casa'], data=x['instante'][:8], url=x['url'], g=dict(origem=x['origem_lida'], n=x['n'], de='restos')) for x in rd('restos_amostra_lida.csv')]
C += [dict(ctx=limpa(x['trecho']), casa='expresso', data=x['captura'][:8], url=x['endereco'], g=dict(origem=x['origem_lida'], n=x['n'], de='expresso2011')) for x in rd('expresso_2011_lidos.csv')]; S.shuffle(C)
for nome, L, lote in (('A', A, 41), ('B', B, 40), ('C', C, 45)):
    json.dump([x['g'] for x in L], open(D + f'gabarito/{nome}.json', 'w', encoding='utf8'), ensure_ascii=False)
    k = 0
    for i in range(0, len(L), lote):
        k += 1
        with open(D + f'{nome}_{k:02d}.md', 'w', encoding='utf8') as f:
            for j, x in enumerate(L[i:i + lote], i + 1):
                f.write(f'{nome}{j:03d} | ' + (f"palavra: {x['palavra']} | etiqueta: {x['rotulo']}" if nome == 'A' else f"{x['casa']} | {x['data']}") + f"\n  {x['ctx']}\n  {x['url']}\n")
    print(nome, len(L), 'em', k, 'lotes')
