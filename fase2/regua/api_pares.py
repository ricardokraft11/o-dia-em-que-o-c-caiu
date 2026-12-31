#!/usr/bin/env python3
"""Segunda fonte: contagem por ano da busca do Arquivo.pt para cada par e casa (um pedido por forma, todos os anos de uma vez). Retomável.
uso: api_pares.py corre | tabela      Saída: dados/api_contagens.csv"""
import csv, os, sys, time
from rede_regua import *
from casas import CASAS
# só formas que a API consegue separar: sem palavras vazias no meio que mudem o sentido, sem depender de maiúsculas
FORMAS = {
 'kiev': ('Kiev', 'Kyiv'), 'holanda': ('Holanda', 'Países Baixos'), 'clima': ('aquecimento global', 'alterações climáticas'), 'chequia': ('República Checa', 'Chéquia'), 'birmania': ('Birmânia', 'Myanmar'),
 'belarus': ('Bielorrússia', 'Belarus'), 'daesh': ('Estado Islâmico', 'Daesh'), 'penalti': ('grande penalidade', 'penálti'), 'champions': ('Liga dos Campeões', 'Champions'), 'qatar': ('Qatar', 'Catar'),
 'incendios': ('incêndios florestais', 'incêndios rurais'), 'covid': ('coronavírus', 'covid-19'), 'neerlandes': ('holandês', 'neerlandês'), 'videoarbitro': ('videoárbitro', 'VAR'), 'hacker': ('pirata informático', 'hacker'),
 'drone': ('avião não tripulado', 'drone'), 'fakenews': ('notícias falsas', 'fake news'), 'ciberataque': ('ataque informático', 'ciberataque'), 'blogue': ('blog', 'blogue'), 'paralimpico': ('paraolímpico', 'paralímpico'),
 'essuatini': ('Suazilândia', 'Essuatíni'), 'ligaeuropa': ('Taça UEFA', 'Liga Europa')}
# segunda ronda (23/12, 13h40): os pares escolhidos que faltavam, em sete jornais
RONDA2 = {'deficientes': ('deficientes', 'pessoas com deficiência'), 'pedofilia': ('pedofilia', 'abuso sexual de menores'), 'transexual': ('transexual', 'transgénero'), 'indios2': ('índios', 'indígenas'), 'animais': ('animais de estimação', 'animais de companhia'),
 'crise_clima': ('alterações climáticas', 'crise climática'), 'ilegais': ('imigrantes ilegais', 'imigrantes irregulares'), 'derbi': ('derby', 'dérbi'), 'eutanasia': ('eutanásia', 'morte assistida'), 'funcpublicos': ('funcionários públicos', 'trabalhadores da função pública')}
FORMAS.update(RONDA2); CS2 = ['publico', 'dn', 'jn', 'rr', 'cm', 'sicn', 'expresso']
CS = ['publico', 'dn', 'jn', 'expresso', 'cm', 'observador', 'record', 'abola', 'rtp', 'tsf', 'rr', 'sicn', 'negocios', 'sol']
def url(par, lado, casa): return busca('"%s"' % FORMAS[par][lado], [h for h in CASAS[casa][2] if '/' not in h])
def fila():
    for par in FORMAS:
        for casa in (CS2 if par in RONDA2 else CS):
            for lado in (0, 1): yield par, casa, lado
if __name__ == '__main__':
    if sys.argv[1] == 'corre':
        F = [x for x in fila() if falta(url(x[0], x[2], x[1]))]; print(time.strftime('%H:%M:%S'), 'faltam', len(F), flush=True)
        for k, (p, c, l) in enumerate(F):
            r = conta(url(p, l, c)); print(time.strftime('%H:%M:%S'), k + 1, p, c, FORMAS[p][l], r and r[0], flush=True)
        print('FIM', flush=True)
    L = []
    for p, c, l in fila():
        u = url(p, l, c); g = do_estudo(u) or rede.guardado(u)
        if not g: continue
        an = json.loads(g[1])['timeline']['counts']; L += [dict(par=p, casa=c, forma=FORMAS[p][l], lado='ab'[l], ano=y, capturas=n) for y, n in an.items() if n]
    with open(f'{AQUI}/dados/api_contagens.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, ['par', 'casa', 'forma', 'lado', 'ano', 'capturas']); w.writeheader(); w.writerows(L); f.flush(); os.fsync(f.fileno())
    print('linhas', len(L))
