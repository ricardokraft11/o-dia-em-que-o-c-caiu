#!/usr/bin/env python3
"""Vereditos da página antes e depois da etapa 3. Saída: dados/vereditos_mudados.csv. Diz também se algum outro dado mudou além de vereditos, contagem de trocas e avisos."""
from base_regua import *
A, B = f'{AQUI}/copias/2026-12-23-etapa3/palavras_dados', f'{RAIZ}/fase2/palavras/dados'; J = lambda p, n: json.load(open(f'{p}/{n}', encoding='utf8'))
Q = {(r['par'], r['casa']): r for r in csv.DictReader(open(f'{AQUI}/dados/datas_todas.csv', encoding='utf8'))}; ND = {(r['par'], r['casa']): r for r in csv.DictReader(open(f'{AQUI}/dados/datas_desmentidas.csv', encoding='utf8')) if r['desmentida']}; AP = {(r['par'], r['casa']) for r in csv.DictReader(open(f'{AQUI}/dados/datas_apertadas.csv', encoding='utf8'))}
L = []; outro = []; IA, IB = J(A, 'indice.json'), J(B, 'indice.json')
for x, y in zip(IA, IB):
    for k in y:
        if x.get(k) != y[k]:
            (print(x['id'], k, ':', x.get(k), '->', y[k]) if k in ('avisos', 'trocaram', 'ficaram', 'aviso') else outro.append((x['id'], k)))
    a, b = J(A, x['id'] + '.json'), J(B, x['id'] + '.json'); va, vb = ({j['casa']: j for j in z['jornais']} for z in (a, b)); a['formas'] == b['formas'] or outro.append((x['id'], 'formas'))
    for c in va:
        p, q = va[c], vb[c]; [outro.append((x['id'], c, k)) for k in p if k != 'veredito' and p[k] != q[k]]
        if p['veredito'] != q['veredito']: r = ND.get((x['id'], c)); L.append(dict(par=x['id'], casa=c, jornal=p['nome'], antes=p['veredito']['texto'], depois=q['veredito']['texto'], tipo_antes=p['veredito']['tipo'], tipo_depois=q['veredito']['tipo'], porque='apertou' if (x['id'], c) in AP else f"desmentida: {r['desmentida']}" if r else '?', trechos_novos=Q[x['id'], c]['trechos_novos']))
grava_csv('vereditos_mudados.csv', L)
for l in L: print(' | '.join(map(str, list(l.values())[:1] + list(l.values())[2:])))
print(len(L), 'mudaram;', collections.Counter((l['tipo_antes'], l['tipo_depois']) for l in L)); print('outros dados diferentes:', outro or 'nenhum')
f = lambda P: {os.path.relpath(os.path.join(d, n), P): open(os.path.join(d, n), 'rb').read() for d, _, F in os.walk(P) for n in F}; fa, fb = f(A), f(B); print('ficheiros diferentes:', sorted(k for k in fa.keys() | fb.keys() if fa.get(k) != fb.get(k)))
