import sys,json,re,html; sys.path.insert(0,'../coleta')
from rede import guardado; from buscas import anuncio, alvo
V=re.compile(r'(adop?ta(r|rá|m|mos|do)?|aplica(r|rá|m|do)?|passa(m|rá|r|mos)? a|começa|já escreve|segue|utiliza(r|rá)?|nova grafia|nova ortografia)',re.I)
for c in sys.argv[1:]:
    g=guardado(anuncio(c)); 
    if not g: print(c,'—'); continue
    vis=set(); n=0
    for i in json.loads(g[1])['response_items']:
        t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',i.get('snippet') or '')))
        for m in re.finditer(r'acordo ortogr[áa]fico',t,re.I):
            w=t[max(0,m.start()-170):m.end()+230]
            if V.search(w) and re.search(r'\b(jornal|redac?ção|leitores|edição|edições|direc?ção|agência|Lusa|canal|rádio|semanário|diário|Record|Expresso|RTP|DN|JN|Público|Visão|SIC|TVI|TSF|Renascença|Sábado|Sol|Portal)\b',w):
                k=re.sub(r'\W+','',w[140:260]).lower()
                if k in vis: continue
                vis.add(k); n+=1; print(f"[{c} {i['tstamp'][:8]}] {i['originalURL'][:110]}\n   …{w}…"); break
        if n>=14: break
