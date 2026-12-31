"""De onde vêm os trechos de uma forma numa casa: tipo de página e secção do endereço. uso: quem_escreve.py par lado [de] [ate]"""
from base_regua import *
par, lado = sys.argv[1:3]; de = sys.argv[3] if len(sys.argv) > 3 else '20060101'; ate = sys.argv[4] if len(sys.argv) > 4 else '20261231'
for c in NOME:
    r = C.execute("SELECT tipo,count(*),count(DISTINCT url),count(DISTINCT substr(ts1,1,8)) FROM t WHERE par=? AND lado=? AND casa=? AND conta=1 AND ts1>=? AND ts1<=? GROUP BY 1", (par, lado, c, de, ate + '9')).fetchall()
    if r: print('%-12s' % c, ' '.join(f'{t}:{n} trechos/{u} endereços/{d} dias' for t, n, u, d in r))
