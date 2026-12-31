"""A leitura dos trechos dos pares escolhidos. Refaz o mesmo sorteio que foi lido (semente fixa), grava os trechos com o veredito e calcula a taxa de acerto.
Certo = a palavra tem mesmo o sentido do par, está em texto de notícia e podia ter sido escrita da outra forma.
Os pares marcados com 'seg' ou 'ter' foram corrigidos depois de uma primeira leitura; a taxa é a da leitura seguinte, com trechos novos. Saída: dados/amostra_lida.csv e dados/taxa_acerto.csv"""
from base_regua import *
SEM = {'colaboradores':'seg','transexual':'seg','pedofilia':'seg','crise_clima':'seg','funcpublicos':'seg','indios2':'seg','videoarbitro':'seg','deficientes':'ter','ilegais':'ter','derbi':'ter','incendios':'ter'}
ORDEM = ['holanda','neerlandes','kiev','birmania','deficientes','orgulhogay','transexual','indios2','ilegais','semabrigo','funcpublicos','colaboradores','pedofilia','animais','crise_clima','incendios','daesh','mpox','eutanasia','penalty','derbi','videoarbitro','internet','drone','fakenews']
ERRO = {('kiev','b'):{'Kyiv» é a forma usada':'fala da própria palavra'}, ('birmania','a'):{'A crise na antiga':'fala do nome antigo'}, ('indios2','a'):{'de Brooklyn':'são antilhanos, não povos indígenas'}, ('animais','a'):{'sexual”':'metáfora'},
 ('colaboradores','a'):{'saíram da Função Pública':'trabalhadores do Estado','imigrantes em Portugal':'imigrantes, não pessoal de uma empresa'}, ('crise_clima','a'):{'da CMS Portugal':'nome de departamento'},
 ('eutanasia','b'):{'e a eutanásia Anselmo':'distingue as duas coisas'}, ('drone','a'):{'X-51A':'protótipo de avião hipersónico, não um drone'}, ('fakenews','a'):{'e maldosas':'acusação de 2016, não o fenómeno'}}
L = []; R = []
for p in ORDEM:
    tot = [0, 0]
    for l in 'ab':
        x = C.execute(f"SELECT casa,substr(ts1,1,8),trecho,forma,ts1,url FROM t WHERE par=? AND lado=? AND conta=1 AND casa IN ({IMP}) ORDER BY casa,h", (p, l)).fetchall(); random.Random(f'{p}{l}{SEM.get(p, "")}').shuffle(x); achou = set()
        for c, d, t, f, ts, u in x[:10]:
            i = t.find('«' + f + '»'); s = re.sub(r'\s+', ' ', t[max(0, i-70):i+len(f)+82]); m = ''
            for k, v in ERRO.get((p, l), {}).items():
                if k in s: m = v; achou.add(k)
            L.append(dict(par=p, forma='AB'[l == 'b'], jornal=NOME[c], dia=d, trecho=s, certo='não' if m else 'sim', motivo=m, ligacao=liga(u, ts))); tot[0] += not m; tot[1] += 1
        if set(ERRO.get((p, l), {})) - achou: print('AVISO: o sorteio mudou em', p, l, set(ERRO[p, l]) - achou)
    w = wilson(*tot); R.append(dict(par=p, A=PAR[p]['A'], B=PAR[p]['B'], lidos=tot[1], certos=tot[0], taxa='%.2f' % (tot[0] / tot[1]), wilson='%.2f a %.2f' % w, leitura={'': '1.ª', 'seg': '2.ª, depois de corrigir', 'ter': '3.ª, depois de corrigir'}[SEM.get(p, '')]))
grava_csv('amostra_lida.csv', L); a, b = sum(r['certos'] for r in R), sum(r['lidos'] for r in R)
R.append(dict(par='TODOS', A='', B='', lidos=b, certos=a, taxa='%.3f' % (a / b), wilson='%.3f a %.3f' % wilson(a, b), leitura='')); grava_csv('taxa_acerto.csv', R)
for r in R: print(r['par'], r['certos'], r['lidos'], r['wilson'])
