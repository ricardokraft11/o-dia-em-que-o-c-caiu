"""As tabelas dos documentos, tiradas dos CSV. Cria dados/quem_nao_trocou.csv, dados/precisao_datas.csv e dados/pares_escolhidos.csv, e imprime a tabela em markdown (log/tabela_pares.md)."""
from base_regua import *
from robustez import PER, conta
from vereditos_lista import ORDEM, SENTIDO
le = lambda f: list(csv.DictReader(open(f'{AQUI}/dados/{f}', encoding='utf8')))
T = le('trocas_final.csv'); RB = {r['par']: r for r in le('robustez.csv')}; TX = {r['par']: r for r in le('taxa_acerto.csv')}; L2 = {r['par']: r for r in le('leitura2_pares.csv')}; Q = []; DT = []; S = []
for p in ORDEM:
    y0, y1 = PER[p][2:]; d = collections.defaultdict(lambda: [0, 0])
    for c, _, l, _ in conta(p, y0, y1): d[c][l == 'b'] += 1
    for c, (a, b) in d.items():
        if a + b >= 8: Q.append(dict(par=p, casa=c, jornal=NOME[c], periodo=f'{y0}-{y1}', A=a, B=b, parte_B='%.3f' % (b / (a + b)), lado='continua com A' if b <= .1 * (a + b) else 'já só B' if b >= .9 * (a + b) else 'as duas'))
    x = [t for t in T if t['par'] == p and t['situacao'].startswith('trocou') and t['sentido'] == 'A para B']; larg = [(dia(t['intervalo_ate']) - dia(t['intervalo_de'])).days for t in x]
    DT.append(dict(par=p, jornais_medidos=sum(t['par'] == p and t['situacao'] != 'pouco material' for t in T), trocaram=len(x), com_data_ate_62_dias=sum(l <= 62 for l in larg), ate_um_ano=sum(l <= 366 for l in larg), ate_dois_anos=sum(l <= 731 for l in larg)))
    q = [r for r in Q if r['par'] == p]; r = RB[p]
    S.append(dict(par=p, A=PAR[p]['A'], B=PAR[p]['B'], trechos=sum(int(t['trechos_A']) + int(t['trechos_B']) for t in T if t['par'] == p), antes=r['antes'], B_antes=r['B_antes'], depois=r['depois'], B_depois=r['B_depois'], trechos_antes=r['trechos_antes'], trechos_depois=r['trechos_depois'], painel=r['jornais_no_painel'], sobem=r['jornais_que_subiram'],
        trocaram=len(x), medidos=DT[-1]['jornais_medidos'], continuam_A=', '.join(z['jornal'] for z in q if z['lado'] == 'continua com A'), n_continuam_A=sum(z['lado'] == 'continua com A' for z in q), com_material_recente=len(q), acerto=L2[p]['eu'] + ' e ' + L2[p]['ele'], sentido=SENTIDO.get(p, '')))
grava_csv('quem_nao_trocou.csv', Q); grava_csv('precisao_datas.csv', DT); grava_csv('pares_escolhidos.csv', S)
pc = lambda x: ('%.0f' if float(x) * 100 >= 9.95 or float(x) == 0 else '%.1f') % (100 * float(x)) + '%'
pc0 = pc; pc = lambda x: pc0(x).replace('.', ',')
anos = lambda x: x[:4] if x[:4] == x[5:] else x.replace('-', ' a ')
with open(f'{AQUI}/log/tabela_pares.md', 'w') as f:
    for s in S: print(f"| {s['A']} → {s['B']} | {s['trechos']} | {pc(s['B_antes'])} ({anos(s['antes'])}) | {pc(s['B_depois'])} ({anos(s['depois'])}) | {s['sobem']} de {s['painel']} | {s['trocaram']} de {s['medidos']} | {s['acerto']} | {s['sentido']} |", file=f)
print(open(f'{AQUI}/log/tabela_pares.md').read())
for d in DT: print(*d.values())
print({k: sum(d[k] for d in DT) for k in list(DT[0])[1:]})
for s in S: print(s['par'], '| continuam com A:', s['n_continuam_A'], 'de', s['com_material_recente'], '|', s['continuam_A'])
