"""final.py: o ensaio da etapa final. Uso: final.py salto|marca|semBarra|verbos|grupos|atalhos largura [menu|jornal] [motor]. Cada parte até dois minutos; nada sai desta máquina.
salto: os 23 pares, vindo do menu ou de "O seu jornal": a frase inteira à vista, rolagem no topo e a figura igual, ponto por ponto, à do par aberto do zero."""
import os, sys, json, threading, functools, http.server, time
from pathlib import Path
from playwright.sync_api import sync_playwright; from navegador import CHROME
R = Path(__file__).resolve().parent.parent; TAM = {1440: (1440, 900, 1), 768: (768, 1024, 2), 390: (390, 844, 2), 360: (360, 640, 2)}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
    def end_headers(s): s.send_header('Cache-Control', 'no-store'); super().end_headers()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R))); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{srv.server_port}/index.html'
parte, w = sys.argv[1], int(sys.argv[2]); resto = sys.argv[3:]; W, A, d = TAM[w]; toque = w < 800; IDS = [p['id'] for p in json.load(open(R / 'dados/indice.json', encoding='utf8'))]; PARTE = os.environ.get('PARTE'); IDS = IDS[int(PARTE.split('/')[0])::int(PARTE.split('/')[1])] if PARTE else IDS; falhas = 0      # PARTE=0/3: um terço dos pares
def onde(a, b):
    import io, base64; from PIL import Image, ImageChops; A, B = (Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB') for u in (a, b)); return A.size, B.size, A.size == B.size and ImageChops.difference(A, B).getbbox()
def certo(q, *t):
    global falhas; falhas += not q
    if not q or parte != 'salto': print('certo ' if q else 'ERRADO', w, *t, flush=True)
FIG = "()=>document.querySelector('.quadro canvas').toDataURL()"; PAROU = "()=>{const f=document.querySelector('.quadro canvas');const s=f.width/f.clientWidth;return true}"
with sync_playwright() as pw:
    nav = pw.chromium.launch(executable_path=CHROME, args=['--mute-audio'], headless=True)
    def abre(**k):
        c = nav.new_context(viewport=dict(width=W, height=A), device_scale_factor=d, has_touch=toque, is_mobile=toque, **k); c.route(lambda u: not u.startswith('http://127.0.0.1'), lambda r: r.abort()); p = c.new_page(); p.erros = []; p.on('pageerror', lambda e: p.erros.append(str(e))); return p
    vai = lambda p, q: p.evaluate(f"document.querySelector('{q}').scrollIntoView({{behavior:'instant'}})")
    prova = lambda p: p.evaluate("()=>{const e=document.querySelector('#prova');return e.hidden?null:{de:e.querySelector('.de').textContent,t:e.querySelector('.trecho').textContent,b:e.querySelector('.trecho b')?.className,u:e.querySelector('a').getAttribute('href'),topo:Math.round(e.getBoundingClientRect().top)}}")
    def assenta(q):      # a figura limpa só vale depois de três leituras iguais: com a máquina cheia, a letra dos totais chega atrasada
        v, n = None, 0
        while n < 3: x = q.evaluate(FIG); n = n + 1 if x == v else 0; v = x; q.wait_for_timeout(60)
        return v
    if parte == 'salto':
        de = resto[0]; q = abre(reduced_motion='reduce'); LIMPA = {}
        for x in IDS: q.goto('about:blank'); q.goto(URL + '#' + x); q.wait_for_selector('html.pronto'); q.evaluate("document.fonts.ready.then(()=>1)"); q.wait_for_timeout(150); LIMPA[x] = assenta(q)
        q.context.close(); p = abre(); p.goto(URL + '#kiev'); p.wait_for_selector('html.pronto'); p.wait_for_timeout(1800); n = 0; T = []
        if de == 'jornal': vai(p, '#jornal'); p.wait_for_timeout(300); p.evaluate("document.querySelector('.nomes a[href=\"#jornal-expresso\"]').click()"); p.wait_for_selector('#jornal .fita', state='attached'); p.wait_for_timeout(500)
        for x in IDS[::-1]:
            a = f'#jornal table a[href="#{x}"]' if de == 'jornal' else f'#pares a[href="#{x}"]'; p.evaluate(f"document.querySelector('{a}').closest('tbody')?.classList.remove('fechado')"); p.locator(a).scroll_into_view_if_needed(); y0 = p.evaluate('scrollY'); (p.tap if toque else p.click)(a); t0 = time.time(); ok = False; toque or p.mouse.move(2, 2)      # o rato parado sobre a figura punha o ano em negrito
            while time.time() - t0 < 5:
                if p.evaluate(FIG) == LIMPA[x]: ok = True; break
                p.wait_for_timeout(120)
            T.append(time.time() - t0); m = p.evaluate("()=>{const f=document.querySelector('#frase').getBoundingClientRect(),h=document.querySelector('h1').getBoundingClientRect();return{y:scrollY,f:Math.round(f.top),h:Math.round(h.top),linhas:Math.round(f.height/parseFloat(getComputedStyle(document.querySelector('#frase')).lineHeight)),hash:location.hash}}")
            certo(ok and m['y'] == 0 and m['f'] > 0 and m['h'] >= 0 and m['hash'] == '#' + x, x, 'figura igual à limpa:', ok, m, 'vinha de', y0); n += ok
            if not ok: print('   onde difere:', onde(LIMPA[x], p.evaluate(FIG)), 'leitura:', p.evaluate("document.querySelector('#leitura').textContent"), flush=True); p.screenshot(path=R / f'provas/final/falha-{x}-{de}-{w}.png')
        print(w, de, f'{n} de {len(IDS)} figuras iguais às limpas; {falhas} falhas; assenta em {sum(T) / len(T):.1f} s em média, {max(T):.1f} no pior; erros', p.erros)
    if parte == 'marca':      # abrir um ano de cima, do meio e de baixo: a gaveta não tapa a linha, a metade fica marcada, a leitura diz qual, fechar limpa
        p = abre(); p.goto(URL + '#' + (resto[0] if resto else 'holanda')); p.wait_for_selector('html.pronto'); p.wait_for_timeout(2000); limpa = p.evaluate(FIG); b = p.locator('.quadro canvas').bounding_box()
        for alt, lado in ((.05, 0), (.55, 0), (.93, 1), (.985, 1), (.985, 0)):
            p.evaluate("scrollTo({top:0,behavior:'instant'})"); p.wait_for_timeout(120); b = p.locator('.quadro canvas').bounding_box(); X, Y = b['x'] + (b['width'] - 12 if lado else (70 if toque else 110)), b['y'] + b['height'] * alt; (p.touchscreen.tap if toque else p.mouse.click)(X, Y); p.wait_for_timeout(1100); v = prova(p); s = p.evaluate('scrollY'); fundo = b['y'] + b['height'] * alt - s
            le = p.evaluate("document.querySelector('#leitura').textContent"); certo(v and fundo + 8 < v['topo'], f'linha a {alt:.0%}, lado {lado}: rolou {s}, a linha está em {fundo:.0f} e a gaveta começa em', v and v['topo'], '|', v and v['de'], '|', le); certo(p.evaluate(FIG) != limpa, 'a figura mostra o que está aberto'); certo(v and v['b'] == ('n' if lado else 'a'), 'lado certo na gaveta')
            if alt == .93: p.mouse.move(5, 5) if not toque else None; p.wait_for_timeout(100); p.screenshot(path=R / f'provas/final/marca-{w}.png'); certo(p.evaluate("document.querySelector('#leitura').textContent")[:4] == le[:4], 'com o rato fora, a leitura continua no ano aberto')
            p.click('#prova [data-p="0"]'); p.wait_for_timeout(150); p.mouse.move(5, 5) if not toque else None; p.wait_for_timeout(60); p.evaluate("document.querySelector('h1').click()"); p.wait_for_timeout(60); certo(p.evaluate(FIG) == limpa, 'fechar repõe a figura', p.evaluate("document.querySelector('#leitura').textContent"))
        certo(not p.erros, 'erros', p.erros)
    if parte == 'semBarra':      # um ano sem barra abre os trechos das duas palavras; fechar devolve a leitura e a figura
        for x in resto or ('holanda', 'deficientes', 'daesh', 'eutanasia'):
            p = abre(); p.goto(URL + '#' + x); p.wait_for_selector('html.pronto'); p.wait_for_timeout(1900); limpa = p.evaluate(FIG); L = p.evaluate("async x=>{const p=(await (await fetch('dados/indice.json')).json()).find(p=>p.id===x),L=Le.linhas(p,Le.fimDe([p])),c=document.querySelector('.quadro canvas'),W=c.clientWidth,H=c.clientHeight;return L.map(l=>({id:l.id,n:l.n,t:l.texto||''}))}", x)
            b = p.locator('.quadro canvas').bounding_box(); le = lambda: p.evaluate("document.querySelector('#leitura').textContent"); base = le(); achou = {}
            for y in range(4, int(b['height']), 7):      # procura as linhas de texto a dedo, de cima a baixo
                p.evaluate("scrollTo({top:0,behavior:'instant'})"); (p.touchscreen.tap if toque else p.mouse.click)(b['x'] + 30, b['y'] + y); p.wait_for_timeout(30); t = le(); alvo = next((l for l in L if l['t'] and l['n'] and t.startswith(str(l['id'])) and l['id'] not in achou), None)
                if alvo: p.wait_for_timeout(900); v = prova(p); achou[alvo['id']] = 1; certo(v and v['u'] and f"de {alvo['n']}" in v['de'], x, alvo['t'], '|', v and v['de'], '|', le()); len(achou) == 1 and p.screenshot(path=R / f'provas/final/sembarra-{x}-{w}.png')
                if prova(p): p.click('#prova [data-p="0"]')
            p.evaluate("scrollTo({top:0,behavior:'instant'})"); toque or p.mouse.move(2, 2); p.evaluate("document.querySelector('h1').click()"); p.wait_for_timeout(120); certo(len(achou) == sum(1 for l in L if l['t'] and l['n']), x, 'todos os anos sem barra e com trechos abrem:', list(achou)); certo(le() == base and p.evaluate(FIG) == limpa, x, 'fechar devolve a leitura e a figura', le()); certo(not p.erros, 'erros', p.erros); p.context.close()
    if parte == 'verbos':
        p = abre(); p.goto(URL); p.wait_for_selector('html.pronto'); vai(p, '#verbos'); p.wait_for_function("document.querySelectorAll('.casos li').length>1", timeout=9000); p.wait_for_timeout(1500); vai(p, '#verbos'); p.wait_for_timeout(1700)
        for i, x in ((0, .3), (0, .97), (1, .3), (1, .995)):
            vai(p, '#verbos'); p.wait_for_timeout(150); b = p.locator('.barra canvas').nth(i).bounding_box(); (p.touchscreen.tap if toque else p.mouse.click)(b['x'] + b['width'] * x, b['y'] + b['height'] / 2); p.wait_for_timeout(1000); v = prova(p); certo(v and v['u'] and v['b'] == ('n' if x > .9 else 'a'), 'contratar' if not i else 'despedir', 'lado', int(x > .9), v, '|', p.evaluate("[...document.querySelectorAll('#verbos .lido')].map(e=>e.textContent)")); 
            if i == 0 and x > .9: p.screenshot(path=R / f'provas/final/verbos-aberto-{w}.png')
            if i == 1 and x < .9:
                for _ in range(3): p.click('#prova [data-p="1"]'); p.wait_for_timeout(60)
                certo(prova(p)['de'] != v['de'], 'seguinte:', prova(p)['de'])
        b = p.locator('.barra canvas').nth(1).bounding_box(); certo(b['y'] + b['height'] < prova(p)['topo'], 'a barra não fica tapada'); p.keyboard.press('Escape'); certo(prova(p) is None, 'fecha com Escape'); certo(not p.erros, 'erros', p.erros)
    if parte == 'grupos':
        p = abre(reduced_motion='reduce'); p.goto(URL); p.wait_for_selector('html.pronto'); vai(p, '#reguas'); p.wait_for_selector('#reguas .fita canvas', state='attached'); p.wait_for_timeout(300); tot = 0
        for x in IDS:
            p.evaluate(f"document.querySelector('#pares a[href=\"#{x}\"]').click()"); p.wait_for_function(f"document.querySelector('#reguas h2').textContent.startsWith({json.dumps(json.load(open(R / 'dados/indice.json'))[IDS.index(x)]['A'])})"); p.wait_for_timeout(80); g = p.evaluate("""()=>{const T=document.querySelector('#reguas table'),B=[...T.tBodies],alvo=b=>b.querySelector('button')?.offsetHeight;const antes=B.map(b=>[b.rows[0].textContent.trim(),b.classList.contains('fechado'),b.rows.length-1,alvo(b)]);B.forEach(b=>b.querySelector('button')?.click());const vazias=[...T.querySelectorAll('.fita[role] canvas')].filter(c=>!c.width||c.width!==T.querySelector('.fita[role] canvas').width||!c.clientWidth).length;const n=T.querySelectorAll('tr[data-n]').length,foco=T.querySelectorAll('.fita[tabindex="0"]').length;B.forEach(b=>b.querySelector('button')?.click());return{antes,vazias,n,foco,cab:T.tHead.hidden}}""")
            nj = len(json.load(open(R / f'dados/{x}.json'))['jornais']); certo(g['n'] == nj and sum(a[2] for a in g['antes']) == nj and not g['vazias'] and g['foco'] == 1 and all((a[3] or 44) >= 44 for a in g['antes']) and g['cab'] == all(a[1] for a in g['antes']) and all(int(''.join(c for c in a[0].split(' jorna')[0] if c.isdigit())) == a[2] for a in g['antes']), x, [a[0] for a in g['antes']], '' if not g['vazias'] else g)
        certo(not p.erros, 'erros', p.erros)
    if parte == 'atalhos':
        p = abre(); p.goto(URL); p.wait_for_selector('html.pronto'); p.wait_for_timeout(1200)
        for h in ('#jornal', '#suas', '#pares'):
            p.evaluate("scrollTo({top:0,behavior:'instant'})"); p.wait_for_timeout(150); a = f'.portas a[href="{h}"]'; (p.tap if toque else p.click)(a); p.wait_for_timeout(2600); y = p.evaluate(f"Math.round(document.querySelector('{h}').getBoundingClientRect().top)"); certo(-4 <= y <= 40, 'atalho', h, 'pára a', y, 'px do topo; alvo', p.evaluate(f"document.querySelector('{a}').getBoundingClientRect().height+22"))
        certo(not p.erros, 'erros', p.erros)
    nav.close()
print(parte, w, *resto, 'TUDO CERTO' if not falhas else f'{falhas} FALHAS')
