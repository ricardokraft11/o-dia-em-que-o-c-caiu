"""Ensaio da página no Chromium próprio, mudo e sem janela. Uso: ensaio.py fotos|troca|leitura|uso|ritmo [largura]. Cada parte fica abaixo de um minuto."""
import sys, json, threading, functools, http.server, io, time
from pathlib import Path
from playwright.sync_api import sync_playwright; from navegador import CHROME
import numpy as np; from PIL import Image
R = Path(__file__).resolve().parent.parent; PROVAS = R / 'provas'; TAM = {1440: (1440, 900, 1), 768: (768, 1024, 2), 390: (390, 844, 3), 360: (360, 640, 3)}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
    def end_headers(s): s.send_header('Cache-Control', 'no-store'); super().end_headers()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R))); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{srv.server_port}/index.html'
PARES = [x for x in sys.argv[2:] if x.isalpha() and x not in ('gpu', 'tudo')] or ([p['id'] for p in json.load(open(R / 'dados/indice.json', encoding='utf8'))] if 'tudo' in sys.argv else ['holanda', 'daesh', 'semabrigo', 'videoarbitro', 'internet'])
parte, larguras = sys.argv[1], [int(x) for x in sys.argv[2:] if x.isdigit()] or list(TAM)
def imagem(b): return np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(int)
with sync_playwright() as pw:
    nav = pw.chromium.launch(executable_path=CHROME, args=['--mute-audio'] + (['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=gl', '--enable-gpu-rasterization'] if parte == 'ritmo' and 'gpu' in sys.argv else []), headless=True)
    def abre(w, h=None, hash='', **k):
        W, A, d = TAM[w]; c = nav.new_context(viewport=dict(width=W, height=h or A), device_scale_factor=d, has_touch=w < 800, is_mobile=w < 800, **k); c.route(lambda u: not u.startswith('http://127.0.0.1'), lambda r: r.abort()); p = c.new_page(); p.erros = []; p.on('pageerror', lambda e: p.erros.append(str(e))); p.on('console', lambda m: m.type == 'error' and p.erros.append(m.text)); return p
    if parte == 'fotos':      # a primeira tela de cada par e a página inteira, já parada
        for w in larguras:
            p = abre(w, reduced_motion='reduce')
            for x in PARES:
                p.goto('about:blank'); p.goto(URL + ('' if x == 'holanda' else '#' + x)); p.wait_for_selector('html.pronto'); p.evaluate('document.fonts.ready'); p.wait_for_timeout(250); p.screenshot(path=PROVAS / f'{x}-{w}.png')
                m = p.evaluate("()=>({rola:document.documentElement.scrollWidth-innerWidth,y:scrollY,quadro:document.querySelector('.quadro').getBoundingClientRect().toJSON(),frase:document.querySelector('#frase').offsetHeight,cx:document.querySelector('.frases').offsetHeight})"); print(w, x, 'sobra lateral', m['rola'], 'rolagem', m['y'], 'figura', [round(m['quadro'][k]) for k in ('left', 'top', 'width', 'height')], 'frase', m['frase'], 'de', m['cx'], p.erros or '')
            for q, nome in (('.abaixo', 'pares'), ('#verbos h2', 'verbos'), ('.mesma', 'casos')):
                if q != '.abaixo': p.evaluate("document.querySelector('#verbos').scrollIntoView()"); p.wait_for_function("document.querySelectorAll('.casos li').length>1&&document.querySelectorAll('.barra canvas')[1].width>300", timeout=8000)
                p.evaluate(f"scrollTo(0,document.querySelector('{q}').getBoundingClientRect().top+scrollY-24)"); p.wait_for_timeout(300); p.screenshot(path=PROVAS / f'{nome}-{w}.png')
            p.context.close()
    if parte == 'troca':      # quadros da troca, com o relógio parado na mão
        for w in larguras:
            p = abre(w); p.clock.install(time=0); p.goto(URL); p.wait_for_selector('html.pronto', state='attached'); p.wait_for_timeout(300); p.clock.pause_at(60000); p.evaluate("document.querySelector('#pares a').click()"); p.reload(); p.wait_for_selector('html.pronto', state='attached'); Q = []
            for i in range(8): p.clock.run_for(240 if i else 60); Q.append(p.screenshot())
            p.clock.run_for(2500); p.evaluate("document.querySelector('#pares a[href=\"#videoarbitro\"]').click()"); p.clock.run_for(20); Q2 = [p.screenshot()]
            for i in range(9): p.clock.run_for(96); Q2.append(p.screenshot())
            p.evaluate("document.querySelector('#pares a[href=\"#daesh\"]').click()"); p.clock.run_for(1200)
            for nome, q in (('entrada', Q), ('troca', Q2)):
                im = [Image.open(io.BytesIO(b)).convert('RGB') for b in q]; k = (900 if w < 700 else 1000) / im[0].width / (3 if w < 700 else 2); im = [z.resize((round(z.width * k), round(z.height * k)), Image.LANCZOS) for z in im]; c = 5 if w < 700 else 2; f = Image.new('RGB', (c * (im[0].width + 12), -(-len(im) // c) * (im[0].height + 12)), (190, 190, 190))
                for i, z in enumerate(im): f.paste(z, (i % c * (z.width + 12), i // c * (z.height + 12)))
                f.save(PROVAS / f'{nome}-{w}.png')
            print(w, 'quadros guardados', p.erros or ''); p.context.close()
    if parte == 'ritmo':      # intervalo entre quadros na troca, com a CPU quatro vezes mais lenta
        for w in larguras:
            p = abre(w); s = p.context.new_cdp_session(p); p.goto(URL); p.wait_for_timeout(1200); p.evaluate("document.querySelector('#reguas').scrollIntoView()"); p.wait_for_timeout(1500); p.evaluate('scrollTo(0,0)'); p.wait_for_timeout(700); s.send('Emulation.setCPUThrottlingRate', dict(rate=4)); print(p.evaluate("()=>{const g=document.createElement('canvas').getContext('webgl'),e=g&&g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'sem webgl'}"))
            for x in ('daesh', 'videoarbitro', 'internet', 'kiev', 'colaboradores', 'holanda'):
                p.wait_for_timeout(700)
                v = p.evaluate("async x=>{const T=[];let vivo=true;const f=t=>{T.push(t);if(vivo)requestAnimationFrame(f)};requestAnimationFrame(f);document.querySelector(`#pares a[href=\"#${x}\"]`).click();await new Promise(r=>setTimeout(r,1100));vivo=false;return T}", x); d = np.diff(v); print(w, x, f'{len(d)} quadros; mediana {np.median(d):.1f} ms; p95 {np.percentile(d, 95):.1f}; pior {d.max():.1f}')
            p.context.close()
    if parte == 'leitura':
        for w in larguras:      # a leitura exata: cada palavra de cada linha, e nada sai do sítio
            p = abre(w); p.goto(URL); p.wait_for_timeout(2300); onde = "()=>['#frase','.quadro','.abaixo','#verbos'].map(s=>Math.round(document.querySelector(s).getBoundingClientRect().top)).join()"
            for x in PARES:
                p.evaluate(f"document.querySelector('#pares a[href=\"#{x}\"]').click()"); p.wait_for_timeout(1500); antes = p.evaluate(onde); b = p.locator('.quadro canvas').bounding_box(); vistos, corta = [], 0
                for i in range(60):
                    y = b['y'] + 2 + i * (b['height'] - 4) / 59
                    for dx in (60, b['width'] - 5):
                        if w > 800: p.mouse.move(b['x'] + dx, y)
                        else: p.evaluate("([x,y])=>(document.elementFromPoint(x,y)?.closest('canvas')||document.querySelector('.quadro canvas')).dispatchEvent(new PointerEvent('click',{clientX:x,clientY:y,pointerType:'touch',bubbles:true}))", [b['x'] + dx, y])
                        t, c = p.evaluate("()=>{const l=document.querySelector('#leitura');return[l.textContent,l.scrollWidth-l.clientWidth]}"); vistos.append(t); corta = max(corta, c)
                print(w, x, len(set(vistos)), 'leituras; cortadas', corta, 'px; tudo no sítio', p.evaluate(onde) == antes, '|', max(vistos, key=len))
            if w != 360: p.screenshot(path=PROVAS / f'leitura-{w}.png')
            p.context.close()
    if parte == 'uso':      # endereço, voltar, teclado, movimento reduzido, sem JavaScript, leitor de tela, peso
        p = abre(390); T = {}; p.on('response', lambda r: T.__setitem__(r.url.split('/')[-1], len(r.body()) if r.status == 200 else r.status)); p.goto(URL + '#daesh'); p.wait_for_timeout(1800); est = "()=>({h:location.hash,t:document.title,f:document.querySelector('#frase').textContent,c:document.querySelector('[aria-current]').textContent,tab:document.querySelector('#tabelas caption').textContent,y:Math.round(scrollY)})"; print('direto', p.evaluate(est)); print('peso', T, 'sem fontes', sum(v for k, v in T.items() if not k.endswith('woff2')))
        p.evaluate("document.querySelector('#pares').scrollIntoView()"); p.wait_for_timeout(200); p.tap('#pares a[href="#internet"]'); p.wait_for_timeout(1500); print('toque', p.evaluate(est)); p.go_back(); p.wait_for_timeout(1300); print('voltar', p.evaluate(est)); p.focus('#pares a[href="#holanda"]'); p.keyboard.press('Enter'); p.wait_for_timeout(1300); print('teclado', p.evaluate(est), 'foco', p.evaluate('document.activeElement.textContent')); print('alvos', p.evaluate("[...document.querySelectorAll('#pares a,.casos a')].map(a=>Math.round(a.getClientRects()[0].height)).join()"), 'erros', p.erros); p.context.close()
        for w in (1440, 390):
            p = abre(w, java_script_enabled=False); p.goto(URL); p.wait_for_timeout(500); p.screenshot(path=PROVAS / f'sem-js-{w}.png'); print('sem js', w, 'altura', p.locator('main').bounding_box()['height']); print('fora da vista sem JavaScript:', p.locator('.com-js >> visible=true').count(), 'secções com JavaScript à vista'); p.goto(URL.replace('index', 'tabelas')); p.wait_for_timeout(300); p.locator('#daesh').scroll_into_view_if_needed(); p.screenshot(path=PROVAS / f'sem-js-tabela-{w}.png'); print('tabelas', w, 'sobra', p.locator('table').count(), 'tabelas'); p.context.close()
    nav.close()
