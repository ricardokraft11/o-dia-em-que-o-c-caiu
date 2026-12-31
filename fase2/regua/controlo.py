"""A régua acerta em datas que se conhecem? Quatro nomes mudaram num dia certo. O nome novo não pode aparecer antes desse dia, e a data medida não pode cair antes dele.
Saída: dados/controlo.csv"""
from base_regua import *
D0 = {'ligaeuropa': ('20090701', 'época de 2009/10', 'https://www.uefa.com/news/0268-121578920573-b970b8f59925-1000--from-uefa-cup-to-uefa-europa-league/'), 'aima': ('20231029', '29/10/2023', 'https://www.gov.pt/noticias/agencia-para-a-integracao-migracoes-e-asilo-aima-inicia-funcoes'), 'mpox': ('20221128', '28/11/2022', 'https://www.who.int/news/item/28-11-2022-who-recommends-new-name-for-monkeypox-disease')}
T = list(csv.DictReader(open(f'{AQUI}/dados/trocas_final.csv', encoding='utf8'))); L = []
for p, (d0, nome, fonte) in D0.items():
    ant = [0, 0]; dep = [0, 0]
    for c in NOME:
        for d, a, b in serie(p, c): v = ant if d < d0 else dep; v[0] += a; v[1] += b
    x = [t for t in T if t['par'] == p and t['situacao'].startswith('trocou')]; ok = [t for t in x if t['primeira_captura_depois'] >= d0 and t['intervalo_ate'] >= d0]; dentro = [t for t in x if t['intervalo_de'] <= d0 <= t['intervalo_ate']]
    at = sorted((dia(t['primeira_captura_depois']) - dia(d0)).days for t in x)
    L.append(dict(par=p, data_oficial=nome, fonte=fonte, novo_antes_da_data=ant[1], trechos_antes=sum(ant), parte_nova_depois='%.3f' % (dep[1] / sum(dep)), trechos_depois=sum(dep), jornais_com_troca=len(x), troca_medida_antes_da_data=len(x) - len(ok), intervalo_contem_a_data=len(dentro), atraso_mediano_dias=at[len(at)//2])); print(L[-1])
    print('   ', [(t['casa'], t['intervalo_de'], t['ultima_captura_antes'], t['primeira_captura_depois'], t['intervalo_ate']) for t in x if t not in dentro or t not in ok])
grava_csv('controlo.csv', L)
