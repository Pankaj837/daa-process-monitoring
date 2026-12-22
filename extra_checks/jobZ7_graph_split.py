# Check Z7: is Task 3 circular? The final pipeline learns its graph from the same steps it then diagnoses. Args: seeds...
# same  : graph from the whole run (as in the final pipeline).
# split : graph from minutes 0-2189 only (steps up to 1800), used on the later steps 2200, 2700, 3200, 3600.
# loso  : leave one step out. To diagnose a step, its whole stretch of data (10 min before it to 10 min before the next step)
#         is cut out, the two ends are joined without a jump, its onset votes are dropped, and the graph is learned again.
# Nothing is tuned here. The PCA-SFA model and limits come from the normal window (rows 4000-4400) in every case.
import os, sys, time
try:
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)   # below normal
except Exception: pass
for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[_v] = '1'
SEEDS = [int(s) for s in sys.argv[1:]]; sys.argv = sys.argv[:1]
__file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr5.py'), encoding='utf-8').read())
TT = sorted(int(t) for t in TRUTH.time); END = {t: (TT[i + 1] if i + 1 < len(TT) else 4000) for i, t in enumerate(TT)}
fmt = lambda g: ','.join(f'{a[0]+a[-1]}>{b[0]+b[-1]}' for a, b in sorted(g)) if g != truth_graph else 'flowsheet'
def cut(Xs, t):
    a, b = t - 10, END[t] - 10
    return np.vstack([Xs[:a], Xs[b:] - Xs[b:b + 10].mean(0) + Xs[a - 10:a].mean(0)])
TOT = {}
def tally(k, ok): s = TOT.setdefault(k, [0, 0]); s[0] += ok; s[1] += 1
for sd in SEEDS:
    t0 = time.time(); Xs, _ = add_noise(sd); Zs = standardise(Xs); Ms = build_model(Zs); ev, _, _ = detect_events(Zs, Ms['Phi']); mt = match_truth(ev)
    sh, sg, _, _ = isolate(Zs, Ms, ev); Cu, Lu = unit_change_index(Zs, Ms); on = onset_times(Cu, Lu, ev)
    ev = np.array(ev); tm = [None if m is None else int(m.time) for m in mt]; graphs_ = {}
    def learn(Xp, keep): cg, _, _, vg = graphs(Xp, [on[i] for i in keep], sg[keep]); return cg, vg
    def score(tag, G, idx):
        cg, vg = G
        for name, res in [('PC+rRBC', causal_root(sh, sg, cg)), ('vote+rRBC', causal_root(sh, sg, vg)), ('vote+onset (final)', causal_root_onset(sh, sg, on, vg))]:
            for i in idx: tally((tag, name), res[i][0] in mt[i].unit.split('|'))
    hit = [i for i, t in enumerate(tm) if t is not None]; late = [i for i in hit if tm[i] >= 2200]
    G = learn(Xs, list(range(len(ev)))); score('same, all steps', G, hit); score('same, steps from 2200', G, late); tally(('graph exact', 'same'), G[1] == truth_graph)
    G = learn(Xs[:2190], [i for i in range(len(ev)) if ev[i] < 2180]); score('split, steps from 2200', G, late); tally(('graph exact', 'split'), G[1] == truth_graph); sp = fmt(G[1])
    wrong = []
    for t in sorted({tm[i] for i in hit}):
        keep = [i for i in range(len(ev)) if not (t - 10 <= ev[i] < END[t] - 10)]; idx = [i for i in hit if tm[i] == t]
        G = learn(cut(Xs, t), keep); score('loso, all steps', G, idx); tally(('graph exact', f'loso without {t}'), G[1] == truth_graph)
        if t >= 2200: score('loso, steps from 2200', G, idx)
        r = causal_root_onset(sh, sg, on, G[1]); wrong += [(t, r[i][0], fmt(G[1])) for i in idx if r[i][0] not in mt[i].unit.split('|')]
    print(f'seed {sd}: split graph {sp}; loso misses {wrong}  ({time.time() - t0:.0f} s)', flush=True)
    print('TOTALS so far', {' / '.join(k): f'{a}/{b}' for k, (a, b) in TOT.items()}, flush=True)
