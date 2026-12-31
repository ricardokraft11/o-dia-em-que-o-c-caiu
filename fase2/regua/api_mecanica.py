"""O que a contagem da API é de facto? Perguntas pequenas ao Público e ao DN. Saída: dados/api_mecanica.csv"""
import csv, os, sys, time
from rede_regua import *
P = ['publico.pt']; D = ['dn.pt', 'dn.sapo.pt']
T = []   # (pergunta, q, hosts, extras)
def t(perg, q, h=P, **k): T.append((perg, q, h, k))
for q in ('"Kiev"', '"kiev"', 'Kiev', '"Kyiv"'): t('maiúsculas e aspas', q)
for q in ('"Holanda"', '"holandês"', '"holandesa"', '"holandeses"', '"Países Baixos"', '"país baixo"', '"baixos países"'): t('radical: a busca junta Holanda e holandês?', q)
for q in ('"alterações climáticas"', '"alteração climática"', '"climáticas alterações"', '"aquecimento global"', '"aquecimentos globais"'): t('plural e ordem', q)
for q in ('"Birmânia"', '"Birmania"', '"birmanês"', '"Myanmar"', '"Mianmar"'): t('acentos', q)
for q in ('"sem-abrigo"', '"sem abrigo"', '"abrigo"', '"covid-19"', '"covid 19"', '"covid"'): t('hífen', q)
for q in ('"violência no namoro"', '"violência do namoro"', '"violência namoro"'): t('palavras vazias dentro da frase', q)
for v in ('-1', '1', '2'): t('dedupValue muda a contagem?', '"Kyiv"', dedupValue=v, dedupField='url')
for y in (2014, 2019, 2022): t('linha do tempo x janela de um ano', '"Kiev"', **{'from': f'{y}0101', 'to': f'{y}1231235959'})
t('enumerar tudo o que diz ter', '"Kyiv"', maxItems=500, dedupValue=-1, snippetMaxLength=0, fields='title,originalURL,tstamp,digest,collection,snippet', **{'from': '20180101', 'to': '20181231235959'})
t('enumerar tudo o que diz ter', '"Kyiv"', maxItems=500, dedupValue=-1, snippetMaxLength=0, fields='title,originalURL,tstamp,digest,collection,snippet', **{'from': '20240101', 'to': '20241231235959'})
t('enumerar tudo o que diz ter', '"Essuatíni"', maxItems=500, dedupValue=-1, snippetMaxLength=0, fields='title,originalURL,tstamp,digest,collection,snippet')
t('enumerar tudo o que diz ter', '"Suazilândia"', D, maxItems=500, dedupValue=-1, snippetMaxLength=0, fields='title,originalURL,tstamp,digest,collection,snippet', **{'from': '20100101', 'to': '20121231235959'})
L = []
for perg, q, h, k in T:
    u = busca(q, h, **k); t0 = time.time(); r = conta(u)
    if not r: print('sem resposta', q, flush=True); continue
    n, an, j = r; it = j['response_items']
    L.append(dict(pergunta=perg, q=q, sites=' '.join(h), extras=' '.join(f'{a}={b}' for a, b in k.items() if a not in ('fields',)), estimativa=n, soma_linha_do_tempo=sum(an.values()), devolvidos=len(it), enderecos_distintos=len({i['originalURL'] for i in it}), por_ano=' '.join(f'{a}:{b}' for a, b in an.items() if b)))
    print(time.strftime('%H:%M:%S'), perg[:30], q, k.get('dedupValue', ''), n, sum(an.values()), len(it), L[-1]['por_ano'][-230:], flush=True)
with open(f'{AQUI}/dados/api_mecanica.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, L[0].keys()); w.writeheader(); w.writerows(L); f.flush(); os.fsync(f.fileno())
