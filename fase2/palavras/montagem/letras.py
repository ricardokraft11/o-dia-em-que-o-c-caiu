"""letras.py: o eixo de esticar. Escreve ../letras.js (as letras dos pares da página e de contratar e despedir) e ../letras-mais.js (as outras e os algarismos, que só as palavras livres pedem), com cada letra desenhada em sete larguras (nós), do muito apertado ao muito esticado.
Entre dois nós tudo é interpolação linear, ponto a ponto: a largura de uma palavra é linear no eixo e acha-se sem tentativas.

  nó 0  a largura 62 da Archivo, apertada a 30%: horizontais mais finas, para as letras não fecharem
  nó 1  Archivo, largura 62     nó 2  largura 100     nó 3  largura 125
  nós 4, 5, 6  duas, quatro e dez vezes mais largas que o nó 3. A letra cresce pelo eixo de largura da própria fonte (os brancos abrem, as hastes quase não);
               as hastes engrossam só o que for preciso para o cinzento da palavra ficar igual. As diagonais (A, V, X…) crescem por escala, para não afinar.
               Os espaços entre letras não crescem: a palavra continua a ser uma barra.
Acentos: a letra acentuada baixa para 87% e o acento, mais fino, sobe só 10% acima da maiúscula. O intervalo entre linhas é de 17%: nenhuma linha invade a de cima.
A cedilha desce 4%, para não encontrar um til da linha de baixo.
Unidade: a altura da maiúscula vale 1. Uso: letras.py [prova]"""
import functools, json, sys; from mestres import *; import uharfbuzz as hb, cairo
NOS = 7; S_NO = (2, 4, 10); ESTREITO = .3
DIAG = dict(A=1, V=1, W=1, X=1, Y=1, K=.6, Z=.6, M=.5, R=.25, Q=.2, **{'4': .5, '7': .5})
SOBRE = {'Á': 'A', 'À': 'A', 'Â': 'A', 'Ã': 'A', 'É': 'E', 'Ê': 'E', 'Í': 'I', 'Ó': 'O', 'Ô': 'O', 'Õ': 'O', 'Ú': 'U', 'Ü': 'U'}      # letra com acento por cima
CORTE, FOLGA, TETO = .87, .045, 1.10      # altura da letra acentuada; espaço entre ela e o acento; até onde o acento sobe
LETRAS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ''.join(SOBRE) + 'Ç' + '-' + 'Internet' + 'internet' + '0123456789'
LETRAS = ''.join(dict.fromkeys(LETRAS)); 
esq = lambda P: P - [P[:, 0].min(), 0]; larg = lambda P: P[:, 0].max() - P[:, 0].min()
mistura = lambda a, b: np.column_stack([a[:, 0], b[:, 1]])      # horizontais de um desenho, verticais de outro

def dele(ch, w, gx, gy=None):
    P, on, fins, _ = glifo(ch, w, gx); return (mistura(P, glifo(ch, w, gy)[0]) if gy else P), on, fins
def hastes(S, phi):
    """Quanto andar no eixo da largura (e) e no do peso (k) para o H ficar S vezes mais largo com a haste a valer phi da largura."""
    a = glifo('H', 125, 900)[0]; dW = a - glifo('H', 100, 900)[0]; dB = a - glifo('H', 125, 600)[0]; w = lambda P: P[6, 0] - P[0, 0]; s = lambda P: P[2, 0] - P[0, 0]
    return np.linalg.solve([[w(dW), w(dB)], [s(dW), s(dB)]], [S * w(a) - w(a), phi * S * w(a) - s(a)])
def peso_de(leve):
    """O peso em que a haste vertical da largura 125 vale leve vezes a do peso 900."""
    s = lambda g: (lambda H: H[2, 0] - H[0, 0])(glifo('H', 125, g)[0]); lo, hi = 100, 900
    for _ in range(24): m = (lo + hi) / 2; lo, hi = (lo, m) if s(m) > leve * s(900) else (m, hi)
    return round((lo + hi) / 2, 1)
def ene(w, t): p = t * .926; y = .503; return np.array([(0, 0), (0, 1.003), (p, 1.003), (w - t, y), (w - t, 1.003), (w, 1.003), (w, 0), (w - p, 0), (t, 1.003 - y), (t, 0)]), [1] * 10, [9]      # o N da fonte tem recortes nos cantos que, esticados, viram mossas
def alisa(ch, O):
    """A fonte cava um recorte onde duas diagonais se encontram (A, M, V, W, Y), para a tinta não entupir. Esticado, o recorte vira um joelho: aqui os lados ficam retos até ao vértice."""
    if ch not in 'AMVWY': return O
    P, on, fins = dele(ch, 125, 900); O = O.copy(); a = 0; perto = lambda i, j: np.hypot(*(P[i] - P[j])) < .06
    for z in fins:
        n = z - a + 1; at = lambda i: a + i % n; i = 0
        while i < n:
            if on[at(i)] and not on[at(i + 1)]:
                j = i + 1
                while not on[at(j)]: j += 1
                u, v = (i - 1, j) if perto(at(j), at(j + 1)) else (i, j + 1) if perto(at(i), at(i - 1)) else (0, 0)
                if v:
                    p, q = O[at(u)].copy(), O[at(v)].copy()
                    if abs(P[at(u), 0] - P[at(v), 0]) < .02: k = at(j if perto(at(j), at(j + 1)) else i); p[0] = q[0] = O[at(u if k == at(v) else v), 0]; O[k, 0] = p[0]      # a perna do M é vertical
                    for m in range(u + 1, v): O[at(m), 0] = p[0] + (O[at(m), 1] - p[1]) / (q[1] - p[1]) * (q[0] - p[0])
                i = j
            else: i += 1
        a = z + 1
    return O
def simples(ch, no, par):
    """Uma letra sem acento num nó."""
    if no < 4:
        w = (62, 62, 100, 125)[no]; gx, gy = par[no]
        if ch == 'N': H = dele('H', w, gx)[0]; P, on, fins = ene(H[6, 0] - H[0, 0] if no else H[6, 0] - H[0, 0], H[2, 0] - H[0, 0]); Q = dele('N', w, gx)[0]; P = P * [larg(Q) / larg(P), 1]
        else: P, on, fins = dele(ch, w, gx, gy)
        P = esq(P); return P * [ESTREITO if no == 0 else 1, 1], on, fins
    S = S_NO[no - 4]; phi, leve = par[no]; a, on, fins = dele(ch, 125, 900); e, k = hastes(S, phi); L = 1.255 * S
    if ch == 'N': return ene(L, phi * L)
    d = a if leve == 1 else mistura(glifo(ch, 125, peso_de(leve))[0], a) if DIAG.get(ch) else a      # a diagonal cresce por escala: para a haste dela afinar, parte de um peso menor
    O = a.copy(); O[:, 0] += e * (a - glifo(ch, 100, 900)[0])[:, 0] + k * (a - glifo(ch, 125, 600)[0])[:, 0]; b = DIAG.get(ch, 0); return alisa(ch, esq(O) * [1 - b, 1] + esq(d) * [S * larg(a) / larg(d), 0] * [b, 0]), on, fins
def junta(a, b): return np.vstack([a[0], b[0]]), a[1] + b[1], a[2] + [len(a[0]) + f for f in b[2]]
def parte(ch, base, no, par):
    """O acento de ch, solto, esticado como a letra."""
    n = len(glifo(base, 125, 900)[0]); P, on, fins = simples(ch, no, par) if base != 'I' else simples(ch, min(no, 3), par); A = P[n:]; return A, on[n:], [f - n for f in fins if f >= n]
def desenho(ch, no, par):
    if ch == 'Ç':
        C, on, f = simples('C', no, par); c, onc, fc = parte('Ç', 'C', no, par); y0, y1 = c[:, 1].min(), 0; h = .24; fundo = -.04; m = larg(C) / 2; w = min(larg(c), max(.42 * larg(C), larg(c) if no < 4 else 0))
        cc = np.column_stack([m + (c[:, 0] - (c[:, 0].min() + c[:, 0].max()) / 2) * w / larg(c), (c[:, 1] - y0) / (c[:, 1].max() - y0) * h + fundo]); C = C * [1, .865] + [0, .152]; return junta((C, on, f), (cc, onc, fc))
    if ch == 'Q':      # a cauda desce o mesmo que a cedilha, senão a linha de baixo corta-a
        P, on, f = simples(ch, no, par); y0, y1 = P[:, 1].min(), P[:, 1].max(); return np.column_stack([P[:, 0], (P[:, 1] - y0) / (y1 - y0) * (y1 + .04) - .04]), on, f
    if ch not in SOBRE: return simples(ch, no, par)
    b = SOBRE[ch]; B, on, f = simples(b, no, par); corte, folga, teto_y = (.91, .035, 1.115) if b == 'I' else (CORTE, FOLGA, TETO); B = B * [1, corte]; A, oa, fa = parte(ch, b, no, par); y0, y1 = A[:, 1].min(), A[:, 1].max(); w = larg(A); teto = larg(B) * (1.22 if b == 'I' else .62); m = larg(B) / 2
    w = teto if b == 'I' else min(w, teto); A = np.column_stack([m + (A[:, 0] - (A[:, 0].min() + A[:, 0].max()) / 2) * w / larg(A), corte + folga + (A[:, 1] - y0) / (y1 - y0) * (teto_y - corte - folga)]); P, on, f = junta((B, on, f), (A, oa, fa)); return esq(P), on, f

# --- espaços: a distância entre a tinta de uma letra e a da outra, com o acerto de par (kern) da fonte
_hb = {}
@functools.lru_cache(None)
def avanco(par, w, g):
    if (w, g) not in _hb: f = hb.Font(hb.Face(hb.Blob.from_file_path(FONTE))); f.set_variations({'wdth': w, 'wght': g}); _hb[w, g] = f
    b = hb.Buffer(); b.add_str(par); b.guess_segment_properties(); hb.shape(_hb[w, g], b, {'liga': False}); return sum(p.x_advance for p in b.glyph_positions) / CAIXA
def margens(ch, no, par):
    w = (62, 62, 100, 125, 125, 125, 125)[no]; g = par[no][0] if no < 4 else 900; c = SOBRE.get(ch, 'C' if ch == 'Ç' else ch); P, _, _, adv = glifo(c, w, g); f = ESTREITO if no == 0 else 1; return P[:, 0].min() * f, (adv - P[:, 0].max()) * f
def acerto(a, b, no, par):
    w = (62, 62, 100, 125, 125, 125, 125)[no]; g = par[no][0] if no < 4 else 900; a, b = (SOBRE.get(x, 'C' if x == 'Ç' else x) for x in (a, b)); return (avanco(a + b, w, g) - avanco(a, w, g) - avanco(b, w, g)) * (ESTREITO if no == 0 else 1)
ESPACO = (.05, .17, .3, .4, .52, .72, 1.1)      # o que se soma entre duas palavras

class Eixo:
    def __init__(s, par, letras=LETRAS):
        s.par = par; s.D = {c: [desenho(c, n, par) for n in range(NOS)] for c in letras}; s.M = {c: [margens(c, n, par) for n in range(NOS)] for c in letras}; s.K = {}
        for c, d in s.D.items(): assert len({len(x[0]) for x in d}) == 1, c
    def vao(s, a, b, n):
        if (a, b) not in s.K: s.K[a, b] = [acerto(a, b, i, s.par) for i in range(NOS)]
        return s.M[a][n][1] + s.M[b][n][0] + s.K[a, b][n]
    def medidas(s, t):
        """Por nó: a posição de cada letra e a largura da palavra, de tinta a tinta."""
        R = []
        for n in range(NOS):
            x, pos, ant, esp = 0, [], None, False
            for c in t:
                if c == ' ': esp = True; continue
                if ant: x += s.vao(ant, c, n) + (ESPACO[n] if esp else 0)
                pos.append(x); x += larg(s.D[c][n][0]); ant = c; esp = False
            R.append((pos, x))
        return R
    def palavra(s, t, R):
        """A palavra com R de largura: lista de (pontos, na curva?, fins)."""
        m = s.medidas(t); w = [x[1] for x in m]; n = next((i for i in range(NOS - 1) if R <= w[i + 1]), NOS - 2); f = (R - w[n]) / (w[n + 1] - w[n]); e = 1
        if f < 0: f, e = 0, R / w[0]      # mais apertado que o nó 0: só escala
        return [(((1 - f) * (s.D[c][n][0] + [m[n][0][i], 0]) + f * (s.D[c][n + 1][0] + [m[n + 1][0][i], 0])) * [e, 1], *s.D[c][n][1:]) for i, c in enumerate(t.replace(' ', ''))], n + f

# --- desenhar e medir
def traca(cr, P, on, fins):
    a = 0
    for z in fins:
        p, o = P[a:z + 1], on[a:z + 1]; n = len(p); st = o.index(1); q = [(p[(st + i) % n], o[(st + i) % n]) for i in range(n)] + [(p[st], 1)]; cr.move_to(*q[0][0]); cur, i = q[0][0], 1
        while i <= n:
            v, ov = q[i]
            if ov: cr.line_to(*v); cur = v; i += 1; continue
            b, ob = q[i + 1]; fim = b if ob else (v + b) / 2; i += 2 if ob else 1; cr.curve_to(*(cur + 2 * (v - cur) / 3), *(fim + 2 * (v - fim) / 3), *fim); cur = fim
        cr.close_path(); a = z + 1
def cinzento(G, R, res=120):
    """Fração de tinta na faixa da palavra."""
    k = min(res, 4000 / R); w = max(1, round(R * k)); s = cairo.ImageSurface(cairo.FORMAT_A8, w, res); cr = cairo.Context(s); cr.scale(w / R, res); [traca(cr, *g) for g in G]; cr.fill(); s.flush(); return np.frombuffer(s.get_data(), np.uint8).reshape(res, -1)[:, :w].mean() / 255

BASE = [(840, 520), (800, 780), (880, 900), (900, 900)]      # peso das verticais e das horizontais nos nós 0 a 3
FINA = {'inteira': (1, 1, 1), 'a 75%': (.92, .75, .75), 'a 60%': (.86, .6, .6)}      # quanto da haste fica nos nós 4 a 6; o 4 acompanha um pouco, para a passagem não dar um salto
nos = lambda qual: BASE + [(phi * f, f) for phi, f in zip((.25, .215, .185), FINA[qual])]      # haste ÷ largura do H, e quanto afinam as diagonais
ESCOLHA = 'a 60%'; PARES_NOS = nos(ESCOLHA)
def escreve(E, destino, mais, usadas):
    """letras.js: por letra, os fins de contorno, os pontos fora da curva e, por nó, as coordenadas em milésimos (os y dos nós 4 a 6 são os do 3); as margens; e os acertos de par que não são zero."""
    q = lambda v: int(round(v * 1000)); L = {}; K = {}
    for c, d in E.D.items():
        assert all(np.allclose(d[3][0][:, 1], d[n][0][:, 1]) for n in (4, 5, 6)), c
        L[c] = [d[0][2], [i for i, o in enumerate(d[0][1]) if not o], [[q(v) for v in x[0][:, 0]] for x in d], [[q(v) for v in x[0][:, 1]] for x in d[:4]], [[q(a), q(b)] for a, b in E.M[c]]]
    cx = [c for c in E.D if not c.islower()]; mistas = {a + b for t in ('Internet', 'internet') for a, b in zip(t, t[1:])}
    for a in E.D:
        for b in E.D:
            if not (a in cx and b in cx or a + b in mistas): continue
            k = [acerto(a, b, n, E.par) for n in (1, 2, 3)]
            if max(map(abs, k)) > .012: K[a + b] = [q(v) for v in k]
    grava = lambda f, t: (open(f, 'w', encoding='utf8').write(t), print(os.path.basename(f), len(t.encode()) // 1000, 'kB')); js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')); U = {c for c in L if c in usadas}; sem = [c for c in usadas if c not in L]; assert not sem, sem
    L1 = {c: v for c, v in L.items() if c in U}; K1 = {k: v for k, v in K.items() if k[0] in U and k[1] in U}; print(len(L1), 'letras e', len(K1), 'acertos de par;', len(L) - len(L1), 'e', len(K) - len(K1), 'à parte')
    grava(destino, 'const LETRAS=' + js(dict(l=L1, k=K1, e=[q(v) for v in ESPACO], a=q(ESTREITO))) + ';\n'); grava(mais, 'Object.assign(LETRAS.l,' + js({c: v for c, v in L.items() if c not in U}) + ');Object.assign(LETRAS.k,' + js({k: v for k, v in K.items() if k not in K1}) + ');\n')
def usadas():
    U = set('TRABALHADORES' 'COLABORADORES')
    for p in json.load(open(f'{RAIZ}/dados/indice.json', encoding='utf8')): t = p['A'] + p['B']; U |= set(t.upper() if p['caixa'] == 'alta' else t)
    return U - {' '}
def prova(destino, palavras=None):
    """As três hastes, no tamanho em que a palavra aparece a 1440: três linhas de cada, para se ver o conjunto."""
    W, h, passo, D = 1306, 28, 33, 2; T = palavras or ['HOLANDA', 'SITUAÇÃO DE SEM-ABRIGO']; alt = len(FINA) * (len(T) * (3 * passo + 14) + 40) + 20; s = cairo.ImageSurface(cairo.FORMAT_RGB24, (W + 80) * D, alt * D); cr = cairo.Context(s); cr.scale(D, D); cr.set_source_rgb(.984, .988, .992); cr.paint(); y = 34; cr.select_font_face('Archivo'); cr.set_font_size(14)
    for q in FINA:
        E = Eixo(nos(q), sorted(set(''.join(T)) - {' '})); cz = []
        for t in T:
            G, n = E.palavra(t, W / h); cz.append(f'{t}: nó {n:.1f}, cinzento {cinzento(G, W / h):.2f}')
            for i in range(3):
                cr.save(); cr.translate(40, y + 12 + (i + 1) * passo - 2 + T.index(t) * (3 * passo + 14)); cr.scale(h, -h); cr.set_source_rgb(*((0, 0, 0) if t == T[0] else (0, .682, .937))); [traca(cr, *g) for g in G]; cr.fill(); cr.restore()
        cr.set_source_rgb(0, 0, 0); cr.move_to(40, y); cr.show_text(f'haste {q}   ' + '   '.join(cz)); print(q, cz); y += len(T) * (3 * passo + 14) + 40
    s.write_to_png(destino)
if __name__ == '__main__':
    if sys.argv[1:2] == ['prova']: prova(*(sys.argv[2:3] or [f'{RAIZ}/provas/hastes.png']), sys.argv[3:])
    else: E = Eixo(PARES_NOS); escreve(E, f'{RAIZ}/letras.js', f'{RAIZ}/letras-mais.js', usadas())
