/* palavras.js: a página. Lê dados/indice.json, desenha o par do endereço (#holanda) e troca-o no mesmo sítio. O que fica mais abaixo (reguas.js, suas.js e os seus dados) vem quando a pessoa chega perto. */
'use strict';
(async () => {
  const $ = s => document.querySelector(s), raiz = document.documentElement, quadro = $('.quadro'), tela = quadro.firstElementChild, frase = $('#frase'), nota = $('#nota'), pares = $('#pares'), tabelas = $('#tabelas'), leitura = $('#leitura'), legenda = $('#legenda'), rato = matchMedia('(hover:hover) and (pointer:fine)');
  const quieto = matchMedia('(prefers-reduced-motion:reduce)');
  let I; try { const r = await fetch('dados/indice.json'); if (!r.ok) throw r.status; I = await r.json(); } catch { raiz.classList.remove('js'); return; }      // sem os dados ficam as tabelas
  const P = new Map(I.map(p => [p.id, p])), fim = Le.fimDe(I), titulo = document.title, estreito = () => innerWidth < 760;

  /* 1. a figura: a altura vem do quadro (estilo.css), que é o ecrã menos a frase e um pouco do que vem depois */
  const fig = Figura(tela, { rotulo: estreito() ? 64 : 98, alturaTexto: estreito() ? 20 : 26, toca: true }); let atual = null, larg = 0, alt = 0, lendo = null;      // lendo: a palavra de que há um trecho aberto
  const diz = m => { m ||= lendo; leitura.innerHTML = m ? Le.leitura(atual, m.linha, m.lado, !estreito()) : Le.instrucao(rato.matches); };
  /* um par com poucos anos não enche o quadro: a primeira tela encolhe até à figura, para a legenda ficar ao pé dela. Numa troca, só depois de tudo parar */
  const ecra = $('.ecra'), abaixo = [legenda, $('.portas'), $('.abaixo')];
  const desenha = (como, atraso) => {
    ecra.style.height = ecra.style.minHeight = ''; larg = quadro.clientWidth; alt = quadro.clientHeight; const cheia = alt, encolhe = () => { const h = fig.altura; if (cheia - h < 24) return; ecra.style.minHeight = 0; ecra.style.height = ecra.offsetHeight - cheia + h + 'px'; alt = quadro.clientHeight; if (como === 'troca' && !quieto.matches) abaixo.forEach(e => e.animate([{ opacity: 0 }, { opacity: 1 }], 280)); };
    fig.mostra(Le.linhas(atual, fim), { larg, alt, teto: Math.max(64, larg * .11), como, atraso, fim: como === 'troca' ? encolhe : null }); if (como !== 'troca') encolhe();
  };
  const endereco = () => decodeURIComponent(location.hash.slice(1)), PRIMEIRO = I[0].id;
  const veste = p => {
    frase.innerHTML = Le.frase(p); legenda.innerHTML = Le.legenda(p, fim); nota.innerHTML = Le.nota(p); tabelas.innerHTML = `<table>${Le.tabela(p)}</table>`; document.title = p.id === PRIMEIRO ? titulo : `${p.A} ou ${p.B}. ${titulo}`;
    pares.querySelectorAll('a').forEach(a => a.getAttribute('href') === '#' + p.id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
  };
  /* primeiro a figura volta à vista, depois troca. O lugar é o topo da página: a frase nova pode ter mais linhas do que a antiga. Espera que a rolagem chegue, ou que a pessoa a pare */
  const chega = () => new Promise(ok => { if (scrollY < 2) return ok(); if (quieto.matches) { scrollTo(0, 0); return ok(); } const t0 = performance.now(); let y = -1, parado = 0; scrollTo({ top: 0, behavior: 'smooth' }); const v = () => { parado = scrollY === y ? parado + 1 : 0; y = scrollY; if (y < 2 || parado > 12 || performance.now() - t0 > 1500) ok(); else setTimeout(v, 30); }; v(); });
  /* de longe (o seu jornal fica muitas telas abaixo) não se rola a página toda: salta, e o par novo entra numa figura limpa */
  let vez = 0; const troca = async (id, rola) => {
    if (id === atual.id) { if (rola) chega(); return; } const v = ++vez, longe = rola && scrollY > 3 * innerHeight; if (longe) scrollTo({ top: 0, behavior: 'instant' }); else if (rola) await chega(); if (v !== vez) return;
    lendo = null; atual = P.get(id); veste(atual); diz(); reguasDoPar(true); if (!quieto.matches) frase.animate([{ opacity: 0 }, { opacity: 1 }], 280); desenha(longe ? 'entrada' : 'troca');
  };

  if (P.has(endereco()) && performance.getEntriesByType('navigation')[0]?.type === 'navigate') scrollTo(0, 0);      // o endereço do par não é um lugar na página
  pares.innerHTML = Le.lista(I); $('.portas').innerHTML = Le.portas(I); $('#medidas').innerHTML = I.map(p => `<p>${Le.frase(p)}</p>`).join('');      // as frases todas, invisíveis, guardam a altura da maior: a figura não muda de sítio
  atual = P.get(endereco()) || I[0]; veste(atual); diz(); raiz.classList.add('pronto'); desenha('entrada', 120);
  document.fonts.load('400 14px Archivo', '2006').then(() => fig.refaz());
  pares.addEventListener('click', e => { const a = e.target.closest('a'); if (!a || !P.has(a.getAttribute('href').slice(1)) || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); const id = a.getAttribute('href').slice(1); if (id !== atual.id) history.pushState(null, '', '#' + id); troca(id, true); });
  addEventListener('popstate', () => requestAnimationFrame(() => requestAnimationFrame(rota)));      // depois de o navegador repor a rolagem
  new ResizeObserver(() => requestAnimationFrame(() => { if (quadro.clientWidth !== larg || quadro.clientHeight !== alt) desenha(''); })).observe(quadro);
  matchMedia('(forced-colors:active)').addEventListener('change', () => fig.refaz());

  /* a leitura exata: o cursor por cima, ou um toque, numa linha. O lugar é sempre o mesmo, por cima da figura */
  const aponta = (alvo, f, mostra) => {
    const le = e => { const r = alvo.getBoundingClientRect(), m = f.em(e.clientX - r.left, e.clientY - r.top, e.pointerType === 'mouse' ? 4 : 34); f.le(m && m.linha.id); mostra(m); }, sai = () => { f.le(null); mostra(null); };
    alvo.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && rato.matches) le(e); }); alvo.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') sai(); }); alvo.addEventListener('click', le);
    document.addEventListener('click', e => { if (!alvo.contains(e.target) && !e.target.closest('#prova')) sai(); });
  };
  const perto = e => e.detail && rato.matches ? 4 : 34, lugar = (fig, id, tela) => () => { const s = fig.sitio(id); if (!s) return null; const y = tela.getBoundingClientRect().top; return { top: y + s[0], bottom: y + s[1] }; };
  tela.addEventListener('click', e => { const r = tela.getBoundingClientRect(), m = fig.em(e.clientX - r.left, e.clientY - r.top, perto(e)); if (m) provaDoAno(m); });
  aponta(tela, fig, diz);

  /* 2. contratar e despedir: os dados vêm quando a tela se aproxima */
  const V = $('#verbos'); let verbos = null; const monta = () => verbos ||= (async () => {
    const le = u => fetch(u).then(r => r.ok ? r.json() : Promise.reject(r.status)); let j; try { j = await le('dados/verbos.json'); } catch { verbos = null; return; }
    const [c, d] = j.verbos, telas = [...V.querySelectorAll('.barra')], figs = telas.map(t => Figura(t.firstElementChild)); let W = 0;
    V.querySelector('h2').innerHTML = Le.fraseVerbos(j.verbos); V.querySelector('.nota').innerHTML = Le.notaVerbos(j.verbos, j.avisos); V.querySelector('table').innerHTML = Le.tabelaVerbos(j.verbos); V.querySelector('.casos').innerHTML = Le.casos(j.divididos); V.querySelector('.pe').innerHTML = Le.peVerbos(rato.matches);
    const linha = v => [{ id: v.id, ordem: 0, rotulo: '', a: 1 - v.parte, b: v.parte, A: v.A.toLocaleUpperCase('pt'), B: v.B.toLocaleUpperCase('pt') }], mostra = como => { W = telas[0].clientWidth; figs.forEach((f, i) => f.mostra(linha(j.verbos[i]), { larg: W, alt: telas[i].clientHeight, como, atraso: i * 420 })); };
    const L = [...V.querySelectorAll('.lido')], abertos = []; L.forEach((e, i) => { e.innerHTML = Le.leituraVerbo(j.verbos[i]); });
    figs.forEach((f, i) => {
      const t = telas[i].firstElementChild, v = j.verbos[i], fala = m => { L[i].innerHTML = Le.leituraVerbo(v, (m || abertos[i])?.lado); }; aponta(t, f, fala);
      t.addEventListener('click', async e => {      // as notícias desse lado, da primeira à última; o nome é o de todos os jornais que escreveram assim
        const r = t.getBoundingClientRect(), m = f.em(e.clientX - r.left, e.clientY - r.top, 34); if (!m) return; let D; try { [, D] = await Promise.all([traz('reguas.js'), dados('verbo_' + v.id)]); } catch { return; }
        const lista = D.filter(x => x[3 + m.lado].length).map(x => ({ nome: x[3 + m.lado].join(', '), dia: x[0], lado: m.lado, t: x[5][x[5].length > 1 ? m.lado : 0] })), bom = Math.max(0, lista.findIndex(x => !/\ufffd/.test(x.t.join(''))));
        const segue = k => { abertos[i] = k === null ? null : m; f.abre(k === null ? null : v.id, m.lado); fala(null); }; Provas.abre(lista, bom, telas[i], segue, lugar(f, v.id, t));
      });
    });
    let visto = false; new IntersectionObserver((E, o) => { if (E.some(e => e.isIntersecting)) { o.disconnect(); visto = true; mostra('entrada'); } }, { threshold: .6 }).observe(telas[0]);
    new ResizeObserver(() => requestAnimationFrame(() => { if (visto && telas[0].clientWidth !== W) mostra(''); })).observe(telas[0]);
  })();
  new IntersectionObserver((E, o) => { if (E.some(e => e.isIntersecting)) { o.disconnect(); monta(); } }, { rootMargin: '900px' }).observe(V);

  /* 3. o que vem ao chegar perto */
  const pecas = new Map(), uma = (k, f) => { let p = pecas.get(k); if (!p) pecas.set(k, p = f().catch(e => { pecas.delete(k); throw e; })); return p; };
  const traz = f => uma(f, () => new Promise((ok, mal) => { const s = document.createElement('script'); s.src = f; s.onload = ok; s.onerror = mal; document.head.append(s); })), dados = id => uma('d' + id, () => fetch(`dados/${id}.json`).then(r => r.ok ? r.json() : Promise.reject(r.status)));
  const aoPe = (el, f) => new IntersectionObserver((E, o) => { if (E.some(e => e.isIntersecting)) { o.disconnect(); f(); } }, { rootMargin: '700px' }).observe(el);
  const provaDoAno = async m => { const p = atual, id = m.linha.id, segue = k => { if (p !== atual) return; lendo = k === null ? null : m; fig.abre(k === null ? null : id, m.lado); diz(); }; try { await traz('reguas.js'); const d = await dados(p.id); if (p === atual) Provas.ano(p.id, d.jornais, m.linha, m.lado, $('.ecra'), segue, lugar(fig, id, tela)); } catch { /* sem rede, fica a leitura por cima da figura */ } };

  /* as réguas do par: uma linha por jornal */
  const R = $('#reguas'); let reguas = null, pertoR = false;
  const reguasDoPar = async depois => {
    if (typeof Provas !== 'undefined' && Provas.aberta) Provas.fecha(); if (!pertoR) return; const p = atual; let d; if (depois && !quieto.matches) { await new Promise(r => setTimeout(r, 1200)); if (p !== atual) return; }      // primeiro acaba a troca lá em cima, depois redesenham-se as réguas
    try { await traz('reguas.js'); d = await dados(p.id); } catch { R.querySelector('.resumo').textContent = 'Os trechos não chegaram. Recarregue a página.'; return; } if (p !== atual) return;
    R.querySelector('h2').innerHTML = Le.tituloReguas(p); R.querySelector('.resumo').innerHTML = Le.quantosTrocaram(d.jornais, rato.matches); R.querySelector('.chave').innerHTML = Le.chave(p); R.querySelector('.datas').innerHTML = Le.notaDatas(d.jornais);
    reguas ||= Reguas(R.querySelector('table'), R); reguas.mostra(Le.gruposPar(d.jornais.map(j => ({ ...j, jornal: j.nome, rotulo: j.nome, par: p.id, A: p.A, B: p.B })), p), { cabeca: 'Jornal', de: p.desde || Le.INICIO, ate: fim });
  };
  aoPe(R, () => { pertoR = true; reguasDoPar(); });

  /* o seu jornal: a mesma tela, uma linha por par */
  const J = $('#jornal'), nomes = J.querySelector('.nomes'), nomeDe = c => nomes.querySelector(`a[href="#jornal-${c}"]`)?.textContent; let dele = null, casa = '';
  const abreJornal = async (c, rola) => {
    const nome = nomeDe(c); if (!nome) return; casa = c; nomes.querySelectorAll('a').forEach(a => a.getAttribute('href') === '#jornal-' + c ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    const h = J.querySelector('h3'), r = J.querySelector('.dele .resumo'), ve = () => { if (rola) h.scrollIntoView({ behavior: quieto.matches ? 'auto' : 'smooth' }); }; h.textContent = nome; r.textContent = `Trazendo os ${I.length} pares`; J.querySelector('.dele').hidden = false; ve();
    let D; try { await traz('reguas.js'); D = await Promise.all(I.map(p => dados(p.id))); } catch { r.textContent = 'Os trechos não chegaram. Tente outra vez.'; return; } if (casa !== c) return;
    const L = I.map((p, i) => { const j = D[i].jornais.find(j => j.casa === c), t = `${p.A} ou ${p.B}`; return { nome: `<a href="#${p.id}">${Le.marca(t)}</a>`, rotulo: t, jornal: nome, par: p.id, casa: c, A: p.A, B: p.B, a: 0, b: 0, t: [], ...(j && j.t.length ? { a: j.a, b: j.b, t: j.t, veredito: j.veredito } : {}) }; });
    r.textContent = Le.resumoJornal(L) + ' ' + Le.toque(rato.matches); dele ||= Reguas(J.querySelector('table'), J); dele.mostra(Le.gruposJornal(L), { cabeca: 'Palavras', de: Le.INICIO, ate: fim });
  };
  const simples = e => { const a = e.target.closest('a'); return !a || e.metaKey || e.ctrlKey || e.shiftKey || e.button ? null : a; };
  /* os atalhos para baixo: o que falta pelo caminho chega primeiro, para o lugar não fugir */
  $('.portas').addEventListener('click', async e => { const a = simples(e); if (!a) return; e.preventDefault(); const h = a.getAttribute('href'); history.pushState(null, '', h); if (h !== '#pares') pertoR = true, await Promise.race([Promise.all([monta(), reguasDoPar()]), new Promise(r => setTimeout(r, 2500))]); $(h).scrollIntoView({ behavior: quieto.matches ? 'auto' : 'smooth' }); });
  nomes.addEventListener('click', e => { const a = simples(e); if (!a) return; e.preventDefault(); const c = a.getAttribute('href').slice(8); if (c !== casa) history.pushState(null, '', '#jornal-' + c); abreJornal(c, true); });
  J.querySelector('table').addEventListener('click', e => { const a = simples(e); if (!a) return; e.preventDefault(); const id = a.getAttribute('href').slice(1); history.pushState(null, '', '#' + id); troca(id, true); });

  /* as suas palavras */
  const S = $('#suas'); aoPe(S, async () => { try { await Promise.all([traz('letras-mais.js'), traz('suas.js')]); } catch { return; } Suas(S, { primeira: $('#medida .primeira').href, fim }); });

  $('#medida .conta').innerHTML = Le.metodo(I);
  const rota = () => { const h = endereco(); if (P.has(h)) troca(h, true); else if (h.startsWith('jornal-')) { if (h.slice(7) !== casa) abreJornal(h.slice(7), true); } else if (!h) troca(PRIMEIRO, true); };
  if (endereco().startsWith('jornal-')) abreJornal(endereco().slice(7), true);
})();
