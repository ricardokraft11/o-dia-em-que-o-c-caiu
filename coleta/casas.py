"""Casas medidas e os endereços que a página inicial de cada uma teve ao longo do tempo."""
CASAS = {
 # jornais
 'publico':   ('Público','jornal',['publico.pt','publico.clix.pt','jornal.publico.pt','ultimahora.publico.pt','ultimahora.publico.clix.pt']),
 'p3':        ('P3 (Público)','suplemento',['p3.publico.pt']),
 'dn':        ('Diário de Notícias','jornal',['dn.pt','dn.sapo.pt']),
 'jn':        ('Jornal de Notícias','jornal',['jn.pt','jn.sapo.pt']),
 'expresso':  ('Expresso','jornal',['expresso.pt','aeiou.expresso.pt','expresso.sapo.pt','online.expresso.pt','expresso.clix.pt']),
 'cm':        ('Correio da Manhã','jornal',['cmjornal.pt','cmjornal.xl.pt','correiomanha.pt','correiodamanha.pt','correiomanha.xl.pt','cm-jornal.pt']),
 'sol':       ('Sol','jornal',['sol.pt','sol.sapo.pt','sol.iol.pt']),
 'i':         ('i','jornal',['ionline.pt','ionline.sapo.pt','inevitavel.pt']),
 'observador':('Observador','jornal',['observador.pt']),
 # desporto
 'record':    ('Record','desporto',['record.pt','record.xl.pt']),
 'abola':     ('A Bola','desporto',['abola.pt']),
 'ojogo':     ('O Jogo','desporto',['ojogo.pt','ojogo.sapo.pt']),
 # economia
 'negocios':  ('Jornal de Negócios','economia',['jornaldenegocios.pt','negocios.pt','jornaldenegocios.xl.pt','canaldenegocios.pt']),
 'economico': ('Diário Económico','economia',['economico.pt','economico.sapo.pt','diarioeconomico.com','diarioeconomico.sapo.pt','de.iol.pt','semanarioeconomico.com']),
 'jeconomico':('Jornal Económico','economia',['jornaleconomico.sapo.pt','jornaleconomico.pt','oje.pt','leitor.jornaleconomico.pt']),
 # rádio e televisão
 'rtp':       ('RTP','rádio e TV',['rtp.pt','www1.rtp.pt','ww1.rtp.pt','tv1.rtp.pt','tv.rtp.pt','ww2.rtp.pt','rtp.pt/noticias','tv1.rtp.pt/noticias']),
 'tsf':       ('TSF','rádio e TV',['tsf.pt','tsf.sapo.pt']),
 'rr':        ('Renascença','rádio e TV',['rr.pt','rr.sapo.pt']),
 'tvi':       ('TVI24 / TVI','rádio e TV',['tvi24.iol.pt','tvi.iol.pt','tviplayer.iol.pt','tvi24.pt','portugaldiario.iol.pt','cnnportugal.iol.pt']),
 'sicn':      ('SIC Notícias','rádio e TV',['sicnoticias.pt','sicnoticias.sapo.pt','sic.sapo.pt','sic.aeiou.pt','sicnoticias.clix.pt']),
 # revistas e portais
 'visao':     ('Visão','revista',['visao.pt','visao.sapo.pt','aeiou.visao.pt','visaoonline.clix.pt','visaoonline.pt','visao.clix.pt']),
 'sabado':    ('Sábado','revista',['sabado.pt','sabado.xl.pt']),
 'sapo':      ('SAPO Notícias','portal',['noticias.sapo.pt','sapo.pt','24.sapo.pt']),
 'aeiou':     ('IOL','portal',['iol.pt','diario.iol.pt']),
 'nm':        ('Notícias ao Minuto','portal',['noticiasaominuto.com']),
 'dinheirovivo':('Dinheiro Vivo','economia',['dinheirovivo.pt']),
 'lusa':      ('Lusa','agência',['lusa.pt']),
 # Estado
 'governo':   ('Portal do Governo','Estado',['portugal.gov.pt']),
 'parlamento':('Assembleia da República','Estado',['parlamento.pt']),
 'dre':       ('Diário da República','Estado',['dre.pt','diariodarepublica.pt']),
 'presidencia':('Presidência da República','Estado',['presidencia.pt']),
 'financas':  ('Portal das Finanças','Estado',['portaldasfinancas.gov.pt','e-financas.gov.pt','dgci.min-financas.pt']),
 'minedu':    ('Ministério da Educação','Estado',['dge.mec.pt','dgidc.min-edu.pt','min-edu.pt']),
 'bportugal': ('Banco de Portugal','Estado',['bportugal.pt']),
 'cmlisboa':  ('Câmara Municipal de Lisboa','Estado',['cm-lisboa.pt','lisboa.pt']),
 'cmporto':   ('Câmara Municipal do Porto','Estado',['cm-porto.pt']),
 # universidades
 'ulisboa':   ('Universidade de Lisboa','universidade',['ulisboa.pt','ul.pt']),
 'uporto':    ('Universidade do Porto','universidade',['up.pt','sigarra.up.pt','sigarra.up.pt/up']),
 'uc':        ('Universidade de Coimbra','universidade',['uc.pt']),
 'uminho':    ('Universidade do Minho','universidade',['uminho.pt']),
 'ua':        ('Universidade de Aveiro','universidade',['ua.pt']),
 'unl':       ('Universidade Nova de Lisboa','universidade',['unl.pt']),
 # dicionários
 'portoeditora':('Porto Editora','língua',['portoeditora.pt']),
 'infopedia': ('Infopédia','língua',['infopedia.pt']),
 'priberam':  ('Priberam','língua',['priberam.pt','dicionario.priberam.org','priberam.pt/dlpo']),
 'ciberduvidas':('Ciberdúvidas','língua',['ciberduvidas.pt','ciberduvidas.sapo.pt','ciberduvidas.iscte-iul.pt','ciberduvidas.com']),
 # outros
 'jangola':   ('Jornal de Angola','África',['jornaldeangola.sapo.ao','jornaldeangola.com','jornaldeangola.ao','ja.sapo.ao']),
 'pcp':       ('PCP','partido',['pcp.pt']),
 'ps':        ('PS','partido',['ps.pt']),
 'psd':       ('PSD','partido',['psd.pt']),
 'be':        ('Bloco de Esquerda','partido',['bloco.org','esquerda.net']),
 'cds':       ('CDS-PP','partido',['cds.pt']),
}
# Endereços que, em certa altura, mostraram outro sítio (visto a 23/12/2026, lendo as páginas guardadas; ver copias/2026-12-23-jeconomico/MUDOU.md).
# (endereço, de, até, começo do título ou None, casa certa; None = a página fica no total de páginas lidas, mas as palavras dela não contam)
EXCECOES = [
 ('sabado.pt', '20191201', '20210831', ('Negócios: Cota', 'NegÃ³cios: Cota', 'Jornal de Negócios', 'Jornal de NegÃ³cios'), 'negocios'),   # o Arquivo.pt guardou a página inicial e o RSS do Jornal de Negócios neste endereço
 ('oje.pt', '20170101', '99999999', None, None),                 # o domínio foi vendido: anúncios de acompanhantes
 ('diarioeconomico.com', '20170101', '99999999', None, None),    # à venda, depois um sítio espanhol
 ('semanarioeconomico.com', '20130101', '99999999', None, None), # sítio espanhol
 ('sic.sapo.pt', '20140101', '99999999', None, None),            # programas de entretenimento da SIC; até 2013 era aqui a informação da SIC e da SIC Notícias
]
def casa_certa(casa, url, ts, titulo=''):
    """A casa a que a captura pertence de facto. None = não é de nenhuma das medidas."""
    h = url.split('://', 1)[-1].split('/', 1)[0].split(':')[0].lower(); h = h[4:] if h.startswith('www.') else h
    for e, de, ate, tit, certa in EXCECOES:
        if (h == e or h.endswith('.' + e)) and de <= ts[:8] <= ate and (tit is None or (titulo or '').startswith(tit)): return certa
    return 'economico' if h == 'semanarioeconomico.com' or h.endswith('.semanarioeconomico.com') else casa
