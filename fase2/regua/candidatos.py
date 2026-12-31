"""Mostra trechos candidatos a prova, para escolher à mão. uso: candidatos.py par casa lado de ate [n] [texto a procurar]"""
from base_regua import *
def lista(par, casa, lado, de, ate, n=12, rx=None):
    x = C.execute("SELECT ts1,url,tipo,vezes,trecho,forma FROM t WHERE par=? AND casa=? AND lado=? AND conta=1 AND ts1>=? AND ts1<=? ORDER BY ts1", (par, casa, lado, de, ate + '9')).fetchall()
    if rx: x = [i for i in x if re.search(rx, i[4], re.I)]
    print('##', par, casa, lado, de, ate, 'total', len(x)); passo = max(1, len(x) // n)
    for ts, u, tp, v, t, f in x[::passo][:n]: i = t.find('«' + f + '»'); print(ts, tp, u[:110]); print('     …' + (t[max(0, i-90):i] + f'«{f}»' + t[i+len(f)+2:][:90]).replace('\n', ' '))
if __name__ == '__main__':
    a = sys.argv[1:]; lista(*a[:5], int(a[5]) if len(a) > 5 else 12, a[6] if len(a) > 6 else None)
