#!/usr/bin/env python3
"""De onde vem a grafia minoritária depois da virada (ou, nas casas que não adotaram, desde sempre).
A origem é decidida pelo ENDEREÇO e pelo CONTEXTO de 260 caracteres no texto integral. Regras em ORIG, na ordem; a primeira que casar vale."""
from comum import *
C = 260
COM = re.compile(r'(coment[aá]rio|denunciar|responder|anónimo|anonimo|leitor(es)? d|\d+ ?h ?\d*.{0,20}(lisboa|porto|faro|braga)|iniciar sess[aã]o para comentar|votar|reportar abuso|inapropriado|regist(e|o).{0,20}coment|link permanente|escreveu:|às \d\d:\d\d)', re.I)
ORIG = [
 ('comentário de leitor', lambda u, c, t: bool(re.search(r'coment|forum|f[oó]rum', u, re.I)) or len(COM.findall(c)) >= 2),
 ('agência (assinada)', lambda u, c, t: bool(re.search(r'(\(Lusa\)|Lusa/|/Lusa|\bLusa\b|AFP|Reuters|LUSA)', c)) or 'lusa' in u.lower()),
 ('vídeo ou multimédia', lambda u, c, t: bool(re.search(r'multimedia|/video|videos?[/.]|galeria|fotogaler|infograf', u, re.I))),
 ('opinião, coluna ou blogue', lambda u, c, t: bool(re.search(r'opini|colun|cronic|blog|editorial|/autor/', u, re.I))),
 ('agenda e programação', lambda u, c, t: bool(re.search(r'agenda|cinecartaz|guiadolazer|lazer\.|programa|televis|/tv\b|roteiro|cartaz|sess[oõ]es', u, re.I)) or bool(re.search(r'(\d{1,2}h\d{0,2}[^a-z]{1,6}.*\d{1,2}h\d{0,2}|bilhetes?|sinopse|maestro|orquestra|soprano)', c, re.I))),
 ('conteúdo comercial', lambda u, c, t: bool(re.search(r'public(idade|a[cç])|patrocin|paid|brand|studio|emprego|imobili|classific|loja|assina|promo', u, re.I)) or bool(re.search(r'\b(publicidade|patrocinad|conteúdo comercial|suplemento comercial|compre|encomend|oferta|PVP|€ ?\d|\d ?€)\b', c, re.I))),
 ('nome próprio ou citação', None),
 ('texto da redação ou não identificado', lambda u, c, t: True)]
def nome(f, c, i):
    """Maiúscula no meio da frase, ou aspas abertas antes da palavra (dentro de 200 caracteres)."""
    a = c[:i]; asp = (a.count('“') > a.count('”')) or (a.count('«') > a.count('»')) or a.count('"') % 2 == 1
    return asp or (f[0].isupper() and not f.isupper() and bool(re.search(r'[a-zà-ú,] ?$', a)) )
def origem(url, tit, t, i, f):
    c = t[max(0, i - C):i + C]; k = min(i, C)
    for n, r in ORIG:
        if r is None:
            if nome(f, c, k): return n
        elif r(url, c, tit): return n
def ocorrencias(casa, est, de, ate, lim=4000, classe='consoante', sem=7):
    """Trechos vivos da casa na grafia `est`, com o texto integral da página em que apareceram pela 1.ª vez."""
    L = DV.execute("SELECT o.chave,o.forma,o.trecho,o.ts1,o.url,o.tipo,o.data,p.resp,p.titulo,o.fixo FROM oc o JOIN pg p ON p.casa=o.casa AND p.ts=o.ts1 AND p.url=o.url WHERE o.casa=? AND o.est=? AND o.classe=? AND o.ts1>=? AND o.ts1<=? AND o.fixo=0", (casa, est, classe, de, ate + '9')).fetchall()
    if len(L) > lim: L = random.Random(sem).sample(L, lim)
    L.sort(key=lambda r: (r[7], r[4], r[3])); vis = {}
    for ch, f, tr, ts, u, tp, dt, rid, tit, fx in L:
        k = (u, ts)
        if k not in vis: vis.clear(); vis[k] = texto(rid, u, ts)
        t = vis[k]; a, _, d = re.split('[«»]', tr)[:3]
        toks = (a + f + d).split() and [re.escape(x) for x in TOK.findall(a)[-3:] + [f] + TOK.findall(d)[:3]]
        m = re.search(r'[^A-Za-zÀ-ÿ]+'.join(toks), t)
        if not m: continue
        i = t.find(f, m.start()); yield dict(chave=ch, forma=f, ts=ts, url=u, tipo=tp, data=dt, titulo=tit, texto=t, i=i, antiga=bool(dt and (dia(ts) - dia(dt)).days > 365))
if __name__ == '__main__':
    casa, est, de, ate = sys.argv[1:5]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    G = collections.defaultdict(list)
    for o in ocorrencias(casa, est, de, ate): G['página republicada (texto com mais de um ano)' if o['antiga'] and est == 'a' else origem(o['url'], o['titulo'], o['texto'], o['i'], o['forma'])].append(o)
    T = sum(map(len, G.values())); random.seed(3)
    for k, v in sorted(G.items(), key=lambda x: -len(x[1])):
        print('##', k, len(v), '%.0f%%' % (100 * len(v) / T), 'páginas', len({o['url'] for o in v}))
        for o in random.sample(v, min(n, len(v))): print('   ', o['ts'][:8], o['data'], o['texto'][max(0, o['i'] - 90):o['i'] + 70].replace('\n', ' '), '|', o['url'][:110])
