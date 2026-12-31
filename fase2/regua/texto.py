"""Preenche os [[…]] dos modelos com números tirados dos CSV: nenhum número medido se escreve à mão. Cada [[…]] é uma expressão com as funções daqui."""
import csv, os, re, statistics as st
from vereditos_lista import ORDEM
A = os.path.dirname(os.path.abspath(__file__)); le = lambda n: list(csv.DictReader(open(f'{A}/dados/{n}', encoding='utf8')))
mil = lambda n: f'{int(n):,}'.replace(',', ' '); p = lambda x: '%.0f' % (100 * float(x) + 1e-9); p1 = lambda x: ('%.1f' % (100 * float(x) + 1e-9)).replace('.', ','); d1 = lambda x: ('%.1f' % float(x)).replace('.', ',')
MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(); EXT = 'zero um dois três quatro cinco seis sete oito nove dez'.split(); ext = lambda n: EXT[int(n)] if int(n) <= 10 else str(n)
class Cache(dict):
    def __missing__(s, k): s[k] = le(k); return s[k]
V = Cache()
def ha(arq, **k): r = [x for x in V[arq] if all(x[a] == str(b) for a, b in k.items())]; assert len(r) == 1, (arq, k, len(r)); return r[0]
def fm(a, b, f): a, b = int(a), int(b); return f.format(A=mil(a), B=mil(b), n=mil(a + b), p=p(b / (a + b)), p1=p1(b / (a + b)))
def N(par, numero, f): r = ha('numeros_achados.csv', par=par, numero=numero); return fm(r['A'], r['B'], f)
def R(par, q, f='{p}% em {per} ({n})'): r = ha('robustez.csv', par=par); return f.format(p=p(r['B_' + q]), p1=p1(r['B_' + q]), n=mil(r['trechos_' + q]), per=r[q].replace('-', ' a '))
def S(par, assunto, periodo, f='{p}% ({B} de {n})'): r = ha('assunto.csv', par=par, assunto=assunto, periodo=periodo); return fm(int(r['trechos']) - int(r['B']), r['B'], f)
def sobem(par):
    r = ha('robustez.csv', par=par); a, b = int(r['jornais_que_subiram']), int(r['jornais_no_painel']); return f'Subiu nos {b} jornais com material nas duas épocas' if a == b else f'Dos {b} jornais com material nas duas épocas, {a} subiram'
def T(par, casa):
    """A troca como a página a diz: a conta do acervo, corrigida pela segunda coleta (datas_decide.py aperta, datas_desmente.py alarga ou desmente)."""
    r = ha('trocas_final.csv', par=par, casa=casa); n = [x for x in V['datas_apertadas.csv'] if (x['par'], x['casa']) == (par, casa)]; d = [x for x in V['datas_desmentidas.csv'] if (x['par'], x['casa']) == (par, casa) and x['desmentida']]
    if n: r = {**r, **n[0]}
    if d and d[0]['novo_de']: r = {**r, 'intervalo_de': d[0]['novo_de'], 'intervalo_ate': d[0]['novo_ate']}
    elif d: r = {**r, 'intervalo_de': '', 'intervalo_ate': ''}
    return r
def dma(x, ano=True): return f'{int(x[6:8])}/{int(x[4:6])}' + (f'/{x[:4]}' if ano else '')
def ma(x): return f'{MES[int(x[4:6]) - 1]} de {x[:4]}'
def meses(par, casa): r = T(par, casa); assert r['situacao'].startswith('trocou'), (par, casa); a, b = r['intervalo_de'], r['intervalo_ate']; return f'entre {MES[int(a[4:6]) - 1] if a[:4] == b[:4] else ma(a)} e {ma(b)}'
def linha_troca(par, casa, nome):
    r = T(par, casa); assert r['situacao'].startswith('trocou'); q = lambda x: p1(x).replace(',0', ''); return f"| {nome} | {dma(r['ultima_captura_antes'])} | {dma(r['primeira_captura_depois'])} | {dma(r['intervalo_de'], 0)} a {dma(r['intervalo_ate'], 0)} | {q(r['parte_nova_antes'])}% ({r['trechos_antes']}) | {q(r['parte_nova_depois'])}% ({r['trechos_depois']}) |"
def Y(par, casa, ano, k='busca'): return p(ha('achados_api_anos.csv', par=par, casa=casa, ano=ano)[k]) if not k.endswith('_n') else ha('achados_api_anos.csv', par=par, casa=casa, ano=ano)[k]
def faixa(par, casa, *anos): v = [int(Y(par, casa, y)) for y in anos]; return f'{min(v)}% a {max(v)}%'
def busca(par): 
    X = [r for r in V['achados_api.csv'] if r['par'] == par and r['busca_antes'] and r['busca_depois']]; a = [float(r['busca_antes']) for r in X]; b = [float(r['busca_depois']) for r in X]; return dict(n=len(X), sobem=sum(y > x for x, y in zip(a, b)), antes=p(st.median(a)), depois=p(st.median(b)))
def E(verbo, recorte, f='{p1}%'):
    r = ha('contratar_despedir_acontecimentos.csv', verbo=verbo, recorte=recorte); w = r['wilson'].split(' a '); return f.format(p=p(r['parte']), p1=p1(r['parte']), n=mil(r['acontecimentos']), t=mil(r['trechos']), de=p1(w[0]), ate=p1(w[1]), so_a=r['so_trabalhadores'], so_b=r['so_colaboradores'], duas=r['as_duas'])
def total(par): r = ha('pares_escolhidos.csv', par=par); return mil(r['trechos'])
def continuam(par): r = ha('pares_escolhidos.csv', par=par); return f"{r['n_continuam_A']} dos {r['com_material_recente']} jornais medidos"
def ficam(par, teto=.1): return sorted((r['jornal'].replace('TVI24 / TVI', 'TVI') for r in V['ficam_com_a.csv'] if r['par'] == par and float(r['parte_B']) <= teto), key=str.lower)
def lista(v): return v[0] if len(v) == 1 else ', '.join(v[:-1]) + ' e ' + v[-1]
def datas(k): return sum(int(r[k]) for r in V['precisao_datas.csv'])
def motivo(m, conj='113 pares'): return mil(ha('motivos.csv', conjunto=conj, motivo=m)['trechos'])
def sens(k):
    v = sorted(abs(float(r['parte_B']) - float(r[k])) for r in V['regras_sensibilidade.csv'] if r[k]); return d1(100 * st.median(v)), d1(100 * v[int(.9 * (len(v) - 1))]), d1(100 * v[-1])
def dura():
    X = [r for r in V['dedup_forte.csv'] if r['recorte'] == 'todos' and r['periodo'] in ('antes', 'depois')]; v = sorted(100 * abs(float(r['parte_B']) - float(r['parte_B_dura'])) for r in X); return dict(n=len(X), de=mil(sum(int(r['trechos']) for r in X)), para=mil(sum(int(r['duros']) for r in X)), med=d1(st.median(v)), max=d1(v[-1]))
def no_ano(ano, casa=None, ate=None): return mil(sum(int(r['A']) + int(r['B']) for r in V['anos_final.csv'] if r['par'] in ORDEM and ano <= r['ano'] <= (ate or ano) and (casa is None or r['casa'] == casa)))
def ctl(k): return sum(int(r[k]) for r in V['controlo.csv'])
def L2(m): return ha('leitura2_resumo.csv', medida=m)['valor'].replace('.', ',')
def W(k, n):
    z = 1.96; k, n = int(k), int(n); q = k / n; c = (q + z * z / 2 / n) / (1 + z * z / n); h = z * (q * (1 - q) / n + z * z / 4 / n / n) ** .5 / (1 + z * z / n); return f'{p1(c - h)}% a {p1(c + h)}%'
def preenche(s):
    def f(m):
        try: v = eval(m[1], globals())
        except Exception as e: raise SystemExit(f'não preenche: [[{m[1]}]] {type(e).__name__} {e}')
        return str(v)
    n = len(re.findall(r'\[\[.+?\]\](?!\])', s, re.S)); s = re.sub(r'\[\[(.+?)\]\](?!\])', f, s, flags=re.S); assert '[[' not in s; return s, n
def quantos_ate(par, dias=366, menos=()):
    """Dos jornais que a página diz que trocaram, quantos têm intervalo até tantos dias, e o começo e o fim de todos eles juntos."""
    from datetime import date; q = lambda x: date(int(x[:4]), int(x[4:6]), int(x[6:8])); X = [T(par, c) for (p, c), v in vereditos().items() if p == par and v['tipo'] in ('datado', 'intervalo', 'trocou')]
    Y = [r for r in X if r['casa'] not in menos and r['intervalo_de'] and (q(r['intervalo_ate']) - q(r['intervalo_de'])).days <= dias]; return dict(n=len(Y), total=len(X), de=ma(min(r['intervalo_de'] for r in Y)), ate=ma(max(r['intervalo_ate'] for r in Y)))
def vereditos(pasta=None):
    import json; P = pasta or f'{A}/../palavras/dados'; return {(p, j['casa']): j['veredito'] for p in ORDEM for j in json.load(open(f'{P}/{p}.json', encoding='utf8'))['jornais']}
def tipos(k, antes=False): return sum(v['tipo'] == k for v in vereditos(f'{A}/copias/2026-12-23-etapa3/palavras_dados' if antes else None).values())
def diz(par, casa): return vereditos()[par, casa]['texto'].replace('*', '')
# a segunda coleta
def dc(k): L = V['datas_coleta.csv']; return mil(dict(pedidos=len(L), certos=sum(r['estado'] == '200' for r in L), vazias=sum(int(r['paginas'] or 0) == 0 for r in L), teto=sum(r['cheio'] in ('1', 'sim', 'True') for r in L), paginas=sum(int(r['paginas'] or 0) for r in L), trocas=len({(r['par'], r['casa']) for r in L}))[k])
def novos(): return mil(sum(int(r['trechos_novos']) for r in V['datas_todas.csv']))
def dts(k):
    P2 = V['datas_segunda_peneira.csv']; D = [r for r in V['datas_desmentidas.csv'] if r['desmentida']]
    return dict(trocas=len(V['datas_todas.csv']), quatro=sum(r['muda'] == 'sim' for r in V['datas_todas.csv']), seis=len(V['datas_apertadas.csv']), sai5=sum(r['motivo_antes'] == '' and r['regra5'] == 'não' for r in P2), sai6=sum(r['motivo_antes'] == '' and r['regra5'] == 'sim' and r['regra6'] == 'não' for r in P2), com_data=len(V['datas_desmentidas.csv']), caem=sum(r['ainda_trocou'] != '' for r in D), sem_troca=sum(r['ainda_trocou'] == 'não' for r in D), alargam=sum(r['novo_de'] != '' for r in D), mudados=sum(r['antes'] != r['depois'] for r in V['vereditos_mudados.csv']), poucos=sum(int(ha('datas_segunda_peneira.csv', par=r['par'], casa=r['casa'])['trechos_acervo']) < 10 for r in V['datas_apertadas.csv']))[k]
def pv(k):
    """A prova do peso, janela a janela (datas_prova.csv): mediana e nove em cada dez, em pontos."""
    v = sorted(abs(float(r['nova_acervo']) - float(r[k])) for r in V['datas_prova.csv']); return p1(v[len(v) // 2]), p1(v[int(.9 * len(v))])
def mudados(porque): return '\n'.join(f"| {nomes(r['par'])} | {r['jornal'].replace('TVI24 / TVI', 'TVI')} | {r['antes'].replace(', sem data que se possa dizer', ', sem data')} | {r['depois'].replace(', sem data que se possa dizer', ', sem data')} |" for r in V['vereditos_mudados.csv'] if r['porque'].startswith(porque) and r['antes'] != r['depois'])
def capas_expresso(de, ate):
    """Daesh nas capas do Expresso, no acervo."""
    from base_regua import C; b, n = C.execute("SELECT sum(lado='b'),count(*) FROM t WHERE par='daesh' AND casa='expresso' AND conta=1 AND lado<>'c' AND tipo='capa' AND substr(ts1,1,8) BETWEEN ? AND ?", (de, ate)).fetchone(); return fm(n - b, b, '{p}% ({B} de {n})')
def expresso_verao(k): return p(ha('datas_prova.csv', par='daesh', casa='expresso', de='20150701')[k])
def fem(n): return {1: 'uma', 2: 'duas'}.get(int(n), ext(n))
def tipo_de_pagina(de, k): return ha('datas_paginas.csv', de=de, tipo=k)['parte']
def divididos():
    L = []
    for r in V['divididos.csv']:
        if r['na_pagina'] == '1': L.append(f"[{r['jornal']}, {dma(r['ts'])}]({'https://arquivo.pt/wayback/' + r['ts'] + '/' + r['url']}): «{r['antes'].strip()} **{r['forma']}**{r['depois'].rstrip()}»")
    return '\n'.join('- ' + '; '.join(L[i:i + 2]) for i in range(0, len(L), 2))
from vereditos_lista import DE_LADO
def sobe_busca(par): b = busca(par); return f"sobem os {b['n']} jornais pedidos" if b['n'] == b['sobem'] else f"sobem {b['sobem']} dos {b['n']} jornais pedidos"
def um_em(v): return round(1 / float(ha('contratar_despedir_acontecimentos.csv', verbo=v, recorte='todos')['parte']))
def n_regras(): import filtros; return len(filtros.R)
def nomes(par):
    from base_regua import PAR; return f"{PAR[par]['A']} → {PAR[par]['B']}"
def tabela_duas(): return '\n'.join(f"| {nomes(r['par'])} | {r['saem']} | {p1(r['parte'])}% | {p1(r['parte_B_com'])}% e {p1(r['parte_B_sem'])}% | {p1(r['maior_diferenca_num_ano'])} |" for r in sorted(V['duas_formas.csv'], key=lambda r: -float(r['parte'])) if float(r['parte']) >= .02)
def tabela_leituras(): return '\n'.join(f"| {nomes(r['par'])}{'' if r['na_pagina'] == 'sim' else ' (posto de lado)'} | {r['eu']} | {r['ele']}{' e 1 dúvida' if r['duvida'] == '1' else ' e ' + r['duvida'] + ' dúvidas' if int(r['duvida']) > 1 else ''} | {r['iguais']} | {r['certos_no_fim']} |" for r in V['leitura2_pares.csv'])
def so23(k): return sum(int(r[k]) for r in V['leitura2_pares.csv'] if r['na_pagina'] == 'sim')
def variola():
    import sqlite3; from base_regua import C, IMP
    return C.execute(f"SELECT sum(lower(forma) LIKE 'varíola%'),count(*) FROM t WHERE par='mpox' AND lado='a' AND frase=1 AND fixo=0 AND datado=1 AND ing=0 AND duas=0 AND coment=0 AND casa IN ({IMP})").fetchone()
