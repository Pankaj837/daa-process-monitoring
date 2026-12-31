"""Two checks that need no plant data: the notebook's own functions run on steady white noise.

1. SFA: with all 12 slow features kept, Ts2 + Tf2 is Hotelling's T2 of the 12 PCA scores, so SFA cannot change a result.
2. Length of the normal window: false events with 401 training rows (the method) and with 100 (as in the ablation variant
   "old normal window rows 0-99"), on noise without any start-up transient.

Run: python extra_checks/jobZ11_noise_only.py [first_seed last_seed]
"""
import ast
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.linalg
from scipy import stats

NB = json.loads((Path(__file__).resolve().parents[1] / 'NYS_corrected.ipynb').read_text(encoding='utf-8'))
UNITS, SIZES = ['Mixer', 'Reactor', 'Column1', 'Column2'], [10, 10, 101, 106]      # variables per unit, as in the notebook
N, p, K_PC, WP, NB_BASE, GAP, LIM_Q = 4401, sum(SIZES), 3, 10, 60, 12, .999         # the notebook's settings
edges = np.r_[0, np.cumsum(SIZES)]
ns = dict(np=np, pd=pd, scipy=scipy, stats=stats, UNITS=UNITS, N=N, p=p, K_PC=K_PC, WP=WP, NB=NB_BASE, GAP=GAP, LIM_Q=LIM_Q,
          blk={u: np.arange(a, b) for u, a, b in zip(UNITS, edges, edges[1:])})
WANTED = {'build_model', 'delta_kernel', 'delta_all', 'quad', 'detect_events'}
for cell in NB['cells']:
    if cell['cell_type'] == 'code':
        source = ''.join(cell['source'])
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef) and node.name in WANTED:
                exec(ast.get_source_segment(source, node), ns)
                WANTED.discard(node.name)
assert not WANTED, WANTED

lo, hi = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (0, 20)
over, minutes, events, gap = {401: 0, 100: 0}, {401: 0, 100: 0}, {401: 0, 100: 0}, 0.
for seed in range(lo, hi):
    X = np.random.default_rng(seed).standard_normal((N, p))
    for rows in (401, 100):
        train = ns['TRAIN'] = np.arange(N - rows, N)
        Z = (X - X[train].mean(0)) / X[train].std(0, ddof=1)
        M = ns['build_model'](Z)
        ev, C, limit = ns['detect_events'](Z, M['Phi'])
        c = C[70:3900]                                       # the same minutes for both, all outside the training rows
        over[rows] += int((c > limit).sum()); minutes[rows] += len(c); events[rows] += int((np.asarray(ev) < 3900).sum())
        if rows == 401:
            S = Z @ M['Pm']
            t2 = np.einsum('ij,jk,ik->i', S, np.linalg.inv(np.cov(S[train].T)), S)
            gap = max(gap, float(np.abs(M['Ts2'] + M['Tf2'] - t2).max()))
print(f'{hi - lo} noise-only runs (seeds {lo}-{hi - 1}), {c.size} minutes each')
print(f'largest |Ts2 + Tf2 - T2| = {gap:.1e}')
for rows in over:
    print(f'{rows} training rows: {events[rows]} false events, {over[rows] / minutes[rows]:.2%} of the minutes above the 99.9% limit')
