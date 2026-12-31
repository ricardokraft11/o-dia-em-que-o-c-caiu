#!/usr/bin/env python3
"""Compara os dados do site com uma cópia anterior, casa a casa e campo a campo. Só escreve o relatório.
Uso: python3 compara_casas.py <pasta da cópia> <ficheiro .md de saída> [casa casa …: as que podem mudar]. Sai com erro se mudar outra."""
import collections, csv, difflib, glob, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = os.path.join(R, sys.argv[1]); PODE = set(sys.argv[3:]); J = lambda b, f: json.load(open(f'{b}/site-dados/{f}', encoding='utf8')); O = []; M = collections.defaultdict(list)
s = lambda x: '(não havia)' if x is None else json.dumps(x, ensure_ascii=False) if isinstance(x, (dict, list)) else str(x)
def nota(casa, fich, campo, a, d): M[casa].append((fich, campo, s(a), s(d)))
def dic(fich, a, d):
    for c in sorted(set(a) | set(d)):
        x, y = a.get(c), d.get(c)
        if x == y: continue
        if isinstance(x, dict) and isinstance(y, dict):
            for k in sorted(set(x) | set(y)):
                if x.get(k) == y.get(k): continue
                if k == 'anos':
                    for q in sorted(set(x[k]) | set(y[k])):
                        if x[k].get(q) != y[k].get(q): nota(c, fich, f'anos.{q}', x[k].get(q), y[k].get(q))
                else: nota(c, fich, k, x.get(k), y.get(k))
        else: nota(c, fich, '(tudo)', x, y)
porid = lambda L: {o['id']: o for o in L}
dic('veiculos.json', porid(J(V, 'veiculos.json')), porid(J(R, 'veiculos.json')))
corta = lambda P: {c: {k: ([{'data': i['data'], 'palavra': i['palavra'], 'url': i['url']} for i in v] if isinstance(v, list) else v) for k, v in o.items()} for c, o in P.items()}
dic('provas.json', corta(J(V, 'provas.json')), corta(J(R, 'provas.json')))
rt = lambda P: {c: {k: v if k != 'origens' else {i['origem']: i['n'] for i in v} for k, v in o.items() if k not in ('leituras',)} for c, o in P.items()}
dic('restos.json', rt(J(V, 'restos.json')), rt(J(R, 'restos.json')))
a, d = J(V, 'meses.json')['casas'], J(R, 'meses.json')['casas']
for c in sorted(set(a) | set(d)):
    x, y = ({l[0]: l[1:] for l in z.get(c, [])} if isinstance(z.get(c), list) else z.get(c, {}) for z in (a, d)); m = sorted(k for k in set(x) | set(y) if x.get(k) != y.get(k))
    for k in m: nota(c, 'meses.json', str(k), x.get(k), y.get(k))
a, d = J(V, 'meses-exemplos.json')['casas'], J(R, 'meses-exemplos.json')['casas']
for c in sorted(set(a) | set(d)):
    m = [k for k in set(a.get(c, {})) | set(d.get(c, {})) if a.get(c, {}).get(k) != d.get(c, {}).get(k)]
    if m: nota(c, 'meses-exemplos.json', 'meses com outras páginas de exemplo', '', f'{len(m)}: ' + ', '.join(sorted(m)))
F = collections.defaultdict(lambda: [0, 0, 0]); P2 = {}
for b, i in ((V, 0), (R, 1)):
    for f in glob.glob(f'{b}/site-dados/palavras-?.json'):
        for w in json.load(open(f, encoding='utf8')): P2.setdefault((w['a'], w['n'], w['r']), [None, None])[i] = w
so = [k for k, (x, y) in P2.items() if not x or not y]
for k, (x, y) in P2.items():
    if not x or not y: continue   # ficha que entrou ou saiu por passar o mínimo de 40 trechos: vai à parte, em «apareceram ou desapareceram»
    for c in set((x or {}).get('c', {})) | set((y or {}).get('c', {})): F[c][0] += (x or {}).get('c', {}).get(c) != (y or {}).get('c', {}).get(c)
    for c in set((x or {}).get('p', {}) or {}) | set((y or {}).get('p', {}) or {}): F[c][1] += ((x or {}).get('p') or {}).get(c) != ((y or {}).get('p') or {}).get(c)
IND = {b: J(b, 'palavras-indice.json')['casas'] for b in (V, R)}
for c, (n, m, _) in F.items():
    if n or m: nota(IND[R][int(c)] if c.isdigit() else c, 'palavras-*.json', 'fichas com outros números / outra primeira página', '', f'{n} / {m}')
a, d = J(V, 'trechos-jogo.json'), J(R, 'trechos-jogo.json')
for i, (x, y) in enumerate(zip(a, d)):
    if x != y: nota(y['casa'], 'trechos-jogo.json', f'trecho {i + 1}', f"{x['casa']} {x['data']}: {x['trecho'][:60]}", f"{y['casa']} {y['data']}: {y['trecho'][:60]}")
G = [(k, s(x), s(y)) for (k, x), y in zip(J(V, 'metodo.json').items(), J(R, 'metodo.json').values()) if x != y]; igual = [f for f in ('anuncios.json', 'publico-trechos.json') if J(V, f) != J(R, f)]
for f in igual: M['(geral)'].append((f, 'ficheiro', '', 'mudou'))
nome = {o['id']: o['nome'] for o in J(R, 'veiculos.json')}; fora = [c for c in M if c not in PODE]
W = ['## Lista exata: casa, campo, antes, depois', '', f'Comparação feita por `analise/compara_casas.py` entre `{sys.argv[1]}` e os dados de agora. Das {len(nome)} casas mudaram {len([c for c in M if c in nome])}: {", ".join(nome[c] for c in M if c in nome) or "nenhuma"}.', '']
for c in sorted(M, key=lambda c: -len(M[c])):
    W += [f'### {nome.get(c, c)} (`{c}`)', '', '| Ficheiro | Campo | Antes | Depois |', '|---|---|---|---|'] + ['| ' + ' | '.join(str(z).replace('|', '/')[:420] for z in l) + ' |' for l in M[c]] + ['']
W += ['### Totais (`metodo.json`)', '', '| Campo | Antes | Depois |', '|---|---|---|'] + [f'| {k} | {x[:300]} | {y[:300]} |' for k, x, y in G] + ['', f'Fichas de palavras que apareceram ou desapareceram: {len(so)}' + (': ' + ', '.join('/'.join(k[:2]) for k in so[:20]) if so else '') + '.', '']
for f in ('ACHADOS.md', 'VALIDACAO.md', 'DADOS-DO-SITE.md'):
    x, y = (open(f'{b}/{f}', encoding='utf8').read().split('\n') for b in (V, R)); D = [l for l in difflib.unified_diff(x, y, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    W += [f'### `{f}`', '', 'Sem mudanças.' if not D else '```diff\n' + '\n'.join(l[:900] for l in D) + '\n```', '']
with open(os.path.join(R, sys.argv[2]), 'w', encoding='utf8') as g: g.write('\n'.join(W)); g.flush(); os.fsync(g.fileno())
print({c: len(v) for c, v in M.items()}, '| totais', [k for k, _, _ in G], '| fora das permitidas:', fora or 'nenhuma'); sys.exit(bool(PODE and fora))
