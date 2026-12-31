#!/usr/bin/env python3
"""site-dados/palavras-<letra>.json e palavras-indice.json: contagens por palavra, casa e ano, mais a primeira página com a grafia nova.
Contagem = trechos distintos (menus incluídos uma vez só), em capas, secções e artigos com data declarada até 30 dias antes da captura."""
from comum import *; import csv, unicodedata
MIN = 40
def sem(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
def fresco(tp, dt, ts): return tp != 'artigo' or (dt and (dia(ts) - dia(dt)).days <= 30)
SO = {'jornal', 'desporto', 'economia', 'rádio e TV', 'revista', 'portal', 'agência', 'Estado', 'suplemento'}   # tipos de casa que entram na ficha da palavra
def contagens(V):
    N = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])); P = {}; T = collections.Counter()
    for casa, est, cl, ch, ts, u, tp, dt in DV.execute("SELECT casa,est,classe,chave,ts1,url,tipo,data FROM oc WHERE classe IN ('consoante','acento','hifen','dupla','facto','hiper','mes')"):
        if CASAS[casa][1] not in SO or not fresco(tp, dt, ts): continue
        T[cl, ch] += 1
        N[cl, ch][casa, ts[:4]][est == 'n'] += 1
        if est == 'n' and cl in ('consoante', 'acento', 'hifen'):
            k = (cl, ch, casa)
            g = V.get(casa, {}).get('primeira_captura_nova') or '0'
            if ts[:8] >= g and (k not in P or ts < P[k][0]): P[k] = (ts, u)      # primeira página com a grafia nova a partir da virada da casa
    # Egipto/Egito vem de passagem à parte (egipto.py), com a mesma regra de trecho distinto
    pe = f'{R}/dados/bruto/egipto.sqlite'
    if os.path.exists(pe):
        for casa, est, ts, u, tp, dt in sqlite3.connect(f'file:{pe}?mode=ro', uri=True, timeout=60).execute('SELECT casa,est,ts1,url,tipo,data FROM oc'):
            if CASAS[casa][1] not in SO or not fresco(tp, dt, ts): continue
            k = ('consoante', 'Egipto'); T[k] += 1; N[k][casa, ts[:4]][est == 'n'] += 1
            if est == 'n' and ts[:8] >= (V.get(casa, {}).get('primeira_captura_nova') or '0') and ((*k, casa) not in P or ts < P[(*k, casa)][0]): P[(*k, casa)] = (ts, u)
    return N, P, T
if __name__ == '__main__':
    from viradas_final import carrega; V = carrega()
    N, P, T = contagens(V); casas = sorted({c for v in N.values() for c, _ in v}); ix = {c: i for i, c in enumerate(casas)}
    from lexico import DUP_A, FACTO, HIPER, HIFEN, CLASSE
    letras = collections.defaultdict(list); indice = []; linhas = []
    sel = [k for k, t in T.most_common() if t >= MIN or k[0] == 'facto'][:1000]; PP = collections.defaultdict(dict)
    for (q, h, casa), v in P.items(): PP[q, h][ix[casa]] = list(v)
    for cl, ch in sel:
        nova = {'consoante': ANT, 'acento': ANT, 'hifen': ANT, 'dupla': DUP_A, 'facto': FACTO, 'hiper': HIPER}.get(cl, {}).get(ch) or ('Egito' if ch == 'Egipto' else None) or (HIFEN.get(ch) if cl == 'hifen' else ch.lower())
        tipo = {'consoante': 'muda', 'acento': 'muda', 'hifen': 'muda', 'mes': 'muda', 'dupla': 'dupla', 'facto': 'não muda', 'hiper': 'não muda'}[cl]
        c = {}
        for (casa, ano), (a, n) in N[cl, ch].items(): c.setdefault(ix[casa], {})[ano[2:]] = [a, n]; linhas.append((ch, nova, tipo, casa, ano, a, n))
        d = dict(a=ch, n=nova, t=tipo, r=cl, c=c)
        if tipo == 'não muda': d['n'] = ch; d['x'] = nova                     # x = forma sem a consoante (erro, grafia brasileira ou, em «fato», peça de roupa)
        pp = PP.get((cl, ch))
        if pp: d['p'] = pp
        letras[sem(ch[0]).lower()].append(d); indice.append([ch, d['n'], tipo, T[cl, ch]])
    for ch in 'pacto apto rapto técnico eucalipto néctar compacto intelecto'.split():      # também não mudam; sem contagem
        if not any(i[0] == ch for i in indice): letras[sem(ch[0]).lower()].append(dict(a=ch, n=ch, t='não muda', r='hiper', c={})); indice.append([ch, ch, 'não muda', 0])
    tot = sum(grava(f'site-dados/palavras-{l}.json', v) for l, v in letras.items())
    print('palavras', len(indice), 'bytes', tot, 'índice', grava('site-dados/palavras-indice.json', dict(casas=casas, letras=sorted(letras), palavras=indice)))
    with open(f'{R}/dados/tabelas/palavras_por_casa_e_ano.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f); w.writerow(['anterior', 'nova', 'tipo', 'casa', 'ano', 'trechos_grafia_anterior', 'trechos_grafia_nova']); w.writerows(sorted(linhas)); f.flush(); os.fsync(f.fileno())
