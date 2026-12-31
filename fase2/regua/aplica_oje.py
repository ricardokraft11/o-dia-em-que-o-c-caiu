#!/usr/bin/env python3
"""Aplica a data nova do Jornal Económico em dados/tabelas/viradas.csv e site-dados/veiculos.json. Lê a base à parte de oje_mede.py e usa viradas_final.py e gera_site.py do estudo, sem os alterar.
Só muda o registo desse jornal e o lugar dele na ordem. As páginas novas não entram em paginas_lidas, dias_com_dados, nova_por_ano nem em `anos`. A cópia *.antes-economico é feita uma vez e nunca escrita por cima; o ponto de partida é sempre ela.
uso: aplica_oje.py [grava]   (sem grava, só mostra)"""
import csv, io, json, os, sqlite3, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); JE = f'{AQUI}/je'; C = 'jeconomico'; ALVO = os.environ.get('ALVO', RAIZ)      # ALVO = outra raiz, para o ensaio
sys.dont_write_bytecode = True; sys.path[:0] = [f'{JE}/analise', f'{JE}/coleta']
import comum, viradas_final as v, gera_site as gs; assert comum.R == JE == gs.R, comum.R
n = comum.DV.execute('SELECT count(*) FROM pg').fetchone()[0]; assert n == 4700 + 1139, ('a base à parte não tem as páginas novas: correr oje_mede.py', n)
def poe(p, b):
    with open(p + '.tmp', 'wb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
    os.replace(p + '.tmp', p)
TAB, VEI = f'{ALVO}/dados/tabelas/viradas.csv', f'{ALVO}/site-dados/veiculos.json'; ANTES = {}
for p in (TAB, VEI):
    if not os.path.exists(p + '.antes-economico') and 'grava' in sys.argv: poe(p + '.antes-economico', open(p, 'rb').read())
    ANTES[p] = open(p + '.antes-economico' if os.path.exists(p + '.antes-economico') else p, 'rb').read()
# ---- a tabela: as mesmas contas de viradas_final.tudo e do bloco que escreve viradas.csv
L = list(csv.DictReader(io.StringIO(ANTES[TAB].decode(), newline=''))); r = next(x for x in L if x['casa'] == C); velho = dict(r)
j = v.JANELA[C]; s = v.serie_filtrada(C, de=j[0], ate=j[1]); g = v.ajusta(s); a, d = comum.share(s, comum.mais(g['dia'], -90), g['vespera']), comum.share(s, g['dia'], comum.mais(g['dia'], 90))
r.update(ultima_captura_anterior=g['vespera'], primeira_captura_nova=g['dia'], intervalo_de=g['de'], intervalo_ate=g['ate'], dia_da_semana=comum.SEM[comum.dia(g['dia']).weekday()], nova_90_dias_antes='%.3f' % a[0], trechos_antes=str(a[1]), nova_90_dias_depois='%.3f' % d[0], trechos_depois=str(d[1]))
L.sort(key=lambda x: (x['primeira_captura_nova'] or '9', x['casa']))
f = io.StringIO(newline=''); w = csv.DictWriter(f, L[0].keys(), lineterminator='\r\n' if b'\r\n' in ANTES[TAB] else '\n'); w.writeheader(); w.writerows(L); TB = f.getvalue().encode()
# ---- o registo do site: gera_site.veiculo, com a linha nova
V = json.loads(ANTES[VEI]); i = next(k for k, x in enumerate(V) if x['id'] == C); o = gs.veiculo(r); assert (o['paginas'], o['dias']) == (V[i]['paginas'], V[i]['dias']); o['anos'] = V[i]['anos']; vv = V[i]; V[i] = o
ordem = {x['casa']: k for k, x in enumerate(L)}; assert [x['id'] for x in V if x['id'] != C] == [x['casa'] for x in L if x['casa'] != C], 'a ordem de antes não era a da tabela'; V.sort(key=lambda x: ordem[x['id']])
VB = json.dumps(V, ensure_ascii=False, separators=(',', ':')).encode()
# ---- conferência: nada mais mudou
l0, l1 = ANTES[TAB].splitlines(), TB.splitlines(); assert sorted(x for x in l0 if not x.startswith(C.encode())) == sorted(x for x in l1 if not x.startswith(C.encode())) and len(l0) == len(l1) and l0[0] == l1[0]
V0 = json.loads(ANTES[VEI]); assert [x for x in V0 if x['id'] != C] == [x for x in V if x['id'] != C]; assert json.dumps(V0, ensure_ascii=False, separators=(',', ':')).encode() == ANTES[VEI], 'veiculos.json não se escreve igual'
pg = sum(x['paginas'] for x in V); assert pg == sum(int(x['paginas_lidas']) for x in L) == json.load(open(f'{ALVO}/site-dados/metodo.json'))['paginas'] == sum(x['paginas'] for x in V0), pg
print('TABELA'); [print(f'  {k}: {velho[k]!r} -> {r[k]!r}') for k in r if velho[k] != r[k]]; print('  lugar', [x.split(b',')[0].decode() for x in l0].index(C), '->', ordem[C] + 1, '| vizinhos', L[ordem[C] - 1]['casa'], L[ordem[C] + 1]['casa'])
print('SITE'); [print(f'  {k}: {vv.get(k)!r} -> {o.get(k)!r}') for k in dict.fromkeys([*vv, *o]) if vv.get(k) != o.get(k)]; print('  anos iguais:', vv['anos'] == o['anos'], '| total de páginas', pg)
if 'grava' in sys.argv: poe(TAB, TB); poe(VEI, VB); print('gravado')
