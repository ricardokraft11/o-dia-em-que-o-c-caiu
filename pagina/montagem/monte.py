#!/usr/bin/env python3
"""dados/monte.json: o monte da seção 10. Cada letra vale dois mil trechos na grafia nova (numeros.json → letras). As letras são o c e o p da Archivo, com o contorno verdadeiro,
largadas uma a uma e deixadas assentar por um motor de física 2D (pymunk, licença MIT; só é preciso para refazer este arquivo). A semente é fixa: dá sempre o mesmo monte.
A última letra fica de fora do desenho e traz o caminho da queda, para a página a deixar cair quando o leitor chega."""
from base import *; import math, random, sys
import pymunk; from pymunk.autogeometry import convex_decomposition
from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; from fontTools.pens.recordingPen import DecomposingRecordingPen; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.transformPen import TransformPen
LARG, PESO, VALE = 88, 900, 2000
def letras():
    f = instancer.instantiateVariableFont(TTFont(f'{P}/fontes/orig/archivo_Archivo-wdth_wght.ttf'), dict(wdth=LARG, wght=PESO), inplace=False); G = f.getGlyphSet(); u = f['head'].unitsPerEm; O = {}
    for ch in 'cp':
        r = DecomposingRecordingPen(G); G[ch].draw(r); C = []; at = None
        for op, a in r.value:
            if op == 'moveTo': C.append([a[0]]); at = a[0]
            elif op == 'lineTo': C[-1].append(a[0]); at = a[0]
            elif op == 'qCurveTo':
                pts = list(a)
                for i in range(len(pts) - 1):
                    c = pts[i]; fim = pts[-1] if i == len(pts) - 2 else ((c[0] + pts[i+1][0]) / 2, (c[1] + pts[i+1][1]) / 2)
                    for k in range(1, 4): t = k / 3; C[-1].append(tuple((1-t)**2 * at[j] + 2*t*(1-t) * c[j] + t*t * fim[j] for j in (0, 1)))
                    at = fim
        fora = max(C, key=lambda c: abs(sum(c[i-1][0] * c[i][1] - c[i][0] * c[i-1][1] for i in range(len(c))))); xs, ys = [p[0] for p in fora], [p[1] for p in fora]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        s = SVGPathPen(G, ntos=lambda v: f'{v:.0f}'); G[ch].draw(TransformPen(s, (1000 / u, 0, 0, -1000 / u, -cx * 1000 / u, cy * 1000 / u)))        # desenho centrado na letra, em milésimos de corpo, y para baixo
        O[ch] = dict(d=s.getCommands(), pol=[((x - cx) / u, (cy - y) / u) for x, y in fora])
    return O
def corpo(sp, pol, em, x, y, a):
    q = [(px * em, py * em) for px, py in pol]; q = [p for i, p in enumerate(q) if math.dist(p, q[i-1]) > .02 * em]; ar = sum(q[i-1][0] * q[i][1] - q[i][0] * q[i-1][1] for i in range(len(q)))
    q = q if ar > 0 else q[::-1]; pc = convex_decomposition(q + [q[0]], .012 * em); m = 1; b = pymunk.Body(m, pymunk.moment_for_poly(m, q)); b.position = (x, y); b.angle = a; fs = []
    for h in pc:
        s = pymunk.Poly(b, h[:-1] if h[0] == h[-1] else h, radius=.004 * em); s.friction = .62; s.elasticity = .08; fs.append(s)
    sp.add(b, *fs); return b
def monte(L, W, em, abre, seed):
    """W: largura em px; abre: por onde as letras caem, em parte da largura."""
    R = random.Random(seed); n = NU['letras']; nc, np = round(n['c'] / VALE), round(n['p'] / VALE); fila = ['c'] * (nc - 1) + ['p'] * np; R.shuffle(fila); sp = pymunk.Space(); sp.gravity = (0, 2400); sp.iterations = 25; H = 0
    for a, b in (((-60, 0), (W + 60, 0)), ((0, 40), (0, -6000)), ((W, 40), (W, -6000))): s = pymunk.Segment(sp.static_body, a, b, 1); s.friction = .9; sp.add(s)
    B = []; dt = 1 / 240
    alto = lambda: min([-em] + [b.position.y for _, b in B if b.velocity.length < 60]) - 5 * em
    for i, ch in enumerate(fila):
        B.append((ch, corpo(sp, L[ch]['pol'], em, W * (.5 + (R.random() - .5) * abre), alto(), R.uniform(-3.1, 3.1))))
        for _ in range(26): sp.step(dt)
    for _ in range(240 * 6): sp.step(dt)
    base = [[ch, round(b.position.x, 1), round(b.position.y, 1), round(math.degrees(b.angle) % 360)] for ch, b in B]
    topo = min(b.position.y for _, b in B); fx = pymunk.Space(); fx.gravity = (0, 2400); fx.iterations = 25          # o monte assente vira chão para a última letra
    for a, b in (((-60, 0), (W + 60, 0)), ((0, 40), (0, -6000)), ((W, 40), (W, -6000))): s = pymunk.Segment(fx.static_body, a, b, 1); s.friction = .9; fx.add(s)
    for _, b in B:
        for s in b.shapes: q = pymunk.Poly(fx.static_body, [b.local_to_world(v) for v in s.get_vertices()], radius=.004 * em); q.friction = .62; q.elasticity = .08; fx.add(q)
    velho, sp = sp, fx; u = corpo(sp, L['c']['pol'], em, W * .5 + em * .1, topo - (6.5 * em if W > 700 else 8 * em), -.14); u.angular_velocity = 1.6; cam = [[u.position.x, u.position.y, u.angle]]
    for k in range(240 * 4):
        sp.step(dt)
        if k % 8 == 7: cam.append([u.position.x, u.position.y, u.angle])
        if k > 100 and u.velocity.length < 1 and abs(u.angular_velocity) < .05: break
    x = max(b.position.x for _, b in B), min(b.position.x for _, b in B); assert all(-1 < c[1] < W + 1 and c[2] < 2 for c in base) and len(base) + 1 == nc + np
    return dict(W=W, em=em, alto=round(-topo + .5 * em), letras=base, queda=[[round(a, 1), round(b, 1), round(math.degrees(c))] for a, b, c in cam], fps=30)
if __name__ == '__main__':      # monte.py largo | estreito, um de cada vez; cada um grava a sua parte
    NU = json.load(open(f'{P}/dados/numeros.json')); L = letras(); arq = f'{P}/dados/monte.json'; O = json.load(open(arq)) if os.path.exists(arq) else {}; O['formas'] = {k: v['d'] for k, v in L.items()}; O['vale'] = VALE
    for q in sys.argv[1:] or ('largo', 'estreito'): O[q] = monte(L, 1408, 99, .42, 7) if q == 'largo' else monte(L, 328, 52, .5, 7)      # metade das letras, cada uma com o dobro da área
    print({k: (O[k]['alto'], len(O[k]['letras']), len(O[k]['queda']), O[k]['queda'][-1]) for k in ('largo', 'estreito') if k in O}, grava('dados/monte.json', O))
