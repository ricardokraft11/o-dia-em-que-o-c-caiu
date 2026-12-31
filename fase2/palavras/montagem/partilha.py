"""partilha.png (1200 × 630): a imagem de partilha. É a figura da página, desenhada pelo mesmo código e com os mesmos dados, só nos anos em volta da troca. Uso: partilha.py (serve a pasta a si mesma; nada sai desta máquina)."""
import threading, functools, http.server
from pathlib import Path
from playwright.sync_api import sync_playwright; from navegador import CHROME
R = Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
PAGINA = """<!DOCTYPE html><meta charset="utf-8"><base href="%s"><style>
@font-face{font-family:Archivo;src:url(fontes/archivo.woff2);font-weight:300 900;font-stretch:62%% 125%%}
:root{--papel:#fbfcfd;--tinta:#000;--ciano:#00aeef;--cinza:#5d666e;--fio:#c3cbd1}
body{margin:0;width:1200px;height:630px;background:var(--papel);color:var(--tinta);font-family:Archivo;position:relative;overflow:hidden}
canvas{position:absolute;left:48px;top:36px;font:400 25px/1 Archivo}
h1{position:absolute;left:46px;right:40px;bottom:36px;margin:0;font-weight:900;font-stretch:66%%;font-size:78px;line-height:1;white-space:nowrap}
</style><canvas></canvas><h1></h1><script src="letras.js"></script><script src="figura.js"></script><script src="textos.js"></script>""" % U
with sync_playwright() as pw:
    n = pw.chromium.launch(executable_path=CHROME, args=['--mute-audio'], headless=True); p = n.new_context(viewport=dict(width=1200, height=630), reduced_motion='reduce').new_page(); p.route('**/partilha-molde', lambda r: r.fulfill(body=PAGINA, content_type='text/html')); p.goto(U + 'partilha-molde')
    p.evaluate("""async () => { await Promise.all(['400 25px Archivo', '900 78px Archivo'].map(f => document.fonts.load(f, 'a2')));
      const I = await (await fetch('dados/indice.json')).json(), p = I[0], L = Le.linhas(p, Le.fimDe(I)).filter(l => l.id >= 2017 && l.id <= 2024); if (L.length !== 8 || L.some(l => l.texto || l.baixa)) throw Error('os anos da imagem já não servem');
      Figura(document.querySelector('canvas'), { rotulo: 78 }).mostra(L.map(l => ({ ...l, total: '' })), { larg: 1104, alt: 464 });
      const t = await (await fetch('index.html')).text(); document.querySelector('h1').textContent = new DOMParser().parseFromString(t, 'text/html').querySelector('h1').textContent; }""")
    larg = p.evaluate("()=>{const r=document.createRange();r.selectNodeContents(document.querySelector('h1'));return r.getBoundingClientRect().width}"); assert larg < 1112, larg; p.wait_for_timeout(100); p.screenshot(path=R / 'partilha.png'); print('partilha.png', (R / 'partilha.png').stat().st_size // 1000, 'kB; título com', round(larg), 'px'); n.close()
