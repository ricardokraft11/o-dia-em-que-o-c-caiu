"""tela.py: fotografias soltas, sem bloquear nada do que se vê. Uso: tela.py largura hash seletor|topo nome [clique…]. Rede fora desta máquina bloqueada."""
import sys, threading, functools, http.server
from pathlib import Path
from playwright.sync_api import sync_playwright; from navegador import CHROME
R = Path(__file__).resolve().parent.parent; TAM = {1440: (1440, 900, 1), 768: (768, 1024, 2), 390: (390, 844, 2), 360: (360, 640, 2)}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R))); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    nav = pw.chromium.launch(executable_path=CHROME, args=['--mute-audio'], headless=True)
    for pedido in ' '.join(sys.argv[1:]).split(' / '):
        w, hash, q, nome, *cliques = pedido.split(); w = int(w); W, A, d = TAM[w]; c = nav.new_context(viewport=dict(width=W, height=A), device_scale_factor=d, has_touch=w < 800, is_mobile=w < 800, reduced_motion='reduce'); c.route(lambda u: not u.startswith('http://127.0.0.1'), lambda r: r.abort()); p = c.new_page(); er = []; p.on('pageerror', lambda e: er.append(str(e))); p.goto(f'http://127.0.0.1:{srv.server_port}/index.html' + ('' if hash == '-' else '#' + hash)); p.wait_for_selector('html.pronto'); p.wait_for_timeout(500)
        if q != 'topo': p.evaluate("()=>document.querySelector('#reguas').scrollIntoView()"); p.wait_for_timeout(900); p.evaluate(f"document.querySelector('{q}').scrollIntoView()"); p.wait_for_timeout(900); p.evaluate(f"document.querySelector('{q}').scrollIntoView()"); p.wait_for_timeout(300)
        for k in cliques:
            if ',' in k: x, y = k.split(','); (p.touchscreen.tap if w < 800 else p.mouse.click)(float(x) * W, float(y) * A)
            else: p.locator(k.replace('~', ' ')).first.click()
            p.wait_for_timeout(700)
        p.screenshot(path=R / f'provas/final/{nome}-{w}.png'); print(nome, w, 'rolagem', p.evaluate('scrollY'), 'sobra', p.evaluate('document.documentElement.scrollWidth-innerWidth'), er or ''); c.close()
    nav.close()
