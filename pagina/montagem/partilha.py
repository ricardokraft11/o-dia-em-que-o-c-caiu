#!/usr/bin/env python3
"""partilha.png (1200 × 630), icone.svg, icone-180.png: a imagem de partilha e o ícone da aba. O desenho é o da abertura: acção de margem a margem, com o c a cair em ciano.
Uso: partilha.py (gera partilha.html e icone.svg em montagem/leituras/) e depois node partilha.mjs (fotografa)."""
from base import *; from medidas import larg, folgas; import textos as T
MO = json.load(open(f'{P}/dados/monte.json', encoding='utf8')); c = MO['formas']['c']
grava('icone.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-50 -50 100 100"><rect x="-50" y="-50" width="100" height="100" fill="#fbfcfd"/><path fill="#00aeef" transform="rotate(-22) scale(.148)" d="{c}"/></svg>')
W, m = 1200, 48; a, b = folgas('acção', 62); L = larg('a', 62) + larg('c', 62) + larg('ção', 62) - a - b; f = (W - 2 * m) / L
grava('montagem/leituras/partilha.html', f'''<!DOCTYPE html><meta charset="utf-8"><style>@font-face{{font-family:A;src:url(../../fontes/archivo.woff2);font-weight:300 900;font-stretch:62% 125%}}
body{{margin:0;width:{W}px;height:630px;background:#fbfcfd;color:#000;font-family:A;position:relative;overflow:hidden}}
.p{{position:absolute;left:{m}px;top:-34px;font-weight:900;font-stretch:62%;font-size:{f:.1f}px;line-height:1;white-space:nowrap;margin-left:{-a * f:.1f}px}}
.p b{{display:inline-block;font-weight:900;color:#00aeef;transform:translate(-.012em,.105em) rotate(-17deg)}}
.f{{position:absolute;left:{m}px;right:{m}px;bottom:40px;display:flex;justify-content:space-between;align-items:flex-end}}
h1{{margin:0;font-weight:900;font-stretch:66%;font-size:62px;line-height:1}}p{{margin:0 0 -3px;font-size:25px;font-stretch:112%;font-weight:400;line-height:1.25}}</style><div class="p">a<b>c</b>ção</div><div class="f"><h1>{T.TITULO}</h1><p>{T.PARTILHA}</p></div>''')
print('corpo', round(f), 'px')
