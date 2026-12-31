"""«Colaboradores» quando se contrata e quando se despede: só o verbo colado ao número (até 25 letras antes do número, sem ponto nem maiúscula de título novo pelo meio).
Saída: dados/contratar_despedir.csv; com um número como argumento, sorteia trechos para ler."""
from base_regua import *
V = {'despedir': r'\b(?:desped(?:e|em|ir|iu|iram|imento\w*)|dispens(?:a|am|ar|ou|aram)|rescind\w+|rescis\w+)\b[^.!?|•]{0,25}$', 'contratar': r'\b(?:contrat(?:a|am|ar|ou|aram|ação|ações)|recrut(?:a|am|ar|ou|aram|amento)|admit(?:e|em|ir|iu|iram))\b[^.!?|•]{0,25}$'}
R = C.execute(f"SELECT casa,substr(ts1,1,8),lado,trecho,forma,url FROM t WHERE par='colaboradores' AND conta=1 AND lado<>'c' AND casa IN ({IMP})").fetchall(); L = []; S = {}
for k, rx in V.items():
    rx = re.compile(rx, re.I); x = [r for r in R if rx.search(r[3][:r[3].find('«' + r[4] + '»')])]; S[k] = x
    for nome, f in (('todos', lambda r: True), ('2006 a 2013', lambda r: r[1] < '2014'), ('2014 a 2024', lambda r: r[1] >= '2014'), ('sem a imprensa económica', lambda r: r[0] not in ('negocios','economico','jeconomico','dinheirovivo'))):
        y = [r for r in x if f(r)]; n = len(y); b = sum(r[2] == 'b' for r in y); w = wilson(b, n)
        L.append(dict(verbo=k, recorte=nome, trechos=n, colaboradores=b, parte='%.3f' % (b / n), wilson='%.3f a %.3f' % w, jornais=len({r[0] for r in y}), paginas=len({r[5] for r in y}))); print(*L[-1].values(), sep=' | ')
grava_csv('contratar_despedir.csv', L)
# título a título: cada frase (o mesmo número e as 3 palavras seguintes) conta uma vez em todo o conjunto, qualquer que seja o jornal
for k, x in S.items():
    u = {(re.sub(r'\D', '', r[4]), r[2], ' '.join(re.findall(r'\w+', r[3][r[3].find('»') + 1:])[:3]).lower()) for r in x}; b = sum(i[1] == 'b' for i in u); print(k, 'frases diferentes', len(u), 'colaboradores', b, '%.3f' % (b / len(u)))
if len(sys.argv) > 1:
    for k, x in S.items():
        for l in 'ab':
            y = [r for r in x if r[2] == l]; random.Random(k + l).shuffle(y); print('==', k, l)
            for r in y[:int(sys.argv[1])]: i = r[3].find('«' + r[4] + '»'); print('  ', r[0], r[1], '…' + r[3][max(0, i-55):i+75].replace('\n', ' '))
