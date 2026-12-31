/* A página nasce na grafia anterior ao Acordo e muda quando o leitor atravessa a meia-noite do jornal escolhido.
   Outro jornal, outra meia-noite: a página volta a 2008 e as letras caem de novo. Onde a meia-noite não chegou, ela fica com as consoantes até ao fim.
   Nada aqui é preciso para ler: sem JavaScript, a primeira metade fica como em 2008 e a segunda como hoje. */
(() => {
'use strict';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const { pal, caixa, volta: VOLTA, rot } = window.DADOS, raiz = document.documentElement, dia = $('#dia'), lista = $('#jornais');
const quieto = matchMedia('(prefers-reduced-motion: reduce)'), MES = 'jan fev mar abr mai jun jul ago set out nov dez'.split(' ');
const MESL = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(' ');
let casa = 'dn', mudou = false, bloqueio = false, originais = new Map();

/* ---------- a queda ---------- */
const PALAVRA = /[A-Za-zÀ-ÿ]+/g;
function sensiveis(raizes) {              // palavras da voz da página que vão mudar, com a posição da letra
  const o = [];
  for (const r of raizes) {
    const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement.closest('i,mark,blockquote') ? 2 : 1 });
    for (let n; (n = w.nextNode());) for (const m of n.data.matchAll(PALAVRA)) {
      const p = pal[m[0].toLowerCase()];
      if (p) o.push({ n, i: m.index, t: m[0], k: p[1] }); else if (caixa[m[0]]) o.push({ n, i: m.index, t: m[0], troca: caixa[m[0]] });
    }
  }
  return o;
}
let semente = 7; const acaso = () => (semente = (semente * 16807) % 2147483647) / 2147483647;
const suave = x => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);

function muda(anima) {                    // troca a grafia; se `anima`, devolve as letras e os vãos que a queda usa
  const letras = [], vaos = [], H = innerHeight, blocos = mudou ? [] : $$('.v'), alvo = sensiveis(blocos), r = document.createRange();
  if (!mudou) for (const b of blocos) if (!originais.has(b)) originais.set(b, b.innerHTML);
  if (anima) for (const a of alvo) if (a.k !== undefined) {
    r.setStart(a.n, a.i + a.k); r.setEnd(a.n, a.i + a.k + 1); const c = r.getBoundingClientRect(); a.w = c.width;
    if (c.width && c.bottom > 0 && c.top < H) letras.push({ c, l: a.t[a.k], e: getComputedStyle(a.n.parentElement) });
  }
  if (anima) for (const b of blocos) if (b.offsetHeight) b.style.minHeight = b.getBoundingClientRect().height + 'px';
  const por = new Map(); for (const a of alvo) por.has(a.n) ? por.get(a.n).push(a) : por.set(a.n, [a]);
  for (const [n, as] of por) {
    const t = n.data, f = document.createDocumentFragment(); let j = 0, acum = '';
    for (const a of as) {
      acum += t.slice(j, a.i); j = a.i + a.t.length;
      if (a.troca) { acum += a.troca; continue; }
      acum += a.t.slice(0, a.k);
      if (anima && a.w) { f.append(acum); const s = document.createElement('span'); s.className = 'folga'; s.style.paddingLeft = a.w + 'px'; f.append(s); vaos.push([s, a.w]); acum = ''; }
      acum += a.t.slice(a.k + 1);
    }
    f.append(acum + t.slice(j)); n.replaceWith(f);
  }
  let b = $('.mudo', dia);
  if (b && b.textContent) {
    const c = b.getBoundingClientRect(), { fontFamily, fontSize, fontWeight, fontStretch, fontStyle } = getComputedStyle(b), vazio = b.cloneNode();
    if (anima && c.bottom > 0 && c.top < H) { letras.push({ c, l: b.textContent, e: { fontFamily, fontSize, fontWeight, fontStretch, fontStyle }, grande: true }); vazio.dataset.w = c.width; }
    b.replaceWith(vazio); b = vazio;      // caixa nova: o Safari guarda a linha de base da que tinha letra
  }
  mudou = true; raiz.classList.add('caiu');
  return { letras, vaos, b: b && b.dataset.w ? b : null };
}
function cair() {
  const primeira = !mudou;
  if (quieto.matches) { const q = muda(true); arruma(q); if (primeira) { aviso(); deitadas(q.letras); } return; }
  const { letras, vaos, b } = muda(true), caixaQ = document.createElement('div'), H = innerHeight; semente = 7;
  caixaQ.className = 'queda'; caixaQ.setAttribute('aria-hidden', 'true');
  const L = letras.map(({ c, l, e, grande }) => {
    const s = document.createElement('span'); s.textContent = l;
    s.style.cssText = `left:${c.left}px;top:${c.top}px;width:${c.width}px;font-family:${e.fontFamily};font-size:${e.fontSize};font-weight:${grande ? e.fontWeight : 600};font-stretch:${e.fontStretch};font-style:${e.fontStyle};line-height:${c.height}px`;
    caixaQ.append(s);
    return { s, y: c.top, h: c.height, d: grande ? 60 : acaso() * 130, vx: (acaso() - .5) * (grande ? 50 : 90), vr: (acaso() - .5) * (grande ? 70 : 520), ar: grande ? -9 : (acaso() - .5) * 26, g: grande };
  });
  document.body.append(caixaQ);
  const resto = b ? .056 * parseFloat(getComputedStyle(b).fontSize) : 0;   // o vão que fica, com o traço dentro
  if (b) { b.style.width = b.dataset.w + 'px'; b.style.setProperty('--traco', 0); }
  const t0 = performance.now(), SOLTA = 260, G = 1650;
  let avisar = primeira;                  // "Foi agora" só depois de as palavras fecharem
  const passo = agora => {
    const t = agora - t0; let vivas = 0;
    for (const x of L) {
      const u = t - x.d; let y = 0, a = 0, dx = 0;
      if (u > 0) { const q = suave(u / SOLTA); a = x.ar * q; y = x.h * .05 * q; }
      if (u > SOLTA) { const s = (u - SOLTA) / 1000; y += G * s * s / 2; dx = x.vx * s; a += x.vr * s; }
      x.s.style.transform = `translate(${dx.toFixed(2)}px,${y.toFixed(2)}px) rotate(${a.toFixed(2)}deg)`;
      if (x.y + y < H + x.h) vivas++;
    }
    const f = 1 - suave((t - 200) / 340); if (avisar && f <= 0) { avisar = false; aviso(); }
    for (const [s, w] of vaos) s.style.paddingLeft = (w * f).toFixed(2) + 'px';
    if (b) { b.style.width = (resto + (b.dataset.w - resto) * f).toFixed(2) + 'px'; b.style.setProperty('--traco', (1 - f).toFixed(3)); }
    if (vivas || f > 0) requestAnimationFrame(passo); else { caixaQ.remove(); arruma({ vaos, b }); }
  };
  passo(t0); requestAnimationFrame(passo);
}
function arruma({ vaos, b }) {
  const pais = new Set(vaos.map(([s]) => s.parentNode)); for (const [s] of vaos) s.remove(); for (const p of pais) p && p.normalize();
  if (b) { b.style.width = ''; b.style.removeProperty('--traco'); delete b.dataset.w; }
}
const linhaAtual = () => $('[data-vira]', dia);      // nos jornais que não mudaram não há linha: a página nunca vira
function aviso() {
  const a = $('.agora', linhaAtual()), b = document.createElement('button'); b.type = 'button'; b.textContent = rot.denovo; b.onclick = deNovo;
  a.textContent = rot.agora + ' '; a.append(b);
}
function deitadas(L) {                    // quem pede menos movimento vê as letras já no chão
  const c = $('.chao', dia); if (!c) return; raiz.classList.add('parado'); c.textContent = '';
  semente = 11; const R = c.parentElement.getBoundingClientRect(), borda = parseFloat(getComputedStyle(dia).paddingLeft);
  for (const { l, c: q, grande } of L) {  // cada uma debaixo do lugar de onde saiu, deitada sobre a linha da meia-noite
    const s = document.createElement('span'); s.dataset.l = l; if (grande) s.className = 'gr'; c.append(s);
    s.style.left = Math.max(borda, Math.min(R.width - borda - 50, q.left - R.left + (grande ? 60 : (acaso() - .5) * 50))) + 'px'; s.style.transform = `rotate(${Math.round(grande ? -78 : (acaso() - .5) * 230)}deg)`;
  }
}
function volta() {                        // a página como era na véspera
  for (const [b, h] of originais) if (b.isConnected) { b.innerHTML = h; b.style.minHeight = ''; }
  originais = new Map(); mudou = false; raiz.classList.remove('caiu', 'parado'); poeLetra(); $$('.agora').forEach(a => a.textContent = '');
}
function deNovo() {
  bloqueio = true; volta(); const l = linhaAtual(), y = scrollY + l.getBoundingClientRect().top - innerHeight * .62;
  scrollTo({ top: Math.max(0, y), behavior: quieto.matches ? 'auto' : 'smooth' });
  setTimeout(() => { cair(); bloqueio = false; }, quieto.matches ? 0 : 1100);
}
function poeLetra() { const b = $('.mudo', dia); if (b) b.textContent = b.dataset.l; }
function espia() {
  const l = linhaAtual(); if (bloqueio || mudou || !l) return;
  const y = l.getBoundingClientRect().top; if (y > innerHeight * .64) return;
  if (y < -innerHeight * .4) { muda(false); return; }     // passou longe: já mudou, sem espetáculo
  cair();
}
function assenta() {                      // enquanto a página corre sozinha até ao jornal escolhido, nada cai
  bloqueio = true; let r = 0; const fim = () => { clearTimeout(r); removeEventListener('scroll', adia); for (const e of ['wheel', 'touchmove']) removeEventListener(e, fim); bloqueio = false; rolou(); }, adia = () => { clearTimeout(r); r = setTimeout(fim, 180); };
  addEventListener('scroll', adia, { passive: true }); for (const e of ['wheel', 'touchmove']) addEventListener(e, fim, { passive: true }); r = setTimeout(fim, quieto.matches ? 80 : 500);
}
let pedido = 0; const rolou = () => { if (!pedido) pedido = requestAnimationFrame(() => { pedido = 0; espia(); }); };

/* ---------- onde a meia-noite não chegou ----------
   As seções 3 a 10 vêm na grafia de hoje. Se o jornal escolhido não mudou, o texto da página troca aqui, nó a nó, para a grafia de 2008: as consoantes voltam às palavras que a montagem
   aprovou (VOLTA) e os meses à maiúscula. Citações, nomes e palavras em itálico ou entre aspas ficam como estão. Troca-se o texto de verdade, para quem ouve a página ouvir a palavra inteira. */
const resto = $$('main>section').filter(s => s.id !== 'abertura' && s !== dia), FICA = 'i,em,mark,blockquote,.nela,.toques,.teimosas,tr[data-c] th,.casas tbody th,[lang="pt-PT"]', guardado = new Map(), M_ = MESL.join('|'), Mc = MES.join('|');
const maiu = m => m[0].toUpperCase() + m.slice(1), datas = [[new RegExp(`(\\d de )(${M_})(?![a-zà-ÿ])`, 'g'), (_, a, m) => a + maiu(m)], [new RegExp(`(^|[^A-Za-zÀ-ÿ])(${M_})(?= (?:[ea] (?:${M_}) )?de \\d{4})`, 'g'), (_, a, m) => a + maiu(m)], [new RegExp(`(^|[\\s–])(${Mc})(?=–(?:${Mc}) \\d{4}| \\d{4})`, 'g'), (_, a, m) => a + maiu(m)]];
const antiga = t => t.split(/(“[^”]*”)/).map((p, i) => { if (i % 2) return p; p = p.replace(PALAVRA, w => { const a = VOLTA[w.toLowerCase()]; return a ? w[0] === w[0].toLowerCase() ? a : maiu(a) : w; }); for (const [r, f] of datas) p = p.replace(r, f); return p; }).join('');
function recua(r) {
  const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT), L = r.nodeType === 3 ? [r] : []; for (let n; (n = w.nextNode());) L.push(n);
  for (const n of L) { if (guardado.get(n)?.[1] === n.data || !n.parentElement || n.parentElement.closest(FICA)) continue; const a = antiga(n.data); if (a !== n.data) { guardado.set(n, [n.data, a]); n.data = a; } }
  if (r.nodeType === 1) for (const e of [r, ...$$('[aria-label]', r)]) { const v = e.getAttribute('aria-label'); if (!v || e.closest('tr[data-c]')) continue; const a = antiga(v); if (a !== v) { guardado.set(e, [v, a]); e.setAttribute('aria-label', a); } }
}
const novidade = new MutationObserver(L => { for (const m of L) for (const n of m.addedNodes) if (n.isConnected) recua(n); });      // o que a página escreve depois: a ficha de um trecho, a resposta do jogo
function fecho(sim) {                     // a última linha da página, só nesse caso
  $('.fecho-nunca')?.remove(); if (!sim) return; const p = document.createElement('p'), a = document.createElement('a'); p.className = 'fecho-nunca corpo'; const q = $(`#jornais a[href="#${casa}"]`).firstChild.textContent.trim();
  p.innerHTML = rot.nunca.replace('{casa}', `o <i>${q}</i>`) + ' '; a.href = '#jornais'; a.textContent = rot.outro; p.append(a); $('#monte .legenda').after(p);
}
function nunca(sim) {
  if (sim === raiz.classList.contains('nunca') && !sim) return; raiz.classList.toggle('nunca', sim); novidade.disconnect(); fecho(sim);
  if (sim) { resto.forEach(recua); resto.forEach(s => novidade.observe(s, { childList: true, subtree: true })); return; }
  for (const [n, [t, a]] of guardado) if (n.nodeType === 3) { if (n.data === a) n.data = t; } else if (n.getAttribute('aria-label') === a) n.setAttribute('aria-label', t);
  guardado.clear();
}

/* ---------- escolher um jornal ---------- */
const carrega = {}, chegou = {};
function traz(tipo, id) {                 // funciona também aberto como arquivo, sem servidor
  const k = tipo + id; return carrega[k] ||= new Promise((ok, erro) => { chegou[k] = ok; const s = document.createElement('script'); s.src = `dados/${tipo}${id}.js`; s.onerror = () => { delete carrega[k]; erro(); }; document.head.append(s); });
}
window.PUBLICO = (_, x) => chegou['publico'](x); window.PALAVRAS = (id, x) => chegou['palavras/' + id](x); window.JOGO = (_, x) => chegou['jogo'](x); window.PAGINA = { traz, rot, quieto, barra, janela };
window.CASA = (id, h) => chegou['casas/' + id](h); window.EXEMPLOS = (id, x) => chegou['exemplos/' + id](x); window.MESES = (_, x) => chegou['meses'](x);
function janela(a) { a.target = '_blank'; a.rel = 'noopener'; const l = a.getAttribute('aria-label'); if (l) a.setAttribute('aria-label', l + rot.nova.replace(/<[^>]+>/g, '')); else a.insertAdjacentHTML('beforeend', rot.nova); return a; }      // as ligações para o arquivo abrem ao lado
const existe = id => !!$(`#jornais a[href="#${CSS.escape(id)}"]`);
function marca() { $$('a', lista).forEach(a => a.getAttribute('href') === '#' + casa ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')); $$('tr[data-c]').forEach(t => t.classList.toggle('esta', t.dataset.c === casa)); }
async function troca(id, { rola = true, historia = true } = {}) {
  if (!existe(id)) return;
  if (historia) history.replaceState({ y: scrollY }, '');      // para o botão de voltar devolver o leitor ao ponto em que estava
  if (id !== casa) {
    const h = await traz('casas/', id), antes = series(dia); casa = id; assenta(); if (mudou) volta();
    dia.innerHTML = h; poeLetra(); nunca(!linhaAtual()); degrau(dia, antes); marca();
  }
  if (historia) history.pushState(null, '', '#' + id);
  if (rola) { dia.scrollIntoView({ behavior: quieto.matches ? 'auto' : 'smooth' }); $('h2', dia).focus({ preventScroll: true }); }
  rolou();
}
document.addEventListener('click', ev => {
  const a = ev.target.closest('a[href^="#"]'); if (!a || ev.defaultPrevented) return; const id = a.getAttribute('href').slice(1);
  if (existe(id)) { ev.preventDefault(); troca(id); }
});
addEventListener('popstate', async e => { const id = location.hash.slice(1) || 'dn', y = e.state?.y; if (!existe(id)) return; await troca(id, { historia: false, rola: y === undefined }); if (y !== undefined) scrollTo(0, y); });

/* ---------- o degrau ---------- */
const series = r => { const f = $('.degrau', r); return f && { z: +f.dataset.z, a: f.dataset.a.split(',').map(Number), n: f.dataset.n.split(',').map(Number) }; };
function caminhos(P) {
  let c = '', p = '', d = false;
  P.forEach((x, i) => { if (x == null) { if (d) p += 'V100z'; d = false; return; } c += `M${i} 0h1v100h-1z`; if (!d) p += `M${i} 100`; d = true; p += `V${(100 - 100 * x).toFixed(1)}h1`; });
  return [c, d ? p + 'V100z' : p];
}
function degrau(r, antes) {
  const f = $('.degrau', r); if (!f) return; const s = series(r), tela = $('.tela', f), ler = $('.leitura', f), de = f.dataset.de, N = s.a.length;
  if (antes && !quieto.matches) {         // as barras de um jornal viram as do outro
    const P = s.a.map((a, i) => a + s.n[i] ? a / (a + s.n[i]) : null), q = i => { const j = i - s.z + antes.z, a = antes.a[j], n = antes.n[j]; return a + n ? a / (a + n) : i < s.z ? 1 : 0; }, ci = $('.ci', f), pr = $('.pr', f), fim = [ci.getAttribute('d'), pr.getAttribute('d')], t0 = performance.now();
    const passo = t => { const k = suave((t - t0) / 520); if (k >= 1) { ci.setAttribute('d', fim[0]); pr.setAttribute('d', fim[1]); return; }
      const [c, p] = caminhos(P.map((x, i) => x == null ? null : q(i) * (1 - k) + x * k)); ci.setAttribute('d', c); pr.setAttribute('d', p); requestAnimationFrame(passo); };
    requestAnimationFrame(passo);
  }
  const cur = document.createElement('i'); cur.className = 'cursor'; cur.hidden = true; tela.append(cur); let i = s.z;
  const mostra = k => {
    i = Math.max(0, Math.min(N - 1, k)); const d = new Date(Date.UTC(+de.slice(0, 4), +de.slice(4, 6) - 1, +de.slice(6) + i)), a = s.a[i], n = s.n[i], t = a + n;
    cur.hidden = false; cur.style.left = 100 * (i + .5) / N + '%';
    ler.textContent = `${d.getUTCDate()} de ${MESL[d.getUTCMonth()]} de ${d.getUTCFullYear()}: ` + (t ? `${t} trecho${t > 1 ? 's' : ''}, ${n} sem a consoante, ${a} com ela.` : 'sem trechos guardados.');
  };
  const onde = e => { const b = tela.getBoundingClientRect(); return Math.floor((e.clientX - b.left) / b.width * N); };
  tela.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' || e.buttons) mostra(onde(e)); }); tela.addEventListener('pointerdown', e => mostra(onde(e)));
  tela.addEventListener('keydown', e => { const p = { ArrowLeft: -1, ArrowRight: 1, PageUp: -7, PageDown: 7 }[e.key]; if (p) { e.preventDefault(); mostra(i + p); } });
}

/* ---------- a barra presa ao fundo da janela ----------
   Só existe enquanto houver linha da lista à vista por cima dela. Sai da frente quando um título passa por baixo e quando começa a seção seguinte. */
function barra(el, linhas, titulos, topo) {
  const sec = el.closest('section'), depois = $('.epoca', sec.nextElementSibling); let q = 0;
  const mede = () => {
    q = 0; const H = innerHeight, h = el.offsetHeight, cx = L => L.map(x => x.getBoundingClientRect()).filter(r => r.height), fim = depois.getBoundingClientRect().top, tapa = cx(titulos()).filter(r => r.bottom > H - h && r.top < H);
    const ha = cx(linhas()).some(r => r.bottom > topo + 6 && r.top < H - h - 6); el.classList.toggle('posta', ha && !tapa.length && fim >= H); return { H, h, tapa, ha, fim };
  }, ve = () => { if (!q) q = requestAnimationFrame(mede); };
  addEventListener('scroll', ve, { passive: true }); addEventListener('resize', ve); new ResizeObserver(() => requestAnimationFrame(ve)).observe(document.body); mede();
  return () => {                          // depois de uma escolha, a resposta e a linha escolhida têm de se ver: a página acerta-se o que for preciso
    if (getComputedStyle(el).position !== 'fixed') return; sec.style.paddingBottom = Math.max(parseFloat(sec.style.paddingBottom) || 0, el.offsetHeight - 90) + 'px';
    const { H, h, tapa, ha, fim } = mede(), d = fim < H ? fim - H - 4 : tapa.length ? Math.max(...tapa.map(r => r.bottom)) - H + h + 10 : 0; if (ha && d) scrollBy({ top: d, behavior: quieto.matches ? 'auto' : 'smooth' });
  };
}

/* ---------- a escada ---------- */
const escada = $('#escada'), mira = $('.mira'), quadro = document.createElement('i'); let vez = 0;
const nomeDe = tr => ($('th a', tr) || $('th', tr).firstChild).textContent, porMes = matchMedia('(min-width: 1000px)');
async function le(td, x) {                // x: mês contado de janeiro de 2008
  const tr = td.parentElement, id = tr.dataset.c, tri = getComputedStyle($('svg.tri', td)).display !== 'none', p = tri ? 3 : 1, k = Math.max(0, Math.min(156 / p - 1, Math.floor(x / p))), eu = ++vez;
  td.dataset.x = k * p; quadro.style.left = `calc(${100 * k * p / 156}% - 2px)`; quadro.style.width = `calc(${100 * p / 156}% + 4px)`; td.append(quadro);
  $$('.g[tabindex="0"]', escada).forEach(t => t.tabIndex = -1); td.tabIndex = 0;      // uma parada só do teclado para a tabela inteira
  const ms = Array.from({ length: p }, (_, j) => 200801 + Math.floor((k * p + j) / 12) * 100 + (k * p + j) % 12), M = await traz('meses', '');
  if (eu !== vez) return;
  const L = (M[id] || []).filter(m => ms.includes(m[0])), s = j => L.reduce((a, m) => a + m[j], 0), y = Math.floor(ms[0] / 100), nm = m => MESL[m % 100 - 1];
  const quando = p === 1 ? `${nm(ms[0])} de ${y}` : `${nm(ms[0])} a ${nm(ms[2])} de ${y}`, pl = (n, u, v) => n === 1 ? `1 ${u}` : `${n.toLocaleString('pt-BR')} ${v}`;
  if (!L.length) { mira.innerHTML = `<p><b>${nomeDe(tr)}</b>, ${quando}: nenhum trecho contado.</p>`; mostraMira(); return; }
  const ps = [[s(3), 'só sem a consoante'], [s(2), 'só com ela'], [s(4), 'com as duas grafias']].filter(q => q[0]).map(q => `${q[0].toLocaleString('pt-BR')} ${q[1]}`).join(', ');
  const sobra = s(1) - s(2) - s(3) - s(4), outras = !ps ? ', sem nenhuma palavra que mude' : !sobra ? '' : sobra === 1 ? '; na outra, nenhuma palavra que mude' : `; nas outras ${sobra.toLocaleString('pt-BR')}, nenhuma palavra que mude`;
  mira.innerHTML = `<p><b>${nomeDe(tr)}</b>, ${quando}: ${pl(s(1), 'página lida', 'páginas lidas')}${ps && '; ' + ps}${outras}.</p><p class="ex"></p>`; mostraMira();
  const E = await traz('exemplos/', id); if (eu !== vez) return;
  const ex = ms.flatMap(m => E[m] || []).sort((a, b) => a[0] < b[0] ? -1 : 1), dois = [ex.find(x => x[2] === 'a'), ex.find(x => x[2] === 'n')].filter(Boolean); for (const q of ex) if (dois.length < 2 && !dois.includes(q)) dois.push(q);
  for (const [ts, u, g] of dois) { const a = document.createElement('a'); a.className = g; a.href = `https://arquivo.pt/wayback/${ts}/${u}`; a.textContent = `${+ts.slice(6, 8)} ${MES[+ts.slice(4, 6) - 1]} ${ts.slice(0, 4)}, ${g === 'a' ? 'com a consoante' : 'sem ela'}`; $('.ex', mira).append(janela(a), ' '); }
  if (existe(id) && id !== casa) { const a = document.createElement('a'); a.href = '#' + id; a.textContent = rot.abrir; $('.ex', mira).append(a); }
  mostraMira();
}
escada.addEventListener('click', e => {
  const tr = e.target.closest('tr[data-c]'), td = e.target.closest('.g'); if (!tr || e.target.closest('a')) return;
  if (td) { const b = td.getBoundingClientRect(); le(td, (e.clientX - b.left) / b.width * 156); }
  else le($('.g', tr), +tr.dataset.m);      // fora das barras, a linha leva ao mês da mudança; o nome sublinhado, à ficha do jornal
});
escada.addEventListener('keydown', e => {
  const td = e.target.closest('.g'); if (!td) return; const aqui = +(td.dataset.x ?? td.parentElement.dataset.m), v = { ArrowUp: -1, ArrowDown: 1, Home: -99, End: 99 }[e.key], p = { ArrowLeft: -1, ArrowRight: 1, Enter: 0, PageUp: -12, PageDown: 12 }[e.key];
  if (v) { const T = $$('.g', escada), o = T[Math.max(0, Math.min(T.length - 1, T.indexOf(td) + v))]; e.preventDefault(); if (o !== td) { o.focus(); le(o, aqui); } return; }
  if (p === undefined) return; e.preventDefault(); const t = getComputedStyle($('svg.tri', td)).display !== 'none' ? 3 : 1; le(td, aqui + (Math.abs(p) === 12 ? p : p * t));
});

const convida = () => { if (!vez) mira.firstElementChild.textContent = rot.escada[porMes.matches ? 0 : 1]; }; convida(); porMes.addEventListener('change', convida); mira.classList.add('presa');
{ // no celular, as casas que não são jornais ficam recolhidas; sem este programa, abertas
  const c = $('#outras-casas'), b = document.createElement('button'), poe = a => { c.classList.toggle('recolhida', !a); b.setAttribute('aria-expanded', a); b.innerHTML = a ? `<b>${rot.casas.fecha}</b>` : `<b>${rot.casas.abre}</b><span>${rot.casas.porque}</span>`; };
  b.type = 'button'; b.className = 'abre-casas'; b.setAttribute('aria-controls', c.id); b.onclick = () => { const y = b.getBoundingClientRect().top; poe(b.getAttribute('aria-expanded') !== 'true'); scrollBy(0, b.getBoundingClientRect().top - y); }; poe(false); c.before(b);
}
const acerta = barra(mira, () => $$('tr[data-c]', escada), () => $$('h2,.chave,caption,.abre-casas', escada), 24);

function mostraMira() {                   // cada resposta traz o botão de fechar; a próxima escolha volta a abrir
  const b = document.createElement('button'); b.type = 'button'; b.className = 'liso fecha'; b.textContent = rot.fecha; b.onclick = () => { vez++; mira.classList.add('fechada'); quadro.remove(); $('.g[tabindex="0"]', escada)?.focus({ preventScroll: true }); };
  $('.fecha', mira)?.remove(); mira.append(b); mira.classList.remove('fechada'); acerta();
}
{ // o c da abertura já está solto: a quem lhe toca, balança e fica. Só cai à meia-noite
  const p = $('.accao'), c = $('b', p), g = (a, y = .05) => ({ transform: `translate(.012em,${y}em) rotate(${a}deg)` });
  p.addEventListener('pointerdown', () => { if (!quieto.matches && !mudou && c.animate) c.animate([g(-8), g(-15, .07), g(-1), g(-13, .06), g(-4), g(-10), g(-8)], { duration: 900, easing: 'ease-in-out' }); });
}

/* ---------- começo ---------- */
$$('tr[id]', escada).forEach(t => t.removeAttribute('id'));
poeLetra(); marca(); degrau(dia);
addEventListener('scroll', rolou, { passive: true }); addEventListener('resize', () => { originais.forEach((_, b) => b.style.minHeight = ''); rolou(); });
const pedidoH = location.hash.slice(1);
if (existe(pedidoH)) { history.scrollRestoration = 'manual'; troca(pedidoH, { historia: false }).then(() => { dia.scrollIntoView(); }); }
else document.fonts.ready.then(espia);
})();
