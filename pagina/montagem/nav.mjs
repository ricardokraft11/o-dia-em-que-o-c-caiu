// navegador comum às capturas: um só processo, sem rede externa. MOTOR=firefox ou MOTOR=webkit corre o mesmo ensaio noutro motor
import { createRequire } from 'module'; import { fileURLToPath } from 'url'; import path from 'path'; import fs from 'fs';
const req = createRequire(import.meta.url);
// onde está o playwright-core: montagem/local.json (só desta máquina, fora do repositório) ou o que o Node achar. O primeiro serve o Chromium; o último, o Firefox e o WebKit
const L = path.join(path.dirname(fileURLToPath(import.meta.url)), 'local.json'), T = (fs.existsSync(L) ? JSON.parse(fs.readFileSync(L)).playwright : []).filter(p => fs.existsSync(p)); if (!T.length) T.push('playwright-core');
export const { chromium } = req(T[0]), MOTOR = process.env.MOTOR || 'chromium';
export const P = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), URL_ = process.env.PAGINA_URL || 'file://' + P + '/index.html';
const exe = fs.readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium_headless_shell')).sort().pop();
const acha = d => { for (const f of fs.readdirSync(d, { withFileTypes: true })) { const q = path.join(d, f.name); if (f.isDirectory()) { const r = acha(q); if (r) return r; } else if (/^(chrome-)?headless[-_]shell$/.test(f.name)) return q; } };
export const abre = () => MOTOR !== 'chromium' ? req(T.at(-1))[MOTOR].launch() : chromium.launch({ executablePath: acha(process.env.HOME + '/.cache/ms-playwright/' + exe), args: ['--allow-file-access-from-files', '--font-render-hinting=none'] });
