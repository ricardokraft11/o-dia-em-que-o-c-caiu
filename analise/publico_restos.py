#!/usr/bin/env python3
"""Leitura integral da grafia nova no Público e no P3 (2009-2023). Cada trecho recebe um número estável (casa|instante|endereço|palavra|contexto).
Uso: publico_restos.py lista [de] [ate]   mostra os ainda não lidos, com contexto
     publico_restos.py marca              lê do stdin linhas "número código" e grava em dados/tabelas/publico_lidos.csv
     publico_restos.py resumo"""
from restos import *; import csv, hashlib, pickle
ARQ = f'{R}/dados/tabelas/publico_lidos.csv'; CACHE = f'{R}/dados/bruto/publico_oc.pickle'
COD = dict(c='comentário de leitor', o='opinião, coluna ou blogue de autor', g='agência', p='publicidade ou conteúdo comercial', a='agenda, sinopse ou programação', n='nome próprio ou título de obra', q='citação ou documento transcrito', b='autor ou texto brasileiro', v='vídeo ou legenda de imagem', s='sátira ou texto sobre o Acordo', t='texto da redação', u='não se consegue dizer', x='erro de medida', e='PÚBLICO na Escola (projeto para escolas)', j='texto de serviço do sítio (privacidade, assinaturas, ficha técnica)', f='texto de autor convidado ou parceiro')
def todos():
    m = os.path.getmtime(f'{R}/dados/bruto/deriva.sqlite')
    if os.path.exists(CACHE):
        k, L = pickle.load(open(CACHE, 'rb'))
        if k == m: return L
    L = []
    for c in ('publico', 'p3'):
        for o in ocorrencias(c, 'n', '20090101', '20261231', lim=100000):
            i = o['i']; t = o['texto']; h = hashlib.blake2b(f"{c}|{o['forma'].lower()}|{re.sub('[^a-zà-ú]', '', t[max(0, i - 45):i + 45].lower())}".encode(), digest_size=4).hexdigest()
            L.append(dict(id=h, casa=c, ts=o['ts'], url=o['url'], tipo=o['tipo'], data=o['data'], forma=o['forma'], chave=o['chave'], ctx=t[max(0, i - 150):i + 110], i=min(i, 150), regra=origem(o['url'], o['titulo'], t, i, o['forma'])))
    vis = {}; [vis.setdefault(o['id'], o) for o in sorted(L, key=lambda o: o['ts'])]; L = list(vis.values())
    pickle.dump((m, L), open(CACHE, 'wb')); return L
def lidos(): return {r['id']: r for r in csv.DictReader(open(ARQ, encoding='utf8'))} if os.path.exists(ARQ) else {}
if __name__ == '__main__':
    L = todos(); ja = lidos(); P = [o for o in L if o['id'] not in ja]
    if sys.argv[1] == 'lista':
        a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 60); print('por ler', len(P), 'de', len(L))
        # uma linha por página de artigo (o veredito vale para todos os trechos dela, "id*"); nas capas, uma linha por trecho
        G = collections.OrderedDict()
        for o in P: G.setdefault(o['id'] if o['tipo'] == 'capa' else (o['url'], o['ts'][:8]), []).append(o)
        for g in list(G.values())[a:b]:
            print(g[0]['id'] + ('*%d' % len(g) if len(g) > 1 else ''), g[0]['casa'][0] + g[0]['ts'][2:8], ' ## '.join(o['ctx'][max(0, o['i'] - 75):o['i']] + '»' + o['ctx'][o['i']:o['i'] + 40] for o in g[:2]), '|', re.sub(r'https?://(www\.)?|publico\.pt', '', g[0]['url'])[-52:])
    if sys.argv[1] == 'marca':
        D_ = {o['id']: o for o in L}
        for ln in sys.stdin:
            for par in ln.split(','):
                w = par.split()
                if len(w) == 2 and w[0].endswith('*'):            # página inteira
                    o = D_[w[0][:-1]]; ln_ = [x for x in L if x['url'] == o['url'] and x['ts'][:8] == o['ts'][:8]]
                    for x in ln_: ja[x['id']] = dict(id=x['id'], casa=x['casa'], instante=x['ts'], palavra=x['forma'], origem=COD[w[1]], contexto=x['ctx'], url=liga(x['url'], x['ts']))
                    continue
                if len(w) == 2 and w[0] in D_ and w[1] in COD: o = D_[w[0]]; ja[w[0]] = dict(id=w[0], casa=o['casa'], instante=o['ts'], palavra=o['forma'], origem=COD[w[1]], contexto=o['ctx'], url=liga(o['url'], o['ts']))
                elif w: print('ignorado', w)
        with open(ARQ + '.tmp', 'w', newline='', encoding='utf8') as f: c = csv.DictWriter(f, ['id', 'casa', 'instante', 'palavra', 'origem', 'contexto', 'url']); c.writeheader(); c.writerows(ja.values()); f.flush(); os.fsync(f.fileno())
        os.replace(ARQ + '.tmp', ARQ); print('lidos', len(ja))
    if sys.argv[1] == 'resumo':
        for c in ('publico', 'p3'): k = collections.Counter(r['origem'] for r in ja.values() if r['casa'] == c); print(c, sum(k.values()), k.most_common())
