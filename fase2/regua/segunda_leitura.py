#!/usr/bin/env python3
"""A segunda leitura, às cegas, dos mesmos 500 trechos (e de 215 de contratar e despedir), feita por outro leitor. Concordância par a par, cada discordância decidida por mim com a página à vista,
e o que as regras novas tiraram. Não se sorteia nada: a amostra é a da primeira leitura (dados/amostra_lida.csv, congelada).
Saída: dados/leitura2_pares.csv, dados/leitura2_discordancias.csv, dados/leitura2_resumo.csv"""
from base_regua import *
L2 = f'{AQUI}/leitura/'; COP = f'{AQUI}/dados/leitura2_respostas_trechos.csv', f'{AQUI}/dados/leitura2_respostas_numeros.csv'
le = lambda f: list(csv.DictReader(open(f, encoding='utf8')))
import shutil
for o, d in zip(('resposta_trechos.csv', 'resposta_numeros.csv'), COP):
    if os.path.exists(L2 + o): shutil.copyfile(L2 + o, d)
# quem tem razão em cada discordância: 'ele' (o segundo leitor) ou 'eu' (a primeira leitura), e porquê
D = {'32': ('ele', 'são articulistas de um sítio de opinião, não pessoal de uma empresa'), '97': ('eu', 'a página diz que é o pessoal de um aviário inglês: trabalhadores de uma empresa'), '7': ('ele', 'um avião experimental sem piloto é um avião não tripulado'),
 '39': ('ele', 'aparelho de consumo'), '155': ('ele', 'aparelho de consumo'), '456': ('ele', 'táxi aéreo com passageiros'), '258': ('ele', 'as duas formas lado a lado'), '462': ('ele', 'as duas formas lado a lado'), '35': ('ele', 'fala da própria expressão'),
 '59': ('ele', '«notícias falsas» no sentido do par; fui severo demais'), '163': ('ele', 'nome da secção colado ao título seguinte'), '44': ('ele', 'metáfora numa crónica'), '292': ('ele', 'povos indígenas de todo o mundo: não se escreveria índios'), '427': ('ele', 'povo de uma ilha da Índia'),
 '457': ('ele', 'inuíte, no Canadá'), '479': ('eu', 'a página situa-os no Amazonas: também se escreveria índios'), '255': ('ele', 'notícia da mudança do nome'), '294': ('ele', 'notícia da mudança do nome'), '127': ('ele', 'nome próprio de uma fundação'), '436': ('ele', 'comentário de leitor'), '465': ('ele', 'comentário de leitor')}
A = le(f'{AQUI}/dados/amostra_lida.csv'); R = {r['n']: r for r in le(COP[0])}; K = le(f'{AQUI}/dados/bruto/leitura2_chave.csv'); INV = {v: k for k, v in NOME.items()}
from vereditos_lista import ORDEM, DE_LADO
P = collections.OrderedDict((p, collections.Counter()) for p in [*ORDEM, *DE_LADO]); X = []; usadas = set()
for k in K:
    a = A[int(k['linha_amostra'])]; assert a['par'] == k['par'] and a['forma'] == k['forma'], k; eu = a['certo'] == 'sim'; el = R[k['n']]['resposta']; ele = el == 'sim'; c = P[k['par']]; c['lidos'] += 1; c['eu'] += eu; c['ele'] += ele; c['duvida'] += el == 'dúvida'; c['iguais'] += eu == ele; fim = eu
    if eu != ele: q, m = D[k['n']]; usadas.add(k['n']); fim = ele if q == 'ele' else eu; c['ele_tem_razao'] += q == 'ele'
    c['certos_no_fim'] += fim; casa = INV.get(a['jornal'])
    q = re.sub(r'\s+', ' ', a['trecho']).strip(' …'); n = [r[1:] for r in C.execute("SELECT trecho,conta,duas,coment,fora FROM t WHERE par=? AND lado=? AND ts1 LIKE ?", (a['par'], a['forma'].lower(), a['dia'].replace('-', '') + '%')) if q in re.sub(r'\s+', ' ', r[0])]
    conta = max((r[0] for r in n), default=None); c['achados'] += conta is not None; c['contam'] += conta == 1; c['contam_certos'] += conta == 1 and fim; c['tirados_errados'] += conta == 0 and not fim; c['tirados_certos'] += conta == 0 and fim
    if eu != ele or not fim: X.append(dict(n=k['n'], par=k['par'], forma=k['forma'], jornal=a['jornal'], dia=a['dia'], primeira=a['certo'], segunda=el, motivo_da_segunda=R[k['n']]['motivo'], razao=D[k['n']][0] if eu != ele else 'os dois', decisao='certo' if fim else 'errado', porque=D[k['n']][1] if eu != ele else a['motivo'], ainda_conta={1: 'sim', 0: 'não', None: '?'}[conta], trecho=a['trecho']))
assert usadas == set(D), set(D) ^ usadas
grava_csv('leitura2_pares.csv', [dict(par=p, na_pagina='sim' if p in ORDEM else 'não', **{k: c[k] for k in ('lidos', 'eu', 'ele', 'duvida', 'iguais', 'ele_tem_razao', 'certos_no_fim', 'contam', 'contam_certos', 'tirados_errados', 'tirados_certos')}) for p, c in P.items()]); grava_csv('leitura2_discordancias.csv', sorted(X, key=lambda x: x['par']))
S = lambda ps, k: sum(P[p][k] for p in ps); T = list(P); N = S(T, 'lidos'); a, b, i = S(T, 'eu'), S(T, 'ele'), S(T, 'iguais'); esp = (a * b + (N - a) * (N - b)) / N**2; kap = (i / N - esp) / (1 - esp)
M = le(COP[1]); KN = le(f'{AQUI}/dados/bruto/leitura2_numeros_chave.csv'); RN = {r['n']: r['resposta'] for r in M}; okn = sum((RN[k['n']], k['verbo']) in (('entram', 'contratar'), ('saem', 'despedir')) for k in KN)
Z = dict(lidos=N, primeira=a, segunda=b, duvidas=S(T, 'duvida'), iguais=i, kappa='%.2f' % kap, discordancias=N - i, ele_tem_razao=S(T, 'ele_tem_razao'), certos_no_fim=S(T, 'certos_no_fim'), pares_na_pagina=len(ORDEM), lidos_23=S(ORDEM, 'lidos'), contam_23=S(ORDEM, 'contam'), contam_certos_23=S(ORDEM, 'contam_certos'), tirados_errados_23=S(ORDEM, 'tirados_errados'), tirados_certos_23=S(ORDEM, 'tirados_certos'), numeros_lidos=len(KN), numeros_certos=okn)
grava_csv('leitura2_resumo.csv', [dict(medida=k, valor=v) for k, v in Z.items()]); print(Z); print('não achados na base', N - S(T, 'achados'))
for x in X:
    if x['ainda_conta'] != 'não' and x['decisao'] == 'errado' and x['par'] in ORDEM: print('AINDA CONTA', x['n'], x['par'], x['porque'])
for p, c in P.items(): print('%-13s' % p, *(c[k] for k in ('lidos', 'eu', 'ele', 'iguais', 'certos_no_fim', 'contam', 'contam_certos')))
