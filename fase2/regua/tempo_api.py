#!/usr/bin/env python3
"""Corre a fila de api_pares.py e anota quanto demora cada resposta (só a ida e volta à rede, sem a espera da trava). Saída: dados/api_tempos.csv"""
import csv, os, runpy, sys, time, urllib.request
A = os.path.dirname(os.path.abspath(__file__)); F = f'{A}/dados/api_tempos.csv'; abre = urllib.request.urlopen
class R:
    def __init__(s, r, t): s.r, s.t = r, t
    def __enter__(s): return s
    def __exit__(s, *a): s.r.close()
    status = property(lambda s: s.r.status)
    def read(s):
        b = s.r.read(); novo = not os.path.exists(F)
        with open(F, 'a', encoding='utf8') as f:
            if novo: f.write('quando,segundos,bytes\n')
            f.write('%s,%.2f,%d\n' % (time.strftime('%Y-%m-%dT%H:%M:%S'), time.time() - s.t, len(b))); f.flush(); os.fsync(f.fileno())
        with open(f'{A}/log/cors.txt', 'w') as f: f.write('%s access-control-allow-origin: %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S'), s.r.headers.get('access-control-allow-origin')))
        return b
def mede(*a, **k): t = time.time(); return R(abre(*a, **k), t)
urllib.request.urlopen = mede
sys.argv = ['api_pares.py', 'corre']; sys.path.insert(0, A); runpy.run_path(f'{A}/api_pares.py', run_name='__main__')
