#!/usr/bin/env python3
"""Junta as partes e decide o que conta. Saída: dados/bruto/regua.sqlite (tabelas t e p).
Um trecho conta quando:
 1. está dentro de frase: pelo menos uma das palavras vizinhas começa por minúscula (tira menus, etiquetas e listas de temas);
 2. não é texto fixo: visto em páginas iniciais ou de secção com mais de 45 dias entre a primeira e a última captura, ou em 3 ou mais endereços ao longo de mais de 45 dias
    (um artigo recapturado anos depois NÃO é texto fixo: conta na data da primeira captura);
 3. não está num texto em inglês (legendas de fotografia da agência): nenhuma das três palavras de cada lado é «the», «of», «and»…
 4. não é um dos usos que a leitura dos trechos mandou tirar (filtros.py);
 5. a outra forma do par não aparece na mesma janela (110 letras de cada lado): aí o texto fala da palavra, ou usa os dois termos lado a lado (regra da segunda leitura);
 6. não está num comentário de leitor (comentarios.py: entre duas marcas do próprio sítio, como «Votação», «Denunciar», «Responder»);
 7. a data é de confiança: página inicial ou secção (data da captura), ou artigo com data declarada até 30 dias antes da captura (a regra do estudo)."""
import datetime as D, os, re, sqlite3
from pares_regua import SEGUNDA, TERCEIRA
from filtros import fora
import csv, re
from pares_regua import P
AQUI = os.path.dirname(os.path.abspath(__file__)); F = f'{AQUI}/dados/bruto/regua.sqlite'
if os.path.exists(F + '.tmp'): os.remove(F + '.tmp')
O = sqlite3.connect(F + '.tmp'); O.execute('PRAGMA journal_mode=OFF')
def dia(s): return D.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
def dif(a, b):
    try: return (dia(b) - dia(a)).days
    except (ValueError, TypeError): return 10**6      # sem data ou data impossível
O.create_function('dif', 2, dif)
ING = {'the','of','and','in','with','for','from','to','is','by','on','at','are','was','his','her','its','after','near','during','amid','visits','s'}
TOK = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+")
def ingles(t):
    a, r = t.split('«', 1); d = r.split('»', 1)[1] if '»' in r else ''
    return int(any(w.lower() in ING for w in TOK.findall(a[-60:])[-3:] + TOK.findall(d[:60])[:3]))
O.create_function('ingles', 1, ingles)
# cada par vem só da última extração que o cobre: 1.ª leva (tudo), 2.ª (_b), 3.ª (_c)
B, CC = (','.join(f"'{x}'" for x in v) for v in (SEGUNDA, TERCEIRA)); FONTES = []
for k in (0, 1):
    for suf, onde in (('', f"par NOT IN ({B}) AND par NOT IN ({CC})"), ('_b', f'par IN ({B})'), ('_c', f'par IN ({CC})')):
        O.execute(f"ATTACH '{AQUI}/dados/bruto/parte_{k}{suf}.sqlite' AS x{k}{suf}"); FONTES.append((f'x{k}{suf}', onde))
O.execute('CREATE TABLE u AS ' + ' UNION ALL '.join(f'SELECT * FROM {f}.t WHERE {o}' for f, o in FONTES))
# endereços que em certa altura mostraram outro sítio: a casa certa está em coleta/casas.py (casa_certa), a mesma regra do estudo principal
import sys; sys.path.insert(0, f'{AQUI}/../../coleta'); from casas import casa_certa
D0 = sqlite3.connect(f'file:{AQUI}/../../dados/bruto/deriva.sqlite?mode=ro', uri=True); TIT = {(u, ts): t for u, ts, t in D0.execute("SELECT url,ts,titulo FROM pg WHERE url LIKE '%//sabado.pt%' OR url LIKE '%//www.sabado.pt%'")}
def certa(casa, url, ts): return casa_certa(casa, url, ts, TIT.get((url, ts), '')) or 'fora'
O.create_function('certa', 3, certa); SUSP = "(url LIKE '%semanarioeconomico.com%' OR url LIKE '%sabado.pt%' OR url LIKE '%oje.pt%' OR url LIKE '%diarioeconomico.com%' OR url LIKE '%sic.sapo.pt%')"
for a, b, n in O.execute(f'SELECT casa,certa(casa,url,ts1) x,count(*) FROM u WHERE {SUSP} AND x<>casa GROUP BY 1,2').fetchall(): print('trechos mudados de casa:', a, '->', b, n)
O.execute(f'UPDATE u SET casa=certa(casa,url,ts1) WHERE {SUSP}'); O.execute("DELETE FROM u WHERE casa='fora'")
O.execute('''CREATE TABLE t AS SELECT casa,par,lado,h,forma,min(ts1) ts1,max(ts2) ts2,sum(vezes) vezes,sum(nurl) nurl,url,tipo,data,frase,trecho,max(capa) capa FROM u GROUP BY casa,par,lado,h''')      # com min(), o SQLite devolve as outras colunas da linha mais antiga
O.execute('DROP TABLE u')
O.execute('ALTER TABLE t ADD COLUMN ing INT'); O.execute('UPDATE t SET ing=ingles(trecho)'); O.execute('ALTER TABLE t ADD COLUMN fixo INT'); O.execute('ALTER TABLE t ADD COLUMN datado INT'); O.execute('ALTER TABLE t ADD COLUMN conta INT'); O.create_function('fora', 4, fora); O.execute('ALTER TABLE t ADD COLUMN fora INT'); O.execute('UPDATE t SET fora=fora(par,lado,forma,trecho)')
RX = {(p['id'], l): [r for k, r in p['rx'] if k == {'a': 'b', 'b': 'a'}.get(l)] for p in P for l in 'abc'}
def duas(par, lado, forma, t):
    i = t.find('«' + forma + '»'); a, d = t[:i], t[i + len(forma) + 2:]
    return int(any(r.search(a) or r.search(d) for r in RX[par, lado]))
O.create_function('duas', 4, duas); O.execute('ALTER TABLE t ADD COLUMN duas INT'); O.execute('UPDATE t SET duas=duas(par,lado,forma,trecho)')
O.execute('ALTER TABLE t ADD COLUMN coment INT DEFAULT 0'); O.execute('CREATE INDEX i0 ON t(casa,par,lado,h)'); O.executemany('UPDATE t SET coment=1 WHERE casa=? AND par=? AND lado=? AND h=?', [(r['casa'], r['par'], r['lado'], int(r['h'])) for r in csv.DictReader(open(f'{AQUI}/dados/bruto/comentarios.csv'))])
O.execute('UPDATE t SET fixo = (dif(ts1,ts2) > 45 AND (capa=1 OR nurl>=3)), datado = (tipo<>\'artigo\' OR (data IS NOT NULL AND dif(data,ts1) BETWEEN 0 AND 30))')
O.execute('UPDATE t SET conta = (frase=1 AND fixo=0 AND datado=1 AND ing=0 AND fora=0 AND duas=0 AND coment=0)')
O.execute('CREATE TABLE p AS ' + ' UNION ALL '.join(f'SELECT * FROM {f}.p WHERE {o}' for f, o in FONTES))
O.execute(f'UPDATE p SET casa=certa(casa,url,ts) WHERE {SUSP}'); O.execute("DELETE FROM p WHERE casa='fora'")
O.execute('CREATE INDEX i1 ON t(par,casa,ts1)'); O.execute('CREATE INDEX i2 ON p(par,casa,ts)'); O.commit(); O.close(); os.replace(F + '.tmp', F)
C = sqlite3.connect(F); print('trechos', C.execute('SELECT count(*),sum(conta),sum(frase=0),sum(frase=1 AND fixo=1),sum(frase=1 AND fixo=0 AND datado=0),sum(ing),sum(fora),sum(duas),sum(coment) FROM t').fetchone())
