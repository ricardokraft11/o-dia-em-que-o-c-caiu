#!/usr/bin/env python3
"""Lê as respostas guardadas da coleta das datas com as regras de consolida.py de agora: frase, inglês, texto fixo, data, filtros, as duas formas na janela, comentários de leitores e a casa certa do endereço.
Cada trecho leva o peso do pedido de onde veio: páginas que o arquivo diz ter com aquela palavra, a dividir pelas que devolveu (no máximo 100 por pedido). Só conta o trecho da palavra que o pedido procurava.
uso: datas_le.py K N  -> dados/bruto/datas_K.sqlite (tabela n: um trecho por linha; tabela q: um pedido por linha)"""
import hashlib, sys, time
from confere_datas import *
from comentarios import marca
from casas import casa_certa
def pedacos(low, st):
    c = []
    for s in st:
        i = low.find(s)
        while i >= 0: c.append((max(0, i - 80), min(len(low), i + 80 + len(s)))); i = low.find(s, i + len(s))
    c.sort(); o = []
    for a, b in c:
        if o and a <= o[-1][1]: o[-1][1] = max(b, o[-1][1])
        else: o.append([a, b])
    return o
def troca(r, O):
    par, casa = r['par'], r['casa']; X = {}; W = {}; J = janelas(r['intervalo_de'], r['intervalo_ate']); mesma = FORMA[par][0].lower() == FORMA[par][1].lower()
    for k, (a, b) in enumerate(J):
        for l in (0, 1):
            u = pedido_original(par, casa, l, a, b, dedup=2); j = json.loads((do_estudo(u) or rede.guardado(u))[1]); it = j['response_items']; n = len({(i['originalURL'], i['tstamp']) for i in it}); N = max(j['estimated_nr_results'] or 0, n); W[k, 'ab'[l]] = N / n if n else 0
            O.execute('INSERT INTO q VALUES(?,?,?,?,?,?,?,?)', (par, casa, k, a, b, 'ab'[l], N, n))
            for i in it: X.setdefault((i['originalURL'], i['tstamp']), [i.get('snippet') or '', i.get('title') or '', set()])[2].update((k, z) for z in ('ab' if mesma else 'ab'[l]))
    dias = collections.defaultdict(set); T = {}; rx = PARD[par]['rx']; st = [s.lower() for s in PARD[par]['stem']]; OUT = {l: [r2 for z, r2 in rx if z == {'a': 'b', 'b': 'a'}[l]] for l in 'ab'}; fora_casa = 0
    for u, ts in X: dias[u].add(ts[:8])
    for (u, ts), (s, tit, de) in X.items():
        if casa_certa(casa, u, ts, tit) != casa: fora_casa += 1; continue
        t = ESP.sub(' ', html.unescape(TAG.sub('', s))).strip(); low = t.lower(); jan = pedacos(low, st) if len(low) == len(t) else [(0, len(t))]
        if not jan: continue
        tp = tipo(u, len(dias[u])); dt = None if tp != 'artigo' else data_de(u, t, ts)
        for lado, r1 in rx:
            if lado == 'c': continue
            for m in (m for x, y in jan for m in r1.finditer(t, x, y)):
                a, b = m.span(); e = TOK.findall(t[max(0, a - 90):a])[-3:]; d = TOK.findall(t[b:b + 90])[:3]; h = int.from_bytes(hashlib.blake2b(' '.join(e + ['|'] + d).lower().encode(), digest_size=7).digest(), 'big'); o = T.get((lado, h)); pd = {k for k, z in de if z == lado}
                if o is None: o = T[lado, h] = dict(ts2=ts, vezes=0, urls=set(), capa=0, ts1='9')
                if ts < o['ts1']: o.update(ts1=ts, forma=m[0], url=u, tipo=tp, data=dt, frase=int(bool((e and e[-1][0].islower()) or (d and d[0][0].islower()))), trecho=t[max(0, a - 110):a] + '«' + m[0] + '»' + t[b:b + 110], coment=int(tp == 'artigo' and bool(marca(casa, t[max(0, a - 1500):a], t[b:b + 700]))), pedido=min(pd) if pd else -1)
                o['ts2'] = max(o['ts2'], ts); o['vezes'] += 1; o['urls'].add(u); o['capa'] |= tp != 'artigo'
    L = []
    for (lado, h), o in T.items():
        i = o['trecho'].find('«' + o['forma'] + '»'); a, d = o['trecho'][:i], o['trecho'][i + len(o['forma']) + 2:]
        fixo = dif(o['ts1'], o['ts2']) > 45 and (o['capa'] or len(o['urls']) >= 3); datado = o['tipo'] != 'artigo' or (o['data'] is not None and 0 <= dif(o['data'], o['ts1']) <= 30)
        mot = 'menu' if not o['frase'] else 'inglês' if ingles(o['trecho']) else 'fixo' if fixo else 'sem data' if not datado else 'regra' if fora(par, lado, o['forma'], o['trecho']) else 'duas formas' if any(q.search(a) or q.search(d) for q in OUT[lado]) else 'comentário' if o['coment'] else 'outro pedido' if o['pedido'] < 0 else ''
        L.append((par, casa, lado, h, o['forma'], o['ts1'], o['ts2'], o['url'], o['tipo'], o['data'], o['trecho'], mot, o['pedido'], W.get((o['pedido'], lado), 0)))
    O.executemany('INSERT INTO n VALUES(' + ','.join('?' * 14) + ')', L); O.commit(); return len(X), len(L), sum(not x[11] for x in L), fora_casa
if __name__ == '__main__':
    k, n = int(sys.argv[1]), int(sys.argv[2]); F = f'{AQUI}/dados/bruto/datas_{k}.sqlite'
    if os.path.exists(F): os.remove(F)
    O = sqlite3.connect(F); O.execute('PRAGMA synchronous=OFF'); O.execute('CREATE TABLE n(par,casa,lado,h INT,forma,ts1,ts2,url,tipo,data,trecho,motivo,pedido INT,peso REAL)'); O.execute('CREATE TABLE q(par,casa,k INT,de,ate,lado,existem INT,vieram INT)'); t0 = time.time()
    for i, r in enumerate(fila_original()):
        if i % n == k: print(time.strftime('%H:%M:%S'), r['par'], r['casa'], *troca(r, O), flush=True)
    O.commit(); os.sync(); print('FIM', k, '%.0fs' % (time.time() - t0), flush=True)
