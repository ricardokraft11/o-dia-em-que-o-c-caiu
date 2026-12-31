#!/usr/bin/env python3
"""Contratar e despedir, contando acontecimentos e não trechos. Um acontecimento é o mesmo verbo, o mesmo número de pessoas e capturas a menos de 45 dias umas das outras, em qualquer jornal,
e, quando o número é redondo, com pelo menos uma palavra própria do caso em comum (o nome da empresa, do setor ou do lugar) as mesmas palavras a seguir ao número, ou o mesmo jornal até 3 dias depois.
Antes de juntar, saem os trechos em que ninguém foi contratado ou despedido, ou em que o número é outro (regras em FORA). O que um jornal dá como hipótese («pode despedir 500») só fica se outro der o mesmo caso como facto.
Cada acontecimento vale 1. Se os jornais usaram palavras diferentes, vale a parte dos jornais que escreveu «colaboradores».
Saída: dados/acontecimentos.csv (um por linha), dados/contratar_despedir_acontecimentos.csv (as contas), dados/acontecimentos_tirados.csv.
uso: acontecimentos.py [ler]"""
from base_regua import *
import ast
V = ast.literal_eval(re.search(r'^V = (.+)$', open(f'{AQUI}/contratar_despedir.py', encoding='utf8').read(), re.M)[1])
VB = {'despedir': r'\b(?:desped(?:e|em|ir|iu|iram|imento\w*)|dispens(?:a|am|ar|ou|aram)|rescind\w+|rescis\w+)\b', 'contratar': r'\b(?:contrat(?:a|am|ar|ou|aram|ação|ações)|recrut(?:a|am|ar|ou|aram|amento)|admit(?:e|em|ir|iu|iram))\b'}
FR = re.compile(r'[.!?|•»"”]\s|\d\d[:h]\d\d')
# (verbo, onde, expressão, motivo). onde: antes = a frase até ao verbo (60 letras); entre = do verbo ao número; depois = do número ao fim da frase (90 letras)
FORA = [
 ('contratar', 'entre', r'(?i)saíd|sair|saír|corte|cortar|desped|dispens|libert|resci|reform|redu[zç]|elimin|perd|encerr|fech|supr|greve|\bque\b|risco|transfer|suspen', 'admite = reconhece uma saída, não uma entrada'),
 ('contratar', 'entre', r'(?i)col[eé]?c?tiva|, o que', 'contratação coletiva ou soma de outra coisa'),
 ('*', 'antes', r'(?i)\b(?:não|nega|negam|negou|desmente\w*|rejeita\w*|recusa\w*|afasta|exclui|descarta|sem|nunca|em vez de|(?<!não )evit(?:a|ou|ar|am|aram|ado)|trava|travou|travado|impede|impediu|suspende|suspendeu|suspens[oa]s?|anula|anulou|anulado|cancela|cancelou|cancelad[oa]|recua|recuou|desiste|desistiu|reverteu?)(?: (?:o|a|os|as|um|uma|novo|mais|já|vai|vão|irá|autorizar|dará|autorização|para|eventual|à|ao|na|no|de|do|da|primeira|fase|processo|qualquer|haver|há|houve))* $', 'negado, evitado ou revertido'),
 ('*', 'antes', r'recusaram $', 'negado, evitado ou revertido'),
 ('*', 'antes', r'(?i)(?<!já )\b(?:pode(?:rá|rão|m|ria|riam)?(?: vir a| ter de)?|ameaça\w*|admite\w*|pondera\w*|equaciona\w*|risco de|em risco|arrisca\w*|teme\w*|receia\w*|hipótese de|eventual|possível|possibilidade de)(?: (?:o|a|um|novo|mais))? $', 'hipótese, não facto'),
 ('*', 'entre', r'(?i)(?:\d|metade|terço|quarto|parte|maioria|%|por cento)[^,;]{0,12} d[oa]s (?:seus |suas )?(?:atuais |actuais |cerca de |mais de |quase )?$', 'o número é o do efetivo total'),
 ('*', 'depois', r'(?i)^\W{0,3}(?:seria|, ?(?:\w+ ){0,3}neg(?:a|ou)\b)|\bse (?:o |a |os |as )?(?:taxa|iva|governo|não|for|houver|a taxa)\b|serem despedidos', 'hipótese, negado ou entra e sai na mesma frase'),
 ('despedir', 'antes', r'(?i)encapotad', 'chama despedimento a outra coisa'), ('despedir', 'entre', r'(?i)encapotad|evitad|suspens|anulad|ilegal', 'chama despedimento a outra coisa, ou foi evitado'),
]
FORA = [(v, o, re.compile(x), m) for v, o, x, m in FORA]
PARA = set('para pela pelo pelos pelas mais menos entre este esta estes estas desde como sobre quando onde será serão foram está estão anos dias hoje ontem trabalhadores funcionários colaboradores empregados mil milhares centenas dezenas empresa empresas grupo portugal portugueses despedir despede despedimento despedimentos colectivo coletivo dispensa dispensar contrata contratar contratação recruta recrutar recrutamento rescinde rescisão rescisões novos novas processo cerca quase admite próximo próximos meses euros milhões governo economia mundo desporto lusa país notícias últimas comentários partilhar sociedade política internacional nacional vídeo fotos'.split())
NUM = {w: str(i) for i, w in enumerate('zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze'.split())}; NUM.update(duas='2', vinte='20', trinta='30', quarenta='40', cinquenta='50', cem='100', duzentos='200', trezentos='300', quinhentos='500'); PARA |= set(NUM) | {'vai', 'vão', 'quer', 'prevê', 'anuncia', 'anunciou', 'pode', 'poderá', 'deverá', 'cerca', 'perto', 'dois', 'uma', 'que', 'com', 'dos', 'das', 'por', 'não', 'esta', 'após', 'iniciam', 'iniciou', 'prepara', 'ano', 'são', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez', 'jan', 'fev', 'mar', 'abr'}
def pal(t): return {w.lower() for w in re.findall(r'[A-Za-zÀ-ÿ][\wÀ-ÿ-]+', t) if (len(w) >= 4 or w[0].isupper() and len(w) >= 3 or w.isupper() and len(w) >= 2) and w.lower() not in PARA}
def numero(forma, antes):
    f = forma.lower(); d = re.sub(r'\D', '', f); vago = re.match(r'(milhares|centenas|dezenas)', f)
    if vago: return vago[1]
    if 'mil' in f and not d:
        m = re.search(r'(\d[\d.,]*|[a-zêà-ú]+)\s*$', antes.lower()); n = m[1] if m else ''; return (n if n[:1].isdigit() else NUM.get(n, '1')) + ' mil'
    return d + (' mil' if ' mil' in ' ' + f else '')
def le_trechos(con=C, onde=''):
    R = []
    for casa, ts, lado, t, forma, url in con.execute(f"SELECT casa,ts1,lado,trecho,forma,url FROM t WHERE par='colaboradores' AND conta=1 AND lado<>'c' AND casa IN ({IMP}) {onde} ORDER BY ts1"):
        i = t.find('«' + forma + '»'); a, d = t[:i], t[i + len(forma) + 2:]
        for v in V:
            if not re.search(V[v], a, re.I): continue
            m = list(re.finditer(VB[v], a, re.I))[-1]; b = FR.split(a[:m.start()])[-1][-60:]; dd = FR.split(d)[0][:90]
            R.append(dict(verbo=v, casa=casa, ts=ts, lado=lado, forma=forma, url=url, antes=b, vb=m[0], entre=a[m.end():], depois=dd, trecho=t, n=numero(forma, a), pal=pal(b[-60:] + ' ' + a[m.end():] + ' ' + dd[:70]), seg=' '.join(re.findall(r'[\wÀ-ÿ]+', d)[:3]).lower()))
    return R
def motivo(r):
    for v, o, x, m in FORA:
        if v in ('*', r['verbo']) and x.search(r[o]): return m
    return ''
def redondo(n): return not n.isdigit() or int(n) % 50 == 0 or int(n) <= 40
def junta(R, simples=False):
    """Agrupa: mesmo verbo e número, cadeia de capturas a menos de 45 dias. Se o número for redondo (múltiplo de 50, até 40, ou em milhares), pede-se também uma palavra do caso em comum; um número como 336 basta-se."""
    E = []; ab = collections.defaultdict(list)
    for r in R:
        k = r['verbo'], r['n']; g = None
        for e in ab[k]:
            if (dia(r['ts']) - dia(e[-1]['ts'])).days <= 45 and (simples or not redondo(r['n']) or any((r['casa'] == x['casa'] and (dia(r['ts']) - dia(x['ts'])).days <= 3) or r['pal'] & x['pal'] or (r['seg'] and r['seg'] == x['seg']) for x in e)): g = e; break
        if g is None: g = []; ab[k].append(g); E.append(g)
        g.append(r)
    return E
def parte(e):
    """Parte dos jornais que escreveu «colaboradores» (um jornal que usou as duas vale metade)."""
    d = collections.defaultdict(set)
    for r in e: d[r['casa']].add(r['lado'])
    return sum({'a': 0, 'b': 1}[min(s)] if len(s) == 1 else .5 for s in d.values()) / len(d)
def conta(E, nome, v):
    x = [parte(e) for e in E]; n = len(x); b = sum(x); w = wilson(b, n) if n else (0, 0)
    return dict(verbo=v, recorte=nome, trechos=sum(map(len, E)), acontecimentos=n, com_colaboradores='%.1f' % b, parte='%.4f' % (b / n if n else 0), wilson='%.3f a %.3f' % w, so_colaboradores=sum(i == 1 for i in x), so_trabalhadores=sum(i == 0 for i in x), as_duas=sum(0 < i < 1 for i in x))
HIP = 'hipótese, não facto'
def separa():
    """(trechos que ficam, tirados): o que é hipótese num jornal fica se outro o der como facto."""
    R = [{**r, 'motivo': motivo(r)} for r in le_trechos()]; T = [r for r in R if r['motivo'] and r['motivo'] != HIP]; B = []
    for e in junta([r for r in R if r['motivo'] in ('', HIP)]): (B if any(not r['motivo'] for r in e) else T).extend(e)
    B.sort(key=lambda r: r['ts']); return R, B, T
def acontecimentos():
    B = separa()[1]; return {v: junta([r for r in B if r['verbo'] == v]) for v in V}
if __name__ == '__main__':
    A = f'{AQUI}/dados/bruto/regua_antes_leitura2.sqlite'
    if os.path.exists(A):
        X = le_trechos(sqlite3.connect(f'file:{A}?mode=ro', uri=True)); print('A conta de conferência, refeita aqui sobre a base de então, sem tirar nada:')
        for v in V: E = junta([r for r in X if r['verbo'] == v], True); c = conta(E, '', v); fr = sum(sum(r['lado'] == 'b' for r in e) / len(e) for e in E); print('  ', v, 'trechos', c['trechos'], '| acontecimentos', len(E), '| parte por trechos %.1f%%' % (100 * fr / len(E)), '| por jornais %.1f%%' % (100 * float(c['parte'])), '| as duas', c['as_duas'])
    R, B, T = separa(); print('hipóteses que ficam porque outro jornal dá o caso como facto:', sum(r['motivo'] == HIP for r in B))
    grava_csv('acontecimentos_tirados.csv', [{k: r[k] for k in ('verbo', 'motivo', 'casa', 'ts', 'lado', 'antes', 'vb', 'entre', 'forma', 'depois', 'url')} for r in T]); print('trechos', len(R), 'tirados', len(T), collections.Counter((r['verbo'], r['lado']) for r in T), collections.Counter(r['motivo'] for r in T)); L = []; G = []
    ECO = ('negocios', 'economico', 'jeconomico', 'dinheirovivo')
    for v in ('contratar', 'despedir'):
        E = junta([r for r in B if r['verbo'] == v]); S = junta([r for r in B if r['verbo'] == v], True)
        for nome, f in (('todos', lambda e: 1), ('2006 a 2013', lambda e: e[0]['ts'] < '2014'), ('2014 em diante', lambda e: e[0]['ts'] >= '2014'), ('sem a imprensa económica', None)):
            y = junta([r for r in B if r['verbo'] == v and r['casa'] not in ECO]) if f is None else [e for e in E if f(e)]; L.append(conta(y, nome, v)); print(*L[-1].values(), sep=' | ')
        L.append(conta(S, 'juntando só pelo número e pela data', v)); print(*L[-1].values(), sep=' | ')
        for e in E: G.append(dict(verbo=v, numero=e[0]['n'], de=e[0]['ts'][:8], ate=e[-1]['ts'][:8], trechos=len(e), jornais=' '.join(sorted({r['casa'] + ':' + r['lado'] for r in e})), parte='%.2f' % parte(e), exemplo=(e[0]['antes'][-50:] + e[0]['vb'] + e[0]['entre'] + '«' + e[0]['forma'] + '»' + e[0]['depois'][:60]).strip()))
    grava_csv('contratar_despedir_acontecimentos.csv', L); grava_csv('acontecimentos.csv', G)
    if sys.argv[1:] == ['divididos']:
        for v in V:
            for e in sorted((e for e in junta([r for r in R if r['verbo'] == v and r['motivo'] in ('', HIP)], True) if len({r['lado'] for r in e}) == 2), key=lambda e: e[0]['ts']):
                print('\n##', v, e[0]['n'], '%.2f' % parte(e))
                for q in sorted({(r['casa'], r['lado'], r['ts'][:8], (r['antes'] + r['vb'] + r['entre'] + '«' + r['forma'] + '»' + r['depois'])[-190:].strip(), r['url'][:90]) for r in e}, key=lambda q: q[2])[:14]: print('  ', q[0], q[1], q[2], '|', q[3], '|', q[4])
    if sys.argv[1:] == ['juntos']:
        for v in V:
            for e in junta([r for r in B if r['verbo'] == v]):
                if len({r['casa'] for r in e}) > 1 and (v == 'contratar' or redondo(e[0]['n'])): print(v[:4], e[0]['n'], e[0]['ts'][:8], e[-1]['ts'][:8], '%.2f' % parte(e), ' || '.join(sorted({r['casa'] + ':' + r['lado'] + ' ' + (r['antes'][-24:] + r['vb'] + r['entre'] + r['forma'] + r['depois'][:24]).strip() for r in e})[:5]))
    if sys.argv[1:] == ['juncoes']:
        for v in V:
            E = junta([r for r in B if r['verbo'] == v]); W = lambda e: ' || '.join(sorted({r['casa'] + ':' + r['lado'] + ' ' + (r['antes'][-28:] + r['vb'] + r['entre'] + r['forma'] + r['depois'][:38]).strip() for r in e})[:3])
            for k, e in enumerate(E):
                for g in E[k + 1:]:
                    if e[0]['n'] == g[0]['n'] and abs((dia(g[0]['ts']) - dia(e[-1]['ts'])).days) <= 45: print('SEPARADOS', v[:4], e[0]['n'], e[-1]['ts'][:8], g[0]['ts'][:8], '\n     ', W(e), '\n     ', W(g))
    if sys.argv[1:] == ['ler']:
        for r in sorted(T, key=lambda r: (r['verbo'], r['motivo'])): print(r['verbo'][:4], r['lado'], r['casa'], r['ts'][:8], '{' + r['motivo'][:18] + '}', '…' + r['antes'][-45:] + '[' + r['vb'] + ']' + r['entre'] + '«' + r['forma'] + '»' + r['depois'][:60])
