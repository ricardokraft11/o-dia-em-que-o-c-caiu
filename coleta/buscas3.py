#!/usr/bin/env python3
"""Anúncios das viradas tardias (i 2015, Sol 2016, Renascença 2018, Negócios e Sábado 2019) e do CM (2013): busca no próprio sítio e em todo o arquivo."""
import json, time
from rede import *
from casas import CASAS
def h(c): return ','.join(CASAS[c][2])
Q = {'rr_casa':('"acordo ortográfico"','20180101','20181231',h('rr')),'rr_fora':('Renascença "acordo ortográfico" adota site rádio','20180101','20190630',None),
 'neg_casa':('"acordo ortográfico"','20181201','20191231',h('negocios')),'neg_fora':('Cofina "acordo ortográfico" Negócios Sábado adotam 2019','20181201','20200630',None),
 'sab_casa':('"acordo ortográfico"','20180901','20191231',h('sabado')),'sol_casa':('"acordo ortográfico"','20160801','20171231',h('sol')),'i_casa':('"acordo ortográfico"','20151101','20161231',h('i')),
 'cm_casa':('"acordo ortográfico"','20121215','20130630',h('cm')),'jn_casa':('"acordo ortográfico"','20120201','20120630',h('jn')),'tvi_casa':('"acordo ortográfico"','20120101','20120630',h('tvi')),'tsf_casa':('"acordo ortográfico"','20120101','20120630',h('tsf')),
 'abola_casa':('"acordo ortográfico"','20111001','20120630',h('abola')),'pub_casa':('"acordo ortográfico" PÚBLICO leitores provedor','20150101','20191231',h('publico')),'obs_casa':('"acordo ortográfico" Observador escreve','20140501','20161231',h('observador')),'lusa_casa':('"acordo ortográfico"','20091201','20101231',h('lusa')),'oj_casa':('"acordo ortográfico"','20110901','20121231',h('ojogo'))}
def u(k):
    q, a, b, s = Q[k]; d = {'from': a, 'to': b + '235959'}
    if s: d['siteSearch'] = s
    return u_busca(q=q, maxItems=100, dedupValue=1, dedupField='title', snippetMaxLength=1500, fields='title,originalURL,tstamp,snippet', **d)
if __name__ == '__main__':
    for k in Q:
        e, b = pega(u(k))
        try: d = json.loads(b); print(time.strftime('%H:%M:%S'), k, e, d.get('estimated_nr_results'), len(d['response_items']), flush=True)
        except Exception as x: print(k, e, repr(x)[:80], flush=True)
    print('FIM', flush=True)
