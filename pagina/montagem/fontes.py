#!/usr/bin/env python3
"""fontes/*.woff2: Archivo (peso e largura) e Newsreader (romana e itálica), reduzidas aos caracteres usados na página.
Originais e licenças (OFL) em fontes/orig, de github.com/google/fonts. Uso: fontes.py (depois de montar.py); fontes.py palavras (as da segunda página, depois de montar.mjs)."""
from base import *; import glob
from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; from fontTools import subset
def usados():
    s = set(chr(i) for i in range(32, 127)) | set('áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÇ«»“”‘’–—…€ºª·×\u00a0\u202f')
    for f in [f'{P}/index.html', *glob.glob(f'{P}/dados/casas/*.js'), *glob.glob(f'{P}/dados/exemplos/*.js'), *glob.glob(f'{P}/dados/palavras/*.js'), f'{P}/dados/publico.js', f'{P}/dados/jogo.js', f'{P}/pagina.js', f'{P}/secoes.js']: s |= set(open(f, encoding='utf8').read())
    return {ord(c) for c in s if ord(c) >= 32}
def faz(orig, nome, limites, feats, uni, onde=None):
    t = TTFont(f'{P}/fontes/orig/{orig}.ttf', recalcTimestamp=False); t = instancer.instantiateVariableFont(t, limites, inplace=False)
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = feats; o.name_IDs = [0, 1, 2, 13, 14, 25]; o.hinting = False; o.notdef_outline = True
    s = subset.Subsetter(o); falta = uni - set(t.getBestCmap()); s.populate(unicodes=uni); s.subset(t); p = f'{onde or P}/fontes/{nome}.woff2'; subset.save_font(t, p, o)
    print(nome, os.path.getsize(p), 'bytes; sem desenho:', ''.join(chr(x) for x in sorted(falta))[:40])
def tudo(U, onde=None):
    faz('archivo_Archivo-wdth_wght', 'archivo', dict(wght=(300, 900)), ['kern', 'mark', 'mkmk', 'ccmp', 'locl', 'tnum', 'rvrn'], U, onde)
    faz('newsreader_Newsreader-opsz_wght', 'newsreader', dict(wght=(400, 600), opsz=(12, 48)), ['kern', 'mark', 'mkmk', 'ccmp', 'locl', 'liga', 'rvrn'], U, onde)
    faz('newsreader_Newsreader-Italic-opsz_wght', 'newsreader-italica', dict(wght=400, opsz=(12, 48)), ['kern', 'mark', 'mkmk', 'ccmp', 'locl', 'liga', 'rvrn'], U, onde)
def usados_palavras(Q):
    """A segunda página: o que está nela, nos seus programas e nos trechos. De sinais que só há em restos de menu (quadrados, setas) não se cuida."""
    s = set(); [s.update(open(f, encoding='utf8').read()) for f in [f'{Q}/index.html', f'{Q}/tabelas.html', *glob.glob(f'{Q}/*.js'), *glob.glob(f'{Q}/dados/*.json'), *glob.glob(f'{Q}/dados/t/*.json')]]
    return {ord(c) for c in s if 32 <= ord(c) < 0x2070 and ord(c) not in range(0x300, 0x600)} | {ord(c) for c in '€ªº×−'}
if __name__ == '__main__':
    U = usados()
    if 'palavras' in sys.argv: Q = f'{R}/fase2/palavras'; tudo(U | usados_palavras(Q), Q)      # as letras da segunda página
    else: tudo(U)
