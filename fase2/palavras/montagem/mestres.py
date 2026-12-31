"""mestres.py: os nove desenhos-mestres da Archivo (largura 62, 100, 125; peso 100, 600, 900), com os mesmos pontos em todos. Unidade: a altura da maiúscula vale 1."""
import os; from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont; import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); FONTE = f'{RAIZ}/../../pagina/fontes/orig/archivo_Archivo-wdth_wght.ttf'
LARG, PESO, CAIXA = (62, 100, 125), (100, 600, 900), 686
_f = {}
def fonte(w, g):
    if (w, g) not in _f: _f[w, g] = instantiateVariableFont(TTFont(FONTE), {'wdth': w, 'wght': g})
    return _f[w, g]
def glifo(ch, w, g):
    """(pontos n×2, na curva?, fins de contorno, avanço), na unidade da altura da maiúscula."""
    f = fonte(w, g); n = f.getBestCmap()[ord(ch)]; c, fins, fl = f['glyf'][n].getCoordinates(f['glyf']); return np.array(c, float) / CAIXA, [b & 1 for b in fl], list(fins), f['hmtx'][n][0] / CAIXA
