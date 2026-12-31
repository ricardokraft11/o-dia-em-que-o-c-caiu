/* montar.mjs: escreve index.html, tabelas.html (todos os números, para quem não tem JavaScript ou quer a tabela) e as figuras paradas (sem JavaScript), a partir de dados/, com o mesmo código da página.
   A página lê dados/ sozinha; isto só refaz o que quem não tem JavaScript vê, e confere as frases. Correr de novo quando dados/ mudar.
   Com --publicar=<pasta>, escreve lá, e a ligação para a primeira página é a da pasta publicada (../) e não a desta pasta de trabalho. */
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'; import vm from 'node:vm'; import { pathToFileURL } from 'node:url';
const ALVO = process.argv.find(a => a.startsWith('--publicar='))?.slice(11), R = new URL('../', import.meta.url), O = ALVO ? pathToFileURL(ALVO.replace(/\/*$/, '/')) : R, le = f => readFileSync(new URL(f, R), 'utf8'), grava = (f, t) => { writeFileSync(new URL(f, O), t); console.log(f, (Buffer.byteLength(t) / 1000).toFixed(1) + ' kB'); };
const falso = { matches: false }, mundo = vm.createContext({ matchMedia: () => falso, getComputedStyle: t => t.estilo, performance, clearTimeout, setTimeout, cancelAnimationFrame() {}, requestAnimationFrame() {}, devicePixelRatio: 1, console });
vm.runInContext(['letras.js', 'figura.js', 'textos.js'].map(le).join('\n').replace(/'use strict';/g, '') + '\n;this.X={Letras,Figura,FRASES,Le,LETRAS}', mundo);
const { Letras, Figura, FRASES, Le, LETRAS } = mundo.X, I = JSON.parse(le('dados/indice.json')), P = I, fim = Le.fimDe(I);

/* os guiões da página leem-se todos? */
for (const f of ['letras.js', 'letras-mais.js', 'figura.js', 'textos.js', 'palavras.js', 'reguas.js', 'suas.js']) new vm.Script(le(f), { filename: f });
/* as frases e os dados concordam? */
for (const p of P) { if (!FRASES[p.id]) throw Error('falta a frase de ' + p.id); if (!Le.vale(p)) throw Error('a frase de ' + p.id + ' já não é verdade'); if (/NaN|undefined/.test(Le.frase(p))) throw Error('falta número em ' + p.id); for (const c of (p.caixa === 'alta' ? (p.A + p.B).toLocaleUpperCase('pt') : p.A + p.B)) if (c !== ' ' && !LETRAS.l[c]) throw Error(`falta a letra ${c} (${p.id})`); }

/* o limite de trechos por ano: só fica com o menor o par que perderia mais de um terço dos anos */
for (const p of I) { const n = k => p.anos.filter(([y, a, b]) => y >= (p.desde || Le.INICIO) && a + b >= k).length, perde = (n(10) - n(Le.LIMIAR)) / n(10); if (perde > 1 / 3 !== !!Le.EXCECAO[p.id]) throw Error(`acertar EXCECAO em textos.js: ${p.id} perde ${Math.round(100 * perde)}% dos anos`); }

/* os anos com menos páginas no estudo são mesmo os de textos.js? */
{ const [c, ...L] = le('../../dados/tabelas/paginas_por_casa_e_mes.csv').trim().split('\n').map(l => l.split(',')), T = {}, m = c.indexOf('mes'), n = c.indexOf('paginas_lidas'); for (const l of L) T[l[m].slice(0, 4)] = (T[l[m].slice(0, 4)] || 0) + +l[n]; const menos = Object.entries(T).sort((a, b) => a[1] - b[1]).slice(0, Le.POUCAS.length).map(x => +x[0]).sort(); if (menos.join() !== [...Le.POUCAS].sort().join()) throw Error('acertar POUCAS em textos.js: ' + menos);
  const M = {}; for (const l of L) M[l[m]] = (M[l[m]] || 0) + +l[n]; for (const y of Le.POUCAS) { const tem = Le.MES.map((_, i) => (M[y + String(i + 1).padStart(2, '0')] || 0) >= 10), G = []; tem.forEach((q, i) => { if (q) { if (i && tem[i - 1]) G.at(-1)[1] = i; else G.push([i, i]); } }); const diz = G.map(([a, b]) => a === b ? Le.MES[a] : `${Le.MES[a]} a ${Le.MES[b]}`).join(' e de '); if (diz !== Le.MESES[y] || tem.every(Boolean)) throw Error(`acertar MESES em textos.js: ${y} ${diz}`); } }
/* e o jornal que serve de exemplo de um arquivo que encolhe */
const PUB = (() => { const [c, ...L] = le('../../dados/tabelas/paginas_por_casa_e_mes.csv').trim().split('\n').map(l => l.split(',')), n = y => L.filter(l => l[c.indexOf('casa')] === 'publico' && l[c.indexOf('mes')].startsWith(y)).reduce((s, l) => s + +l[c.indexOf('paginas_lidas')], 0), r = [n('2015'), n('2017')]; if (r[1] > r[0] / 4) throw Error('o Público já não serve de exemplo'); return r; })();
/* quantos trechos teve a segunda coleta, que só serve às datas: a soma da tabela da régua e a folha dos dados têm de dizer o mesmo */
const COLETA = [...new Set([(([c, ...L]) => L.reduce((s, l) => s + +l[c.indexOf('trechos_novos')], 0))(le('../regua/dados/datas_todas.csv').trim().split(/\r?\n/).map(l => l.split(','))), +(le('dados/LEIA.md').match(/segunda coleta, de (\d+ \d+) trechos/) || ['', ''])[1].replace(' ', '')])]; if (COLETA.length !== 1 || !COLETA[0]) throw Error('a segunda coleta: ' + COLETA);

/* a figura parada: o mesmo desenho, para um contexto que escreve SVG */
const svg = (p, W, H, rotulo, corpo) => {
  const n = v => String(Math.round(v * 10) / 10), S = []; mundo.Path2D = class { d = ''; closePath() {} rect(x, y, w, h) { this.d += `M${n(x)} ${n(y)}h${n(w)}v${n(h)}h-${n(w)}z`; } moveTo(x, y) { this.d += `M${n(x)} ${n(y)}`; } lineTo(x, y) { this.d += `L${n(x)} ${n(y)}`; } quadraticCurveTo(a, b, x, y) { this.d += `Q${n(a)} ${n(b)} ${n(x)} ${n(y)}`; } };
  const ctx = { fillStyle: '', font: '', globalAlpha: 1, setTransform() {}, clearRect() {}, fill(t) { if (t.d) S.push([this.fillStyle, t.d]); }, fillText(t, x, y) { S.push([null, t, n(x), n(y), this.textAlign === 'right']); } };
  const cores = { '--tinta': '#000', '--ciano': '#00aeef', '--papel': '#fbfcfd', '--fio': '#c3cbd1', '--cinza': '#5d666e' }, tela = { style: {}, estilo: { fontSize: corpo + 'px', fontFamily: 'x', getPropertyValue: k => cores[k] }, getContext: () => ctx }; Figura(tela, { rotulo, alturaTexto: corpo * 1.8 }).mostra(Le.linhas(p, fim), { larg: W, alt: H, teto: 1e9 });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" font-family="Archivo,Arial,sans-serif" font-size="${corpo}">` + S.map(([c, t, x, y, fim]) => c === null ? `<text x="${x}" y="${y}"${fim ? ' text-anchor="end" font-stretch="condensed" fill="#5d666e"' : ''}>${t}</text>` : `<path fill="${c}" d="${t}"/>`).join('') + '</svg>\n';
};
grava('parada-390.svg', svg(P[0], 358, 640, 64, 12)); grava('parada-1440.svg', svg(P[0], 1360, 700, 98, 14));

const V = JSON.parse(le('dados/verbos.json')), D = P.map(p => JSON.parse(le(`dados/${p.id}.json`)));
/* contas que têm de bater: trocaram e medidos do índice com o que as réguas mostram */
P.forEach((p, i) => { const J = D[i].jornais, m = J.filter(j => j.a + j.b >= Le.LIMIAR).length, t = J.filter(j => Le.trocou(j.veredito)).length; if (m !== p.medidos || t !== p.trocaram) throw Error(`${p.id}: medidos ${m}/${p.medidos}, trocaram ${t}/${p.trocaram}`); if (J.some(j => j.a !== j.t.filter(x => !x[1]).length || j.b !== j.t.filter(x => x[1]).length)) throw Error('contagem de ' + p.id); });
/* os jornais, por ordem de nome, tirados dos próprios dados */
const CASAS = [...new Map(D.flatMap(d => d.jornais.map(j => [j.casa, j.nome])))].sort((a, b) => a[1].replace(/^(A|O) /, '').localeCompare(b[1].replace(/^(A|O) /, ''), 'pt'));
/* o que só está nas contas da régua: pares medidos e a leitura mais severa das amostras */
const csv = f => { const [c, ...L] = le('../regua/dados/' + f).trim().split('\n').map(l => l.split(',')); return L.map(l => Object.fromEntries(c.map((k, i) => [k, l[i]]))); };
const MEDIDOS = le('../regua/dados/pares_volume.csv').trim().split('\n').length - 1, LIDOS = csv('leitura2_pares.csv').filter(r => r.na_pagina === 'sim'), CERTOS = Math.min(...['eu', 'ele'].map(k => LIDOS.reduce((s, r) => s + +r[k], 0))), TODOS = LIDOS.reduce((s, r) => s + +r.lidos, 0); if (LIDOS.length !== P.length) throw Error('as leituras não são destes pares');
/* sugestões para as suas palavras: pares fora dos 23 que a régua já conferiu com a busca (regua/dados/api_comparacao_pares.csv) */
const SUGERE = [['Qatar', 'Catar', 'jn'], ['pirata informático', 'hacker', 'dn'], ['República Checa', 'Chéquia', 'observador']], nomeDe = c => CASAS.find(x => x[0] === c)[1];
/* os avisos dos verbos que textos.js diz de outra maneira ainda são os da régua? */
for (const t of Object.keys(Le.DIZ)) if (!V.avisos.includes(t)) throw Error('aviso que mudou: ' + t);
for (const t of Object.keys(Le.DIZPAR)) if (!P.some(p => p.avisos.includes(t))) throw Error('aviso que mudou: ' + t);
/* os casos divididos são mesmo exceção? */
{ const X = V.verbos.flatMap(v => JSON.parse(le(`dados/verbo_${v.id}.json`))); if (X.filter(x => x[3].length && x[4].length).length > X.length / 20) throw Error('os casos divididos já não são exceção'); }
/* uma data em dias sem nenhum traço: o método dá-a como exemplo */
const NM = D[P.findIndex(p => p.id === 'kiev')].jornais.find(j => j.nome === 'Notícias ao Minuto'), diaN = d => Math.round((Date.parse(d) - Date.UTC(2006, 0, 1)) / 864e5); if (NM.veredito.tipo !== 'datado' || NM.t.some(x => x[0] >= diaN(NM.veredito.de) && x[0] <= diaN(NM.veredito.ate))) throw Error('o exemplo da data sem traços já não serve');
/* os campos de publicação */
const PRIMEIRA = ALVO ? '../' : '../../pagina/index.html', AUTOR = 'Ricardo Macêdo', ENDERECO = 'https://ortografia.kraftlabs.dev/palavras/', CODIGO = 'https://github.com/ricardokraft11/o-dia-em-que-o-c-caiu';
const TITULO = 'As palavras que os jornais trocaram', RESUMO = 'Holanda ou Países Baixos, Estado Islâmico ou Daesh: que palavra os jornais portugueses usaram em cada ano, contada nas páginas que o Arquivo.pt guardou.';
/* as tabelas para baixar */
const aspas = v => { const t = String(v ?? '').replace(/\*/g, ''); return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; }, tabela = (cab, L) => [cab, ...L].map(l => l.map(aspas).join(',')).join('\n') + '\n';
const CSVS = [
  ['anos', tabela(['par', 'primeira', 'segunda', 'ano', 'trechos_primeira', 'trechos_segunda'], P.flatMap(p => p.anos.map(([y, a, b]) => [p.id, p.A, p.B, y, a, b]))), 'ano a ano'],
  ['jornais', tabela(['par', 'primeira', 'segunda', 'jornal', 'trechos_primeira', 'trechos_segunda', 'veredito', 'tipo', 'de', 'ate'], P.flatMap((p, i) => D[i].jornais.map(j => [p.id, p.A, p.B, j.nome, j.a, j.b, j.veredito.texto, j.veredito.tipo, ...(Le.temData(j.veredito) ? [j.veredito.de, j.veredito.ate] : ['', ''])]))), 'jornal a jornal'],
  ['contratar_despedir', tabela(['verbo', 'dia', 'numero', 'parte_colaboradores', 'jornais_trabalhadores', 'jornais_colaboradores'], V.verbos.flatMap(v => JSON.parse(le(`dados/verbo_${v.id}.json`)).map(x => [v.verbo, new Date(Date.UTC(2006, 0, 1) + x[0] * 864e5).toISOString().slice(0, 10), x[2], x[1], x[3].join('; '), x[4].join('; ')]))), 'contratar e despedir'],
];
mkdirSync(new URL('tabelas/', O), { recursive: true }); for (const [f, t] of CSVS) grava(`tabelas/${f}.csv`, t);
/* o que é cada tabela e cada coluna; as colunas são conferidas com o cabeçalho */
const PAR = { par: 'nome curto do par; o mesmo do endereço da página', primeira: 'a primeira palavra', segunda: 'a segunda' }, COL = {
  anos: ['Os trechos de cada par, ano a ano.', { ...PAR, ano: 'ano em que a página foi guardada', trechos_primeira: 'trechos com a primeira palavra', trechos_segunda: 'trechos com a segunda' }],
  jornais: ['Os trechos de cada par, jornal a jornal, e o veredito.', { ...PAR, jornal: 'nome do jornal, rádio, televisão ou site', trechos_primeira: 'trechos com a primeira palavra', trechos_segunda: 'trechos com a segunda', veredito: 'o que se pode dizer desse jornal, por extenso', tipo: 'datado = trocou, e sabem-se os dias; intervalo = trocou, entre as duas datas; trocou = trocou, sem data que se possa dizer; nao = não trocou; misto = usa as duas, ou não se pode dizer; pouco = poucos trechos', de: 'começo do intervalo da troca, quando há data', ate: 'fim do intervalo' }],
  contratar_despedir: ['As notícias com um número de pessoas contratadas ou despedidas. Uma linha por notícia; a mesma notícia em vários jornais é uma linha só.', { verbo: 'contratar ou despedir', dia: 'dia em que a primeira página foi guardada', numero: 'quantas pessoas, como está na notícia', parte_colaboradores: 'de 0 a 1, a parte dos jornais que escreveu colaboradores', jornais_trabalhadores: 'os que escreveram trabalhadores, funcionários ou empregados', jornais_colaboradores: 'os que escreveram colaboradores' }],
}, dobra = (t, r = '', n = 100) => { const L = []; let l = ''; for (const w of t.split(' ')) if ((l + ' ' + w).length > n) { L.push(l); l = r + w; } else l = l ? l + ' ' + w : w; return [...L, l].join('\n'); };
grava('tabelas/LEIA-ME.txt', [TITULO, '='.repeat(TITULO.length), '', dobra(RESUMO), '', dobra(`Os trechos vêm de páginas que o Arquivo.pt guardou entre ${Le.INICIO} e ${fim}.`), '', 'COMO LER', '', dobra('Arquivos CSV em UTF-8, com vírgula entre as colunas e ponto nos decimais. Datas em AAAA-MM-DD.'), dobra('Um trecho é a palavra com as três vizinhas de cada lado. Em cada jornal, conta uma vez só, no dia em que aparece pela primeira vez.'), dobra(`Os anos de ${Le.POUCAS.slice(0, -1).join(', ')} e ${Le.POUCAS.at(-1)} estão incompletos. ${Le.sohaDe(Le.POUCAS)}`), dobra(`Para saber quanto a conta erra, ${TODOS} trechos sorteados foram classificados um a um por modelos de linguagem, em duas leituras separadas. Na mais severa, ${CERTOS} estavam certos.`), '',
  ...CSVS.flatMap(([f, t]) => { const L = t.trim().split('\n'), [d, c] = COL[f]; if (L[0] !== Object.keys(c).join(',')) throw Error('colunas por acertar: ' + f); return [`${f}.csv`, '-'.repeat(f.length + 4), dobra(d), `${Le.mil(L.length - 1)} linhas`, '', ...Object.entries(c).map(([k, v]) => '  ' + dobra(`${k}: ${v}`, '      ', 96)), '']; }),
  'COMO CITAR', '', dobra(`${AUTOR.split(' ').at(-1)}, ${AUTOR.split(' ').slice(0, -1).join(' ')}. ${TITULO}. 2026. ${ENDERECO}. Dados: Arquivo.pt.`), '', 'LICENÇA', '', dobra('Pode usar, com crédito: as medidas e as tabelas têm a licença CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/deed.pt). Os trechos de jornal continuam a ser de quem os escreveu.'), ''].join('\n'));
const PARTILHA = 'Uma linha por ano: a palavra Holanda, em preto, dá lugar a Países Baixos, em azul, em 2020.', cabeca = (t, r, f = '') => `<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${t}</title>
<meta name="description" content="${r}">
<meta name="theme-color" content="#fbfcfd">
<link rel="canonical" href="${ENDERECO}${f}">
<link rel="icon" href="icone.svg" type="image/svg+xml">
<link rel="icon" href="icone-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="icone-180.png">
<meta name="author" content="${AUTOR}">
<meta property="og:type" content="article">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="${t}">
<meta property="og:description" content="${r}">
<meta property="og:url" content="${ENDERECO}${f}">
<meta property="og:image" content="${ENDERECO}partilha.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${PARTILHA}">
<meta name="twitter:card" content="summary_large_image">
`;
grava('index.html', cabeca(TITULO, RESUMO) + `<script>document.documentElement.className='js'</script>
<link rel="preload" href="fontes/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="dados/indice.json" as="fetch" crossorigin>
<link rel="stylesheet" href="estilo.css">
<script src="letras.js" defer></script>
<script src="figura.js" defer></script>
<script src="textos.js" defer></script>
<script src="palavras.js" defer></script>
</head>
<body>
<main>
<div class="ecra">
<h1>${TITULO}</h1>
<div class="frases"><p id="frase" aria-live="polite">${Le.frase(P[0])}</p><div id="medidas" aria-hidden="true"></div></div>
<p id="leitura" class="lido" aria-hidden="true"></p>
<div class="quadro" aria-hidden="true"><canvas></canvas></div>
<noscript><picture><source media="(min-width:760px)" srcset="parada-1440.svg" width="1360" height="700"><img src="parada-390.svg" width="358" height="640" style="width:100%;height:auto" alt="Uma linha por ano. Os números estão na tabela."></picture></noscript>
</div>
<p id="legenda">${Le.legenda(P[0], fim)}</p>
<p class="portas com-js">${Le.portas(I)}</p>
<div class="abaixo">
<div id="nota" class="nota">${Le.nota(P[0])}</div>
<nav aria-label="Os pares de palavras"><ul id="pares">${Le.lista(I).replace(/href="#/g, 'href="tabelas.html#')}</ul></nav>
</div>
<div id="tabelas"><table>${Le.tabela(P[0])}</table></div>
<section id="reguas" class="com-js">
<h2 class="mesma">${Le.tituloReguas(P[0])}</h2>
<p class="resumo">${Le.quantosTrocaram(D[0].jornais)}</p>
<p class="chave">${Le.chave(P[0])}</p>
<p class="datas">${Le.notaDatas(D[0].jornais)}</p>
<table class="reguas" role="table"></table>
<p class="outro"><a href="#pares">Ver outro par</a></p>
</section>
<section id="verbos">
<h2>${Le.fraseVerbos(V.verbos)}</h2>
<div class="verbo"><h3>Contratar</h3><p class="lido">${Le.leituraVerbo(V.verbos[0])}</p></div><div class="barra" aria-hidden="true"><canvas></canvas></div>
<div class="verbo"><h3>Despedir</h3><p class="lido">${Le.leituraVerbo(V.verbos[1])}</p></div><div class="barra" aria-hidden="true"><canvas></canvas></div>
<p class="pe">${Le.peVerbos(false).replace(/ Toque.*/, '')}</p>
<div class="so-js"><table>${Le.tabelaVerbos(V.verbos)}</table></div>
<h3 class="mesma">A mesma notícia, duas palavras</h3>
<div class="casos">${Le.casos(V.divididos)}</div>
<div class="nota">${Le.notaVerbos(V.verbos, V.avisos)}</div>
</section>
<section id="jornal" class="com-js">
<h2 class="mesma">O seu jornal</h2>
<p class="resumo">Escolha um jornal para vê-lo nos ${P.length} pares.</p>
<p class="nomes">${CASAS.map(([c, n]) => `<a href="#jornal-${c}" data-t="${n}">${n}</a>`).join(' ')}</p>
<div class="dele" hidden><h3></h3><p class="resumo" aria-live="polite"></p><p class="chave"><span class="a">a primeira palavra, para cima</span> <span class="n">a segunda, para baixo</span></p><table class="reguas" role="table"></table></div>
</section>
<section id="suas" class="com-js">
<h2 class="mesma">As suas palavras</h2>
<p class="resumo">Escreva duas palavras e escolha um jornal. O seu navegador pergunta ao Arquivo.pt quantas páginas guardadas têm cada uma. É outra medida, e o desenho avisa:</p>
<ul class="exemplo"><li><canvas aria-hidden="true"></canvas><span>Letra cheia, até aqui: trechos. O mesmo trecho conta uma vez só em cada jornal.</span></li><li><canvas aria-hidden="true"></canvas><span>Letra em contorno, daqui para baixo: páginas. A mesma página conta de novo cada vez que foi guardada, e as palavras dos menus também contam.</span></li></ul>
<form autocomplete="off">
<input name="a" class="a" aria-label="Primeira palavra" placeholder="uma" maxlength="60" spellcheck="false" autocapitalize="off" enterkeyhint="next">
<input name="b" class="n" aria-label="Segunda palavra" placeholder="outra" maxlength="60" spellcheck="false" autocapitalize="off" enterkeyhint="search">
<div class="pede"><label>no jornal <select>${CASAS.map(([c, n]) => `<option value="${c}"${c === 'publico' ? ' selected' : ''}>${n}</option>`).join('')}</select></label> <button>Perguntar ao Arquivo.pt</button></div>
</form>
<p class="sugere">Para começar: ${SUGERE.map(([a, b, c]) => `<button type="button" data-a="${a}" data-b="${b}" data-c="${c}"><i>${a}</i> ou <i>${b}</i>, ${nomeDe(c)}</button>`).join(' ')}</p>
<p class="aviso" role="status"></p>
<div class="resposta" hidden>
<p class="lido" aria-hidden="true"></p>
<div class="anos-suas" aria-hidden="true"><canvas></canvas></div>
<div class="so"><table></table></div>
<div class="excertos"></div>
<p class="nota">A busca não junta singular e plural: cada forma conta à parte. Leia os excertos antes de acreditar na figura.</p>
<div class="outros" hidden><button type="button">Ver nos outros jornais</button> <p class="quanto" aria-live="polite"></p><div class="quadro-outros" hidden aria-hidden="true"><canvas></canvas></div><div class="so"><table></table></div></div>
</div>
</section>
<section id="medida">
<h2 class="mesma">Como se mediu</h2>
<div class="metodo"><div class="conta">${Le.metodo(I)}</div>
<h3>Os pares</h3><div><p>Foram medidos ${MEDIDOS} pares. Ficaram ${P.length}.</p><p><i>Índios</i> e <i>indígenas</i> saíram porque não querem dizer o mesmo: a segunda serve a qualquer povo originário do mundo. <i>Avião não tripulado</i> e <i>drone</i> saíram porque a coisa mudou junto com a palavra.</p></div>
<h3>As datas</h3><div><p>A data da troca só aparece quando as páginas guardadas bastam para dizê-la. Quando não bastam, lê-se só que o jornal trocou.</p><p>As datas usam também ${Le.mil(COLETA[0])} trechos de uma segunda coleta, que não estão nos traços. Por isso pode haver data em dias sem nenhum traço, como a de <i>Kyiv</i> no Notícias ao Minuto.</p><p>Onde houve comparação com a contagem da busca do Arquivo.pt e as duas fontes não concordam, não há veredito.</p></div>
<h3>Quanto isto erra</h3><div><p>De cada par foram sorteados ${TODOS / P.length} trechos, classificados um a um por programa, em duas leituras automáticas separadas. Na mais severa, ${CERTOS} de ${TODOS} estavam certos.</p></div>
<h3>O que a página não diz</h3><div><p>Não diz por que mudou. Duas coisas próximas no tempo não provam que uma causou a outra. Também não diz quem começou.</p><p>As páginas guardadas são sobretudo capas e listas de notícias: mostram o que cada jornal pôs à vista, e não tudo o que publicou. O texto pode ser de uma agência. ${Le.sohaDe(Le.POUCAS)} São anos incompletos: a barra que falta num deles pode ser falta de páginas, e não de notícias.</p><p>Com um jornal acontece o mesmo. Do <i>Público</i> contaram-se ${Le.mil(PUB[0])} páginas de 2015 e ${Le.mil(PUB[1])} de 2017: menos traços podem ser só menos páginas.</p></div>
<h3>Para levar</h3><div><p><a href="tabelas.html">Todos os números, em tabelas</a>. Em CSV: ${CSVS.map(([f, , t]) => `<a href="tabelas/${f}.csv" download>${t}</a>`).join(', ').replace(/, ([^,]*)$/, ' e $1')}. O que é cada coluna: <a href="tabelas/LEIA-ME.txt">LEIA-ME</a>.</p><p>Pode usar, com crédito: o texto, as medidas e as tabelas desta página têm a licença <a href="https://creativecommons.org/licenses/by/4.0/deed.pt">CC BY 4.0</a>. Os trechos de jornal continuam a ser de quem os escreveu.</p><p>O programa é aberto, com licença MIT: <a href="${CODIGO}">${CODIGO.replace('https://', '')}</a>. Achou um erro? <a href="${CODIGO}/issues">Escreva ali</a>.</p></div>
<h3>Quem fez</h3><div><p>Projeto, texto e medição: ${AUTOR}. Publicado em <time datetime="2026-12-31">31 de dezembro de 2026</time>. Páginas: <a href="https://arquivo.pt/">Arquivo.pt</a>, o arquivo da web portuguesa. Letras: Archivo, de Omnibus-Type, e Newsreader, de Production Type, com licença SIL OFL.</p></div>
</div>
<p class="fim">As mesmas páginas guardam o dia em que cada jornal deixou de escrever <i>acção</i> e passou a escrever <i>ação</i>. As datas, casa a casa, estão em <a class="primeira" href="${PRIMEIRA}">O dia em que o c caiu</a>.</p>
</section>
</main>
<aside id="prova" aria-label="Trecho escolhido" hidden></aside>
</body>
</html>
`);
grava('tabelas.html', cabeca('Todos os números. ' + TITULO, RESUMO, 'tabelas.html') + `<link rel="stylesheet" href="estilo.css">
</head>
<body>
<main class="so-tabelas">
<h1><a href="index.html">${TITULO}</a></h1>
<h2 class="mesma">Todos os números</h2>
<nav aria-label="Os pares de palavras"><ul id="pares">${Le.lista(I)}</ul></nav>
${P.map((p, i) => `<section id="${p.id}"><h3>${Le.marca(p.A)} ou ${Le.marca(p.B)}</h3><p>${Le.frase(p)}</p><div class="nota">${Le.nota(p, false)}</div><div class="par"><table>${Le.tabela(p)}</table><table><caption>Por jornal</caption><thead><tr><th scope="col">Jornal</th><th scope="col">${Le.marca(p.A)}</th><th scope="col">${Le.marca(p.B)}</th><th scope="col">Veredito</th></tr></thead><tbody>${D[i].jornais.map(j => `<tr><th scope="row">${j.nome}</th><td>${Le.mil(j.a)}</td><td>${Le.mil(j.b)}</td><td>${Le.veredito(j.veredito)}</td></tr>`).join('')}</tbody></table></div></section>`).join('\n')}
</main>
</body>
</html>
`);
