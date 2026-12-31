"""Lê dados/trocas<suf>.csv e mostra um par por bloco, as casas por ordem da troca. uso: resumo_trocas.py suf par,par"""
from base_regua import *
suf = sys.argv[1] if sys.argv[1] != '-' else ''; so = sys.argv[2].split(',')
L = list(csv.DictReader(open(f'{AQUI}/dados/trocas{suf}.csv', encoding='utf8')))
for p in so:
    print('==', p, PAR[p]['A'], '|', PAR[p]['B'])
    for l in sorted((l for l in L if l['par'] == p and l['situacao'] != 'pouco material'), key=lambda l: (not l['situacao'].startswith('trocou'), l['primeira_captura_depois'], l['situacao'])):
        t = f"{l['ultima_captura_antes']}->{l['primeira_captura_depois']} [{l['intervalo_de']}..{l['intervalo_ate']}] {l['parte_nova_antes']}/{l['trechos_antes']} -> {l['parte_nova_depois']}/{l['trechos_depois']} {'(B->A)' if l['sentido'] == 'B para A' else ''}" if l['situacao'].startswith('trocou') else l['parte_B_por_ano'][-150:]
        print('  %-20s %-20s A=%s B=%s %s' % (l['jornal'], l['situacao'], l['trechos_A'], l['trechos_B'], t))
