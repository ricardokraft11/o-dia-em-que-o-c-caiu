"""Duplas grafias (sector/setor, espectador/espetador...) depois da virada de cada casa. Lê site-dados/. Uso: python3 analise/duplas.py"""
import json, pathlib
from collections import defaultdict
S = pathlib.Path(__file__).resolve().parent.parent / 'site-dados'
le = lambda n: json.loads((S / n).read_text(encoding='utf8'))
idx = le('palavras-indice.json')['casas']
imprensa = {v['id']: v for v in le('veiculos.json')}
casa = {}
for i, v in imprensa.items():
    if v['situacao'] == 'adotou' and v.get('dia'):
        casa[i] = int(v['dia'][:4]) + 1          # só anos inteiros depois da virada
    elif 'nasceu' in v['situacao']:
        casa[i] = 2009
print('casas contadas:', len(casa), {i: a for i, a in casa.items()})
GR = [('sector/setor', 's', {'sector', 'sectores'}), ('espectador/espetador', 'e', {'espectador', 'espectadores'}),
      ('característica/caraterística', 'c', {'característica', 'características'}), ('facto/fato', 'f', {'facto', 'factos'})]
for nome, f, formas in GR:
    t = defaultdict(lambda: [0, 0])
    for it in le(f'palavras-{f}.json'):
        if it['a'] in formas:
            for c, anos in it['c'].items():
                i = idx[int(c)]
                if i in casa:
                    for y, (a, n) in anos.items():
                        if 2000 + int(y) >= casa[i]:
                            t[i][0] += a; t[i][1] += n
    A = sum(v[0] for v in t.values()); N = sum(v[1] for v in t.values())
    print(f'\n{nome}: com {A}, sem {N}, {N/(A+N):.1%} sem a consoante, {len(t)} casas')
    print('  ', ', '.join(f'{i} {a}/{n}={n/(a+n):.0%}' for i, (a, n) in sorted(t.items(), key=lambda x: x[1][1]/max(1, sum(x[1]))) if a + n >= 20))
