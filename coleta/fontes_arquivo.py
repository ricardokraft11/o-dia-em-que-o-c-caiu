#!/usr/bin/env python3
"""Texto integral (via /textextracted) de páginas arquivadas usadas como fonte externa. uso: fontes_arquivo.py chave [chave...] ; sem argumento: todas as da lista."""
import json, sys
from rede import *; import buscas2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# chave da busca, parte do endereço
F = {'lusa_30dez2010':('negocios','iilp-cplp.cv/index2.php?option=com_content&do_pdf=1&id=79'),'portuguezgrande_jan2013':('cm','emportuguezgrande.blogspot.pt/search/label/ado'),'blogspot_oquemuda':('cm','acordo-ortografico.blogspot.pt/search?updated-max=2013-02-01t22'),
 'publico_30dez2009':('publico','blog.criticanarede.com/2009/12/jornal-publico'),'delito_dn':('cm','delitodeopiniao.blogs.sapo.pt/tag/jornais'),'contacto_2010':('cm','semanariocontacto.blogspot.pt/search/label/acordo'),'cm90':('cm','ilcao.cedilha.net/?p=8932')}
def alvo(k):
    b, p = F[k]
    for i in json.loads(guardado(buscas2.u(b))[1])['response_items']:
        if p in i['originalURL']: return i['originalURL'], i['tstamp']
if __name__ == '__main__':
    for k in sys.argv[1:] or F:
        a = alvo(k)
        if not a: print(k, 'não achei'); continue
        e, c = pega(u_texto(*a)); c = c if isinstance(c, str) else c.decode('utf8', 'replace')
        p = os.path.join(R, 'dados/bruto/fontes', 'arq_' + k + '.txt')
        with open(p, 'w', encoding='utf8') as f: f.write('https://arquivo.pt/wayback/%s/%s\n' % (a[1], a[0]) + c); f.flush(); os.fsync(f.fileno())
        print(k, e, len(c), a, flush=True)
