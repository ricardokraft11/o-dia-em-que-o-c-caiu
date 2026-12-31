from rede import *; from casas import CASAS
import json
ordem=['expresso','record','rtp','publico','governo','abola','dn','jn','ojogo','cm','sol','i','observador','visao','sabado','tsf','rr','tvi','sicn','negocios','economico','jeconomico','lusa','parlamento','dre','presidencia']
ordem+=[k for k in CASAS if k not in ordem]
for k in ordem:
    for a in CASAS[k][2]:
        e,c=pega(u_versoes(a,'20050101','20261231235959',10000))
        try: n=len(json.loads(c)['response_items'])
        except Exception as x: n=repr(x)[:60]
        print(k,a,e,n,flush=True)
print('FIM',flush=True)
