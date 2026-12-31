// O que nasceu na etapa 3. Uso: node ensaio3.mjs nunca|rearma|barra|jogo|quadrados (um de cada vez; um navegador só)
import { abre, URL_ } from './nav.mjs';
const que = process.argv[2], b = await abre(), erros = []; let falhas = 0;
const diz = (ok, t) => { if (!ok) falhas++; console.log(ok ? 'certo ' : 'FALHA ', t); };
const nova = async (w, h, o = {}) => { const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: w < 700, isMobile: w < 700, ...o }), p = await c.newPage(); p.on('pageerror', e => { erros.push(e.message); }); return p; };
const espera = ms => new Promise(r => setTimeout(r, ms));
const texto = p => p.evaluate(() => [...document.querySelectorAll('main>section')].filter(s => !['abertura', 'dia'].includes(s.id)).map(s => s.innerText).join('\n'));
if (que === 'nunca') {
  const p = await nova(390, 844); await p.goto(URL_); await p.evaluate(() => document.fonts.ready); const hoje = await texto(p);
  await p.evaluate(() => document.querySelector('#jornais a[href="#publico"]').click()); await espera(1500);
  diz(await p.evaluate(() => document.documentElement.classList.contains('nunca') && !document.documentElement.classList.contains('caiu')), 'Público: a página fica como em 2008');
  // atravessa a página inteira, com paragens, como um leitor
  const H = await p.evaluate(() => document.documentElement.scrollHeight); for (let y = 0; y < H; y += 1500) { await p.evaluate(y => scrollTo(0, y), y); await espera(60); }
  diz(await p.evaluate(() => !document.documentElement.classList.contains('caiu')), 'chegou ao fim sem virar');
  const velha = await texto(p), D = await p.evaluate(() => window.DADOS.volta), tira = await p.evaluate(() => { const o = []; for (const s of document.querySelectorAll('main>section:nth-of-type(n+3)')) { const w = document.createTreeWalker(s, 4); for (let n; (n = w.nextNode());) if (!n.parentElement.closest('i,em,mark,blockquote,.nela,.toques,.teimosas,tr[data-c] th,script')) o.push(n.data.replace(/“[^”]*”/g, ' ')); } return o.join(' '); });
  const sobrou = [...new Set(tira.match(/[A-Za-zÀ-ÿ]+/g).filter(w => D[w.toLowerCase()]))]; diz(!sobrou.length, 'nenhuma palavra ficou na grafia nova: ' + sobrou);
  const conta = {}; for (const [n, a] of Object.entries(D)) conta[a] = (tira.toLowerCase().match(new RegExp('(?<![a-zà-ÿ])' + a + '(?![a-zà-ÿ])', 'g')) || []).length; diz(Object.values(conta).filter(x => x).length >= 18, 'palavras com a consoante de volta: ' + Object.entries(conta).map(x => x.join(' ')).join(', '));
  const meses = tira.match(/\d de (janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)/g); diz(!meses, 'meses com maiúscula nas datas: ' + meses);
  console.log('fecho:', await p.evaluate(() => document.querySelector('.fecho-nunca')?.innerText)); console.log('linha:', await p.evaluate(() => document.querySelector('#dia .parada').innerText));
  // o que a página escreve depois também vem na grafia de 2008
  await p.evaluate(() => { document.querySelectorAll('.todos .q i')[3].click(); }); await espera(300); console.log('ficha:', await p.evaluate(() => document.querySelector('.leitor .ficha').textContent));
  await p.evaluate(() => { document.querySelector('.mesa .botao').click(); }); await espera(200); console.log('jogo:', await p.evaluate(() => document.querySelector('.veredito').innerText.replace(/\n/g, ' | ')));
  await p.evaluate(() => document.querySelector('#jornais a[href="#jn"]').click()); await espera(1500);
  diz(await p.evaluate(() => !document.documentElement.classList.contains('nunca') && !document.querySelector('.fecho-nunca')), 'outro jornal desfaz');
  const limpa = t => t.replace(/\s+/g, ' '), agora = await texto(p); const A = limpa(hoje).split(' '), B = limpa(agora).split(' '); const dif = A.filter(x => !B.includes(x)); diz(dif.length < 12 && !dif.some(w => /c[tç]|p[tç]|cc/.test(w)), 'as seções voltaram à grafia de hoje: ' + dif.join(' '));
}
if (que === 'rearma') for (const quieto of ['no-preference', 'reduce']) {
  const p = await nova(390, 844, { reducedMotion: quieto }); await p.goto(URL_); await p.evaluate(() => document.fonts.ready); const est = () => p.evaluate(() => ({ caiu: document.documentElement.classList.contains('caiu'), prosa: /^Cada redacção adoptou/.test(document.querySelector('.prosa .v').textContent) ? 'velha' : /^Cada redação adotou/.test(document.querySelector('.prosa .v').textContent) ? 'nova' : '?', c: getComputedStyle(document.querySelector('.accao b')).display, h2: document.querySelector('#dia h2').textContent, y: Math.round(document.querySelector('#dia').getBoundingClientRect().top), agora: document.querySelector('#dia .agora')?.textContent }));
  const linha = () => p.evaluate(() => { const l = document.querySelector('#dia [data-vira]'); scrollTo(0, scrollY + l.getBoundingClientRect().top - innerHeight * .5); });
  await linha(); await espera(2600); let e = await est(); diz(e.caiu && e.prosa === 'nova' && e.c === 'none', `${quieto}: DN virou ` + JSON.stringify(e));
  await p.evaluate(() => { scrollTo(0, document.querySelector('.vizinhos').getBoundingClientRect().top + scrollY - 300); }); await espera(200);
  await p.evaluate(() => document.querySelector('.vizinhos a[href^="#"]').click()); await espera(1600); e = await est(); diz(!e.caiu && e.prosa === 'velha' && e.c !== 'none' && Math.abs(e.y) < 60, `${quieto}: outro jornal, de volta a 2008 ` + JSON.stringify(e));
  await linha(); await espera(2600); e = await est(); diz(e.caiu && e.prosa === 'nova' && /Foi agora/.test(e.agora), `${quieto}: caiu outra vez ` + JSON.stringify(e));
  const y0 = await p.evaluate(() => scrollY); await p.evaluate(() => document.querySelector('.escada tr[data-c=sabado] th a').click()); await espera(1600); e = await est(); diz(!e.caiu && e.h2 === 'Sábado', 'pela lista: ' + JSON.stringify(e)); await p.goBack(); await espera(900); const y1 = await p.evaluate(() => scrollY); diz(Math.abs(y1 - y0) < 40, `voltar devolve ao ponto (${y0} → ${y1}) ` + JSON.stringify(await est())); await p.context().close();
}
if (que === 'barra') for (const [w, h] of [[390, 844], [1440, 900]]) {
  const p = await nova(w, h); await p.goto(URL_); await p.evaluate(() => document.fonts.ready); await p.evaluate(() => scrollTo(0, 99999)); await espera(600);
  for (const [bar, sec, lin, tit] of [['.mira', '#escada', '#escada tr[data-c]', '#escada h2,#escada .chave,#escada caption,.abre-casas,#promessas .epoca,#promessas h2'], ...(w < 1000 ? [['.leitor', '#disse-nao', '.todos .q', '#disse-nao h2,#disse-nao h3,#palavra .epoca,#palavra h2']] : [])]) {
    const r = await p.evaluate(async ([bar, sec, lin, tit]) => { const s = document.querySelector(sec), y0 = s.offsetTop - innerHeight, y1 = s.offsetTop + s.offsetHeight + 200, B = document.querySelector(bar); let vis = 0, mau = [], n = 0, fora = 0; for (let y = y0; y < y1; y += 37) { scrollTo(0, y); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); const v = getComputedStyle(B).visibility === 'visible'; n++; const b = B.getBoundingClientRect(), cx = q => [...document.querySelectorAll(q)].map(x => x.getBoundingClientRect()).filter(r => r.height); if (v) { vis++; if (cx(tit).some(r => r.bottom > b.top && r.top < innerHeight)) mau.push(y); if (!cx(lin).some(r => r.bottom > 0 && r.top < innerHeight)) fora++; } } return { n, vis, mau, fora }; }, [bar, sec, lin, tit]);
    diz(r.vis > 0 && !r.mau.length && !r.fora, `${w} ${bar}: vista em ${r.vis} de ${r.n} pontos; por cima de título em ${r.mau.length}; sem linha à vista em ${r.fora}`);
  }
  console.log(w, await p.evaluate(() => document.querySelector('.mira').innerText)); await p.context().close();
}
if (que === 'quadrados') {
  const p = await nova(1440, 900); await p.goto(URL_); const r = await p.evaluate(() => { const Q = [...document.querySelectorAll('.todos .q i')]; return { n: Q.length, vistos: Q.filter(i => i.offsetWidth).length, moldura: document.querySelectorAll('.moldura .cheio i').length + '+' + document.querySelectorAll('.moldura .oco i').length, outros: document.querySelectorAll('.semacordo .q i').length, grupos: [...document.querySelectorAll('.todos>.grupo')].map(g => g.querySelector('b').textContent + '/' + g.querySelectorAll('.q i').length) }; });
  diz(r.n === 664 && r.vistos === 664 && r.moldura === '5+40' && r.outros === 92 && r.grupos.every(g => { const [a, b] = g.split('/'); return a === b; }), JSON.stringify(r));
  for (const k of [0, 5, 45, 137, 600, 663]) { await p.evaluate(k => document.querySelectorAll('.todos .q i')[k].click(), k); await espera(150); console.log(k + 1, await p.evaluate(() => document.querySelector('.leram').innerText + ' ' + document.querySelector('.passos span').innerText)); }
}
if (que === 'jogo') for (const [w, h] of [[390, 844], [360, 640]]) {
  const p = await nova(w, h); let sem = 0, pior = 0; await p.goto(URL_); await p.evaluate(() => document.fonts.ready); await p.evaluate(() => document.querySelector('#jogo').scrollIntoView()); await p.waitForFunction(() => document.querySelector('.mesa blockquote p').textContent); await espera(300);
  for (let jogo = 0; jogo < 4; jogo++) {      // quatro jogos: passam por todos os 30 trechos
    await p.evaluate(() => document.querySelector('.mesa').scrollIntoView()); const y0 = await p.evaluate(() => scrollY), Y = new Set();
    const mede = () => p.evaluate(() => { const c = q => document.querySelector(q).getBoundingClientRect(), m = c('.mesa'), t = c('.botao'), v = c('.veredito'), z = c('.zona'), n = document.querySelector('.placar+.nota').getBoundingClientRect(); return { alt: Math.round(n.bottom - m.top), bot: Math.round(t.top + scrollY), dentro: m.top >= -1 && n.bottom <= innerHeight + 1, cabe: v.bottom <= z.bottom + 1, y: scrollY }; });
    for (let i = 0; i < 8; i++) {
      let r = await mede(); Y.add(r.bot); if (!r.dentro) sem++; await p.tap('.mesa .botao'); await espera(40); r = await mede(); Y.add(r.bot); pior = Math.max(pior, r.alt); if (!r.dentro || !r.cabe || r.y !== y0) { sem++; console.log(JSON.stringify(r), y0); }
      if (i < 7) await p.tap('.mesa .botao'); await espera(30);
    }
    diz(Y.size === 1, `${w}×${h}, jogo ${jogo + 1}: o botão esteve em ${[...Y]}`); await p.tap('.mesa .botao'); await espera(80); await p.tap('.final .botao'); await espera(80);
  }
  diz(!sem, `${w}×${h}: tudo dentro da janela, sem rolar; altura maior ${pior}`); await p.context().close();
}
diz(!erros.length, 'sem erros de programa ' + erros.slice(0, 3)); console.log(falhas ? `${falhas} FALHAS` : 'tudo certo'); await b.close();
