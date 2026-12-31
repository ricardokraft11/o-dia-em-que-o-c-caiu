"""navegador.py: o Chromium dos ensaios. A variável CHROME diz qual; sem ela, o mais novo que o Playwright instalou; sem nenhum, o Playwright escolhe."""
import glob, os
CHROME = os.environ.get('CHROME') or max(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome')), key=lambda p: int(p.split('chromium-')[1].split('/')[0]), default=None)
