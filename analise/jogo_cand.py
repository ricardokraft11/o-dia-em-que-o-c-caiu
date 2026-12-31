#!/usr/bin/env python3
"""Candidatos a trecho do jogo: frase curta de página inicial ou secção, com palavra que entrega a data, sem nome de pessoa nem ano escrito."""
from comum import *
COMUNS = set('Portugal Lisboa Porto Governo Estado Europa Europeia União Assembleia República Bruxelas Brasil Espanha Banco Benfica Sporting Braga Madeira Açores Coimbra Algarve Parlamento Ministério Direção Direcção Geral Nacional Seleção Selecção Tribunal Câmara Municipal FMI OE PSD PS BCE Lusa França Alemanha Grécia China Angola EUA'.split())
def bom(f):
    if re.search(r'\b(19|20)\d\d\b|https?:|[|■•»«]|\.\.\.|©|@|\d{1,2}[:h]\d\d|seguir utilizador|Coment', f): return False
    w = re.findall(r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wà-ÿ'-]+", f[1:]); return sum(x not in COMUNS for x in w) <= 1
if __name__ == '__main__':
    r = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 8); casas = sys.argv[2].split(',') if len(sys.argv) > 2 else 'publico dn jn expresso cm sol i record abola ojogo negocios economico rtp tsf rr tvi sicn visao sabado observador lusa governo dre'.split()
    for c in casas:
        n = 0
        for y in r.sample(range(int(sys.argv[3]) if len(sys.argv) > 3 else 2007, int(sys.argv[4]) if len(sys.argv) > 4 else 2022), min(15, (int(sys.argv[4]) if len(sys.argv) > 4 else 2022) - (int(sys.argv[3]) if len(sys.argv) > 3 else 2007))):
            ps = DV.execute("SELECT url,ts,resp,a,n FROM pg WHERE casa=? AND ts>=? AND ts<? AND tipo IN ('capa','secao') AND a+n>=3", (c, '%d0101' % y, '%d0101' % (y + 1))).fetchall()
            if not ps: continue
            u, ts, rid, a, nn = r.choice(ps); t = texto(rid, u, ts); fs = []
            for f in re.findall(r'(?<=[.!?] )[A-ZÁÉÍÓÚ][^.!?]{70,185}[.!?]', t):
                fo = [forma(x.lower()) for x in TOK.findall(f)]; k = [x for x in fo if x and x[0] in ('consoante',)]
                if k and bom(f): fs.append((len({x[2] for x in k}) * 5 + len(k), f))
            if fs: print(c, ts, max(fs)[1], '|', u[:70]); n += 1
            if n >= 4: break
