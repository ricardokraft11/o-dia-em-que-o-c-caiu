"""passagem.py casa parte-do-endereço [antes depois] : mostra a passagem sobre o Acordo nas páginas guardadas da busca de anúncios."""
import sys,json,re,html; sys.path.insert(0,'../coleta')
from rede import guardado; from buscas import anuncio
def txt(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or '')))
if __name__=='__main__':
    for a in sys.argv[1:]:
        c,p,q=(a.split('~')+[''])[:3]
        for i in json.loads(guardado(anuncio(c))[1])['response_items']:
            if p in i['originalURL']:
                t=txt(i['snippet']); m=re.search(q or 'acordo ortogr[áa]fico',t,re.I); k=m.start() if m else 0
                print(f"## {c} {i['tstamp']} {i['originalURL'][:150]}\n{t[max(0,k-100):k+1500]}\n"); break
