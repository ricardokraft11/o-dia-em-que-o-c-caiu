"""Sorteia trechos para ler à mão: n de cada forma por par, com semente fixa, só do que conta e só da imprensa. uso: amostra_regua.py n par,par [semente]   Mostra casa, dia, forma no contexto."""
from base_regua import *
n = int(sys.argv[1]); s = sys.argv[3] if len(sys.argv) > 3 else ''
for pid in sys.argv[2].split(','):
    print(f'== {pid}: {PAR[pid]["A"]} | {PAR[pid]["B"]}')
    for l in 'ab':
        x = C.execute(f"SELECT casa,substr(ts1,1,8),trecho,forma FROM t WHERE par=? AND lado=? AND conta=1 AND casa IN ({IMP}) ORDER BY casa,h", (pid, l)).fetchall(); random.Random(f'{pid}{l}{s}').shuffle(x)
        for k, (c, d, t, f) in enumerate(x[:n]):
            i = t.find('«' + f + '»'); print(f' {l}{k+1} {c} {d} …{t[max(0, i-60):i]}«{f}»{t[i+len(f)+2:][:70]}'.replace('\n', ' '))
