#!/usr/bin/env python3
"""Seção do latim: o c de noctem que virou i. O texto está em textos.py (LATIM) e vem de fase2/latim/FONTES-LATIM.md, com as obras e as páginas em fontes.md.
Corrido sozinho (latim.py), refaz lusiadas-1572.webp a partir da fotografia da página."""
import json, math, os, subprocess
from base import P
from medidas import _face, hb, larg, folgas, tinta
import textos as T

# ---------- a forma do c e a do i ----------
def contorno(ch, wdth=62, wght=900, passos=14):
    """Os contornos da letra em Archivo, em unidades da fonte (1000 por corpo, y para cima), com as curvas partidas em segmentos."""
    f = hb.Font(_face); f.set_variations({'wdth': wdth, 'wght': wght}); C = []; d = hb.DrawFuncs()
    def q(a, b, x, y, _):
        X, Y = C[-1][-1]; C[-1].extend(((1 - t) ** 2 * X + 2 * t * (1 - t) * a + t * t * x, (1 - t) ** 2 * Y + 2 * t * (1 - t) * b + t * t * y) for t in (i / passos for i in range(1, passos + 1)))
    d.set_move_to_func(lambda x, y, _: C.append([(x, y)])); d.set_line_to_func(lambda x, y, _: C[-1].append((x, y))); d.set_quadratic_to_func(q); d.set_close_path_func(lambda _: None)
    f.draw_glyph(f.get_nominal_glyph(ord(ch)), d, None); return C
def reparte(L, ts):
    """Pontos da linha L nas frações ts do seu comprimento."""
    ac = [0]; [ac.append(ac[-1] + ((x - a) ** 2 + (y - b) ** 2) ** .5) for (a, b), (x, y) in zip(L, L[1:])]; o = []
    for t in ts:
        s = t * ac[-1]; i = next((i for i in range(1, len(ac)) if ac[i] >= s - 1e-6), len(ac) - 1); k = (s - ac[i-1]) / ((ac[i] - ac[i-1]) or 1); (a, b), (x, y) = L[i-1], L[i]; o.append((a + (x - a) * k, b + (y - b) * k))
    return o
def forma():
    """O c como uma fita que se desenrola: a ponta de baixo solta-se e dá o ponto do i, o resto dá a haste. A letra dá meia volta enquanto cai; por isso o i de chegada está aqui de cabeça para baixo.
    A fita é uma fila de estações. De cada uma guarda-se o passo desde a anterior (comprimento e ângulo) e a meia espessura (idem), no c e no i; o programa da página caminha de uns para os outros, e a espessura não se perde."""
    c = contorno('c')[0]; ponta = [k for k, ((a, b), (x, y)) in enumerate(zip(c, c[1:])) if b == y and abs(a - x) > 100]; assert len(ponta) == 2      # as duas pontas do c são cortes horizontais: a de cima primeiro
    k1, k2 = ponta; fora = c[k2+1:] + c[1:k1+1]; dentro = c[k1+1:k2+1][::-1]
    (px0, _, py0, py1), (hx0, hx1, hy0, hy1) = sorted(((min(x for x, _ in q), max(x for x, _ in q), min(y for _, y in q), max(y for _, y in q)) for q in contorno('i')), key=lambda r: -r[2]); assert px0 == hx0 and hy0 == 0
    corte = (py1 - py0) / (py1 - py0 + hy1); m = lambda L: (min(L) + max(L)) / 2; cx, cy = m([x for x, _ in c]), m([y for _, y in c]); NP, NH = 9, 32
    ts = [corte * i / (NP - 1) for i in range(NP)] + [corte + (1 - corte) * i / (NH - 1) for i in range(NH)]; ys = [(py1 - py0) * i / (NP - 1) for i in range(NP)] + [py1 - hy1 + hy1 * i / (NH - 1) for i in range(NH)]
    f, d = reparte(fora, ts), reparte(dentro, ts); C = [((a + x) / 2, (b + y) / 2) for (a, b), (x, y) in zip(f, d)]; Hs = [((a - x) / 2, (b - y) / 2) for (a, b), (x, y) in zip(f, d)]; graus = lambda x, y, perto: (lambda g: g + 360 * round((perto - g) / 360))(math.degrees(math.atan2(y, x))); E = []; ga, gh = -90, 0
    for k in range(len(ts)):
        dx, dy = (C[k][0] - C[k-1][0], C[k][1] - C[k-1][1]) if k else (0, 0); L = math.hypot(dx, dy); ga = graus(dx, dy, ga) if L > .5 else ga; gh = graus(*Hs[k], gh); E.append([round(L, 1), round(ga, 1), round(ys[k] - ys[k-1] if k else 0, 1), round(math.hypot(*Hs[k]), 1), round(gh, 1)])
    assert abs(gh + 360) < 25 and -470 < ga < -400, (ga, gh); meio = min(range(len(C)), key=lambda k: C[k][0])      # a estação mais à esquerda do c é o eixo: por ela se acerta o resto
    return dict(e=E, p=NP, m=meio, o=[round(C[meio][0] - cx, 1), round(C[meio][1] - cy, 1), 0, round(ys[meio] - py1 / 2, 1)], h=(hx1 - hx0) / 2, c=[round(cx), round(cy)], i=[round((hx0 + hx1) / 2), round(py1 / 2)], desce=210)      # desce: quanto a caixa da letra passa da linha de base (o mesmo de secoes.altura)

# ---------- a seção ----------
def partes(w): a, b, c = w.split('|'); return a, b, c
def inteira(w, nova): a, b, c = partes(w); return a + ('' if nova else b) + c
def secao(M, entrada):
    """M é montar.py, com as listas de palavras; entrada, a linha de época de secoes.py."""
    S = T.LATIM; la, pt = S['grande']; k = tinta(la.replace('|', '')); assert k > tinta(pt.replace('|', '')); g = lambda w, l: f'<p style="--e:{folgas(w.replace("|", ""))[0]:.4f}"><span class="so"{l}>{w.replace("|", "")}</span><span aria-hidden="true">{partes(w)[0]}<b>{partes(w)[1]}</b>{partes(w)[2]}</span></p>'
    assert partes(la)[0] == partes(pt)[0], 'o i tem de ficar por baixo do c'
    LISTA = {w[0]: (w[1], w[2]) for w in M.ler('palavras-indice.json')['palavras']}; li = ''; n = lambda w: w.replace('|', ''); maior = [0, 0]
    for fala, de1, livro, de2 in S['pares']:
        a, b, c = partes(livro); tipo = LISTA[n(livro)]; cai = tipo[1] == 'muda'; assert b == 'c' and partes(fala)[1] == 'i' and (tipo[0] == a + c if cai else tipo == (n(livro), 'não muda')), (livro, tipo)      # cai ou fica: quem diz é a lista do estudo
        maior = [max(maior[0], larg(n(fala))), max(maior[1], larg(n(livro)))]; x, y, z = partes(fala)
        leg = f'<span class="foi">{S["caiu"].format(de=de2)}</span><span class="fica">{S["mudo"].format(de=de2)}</span>' if cai else S['ouve'].format(de=de2)
        li += f'<tr><td><span class="so">{n(fala)}</span><span class="w" aria-hidden="true">{x}<b class="novo">{y}</b>{z}</span><small>{S["de"].format(de=de1)}</small></td><td><span class="so">{a + c if cai else n(livro)}</span><span class="w" aria-hidden="true">{a}{"<b class=mudo></b>" if cai else b}{c}</span><small>{leg}</small></td></tr>'
    I = S['imagem']; W, H = tamanho(); mk = ''.join(f'<i class="{c}" style="left:{100 * a / W:.2f}%;width:{100 * (b - a) / W:.2f}%;top:{100 * y / H:.2f}%"></i>' for c, a, b, y in MARCAS)
    return f'''<section id="latim">
{entrada(S['epoca'])}
<div class="cabeca"><h2>{S['titulo']}</h2><p class="corpo">{S['texto']}</p></div>
<div class="roma"><div class="virou" style="--k:{k:.4f}" data-forma='{json.dumps(forma(), separators=(",", ":"))}'>{g(la, ' lang="la"')}{g(pt, '')}</div>
<div class="livros"><p class="corpo">{S['livros']}</p>
<div class="caixa-pares"><table class="pares" style="--k:{sum(maior) + S['vao']:.4f};--c:{maior[0] + S['vao']:.4f}"><caption class="so">{S['legenda']}</caption><thead><tr><th scope="col">{S['fala']}</th><th scope="col">{S['escrita']}</th></tr></thead><tbody>{li}</tbody></table></div></div>
<figure class="verso"><div><img src="lusiadas-1572.webp" width="{W}" height="{H}" loading="lazy" alt="{I['alt']}">{mk}</div><figcaption><p class="corpo">{I['texto']}</p><p class="nota">{I['credito']}</p></figcaption></figure></div>
<p class="nota fontes">{S['fontes']}</p>
</section>'''

# ---------- os dois versos de 1572 ----------
ORIG, SAI = f'{P}/montagem/originais/lusiadas-1572-fl-1v.jpg', f'{P}/lusiadas-1572.webp'
X, Y, W_, H_ = 908, 773, 1282, 217                       # o recorte na fotografia: dois versos, sem as pontas das letras das linhas vizinhas
MARCAS = (('a', 427, 710, 92), ('n', 496, 668, 194))     # "victorias" e "peyto", em pontos do recorte: início, fim e altura do traço
def tamanho(): return W_, H_
def recorta():
    """A tinta fica preta e o papel, da cor da página. Nada se acrescenta às letras."""
    subprocess.run(['nice', '-n', '15', 'magick', ORIG, '-crop', f'{W_}x{H_}+{X}+{Y}', '+repage', '-colorspace', 'Gray', '(', '+clone', '-blur', '0x60', ')', '-compose', 'Divide_Src', '-composite', '-level', '30%,86%', '+level-colors', '#000000,#fbfcfd', '-strip', '-quality', '62', SAI], check=True); print(SAI, os.path.getsize(SAI), 'bytes')
if __name__ == '__main__': recorta()
