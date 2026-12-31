/* confere_motor.mjs: em larguras de ecrã de 320 a 1680 e nos pares da página, mede a tinta de cada linha (os contornos desenhados, não a conta). A primeira palavra começa na margem, a segunda acaba na largura exata, cada uma ocupa a sua parte dos trechos e nenhuma invade a linha vizinha.
   Uso: confere_motor.mjs. Sai com erro se um desvio passar de meio pixel, ou se a tinta sair da linha mais do que o acento precisa. */
import { readFileSync } from 'node:fs'; import vm from 'node:vm';
const R = new URL('../', import.meta.url), le = f => readFileSync(new URL(f, R), 'utf8'), estilo = { fontSize: '14px', fontFamily: 'x', getPropertyValue: k => k === '--tinta' ? 'A' : 'B' };
const m = vm.createContext({ matchMedia: () => ({ matches: false }), getComputedStyle: () => estilo, performance, clearTimeout, setTimeout, cancelAnimationFrame() {}, requestAnimationFrame() {}, devicePixelRatio: 1 });
let MARCAS = [], base = 0;      // [caminho, x0, x1, y0, y1, base] de cada traço; base: a linha em que a letra assenta, que diz de que ano ela é
const extremo = (p, c, q) => { const v = [p, q], t = p - 2 * c + q; if (t) { const s = (p - c) / t; if (s > 0 && s < 1) v.push((1 - s) ** 2 * p + 2 * s * (1 - s) * c + s * s * q); } return v; };
m.Path2D = class {
  constructor() { this.n = MARCAS.caminhos = (MARCAS.caminhos ?? -1) + 1; } poe(X, Y) { MARCAS.push([this.n, Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y), base]); } closePath() {}
  moveTo(x, y) { this.x = x; this.y = y; } lineTo(x, y) { this.poe([this.x, x], [this.y, y]); this.moveTo(x, y); } quadraticCurveTo(a, b, x, y) { this.poe(extremo(this.x, a, x), extremo(this.y, b, y)); this.moveTo(x, y); } rect(x, y, w, h) { base = y + h; this.poe([x, x + w], [y, y + h]); }
};
vm.runInContext(['letras.js', 'figura.js', 'textos.js'].map(le).join('\n').replace(/'use strict';/g, '') + '\n;this.X={Figura,Le,Letras}', m); const { Figura, Le, Letras } = m.X, desenha = Letras.desenha; Letras.desenha = (T, t, x, y, w, h) => { base = y; return desenha(T, t, x, y, w, h); }; const I = JSON.parse(le('dados/indice.json')), fim = Le.fimDe(I);
const ctx = { setTransform() {}, clearRect() {}, fillText() {}, fill() {}, fillRect() {}, strokeRect() {}, measureText: () => ({ width: 100 }) };
let pior = 0, invade = 0, n = 0, traços = 0, onde = '';
for (let W = 320; W <= 1680; W += 34) for (const p of I) {
  MARCAS = []; const estreito = W < 760, rot = estreito ? 64 : 98, larg = W - (estreito ? 32 : 80), f = Figura({ style: {}, getContext: () => ctx }, { rotulo: rot, alturaTexto: estreito ? 20 : 26, toca: true }); f.mostra(Le.linhas(p, fim), { larg, alt: 660, teto: Math.max(64, larg * .11) }); traços += MARCAS.length;
  const L = f.medidas.filter(l => !l.texto), B = new Map(L.map(l => [l.id, [null, null]]));      
  for (const [k, x0, x1, y0, y1, y] of MARCAS) { const l = L.find(l => y > l.y && y <= l.y + l.h), z = B.get(l.id)[k % 2] ||= [1e9, -1e9, 1e9, -1e9]; z[0] = Math.min(z[0], x0); z[1] = Math.max(z[1], x1); z[2] = Math.min(z[2], y0); z[3] = Math.max(z[3], y1); }
  for (const l of L) {
    const [a, b] = B.get(l.id), t = l.a + l.b, util = larg - rot, wa = a ? a[1] - a[0] : 0, wb = b ? b[1] - b[0] : 0, vao = util - wa - wb; if (!!l.a !== !!a || !!l.b !== !!b) throw Error(`${p.id} ${l.id} a ${W}: falta uma palavra`);
    const e = [Math.abs((a || b)[0] - rot), Math.abs((b || a)[1] - larg), Math.abs(wa - (util - vao) * l.a / t), Math.abs(wb - (util - vao) * l.b / t), Math.max(0, vao - util * .02 - .001), Math.max(0, -vao)], q = Math.max(...e); if (q > pior) { pior = q; onde = `${p.id} ${l.id} a ${W}`; } for (const z of [a, b]) if (z) invade = Math.max(invade, (l.y - z[2]) / l.h, (z[3] - l.y - l.h) / l.h); n++;
  }
}
const mau = pior > .5 || invade > .12; console.log(`${mau ? 'ERRADO' : 'certo '} ${n} linhas: maior desvio de margem, de parte ou de vão ${pior.toFixed(3)} px (${onde}); a tinta que mais sai da própria linha: ${(100 * invade).toFixed(1)}% da altura dela; ${Math.round(traços / n)} traços por linha`); process.exit(mau ? 1 : 0);
