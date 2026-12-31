#!/usr/bin/env python3 -I
"""Baixa uma fonte pública (fora do Arquivo.pt) só se o robots.txt do site o permitir, tanto à regra geral como aos agentes de IA."""
import sys, os, re, html, time, urllib.request, urllib.parse, urllib.robotparser
D = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))), 'dados/bruto/fontes'); UA = 'Mozilla/5.0 (X11; Linux x86_64) pesquisa'
def get(u): 
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=25) as r: return r.read()
def permite(u):
    p = urllib.parse.urlsplit(u)
    try: t = get(f'{p.scheme}://{p.netloc}/robots.txt').decode('utf8', 'replace')
    except urllib.error.HTTPError as e: return e.code in (404, 410), 'robots %s' % e.code
    except Exception as e: return False, repr(e)
    rp = urllib.robotparser.RobotFileParser(); rp.parse(t.splitlines())
    for a in ('*', 'ClaudeBot', 'Claude-User', 'anthropic-ai'):
        if not rp.can_fetch(a, u): return False, 'robots veda ' + a
    return True, ''
for a in sys.argv[1:]:
    nome, u = a.split('=', 1); ok, m = permite(u)
    if not ok: print(nome, 'NÃO CONSULTADO:', m, u); continue
    try: b = get(u)
    except Exception as e: print(nome, 'falhou', repr(e)[:90]); continue
    f = open(f'{D}/{nome}.html', 'wb'); f.write(b); f.flush(); os.fsync(f.fileno())
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', b.decode('utf8', 'replace')); t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    open(f'{D}/{nome}.txt', 'w').write(u + '\n' + time.strftime('%Y-%m-%d') + '\n' + t); print(nome, 'ok', len(t))
