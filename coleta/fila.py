#!/usr/bin/env python3
"""Gera a fila de pedidos por prioridade e executa-a. Reexecutar é seguro: o que já está guardado é saltado.
Cada pedido = busca de texto integral num conjunto de endereços e numa janela de datas (até N páginas com texto completo).
uso: fila.py plano     -> mostra quantos pedidos faltam
     fila.py corre     -> executa (relê fila_extra.txt a cada pedido: linhas casa|de|ate|n|salto[|termo] têm prioridade)"""
import calendar, json, os, sys, time
from rede import *
from casas import CASAS
AQUI = os.path.dirname(os.path.abspath(__file__))
# termo de busca que põe a página inicial no topo; endereços específicos quando o domínio é enorme
TERMO = {'publico':'Público','dn':'Diário de Notícias','jn':'Jornal de Notícias','cm':'Correio da Manhã','sol':'Sol','i':'ionline','negocios':'Negócios',
 'economico':'Económico','jeconomico':'Económico','rtp':'notícias','tsf':'TSF','rr':'Renascença','tvi':'TVI','sicn':'SIC Notícias','sapo':'SAPO notícias','aeiou':'IOL',
 'nm':'Notícias ao Minuto','governo':'Governo','parlamento':'Assembleia da República','dre':'Diário da República','presidencia':'Presidente da República','financas':'Finanças',
 'minedu':'Educação','ulisboa':'Universidade de Lisboa','cmlisboa':'Câmara Municipal de Lisboa','cmporto':'Câmara Municipal do Porto','portoeditora':'Porto Editora','be':'Bloco de Esquerda','cds':'CDS'}
ALVO = {'rtp':'rtp.pt/noticias,tv1.rtp.pt/noticias,ww1.rtp.pt/noticias,ww2.rtp.pt/noticias','sapo':'noticias.sapo.pt,24.sapo.pt,sapo.pt','tvi':'tvi24.iol.pt,tvi.iol.pt,portugaldiario.iol.pt,cnnportugal.iol.pt','aeiou':'iol.pt,diario.iol.pt',
 # o que se pediu ao Arquivo.pt não muda (senão pedia-se tudo outra vez); quem arruma cada captura na casa certa é casas.casa_certa
 'economico':'economico.pt,economico.sapo.pt,diarioeconomico.com,diarioeconomico.sapo.pt,de.iol.pt','jeconomico':'jornaleconomico.sapo.pt,jornaleconomico.pt,oje.pt,semanarioeconomico.com,leitor.jornaleconomico.pt'}
PRIM = ['expresso','record','rtp','publico','governo','abola','dn','jn','ojogo','cm','sol','i','observador','visao','sabado','tsf','rr','tvi','sicn','negocios','economico','jeconomico','lusa','parlamento','dre','presidencia']
SEG = [k for k in CASAS if k not in PRIM]
def url(casa, de, ate, n=100, salto=0, termo=None, alvo=None):
    k = dict(q=termo or TERMO.get(casa, CASAS[casa][0]), siteSearch=alvo or ALVO.get(casa, ','.join(CASAS[casa][2])))
    k.update({'from': de, 'to': ate + '235959', 'maxItems': n, 'dedupValue': -1, 'snippetMaxLength': 0, 'fields': 'title,originalURL,tstamp,digest,collection,snippet'})
    if salto: k['offset'] = salto
    return u_busca(**k)
def janela(ano, m, nm):
    f = m + nm - 1
    return '%d%02d01' % (ano, m), '%d%02d%02d' % (ano, f, calendar.monthrange(ano, f)[1])
FORA = [2008, 2007, 2006, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
def tarefas():
    for anos in ((2010, 2011, 2012, 2013), (2014, 2015, 2016, 2009)):      # casas principais, por trimestre
        for casa in PRIM:
            for ano in anos:
                for m in (1, 4, 7, 10): yield (casa, *janela(ano, m, 3), 100)
    for casa in SEG:                                                        # casas secundárias, por semestre
        for ano in range(2009, 2017):
            for m in (1, 7): yield (casa, *janela(ano, m, 6), 100)
    for casa in PRIM:                                                       # anos de fora
        for ano in FORA:
            for m in (1, 7): yield (casa, *janela(ano, m, 6), 100)
    for casa in SEG:
        for ano in FORA: yield (casa, *janela(ano, 1, 12), 100)
def extra():
    p = os.path.join(AQUI, 'fila_extra.txt')
    if not os.path.exists(p): return
    for l in open(p):
        l = l.strip()
        if l and l[0] != '#':
            c = l.split('|'); yield (c[0], c[1], c[2], int(c[3]), int(c[4]) if len(c) > 4 and c[4] else 0, (c[5] or None) if len(c) > 5 else None, (c[6] or None) if len(c) > 6 else None)
def falta(u): return C.execute('SELECT 1 FROM resp WHERE url=?', (u,)).fetchone() is None
if __name__ == '__main__':
    if sys.argv[1] == 'plano':
        ts = list(tarefas()); print('fila', len(ts), 'faltam', sum(falta(url(*t)) for t in ts)); ex = list(extra()); print('extra', len(ex), 'faltam', sum(falta(url(*t)) for t in ex)); sys.exit()
    ruins = set(); it = iter(tarefas()); fim = False
    while True:
        t = next((t for t in extra() if url(*t) not in ruins and falta(url(*t)) and reserva(url(*t))), None)
        if t is None:
            for t in it:
                if falta(url(*t)) and reserva(url(*t)): break
            else: break
        u = url(*t); t0 = time.time(); e, c = pega(u)
        if e != 200: ruins.add(u); print('ruim', t, e, flush=True); continue
        try: n = len(json.loads(c)['response_items'])
        except Exception: n = -1
        print(time.strftime('%H:%M:%S'), *t, 'n=%d' % n, '%.1fs' % (time.time() - t0), flush=True)
    print('FIM', flush=True)
