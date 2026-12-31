#!/usr/bin/env python3
"""Procura, em todo o arquivo, notícias sobre a adoção (ou recusa) por casa. Fora da base estatística."""
import json, time
from rede import *
Q = {'cm':'"Correio da Manhã" adota "Acordo Ortográfico" jornal passa a escrever','negocios':'"Jornal de Negócios" adota "Acordo Ortográfico"','publico':'PÚBLICO jornal não adopta "Acordo Ortográfico" editorial direcção leitores',
 'publico2':'"PÚBLICO e o Acordo Ortográfico"','rr':'Renascença adota "Acordo Ortográfico" rádio site','abola':'"A Bola" jornal adota "Acordo Ortográfico"','jn':'"Jornal de Notícias" adota "Acordo Ortográfico" hoje','tsf':'TSF adota "Acordo Ortográfico" rádio Controlinveste',
 'tvi':'TVI adota "Acordo Ortográfico" televisão','sabado':'revista Sábado adota "Acordo Ortográfico"','sol':'semanário Sol adota "Acordo Ortográfico"','i':'jornal i adota "Acordo Ortográfico" director','economico':'"Diário Económico" adota "Acordo Ortográfico"',
 'dre':'"Diário da República" "duas grafias" "Acordo Ortográfico"','imprensa':'imprensa portuguesa jornais "Acordo Ortográfico" quem adotou quem não adotou','lusa':'"Agência Lusa" adopta "Acordo Ortográfico" 30 de Janeiro despachos','ojogo':'"O Jogo" jornal adota "Acordo Ortográfico"'}
def u(k): return u_busca(q=Q[k], **{'from':'20090101','to':'20181231235959'}, maxItems=60, dedupValue=1, dedupField='title', snippetMaxLength=1500, fields='title,originalURL,tstamp,snippet')
if __name__ == '__main__':
    for k in Q:
        e, b = pega(u(k))
        try: d = json.loads(b); print(time.strftime('%H:%M:%S'), k, e, d.get('estimated_nr_results'), len(d['response_items']), flush=True)
        except Exception as x: print(k, e, repr(x)[:80], flush=True)
    print('FIM', flush=True)
