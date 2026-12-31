#!/usr/bin/env python3
"""Trechos que estão num comentário de leitor e não em texto do jornal. O comentário reconhece-se por estar entre duas marcas do próprio sítio:
votos, «Denunciar», «Responder», «Reportar abusivo», «seguir utilizador» (cada jornal e época tem as suas). Uma data com hora não chega: as listas de notícias também a têm.
Lê log/coment.pkl (feito por log/explora_coment.py: 1500 letras antes e 700 depois de cada trecho tirado de um artigo). Saída: dados/bruto/comentarios.csv (casa, par, lado, h), que consolida.py usa; dados/comentarios.csv (contagem).
uso: comentarios.py [quantos_ler]"""
from base_regua import *
import pickle
MES = '(?:Jan|Fev|Mar|Abr|Mai|Jun|Jul|Ago|Set|Out|Nov|Dez)'; DIA = '(?:(?:Segunda|Ter.{1,2}a|Quarta|Quinta|Sexta)-[Ff]eira|S.{1,2}bado|Domingo), \\d{1,2} \\w+'
S = re.compile(r'[Ss]eguir utilizador|Reportar abusivo|coment.{1,2}rio abusivo|Denunciar (?:Responder|Denunciado|Coment)|Responder Denunciar|Denunciar(?= \d\d-\d\d-20\d\d)|Vota.{1,4}o: ?[+-]?\d+ \(\d+ votos?\)|N.{1,2}o Gostar \(\d+\)|Inicie a sess.{1,2}o para responder| - \d{1,2} ' + MES + r' 20\d\d \| \d\d: ?\d\d')
R9 = re.compile(r'• \d\d?:\d\d - |' + DIA + r' •'); C9 = re.compile(r'COMENT.{1,2}RIOS ' + DIA + '|' + DIA + r' • \d\d?:\d\d - ')
OB = re.compile(r'(?<=[a-zà-ÿ.] )\d{1,2} ' + MES + r' 20\d\d(?= [A-ZÀ-Ý])'); OC = re.compile(r'\b\d+ [Cc]oment.rios?\b')
def marca(casa, antes, depois):
    if S.search(antes) and S.search(depois): return 'marcas'
    if casa == 'record' and C9.search(antes) and (R9.search(depois) or R9.search(antes[-600:])) and not re.search(r'ÚLTIMAS|Mais notícias|Outros inquéritos|INQUÉRITO', antes[C9.search(antes).end():]): return 'record 2009'
    if casa == 'observador' and OC.search(antes) and OB.search(antes[OC.search(antes).end() - 1:]) and (OB.search(depois) or 'para responder' in depois): return 'observador'
    return ''
if __name__ == '__main__':
    O = [o for o in pickle.load(open(f'{AQUI}/log/coment.pkl', 'rb')) if o[8] >= 0]; X = [(*o[:10], o[10], marca(o[0], o[9], o[10])) for o in O]; F = [x for x in X if x[11]]; n = collections.Counter(x[0] for x in X); m = collections.Counter(x[0] for x in F)
    print('trechos de artigos', len(X), '| em comentário', len(F)); print({c: f'{m[c]}/{n[c]}' for c in sorted(m, key=lambda c: -m[c])}); print(collections.Counter(x[11] for x in F))
    with open(f'{AQUI}/dados/bruto/comentarios.csv', 'w', newline='') as g: w = csv.writer(g); w.writerow(('casa', 'par', 'lado', 'h')); w.writerows((x[0], x[3], x[4], x[5]) for x in F)
    esc = {r['par'] for r in le} if (le := list(csv.DictReader(open(f'{AQUI}/dados/pares_escolhidos.csv')))) else set(); q = collections.Counter((x[3], x[4]) for x in F); tot = collections.Counter({(p, l): k for p, l, k in C.execute(f"SELECT par,lado,count(*) FROM t WHERE conta=1 AND lado<>'c' AND casa IN ({IMP}) GROUP BY 1,2")})
    L = [dict(par=p, trechos=tot[p, 'a'] + tot[p, 'b'], em_comentario=q[p, 'a'] + q[p, 'b'], parte='%.4f' % ((q[p, 'a'] + q[p, 'b']) / (tot[p, 'a'] + tot[p, 'b'])), comentario_A=q[p, 'a'], comentario_B=q[p, 'b']) for p in sorted(esc, key=lambda p: -(q[p, 'a'] + q[p, 'b']))]; grava_csv('comentarios.csv', L)
    for l in L[:12]: print('  ', *l.values())
    if len(sys.argv) > 1:
        k = int(sys.argv[1]); random.seed(11)
        for c in sorted(m, key=lambda c: -m[c]):
            y = [x for x in F if x[0] == c]
            for x in random.sample(y, min(k, len(y))): print('TIRA', c, x[1][:8], x[3], x[11], '|', x[9][-170:], '>>>', x[10][:90])
