// provas/casas-<w>-<id>.png: a seção de cada jornal pedido, por inteiro. Uso: node casas.mjs 1440 visao sol publico
import { abre, P, URL_ } from './nav.mjs';
const [w, ...ids] = process.argv.slice(2), b = await abre();
for (const id of ids) { const p = await b.newPage({ viewport: { width: +w, height: 900 } }); await p.goto(URL_ + '#' + id); await p.waitForFunction(id => document.querySelector('tr.esta')?.dataset.c === id, id); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(700); await p.locator('#dia').screenshot({ path: `${P}/provas/casas-${w}-${id}.png` }); await p.close(); }
await b.close();
