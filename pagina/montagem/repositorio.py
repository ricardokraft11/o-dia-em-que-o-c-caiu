#!/usr/bin/env python3
"""repositorio.py [pasta]: o que entra no repositório de código. Sem pasta, só confere a lista e diz o tamanho; com pasta (que ainda não exista), copia para lá, pronta para o primeiro commit. Nada é enviado.
A lista explicada está em REPOSITORIO.md, na raiz. As TROCAS fazem-se só na cópia: tiram caminhos deste computador e palavras de bastidor. Também só na cópia, os e-mails e telefones de outras pessoas passam a […] (contatos.py). Os originais não mudam."""
import glob, os, re, shutil, subprocess, sys, contatos
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REGUA = '''acontecimentos achados_api amostra_regua api_aviso api_mecanica api_pares aplica_oje assunto aviso_pouco base_regua candidatos celulas coleta_datas comentarios compara_api compara_vereditos confere_busca confere_datas confere_ligacoes
consolida conteudo_casas contratar_despedir controlo datas_base datas_decide datas_desmente datas_ensaio datas_le datas_novas dedup_forte divididos duas_formas enderecos enderecos_corrigidos exporta_pagina extrai_regua filtros motivos numeros_achados
oje oje_mede oje_sensibilidade pagina_texto pares_regua provas quem_escreve rede_regua resumo_trocas robustez segunda_leitura sensibilidade_regra tabelas tempo_api texto titulos_casas trocas vereditos vereditos_lista volume'''.split()
PAGINA = '''base casas.mjs confere_contatos confere_numeros contatos dias enderecos_corrigidos.csv ensaio.mjs ensaio2.mjs ensaio3.mjs ensaio4.mjs fontes latim leiame medidas modelo.html montar monte motores.mjs motores.sh nav.mjs numeros partilha partilha.mjs provas prova_publicar.mjs publicar repositorio secoes textos bateria9.sh'''.split()
PALAVRAS = 'confere_motor.mjs confere_porcentagens.mjs confere_sites ensaio final gira letras mestres montar.mjs navegador partilha tela'.split()
py = lambda d, L: [f'{d}/{x}' if '.' in x else f'{d}/{x}.py' for x in L]
ENTRA = [
 ('Apresentação', ['README.md', 'LICENSE', 'VALIDACAO.md', 'DADOS-DO-SITE.md']),
 ('Coleta no Arquivo.pt', ['coleta/*.py', 'coleta/fila_extra.txt']),
 ('Medição da primeira página', ['analise/*.py', 'analise/final.sh', 'analise/modelos/VALIDACAO.md', 'analise/numeros/*.txt']),
 ('Tabelas da primeira página', ['dados/tabelas/*.csv', 'site-dados/*.json']),
 ('As duas leituras automáticas', ['dados/segunda_leitura/*.md', 'dados/segunda_leitura/*.py', 'dados/segunda_leitura/segunda_leitura.csv', 'dados/segunda_leitura/discordancias.csv', 'dados/segunda_leitura/gabarito/*.json', 'dados/segunda_leitura/respostas/*.tsv']),
 ('Medição da segunda página', [*py('fase2/regua', REGUA), 'fase2/regua/leia_modelo.md', 'fase2/regua/dados/*.csv', 'fase2/regua/dados/bruto/comentarios.csv', 'fase2/regua/dados/prontos-economico/*']),
 ('Primeira página', ['pagina/index.html', 'pagina/*.css', 'pagina/*.js', 'pagina/*.svg', 'pagina/*.webp', 'pagina/*.png', 'pagina/fontes/*.woff2', 'pagina/fontes/*-OFL.txt', 'pagina/fontes/orig/*', 'pagina/dados/*.js*', 'pagina/dados/casas/*', 'pagina/dados/exemplos/*', 'pagina/dados/palavras/*', *py('pagina/montagem', PAGINA)]),
 ('Segunda página', ['fase2/palavras/*.html', 'fase2/palavras/*.css', 'fase2/palavras/*.js', 'fase2/palavras/*.svg', 'fase2/palavras/*.png', 'fase2/palavras/fontes/*', 'fase2/palavras/tabelas/*', 'fase2/palavras/dados/*.json', 'fase2/palavras/dados/LEIA.md', 'fase2/palavras/dados/t/*.json', *py('fase2/palavras/montagem', PALAVRAS)]),
 ('Folhas da aula', ['fase2/aula/*.html', 'fase2/aula/*.css', 'fase2/aula/*.pdf', 'fase2/aula/imagens/*', 'fase2/aula/RECORTES.md']),
]
FORA = re.compile(r'antes-economico|__pycache__|\.sqlite|\.pickle|\.log$|ESTADO|PENDENCIAS|PEDIDO|ORDEM|ACHADOS-REGUA|conteudo_suspeitas|confere_publico|/provas/|/copias/|NOTAS\.md$')
CASA = os.path.expanduser('~'); PROJ = f'{CASA}/Projetos/o-dia-em-que-o-c-caiu'
TROCAS = []
MAU = re.compile(r'/home/(?!-/)[a-z]|' + re.escape(os.path.basename(CASA)) + r'|[\w.]+@(?:gmail|hotmail|outlook)|sk-or-|ghp_\w|/tmp/claude', re.I); BASTIDOR = re.compile(r'\b(?:pela|da|a) direção(?! d)|sub-?agente|\bo Ricardo\b'); TEXTO = ('.py', '.mjs', '.js', '.sh', '.md', '.txt', '.csv', '.json', '.html', '.css', '.svg', '.tsv')
OUTRO_NOME = {'fase2/regua/METODO-PUBLICO.md': 'fase2/regua/METODO.md'}      # na cópia, o método para o público toma o lugar do de trabalho
def lista():
    vistos, out = set(), []
    for nome, moldes in ENTRA:
        L = []
        for m in moldes:
            achou = [f for f in sorted(glob.glob(m, root_dir=R)) if os.path.isfile(f'{R}/{f}') and not FORA.search(f)]
            if not achou: sys.exit(f'nada para {m}')
            L += [f for f in achou if f not in vistos]; vistos |= set(achou)
        out.append((nome, L))
    for f in OUTRO_NOME:
        if os.path.isfile(f'{R}/{f}'): next(L for n, L in out if n == 'Medição da segunda página').append(f)
        else: print(f'AVISO: falta {f}; a cópia segue sem {OUTRO_NOME[f]}')
    return out
def main():
    L = lista(); T = [f for _, g in L for f in g]; usadas, faltas, corpo, trocados = set(), [], {}, {}
    for f in T:
        b = open(f'{R}/{f}', 'rb').read()
        if f.endswith(TEXTO):
            s = b.decode('utf8')
            for i, (q, de, para) in enumerate(TROCAS):
                if f != 'pagina/montagem/repositorio.py' and re.search(q, f) and de in s: s = s.replace(de, para); usadas.add(i)
            if f == 'pagina/montagem/repositorio.py': s = s.replace(s[s.index('TROCAS = ['):s.index('\n]\n', s.index('TROCAS = [')) + 3], 'TROCAS = []\n')      # na cópia já estão feitas
            else: faltas += [f'{f}: {s[max(0, m.start() - 30):m.end() + 30]!r}' for m in [*MAU.finditer(s), *(BASTIDOR.finditer(s) if f in OUTRO_NOME or f.endswith(('.py', '.mjs', '.js', '.sh')) and '/dados/' not in f else ())]][:3]
            if not f.endswith('-OFL.txt'):      # as licenças das letras ficam como o autor as escreveu
                m = contatos.limpa(s, f.endswith(('.json', '.js'))) if f != 'pagina/montagem/confere_contatos.py' else s; faltas += [f'{f}: contacto de outra pessoa, {x!r}' for x in contatos.acha(m) if f != 'pagina/montagem/confere_contatos.py'][:3]      # os exemplos desse são inventados
                if m != s: trocados[f] = m.count(contatos.SINAL) - s.count(contatos.SINAL); s = m
            b = s.encode()
        corpo[f] = b
        if len(b) > 45e6: faltas.append(f'{f}: {len(b) / 1e6:.0f} MB')
    faltas += [f'troca que não se usou: {TROCAS[i][1][:70]!r}' for i in range(len(TROCAS)) if i not in usadas]
    for nome, g in L: print(f'{len(g):5} arquivos {sum(len(corpo[f]) for f in g) / 1e6:6.1f} MB  {nome}')
    print(f'{len(T):5} arquivos {sum(map(len, corpo.values())) / 1e6:6.1f} MB  no total; o maior é {max(corpo, key=lambda f: len(corpo[f]))}')
    print(f'{sum(trocados.values())} contactos de outras pessoas trocados por {contatos.SINAL} em {len(trocados)} arquivos')
    if faltas: sys.exit('A RESOLVER\n' + '\n'.join(faltas))
    print('nenhum caminho pessoal, chave, e-mail nem banco de dados')
    if len(sys.argv) > 1:
        d = os.path.abspath(sys.argv[1])
        if os.path.exists(d): sys.exit(f'{d} já existe: escolha outra pasta')
        for o, b in corpo.items():
            f = OUTRO_NOME.get(o, o); os.makedirs(os.path.dirname(f'{d}/{f}') or d, exist_ok=True); open(f'{d}/{f}', 'wb').write(b); shutil.copymode(f'{R}/{o}', f'{d}/{f}')
        open(f'{d}/.gitignore', 'w').write('__pycache__/\n*.log\n*.sqlite*\ndados/bruto/\npublicar/\npublicar.novo/\nprovas/\nlocal.json\nfase2/regua/je/\n')
        for f in T:
            if f.endswith('.py'): compile(corpo[f], f, 'exec')
            if f.endswith('.mjs'): subprocess.run(['node', '--check', f'{d}/{f}'], check=True)
        print('copiado para', d)
if __name__ == '__main__': main()
