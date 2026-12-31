"""gira.py: rodar o celular e mudar a largura da janela, com a página toda montada. A figura e as réguas têm de ficar da largura nova, sem erro e sem sobra para o lado. Nada sai desta máquina."""
import threading, functools, http.server
from pathlib import Path
from playwright.sync_api import sync_playwright; from navegador import CHROME
R = Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R))); threading.Thread(target=srv.serve_forever, daemon=True).start(); mau = 0
with sync_playwright() as pw:
    n = pw.chromium.launch(executable_path=CHROME, args=['--mute-audio'], headless=True); p = n.new_page(viewport=dict(width=390, height=844)); er = []; p.on('pageerror', lambda e: er.append(str(e))); p.route(lambda u: not u.startswith('http://127.0.0.1'), lambda r: r.abort())
    p.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); p.wait_for_selector('html.pronto'); p.evaluate("document.querySelector('#reguas').scrollIntoView()"); p.wait_for_selector('#reguas .fita canvas', state='attached'); p.evaluate("document.querySelector('#verbos').scrollIntoView()"); p.wait_for_timeout(1500)
    for w, h in ((844, 390), (390, 844), (1440, 900), (768, 1024), (360, 640)):
        p.set_viewport_size(dict(width=w, height=h)); p.wait_for_timeout(700); g = p.evaluate("()=>{const q=document.querySelector('.quadro'),c=q.firstElementChild,f=[...document.querySelectorAll('#reguas .fita canvas')].filter(e=>e.clientWidth),b=document.querySelector('.barra canvas');return{q:Math.abs(q.clientWidth-c.clientWidth),f:Math.max(...f.map(e=>Math.abs(e.clientWidth-e.parentElement.clientWidth))),b:Math.abs(b.clientWidth-b.parentElement.clientWidth),s:document.documentElement.scrollWidth-innerWidth}}")
        ok = g['q'] < 2 and g['f'] < 2 and g['b'] < 2 and g['s'] <= 0; mau += not ok; print('certo ' if ok else 'ERRADO', w, h, g)
    print('erros', er); n.close()
raise SystemExit(bool(mau or er))
