"""Largura de um texto em Archivo, em unidades de corpo (em), para um peso e uma largura do eixo. É com isto que as manchetes ocupam a coluna inteira sem JavaScript."""
import functools, os, uharfbuzz as hb
_F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fontes/orig/archivo_Archivo-wdth_wght.ttf')
_face = hb.Face(hb.Blob.from_file_path(_F))
@functools.lru_cache(9999)
def larg(t, wdth=62, wght=900, esp=0):
    f = hb.Font(_face); f.set_variations({'wdth': wdth, 'wght': wght}); b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(f, b, {'kern': True})
    return sum(p.x_advance for p in b.glyph_positions) / _face.upem + esp * len(t)
@functools.lru_cache(9999)
def folgas(t, wdth=62, wght=900):
    """Branco que a fonte deixa antes da primeira letra e depois da última: descontado, a tinta encosta nas duas margens."""
    f = hb.Font(_face); f.set_variations({'wdth': wdth, 'wght': wght}); b = hb.Buffer(); b.add_str(t.strip()); b.guess_segment_properties(); hb.shape(f, b, {'kern': True})
    g = b.glyph_infos; p = b.glyph_positions; a, z = f.get_glyph_extents(g[0].codepoint), f.get_glyph_extents(g[-1].codepoint)
    return a.x_bearing / _face.upem, (p[-1].x_advance - z.x_bearing - z.width) / _face.upem
def tinta(t, wdth=62, wght=900): return larg(t, wdth, wght) - sum(folgas(t, wdth, wght))
def largura_para(t, alvo, wght=900, lo=62, hi=125, larg=larg):
    """Valor do eixo de largura em que `t` mede `alvo` em; preso aos limites da fonte."""
    if larg(t, lo, wght) >= alvo: return lo
    if larg(t, hi, wght) <= alvo: return hi
    for _ in range(30):
        m = (lo + hi) / 2
        if larg(t, m, wght) < alvo: lo = m
        else: hi = m
    return round(lo, 2)
