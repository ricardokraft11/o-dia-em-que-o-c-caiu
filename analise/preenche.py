#!/usr/bin/env python3
"""Preenche analise/modelos/*.md com os números medidos e grava na raiz do projeto. Uso: python3 preenche.py [VALIDACAO.md ACHADOS.md ...]"""
from comum import *; import csv, collections
MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
def num(n): return f'{n:,}'.replace(',', '\u202f') if n >= 10000 else str(n)
def pct(x, c=1): return (f'%.{c}f%%' % (100 * x)).replace('.', ',')
def parte(x): return pct(round(x[0] * x[1]) / x[1], 0)      # x = [fração já arredondada, total]: volta à contagem antes de arredondar (0,875 de 1500 é 1312, 87%)
def d(s, ano=True): return '%d/%d' % (int(s[6:8]), int(s[4:6])) + ('/' + s[:4] if ano else '')
def ext(s): return '%d de %s de %s' % (int(s[6:8]), MES[int(s[4:6]) - 1], s[:4])
def valores():
    m = json.load(open(f'{R}/site-dados/metodo.json', encoding='utf8')); V = {o['id']: o for o in json.load(open(f'{R}/site-dados/veiculos.json', encoding='utf8'))}; A = json.load(open(f'{R}/site-dados/anuncios.json', encoding='utf8'))
    v = dict(RECOLHA='%s a %s' % (d(m['recolha'][0][:10].replace('-', '')), d(m['recolha'][1][:10].replace('-', ''))), PAGINAS=num(m['paginas']), CASAS=m['casas'], DIAS=num(m['dias_de_captura']), PRIMEIRA=ext(m['primeira']), ULTIMA=ext(m['ultima']),
        ANTERIOR=num(m['trechos_anterior']), NOVA=num(m['trechos_nova']), SENSIVEIS=num(m['palavras_sensiveis']), NEG_N=m['controlo_negativo']['grafia_nova'], NEG_T=num(m['controlo_negativo']['trechos']), NEG_P=pct(m['controlo_negativo']['grafia_nova'] / m['controlo_negativo']['trechos'], 2),
        ANUNCIOS=len(A), SENS_FORA=m['sensibilidade']['fora_do_intervalo'], SENS_TOTAL=m['sensibilidade']['variantes'])
    L = ['| Casa | Anunciado | Medido no sítio | Intervalo de 95% | Cabe? |', '|---|---|---|---|---|']
    for c, o in sorted(V.items(), key=lambda x: x[1].get('anunciada', '9')):
        if o.get('anunciada') and o.get('dia'): L.append('| %s | %s | entre %s e %s | %s a %s | %s |' % (o['nome'], d(o['anunciada']), d(o['vespera']), d(o['dia']), d(o['intervalo'][0]), d(o['intervalo'][1]), 'sim' if o['anunciada_compativel'] else '**não**'))
    v['TABELA_ANUNCIOS'] = '\n'.join(L); q = []
    for r in csv.DictReader(open(f'{R}/dados/tabelas/viradas_sensibilidade.csv', encoding='utf8')):
        f = [k for k, x in r.items() if k not in ('casa', 'intervalo_de', 'intervalo_ate', 'tudo') and x and not r['intervalo_de'] <= x <= r['intervalo_ate']]
        if f: q.append('%s (%d)' % (V[r['casa']]['nome'], len(f)))
    v['SENS_LISTA'] = ', '.join(q) or 'nenhuma'
    for c, o in V.items():
        if o.get('dia'): v.update({f'{c}.V': d(o['vespera']), f'{c}.D': d(o['dia']), f'{c}.I': '%s a %s' % (d(o['intervalo'][0]), d(o['intervalo'][1])), f'{c}.A': '%s de %s' % (parte(o['antes']) if o['antes'][0] is not None else '-', num(o['antes'][1])), f'{c}.P': '%s de %s' % (parte(o['depois']), num(o['depois'][1]))})
    # números dos achados
    r = json.load(open(f'{R}/site-dados/restos.json', encoding='utf8'))['publico']; v.update(PUB_N=num(r['trechos_nova']), PUB_A=num(r['trechos_anterior']), PUB_P=pct(r['trechos_nova'] / (r['trechos_nova'] + r['trechos_anterior'])), PUB_L=r['lidos'])
    q = r['leituras']; w = q['redacao']; k = {o['cod']: o['n'] for o in q['acordo']}; v.update(PUB_T=q['trechos'], PUB_IG=q['iguais'], PUB_IGP=pct(q['iguais'] / q['trechos'], 0), PUB_KA=str(q['kappa']).replace('.', ','), PUB_R1=w['primeira'], PUB_R2=w['segunda'], PUB_RA=w['ambas'], PUB_RO=w['alguma'], PUB_RP=pct(w['alguma'] / (r['trechos_nova'] + r['trechos_anterior'])), PUB_SA=q['sem_acordo'], **{'PUB_' + c: n for c, n in k.items()})
    r = next(x for x in csv.DictReader(open(f'{R}/dados/tabelas/notas_por_casa.csv', encoding='utf8')) if x['casa'] == 'i'); A, N_ = int(r['corpo_grafia_anterior']), int(r['corpo_grafia_nova'])
    v.update(NOTA_I=r['paginas'], NOTA_L=r['atribuem_o_acordo_a_lusa'], NOTA_N=N_, NOTA_T=A + N_, NOTA_P=pct(N_ / (A + N_), 0), NOTA_DEP=num(int(r['artigos_lidos_depois_da_ultima'])))
    le = lambda n: open(f'{R}/analise/numeros/{n}.txt', encoding='utf8').read()
    m = re.search(r'sensíveis: (\d+); com as duas grafias: (\d+)', le('mistaspy')); v.update(MIX_T=num(int(m[1])), MIX_N=num(int(m[2])), MIX_P=pct(int(m[2]) / int(m[1])))
    h = le('curiosidadespy_hiper'); C = {k: [0, 0] for k in ('antes', 'depois')}
    for x in re.finditer(r'^(contacto|contactos|contactar|contactou) \S+ antes (\d+)/(\d+) depois (\d+)/(\d+)', h, re.M):
        for k, i in (('antes', 2), ('depois', 4)): C[k][0] += int(x[i]); C[k][1] += int(x[i + 1])
    for k, a in (('antes', 'A'), ('depois', 'D')): v['CONT_' + a] = '%d de %s ocorrências (%s)' % (C[k][0], num(C[k][1]), pct(C[k][0] / C[k][1]))
    z = le('curiosidadespy_resist').split('##'); g = lambda b, k: re.findall(r'([\wà-ÿ-]+) ([\d.]+)% \((\d+)(?:/(\d+))?', re.search(k + r': (.*)', b)[1])
    v['RES_P'] = re.search(r'média ([\d.]+)%', z[1])[1].replace('.', ',') + '%'; q = g(z[1], 'mais')[:8]; v['RES_MAIS'] = ', '.join('%s em *%s*' % (pct(int(x[2]) / int(x[3]), 0), x[0]) for x in q)      # o relatório corta as casas; aqui arredonda-se a partir da contagem
    w = {x[0]: x for x in g(z[1], 'menos')}; v['RES_MENOS'] = ', '.join('%s%% em *%s* (%s trechos)' % (w[k][1].replace('.', ','), k, w[k][2]) for k in ('actor', 'actriz', 'recepção', 'seleccionador') if k in w)
    k = {x[0]: x for x in g(z[2], 'mais')}['directo']; v['DIRECTO'] = '%s, %s de %s' % (pct(int(k[2]) / int(k[3]), 0), k[2], k[3])
    f = le('fato_listapy_0_60'); 
    for k, a in (('antes', 'A'), ('depois', 'D')): x = re.search(k + r' \{.*«facto»: (\d+) de (\d+)', f); v['FATO_' + a] = '%s de %s ocorrências (%s)' % (x[1], x[2], pct(int(x[1]) / int(x[2])))
    l = le('lusa2py'); q = {m[1]: [int(x) for x in m[2].split()] for m in re.finditer(r'^anuncio (13|sem i) ([\d ]+)$', l, re.M)}; dec = lambda x: ('%.1f' % (100 * x)).replace('.', ',') + '%'
    v['LUSA_A'] = '%s de %s trechos' % (dec(q['13'][0] / q['13'][1]), num(q['13'][1])); v['LUSA_D'] = '%s de %s' % (dec(q['13'][2] / q['13'][3]), num(q['13'][3])); v['LUSA_SI'] = '%s de %s' % (dec(q['sem i'][2] / q['sem i'][3]), num(q['sem i'][3]))
    m = re.search(r"^degrau .* IC \('(\d+)', '(\d+)'\)", l, re.M); v['LUSA_IC'] = '%s a %s' % (d(m[1]), d(m[2]))
    from comum import DV, dia                                              # contagens tiradas diretamente da base
    Q = lambda q, *a: DV.execute(q, a).fetchall(); BASE = "FROM oc WHERE classe='consoante' AND fixo=0"
    k = collections.Counter(e for e, in Q(f"SELECT est {BASE} AND casa='expresso' AND tipo='capa' AND ts1 LIKE '2011%'")); v['EXP_C'] = '%s de grafia nova (%s de %s trechos)' % (pct(k['n'] / sum(k.values()), 0), num(k['n']), num(sum(k.values())))
    k = collections.Counter(e for e, t, dt in Q(f"SELECT est,substr(ts1,1,8),data {BASE} AND casa='expresso' AND tipo='artigo' AND ts1 LIKE '2011%'") if dt and (dia(t) - dia(dt)).days <= 30); v['EXP_A'] = '%s (%s de %s)' % (pct(k['n'] / sum(k.values()), 0), num(k['n']), num(sum(k.values()))); v['EXP_O'] = k['a']
    a, n = (sum(x[i] for y, x in V['pcp']['anos'].items() if y >= '2009') for i in (0, 1)); v['PCP'] = '%s de %s trechos (%s)' % (num(a), num(a + n), pct(a / (a + n), 0))
    k = dict(Q(f"SELECT casa,count(*) {BASE} AND est='n' AND ts1<'20081001' GROUP BY 1")); v.update(NEG_CIB=k['ciberduvidas'], NEG_SAPO=k['sapo'], NEG_CASAS=len(k) - 2, NEG_EXP=k['expresso'], NEG_PUB=k['publico'])
    t = le('mistaspy'); g = lambda c, r: re.search(r'^  %s .*%s (\d+)%% de (\d+)' % (c, r), t, re.M)
    def mist(c, r):                                                      # o relatório corta as casas; aqui conta-se outra vez na base, com a mesma regra, e arredonda-se
        i = next(x for x in csv.DictReader(open(f'{R}/dados/tabelas/viradas.csv', encoding='utf8')) if x['casa'] == c)['primeira_captura_nova']; q = "SELECT count(*),sum(a>0 AND n>0) FROM pg WHERE casa=? AND a+n>=2"
        x = Q(q, c)[0] if r == 'sem virada' else Q(q + ' AND substr(ts,1,8)>=? AND substr(ts,1,8)<?', c, i, mais(i, 365))[0]; m = g(c, r); assert (int(100 * x[1] / x[0]), x[0]) == (int(m[1]), int(m[2])), (c, x); return x
    for c in ('expresso', 'rr', 'jn'): x = mist(c, 'primeiro ano'); v['MIX_' + c] = pct(x[1] / x[0], 0)
    for c in ('observador', 'jangola'): x = mist(c, 'sem virada'); v['MIX_' + c] = '%s de %s' % (pct(x[1] / x[0], 0), num(x[0]))
    v['FATO_L'] = sum(1 for _ in open(f'{R}/dados/tabelas/fato_lidos.csv', encoding='utf8')) - 1
    v['VELHA_T'] = sum(int(x['paginas']) for x in csv.DictReader(open(f'{R}/dados/tabelas/notas_por_casa.csv', encoding='utf8')) if x['nota'].startswith('segundo')) - 2      # menos duas que não são nota: um artigo do JN sobre o assunto e um comentário de leitor no Observador
    a = V['governo']['anos']; v['GOV_ANOS'] = ', '.join('%s em %s (%s)' % (pct(a[y][1] / sum(a[y]), 0), y, num(sum(a[y]))) for y in ('2013', '2015', '2016', '2018', '2019', '2022', '2023', '2024') if y in a and sum(a[y]) >= 20)
    p = json.load(open(f'{R}/site-dados/provas.json', encoding='utf8'))['dn']['par']; v['LIG_DN'] = '[Página de %s](%s) · [página de %s](%s)' % (d(p['antes']['data']), p['antes']['url'], d(p['depois']['data']), p['depois']['url']); v['PAR_DN'] = p['palavra']
    c = json.load(open(f'{R}/pagina/dados/numeros.json', encoding='utf8'))['cm']      # contado por pagina/montagem/numeros.py: trechos do Correio da Manhã com a consoante em 2017 e 2018
    v['CM_ANOS'] = ', '.join('%s em %s' % (pct(V['cm']['anos'][y][1] / sum(V['cm']['anos'][y]), 0), y) for y in ('2016', '2017', '2018', '2019'))
    v.update(CM_T=c['trechos'], CM_N=num(c['nova']), CM_NT=num(c['nova'] + c['trechos']), CM_P=pct(c['nova'] / (c['nova'] + c['trechos']), 0), CM_G=c['grupo'], CM_C=c['comparacao'], CM_A=c['adopcao'], CM_R=c['trechos'] - c['grupo'] - c['adopcao'])
    return v
if __name__ == '__main__':
    v = valores()
    for n in sys.argv[1:] or os.listdir(f'{R}/analise/modelos'):
        s = open(f'{R}/analise/modelos/{n}', encoding='utf8').read(); falta = set()
        def t(m):
            if m[1] not in v: falta.add(m[1]); return m[0]
            return str(v[m[1]])
        s = re.sub(r'@@([\w.]+)@@', t, s); p = f'{R}/{n}'
        with open(p + '.tmp', 'w', encoding='utf8') as f: f.write(s); f.flush(); os.fsync(f.fileno())
        os.replace(p + '.tmp', p); print(n, len(s), 'por preencher:', sorted(falta))
