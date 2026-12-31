#!/usr/bin/env python3
"""Refaz publicar/ do zero, a partir dos dados do estudo. Um comando só: python3 pagina/montagem/publicar.py
Monta as duas páginas, copia só o que vai ao ar, escreve CNAME, .nojekyll e 404.html, troca por […] os e-mails e telefones de outras pessoas que venham nos trechos (contatos.py), e confere: ligações internas, caminhos deste computador, contactos, tamanhos, letras. Nada é enviado.
Não corre a medição (analise/final.sh, viradas_final.py, gera_site.py): essa apaga a data do Jornal Económico. Se alguém a tiver corrido antes, a data é reposta aqui, por fase2/regua/aplica_oje.py.
O monte de letras (monte.py) também não se refaz: precisa de um motor de física (pymunk) e dá sempre o mesmo desenho; montar.py confere que o número de letras é o de agora."""
import csv, glob, html, os, re, shutil, subprocess, sys, time, json, contatos
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(AQUI); R = os.path.dirname(P); Q = f'{R}/fase2/palavras'; FINAL = f'{R}/publicar'; O = f'{R}/publicar.novo'; ENDERECO = 'ortografia.kraftlabs.dev'
LOCAL = f'{AQUI}/local.json'; PY = json.load(open(LOCAL))['python'] if os.path.exists(LOCAL) else sys.executable; t0 = time.time()      # o Python que tem o Playwright: só para as duas imagens de partilha
def corre(onde, *c):
    t = time.time(); r = subprocess.run(['nice', '-n', '10', *c], cwd=onde, capture_output=True, text=True, timeout=170)
    if r.returncode: sys.exit(f'PAROU em {" ".join(c)}\n{r.stdout[-1500:]}\n{r.stderr[-3000:]}')
    print(f'{time.time() - t:5.1f} s  {" ".join(c)}', flush=True); return r.stdout
def juntos(*T):
    with ThreadPoolExecutor(2) as e: [f.result() for f in [e.submit(corre, *x) for x in T]]

# ---- 1. a data do Jornal Económico continua no lugar?
PRONTOS = f'{R}/fase2/regua/dados/prontos-economico'; ONDE = {'viradas_sensibilidade.csv': 'dados/tabelas', 'metodo.json': 'site-dados', 'mistaspy.txt': 'analise/numeros'}
def data_je(): return next(x for x in csv.DictReader(open(f'{R}/dados/tabelas/viradas.csv', encoding='utf8')) if x['casa'] == 'jeconomico')['primeira_captura_nova'], next(x for x in json.load(open(f'{R}/site-dados/veiculos.json', encoding='utf8')) if x['id'] == 'jeconomico').get('data_para_mostrar')
CERTA = ('20120102', '20120102')
if data_je() != CERTA:
    print('a data do Jornal Económico tinha sido apagada', data_je(), ': repõe-se'); corre(R, 'python3', 'fase2/regua/aplica_oje.py', 'grava')
for f, d in ONDE.items():
    if open(f'{PRONTOS}/{f}', 'rb').read() != open(f'{R}/{d}/{f}', 'rb').read(): print('repõe-se', f'{d}/{f}'); shutil.copyfile(f'{PRONTOS}/{f}', f'{R}/{d}/{f}')
assert data_je() == CERTA, data_je()

# ---- 2. as duas páginas, na pasta de trabalho
juntos((AQUI, 'python3', 'provas.py'), (AQUI, 'python3', 'dias.py'), (AQUI, 'python3', 'numeros.py')); corre(AQUI, 'python3', 'montar.py')
corre(Q, 'node', 'montagem/montar.mjs'); juntos((AQUI, 'python3', 'fontes.py'), (AQUI, 'python3', 'fontes.py', 'palavras')); corre(AQUI, 'python3', 'partilha.py'); juntos((AQUI, 'node', 'partilha.mjs'), (Q, PY, 'montagem/partilha.py'))
for f in ('icone.svg', 'icone-32.png', 'icone-180.png'): shutil.copyfile(f'{P}/{f}', f'{Q}/{f}')
print(corre(AQUI, 'python3', 'confere_numeros.py').strip().splitlines()[-1])

# ---- 3. só o que vai ao ar
shutil.rmtree(O, ignore_errors=True); os.makedirs(O)
def leva(de, para, *moldes):
    for m in moldes:
        L = sorted(f for f in glob.glob(f'{de}/{m}') if os.path.isfile(f)); assert L, (de, m)
        for f in L: d = f'{para}/{os.path.relpath(f, de)}'; os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(f, d)
leva(P, O, 'index.html', 'estilo.css', 'pagina.js', 'secoes.js', 'monte-largo.svg', 'monte-estreito.svg', 'lusiadas-1572.webp', 'partilha.png', 'icone.svg', 'icone-32.png', 'icone-180.png', 'fontes/*.woff2', 'fontes/*-OFL.txt', 'aula/*.pdf',
     'dados/meses.js', 'dados/publico.js', 'dados/jogo.js', 'dados/casas/*.js', 'dados/exemplos/*.js', 'dados/palavras/*.js', 'dados/tabelas/*.csv', 'dados/tabelas/LEIA-ME.txt')
leva(Q, f'{O}/palavras', 'estilo.css', *[f'{x}.js' for x in ('letras', 'letras-mais', 'figura', 'textos', 'palavras', 'reguas', 'suas')], 'partilha.png', 'icone.svg', 'icone-32.png', 'icone-180.png', 'fontes/*.woff2', 'fontes/*-OFL.txt', 'dados/*.json', 'dados/t/*.json')
corre(Q, 'node', 'montagem/montar.mjs', f'--publicar={O}/palavras')
open(f'{O}/CNAME', 'w').write(ENDERECO + '\n'); open(f'{O}/.nojekyll', 'w').close()
open(f'{O}/404.html', 'w', encoding='utf8').write("""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Esta página não existe</title>
<link rel="icon" href="/icone.svg" type="image/svg+xml">
<style>
@font-face{font-family:Archivo;src:url(/fontes/archivo.woff2) format("woff2");font-weight:300 900;font-stretch:62% 125%;font-display:swap}
@font-face{font-family:Newsreader;src:url(/fontes/newsreader.woff2) format("woff2");font-weight:400 600;font-display:swap}
body{margin:0;padding:12vh 16px 40px;background:#fbfcfd;color:#000;font:400 21px/1.45 Newsreader,Georgia,serif}
main{max-width:34em}
h1{margin:0 0 20px;font:900 clamp(44px,11vw,104px)/.95 Archivo,"Arial Narrow",Arial,sans-serif;font-stretch:66%}
p{margin:0 0 18px;text-wrap:pretty}
a{padding:10px 0;color:inherit;text-decoration-thickness:1px;text-underline-offset:.18em}
@media (min-width:760px){body{padding-left:40px}}
</style>
</head>
<body>
<main>
<h1>Esta página não existe</h1>
<p><a href="/">O dia em que o c caiu</a>: quando cada jornal português trocou acção por ação.</p>
<p><a href="/palavras/">As palavras que os jornais trocaram</a>: Holanda ou Países Baixos, e outros pares, ano a ano.</p>
</main>
</body>
</html>
""")

# ---- 4. e-mails e telefones de outras pessoas: […]
corre(AQUI, 'python3', 'confere_contatos.py'); E_TEXTO = re.compile(r'(?<!-OFL)\.(html|css|js|json|csv|txt|svg)$'); trocados = {}      # as licenças das letras ficam como o autor as escreveu
for d, _, L in os.walk(O):
    for f in L:
        if not E_TEXTO.search(f): continue
        s = open(f'{d}/{f}', encoding='utf8', newline='').read(); m = contatos.limpa(s, f.endswith(('.json', '.js')))
        if m != s: open(f'{d}/{f}', 'w', encoding='utf8', newline='').write(m); trocados[os.path.relpath(f'{d}/{f}', O)] = m.count(contatos.SINAL) - s.count(contatos.SINAL)
print(f'{sum(trocados.values())} contactos trocados por {contatos.SINAL} em {len(trocados)} arquivos')

# ---- 5. conferência
F = []; T = [os.path.relpath(os.path.join(d, f), O) for d, _, L in os.walk(O) for f in L]; tam = {f: os.path.getsize(f'{O}/{f}') for f in T}; PESSOAL = re.compile(re.escape(os.path.basename(os.path.expanduser('~'))) + r'|/home/(?!-/)|file://|[\w.]+@(?:gmail|hotmail|outlook)|localhost|127\.0\.0\.1|antes-economico', re.I)
for f in T:
    if tam[f] > 5e6: F.append(f'{f}: {tam[f] / 1e6:.1f} MB')
    b = open(f'{O}/{f}', 'rb').read(); s = b.decode('utf8', 'ignore') if re.search(r'\.(html|css|js|json|csv|txt|svg)$', f) else b.decode('latin1'); m = PESSOAL.search(s)
    if m: F.append(f'{f}: {s[max(0, m.start() - 40):m.end() + 40]!r}')
    if E_TEXTO.search(f): F += [f'{f}: contacto de outra pessoa, {x!r}' for x in contatos.acha(s)]
n = 0; fora = {}
for f in T:
    if not f.endswith(('.html', '.css')): continue
    s = open(f'{O}/{f}', encoding='utf8').read(); ids = set(re.findall(r'\bid="([^"]+)"', s)); L = re.findall(r'(?:href|src|srcset)="([^"]*)"', s) if f.endswith('.html') else []; L += re.findall(r'url\(["\']?([^)"\']+)', s)
    for u in map(html.unescape, L):
        if u.startswith('data:'): continue
        if re.match(r'https?:', u): h = u.split('/')[2]; fora[h] = fora.get(h, 0) + 1; continue
        a, _, h = u.partition('#'); a = a.split('?')[0]; d = os.path.normpath(os.path.join(O, a.lstrip('/')) if a.startswith('/') else os.path.join(O, os.path.dirname(f), a)) if a else f'{O}/{f}'; d = d + '/index.html' if os.path.isdir(d) else d; n += 1
        if not os.path.isfile(d): F.append(f'{f}: {u} não existe'); continue
        dinamico = h.startswith('jornal-') or d == f'{O}/{f}' and f == 'index.html' and h in {os.path.basename(x)[:-3] for x in glob.glob(f'{O}/dados/casas/*.js')} or f == 'palavras/index.html' and os.path.exists(f'{O}/palavras/dados/{h}.json')
        if h and not dinamico and h not in (ids if d == f'{O}/{f}' else set(re.findall(r'\bid="([^"]+)"', open(d, encoding='utf8').read()))): F.append(f'{f}: {u} não tem para onde ir')
print(f'{len(T)} arquivos, {sum(tam.values()) / 1e6:.1f} MB; {n} ligações internas; o maior é {max(tam, key=tam.get)}, {max(tam.values()) / 1e6:.1f} MB'); print('ligações para fora:', dict(sorted(fora.items(), key=lambda x: -x[1])))
if F: [print('  -', f) for f in F[:40]]; sys.exit(f'{len(F)} FALTAS; publicar/ ficou como estava, e o que se montou está em publicar.novo/')
if os.path.isdir(FINAL): assert os.path.isfile(f'{FINAL}/CNAME') and os.path.isfile(f'{FINAL}/.nojekyll'), 'publicar/ não é a pasta que este programa faz; veja o que há nela'; shutil.rmtree(FINAL)
os.rename(O, FINAL); os.sync(); print(f'publicar/ pronta em {time.time() - t0:.0f} s. Jornal Económico: {data_je()[0]}. Nada foi enviado.')
