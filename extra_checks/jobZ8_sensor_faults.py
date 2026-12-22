# Check Z8: a fault type the pipeline was never designed on: ONE faulty sensor, injected into the data. Args: mode (flat|run), seeds...
# flat : normal operation only (no MV steps), 24 sensor faults per seed, 150 min apart. The flowsheet graph is given (no steps to learn from).
# run  : the real simulation plus one sensor fault 150 min after every MV step. The graph is learned from the faulty data.
# Faults: a bias of 5, 10 or 20 sigma that stays on, or a drift that reaches 20 sigma in 60 min (sigma = noise std of that sensor).
# Every sensor that the pipeline uses can be hit, with the units chosen equally often. Nothing is tuned here.
# Also asked: does the largest single-variable RBC name the faulty sensor, and how many variables move (|Delta| > 4 normal std)?
import os, sys, time
try:
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)   # below normal
except Exception: pass
MODE, SEEDS = sys.argv[1], [int(s) for s in sys.argv[2:]]; sys.argv = sys.argv[:1]
os.environ['HDR_SKIP'] = 'bfreq|Gv = nx|offs = np.arange|axs = plt.subplots(1, len(events)|show = [('      # bootstrap and plot cells, not needed here
bgraph = set()     # the skipped bootstrap graph is only used for one printed seed-42 count
__file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr5.py'), encoding='utf-8').read())
KINDS = ['bias5', 'bias10', 'bias20', 'drift20']; SIG = NOISE_FRAC * np.abs(raw[TRAIN].mean(0))
def inject(Xs, slots, rng):
    Xs = Xs.copy(); combos = [(u, k) for u in UNITS for k in KINDS]; plan = []
    while len(plan) < len(slots): plan += [combos[i] for i in rng.permutation(len(combos))]
    used, F = set(), []
    for t, (u, k) in zip(slots, plan):
        j = int(rng.choice([c for c in units[u] if c not in used])); used.add(j); sgn = rng.choice([-1, 1])
        prof = np.zeros(len(Xs)); prof[t:] = 20 * np.clip((np.arange(t, len(Xs)) - t) / 60, 0, 1) if k == 'drift20' else float(k[4:])
        Xs[:, j] += sgn * SIG[j] * prof; F.append(dict(t=int(t), unit=u, kind=k, col=j))
    return Xs, F
for sd in SEEDS:
    t0 = time.time(); rng = np.random.default_rng(10000 + sd); Xn, _ = add_noise(sd)
    if MODE == 'flat': Xn = Xn - raw + raw[TRAIN].mean(0); slots = 200 + 150 * np.arange(24)
    else: slots = TRUTH.time.values + 150
    Xs, F = inject(Xn, slots, rng); Zs = standardise(Xs); Ms = build_model(Zs); ev, Cs, cl = detect_events(Zs, Ms['Phi'])
    mt = match_truth(ev) if MODE == 'run' else [None] * len(ev)
    sh, sg, Dg_, _ = isolate(Zs, Ms, ev); Cu, Lu = unit_change_index(Zs, Ms); on = onset_times(Cu, Lu, ev)
    vg = graphs(Xs, on, sg)[3] if MODE == 'run' else truth_graph
    res = causal_root_onset(sh, sg, on, vg)
    trw = np.arange(TRAIN[0] + NB + GAP, TRAIN[-1] - WP + 2); D = np.nan_to_num(Dg_); dsd = D[trw].std(0)
    V = (D @ Ms['Phi'])**2 / np.diag(Ms['Phi']); V = V / V[trw].mean(0); moved = (np.abs(D[ev]) / dsd > 4).sum(1)
    taken = {i for i, m in enumerate(mt) if m is not None}
    for f in F:
        i = next((i for i, ta in enumerate(ev) if i not in taken and 0 <= ta - f['t'] <= (100 if f['kind'] == 'drift20' else 40)), None)
        r = dict(seed=sd, what='sensor', t=f['t'], unit=f['unit'], kind=f['kind'], det=int(i is not None))
        w = np.nan_to_num(Cs[f['t']:f['t'] + (100 if f['kind'] == 'drift20' else 40)]) > cl      # did C exceed the limit at all, and was it already in alarm before the fault?
        r.update(over=int(any(w[q:q + 3].all() for q in range(len(w) - 2))), before=int((np.nan_to_num(Cs[f['t'] - 20:f['t']]) > cl).sum()))
        if i is not None:
            taken.add(i); r.update(delay=int(ev[i] - f['t']), T1=int(UNITS[int(sh[i].argmax())] == f['unit']), T3=int(res[i][0] == f['unit']),
                                   root=res[i][0], anom=len(res[i][1]), sensor=int(order[int(V[ev[i]].argmax())] == f['col']), moved=int(moved[i]))
        print(r, flush=True)
    for i, m in enumerate(mt):
        if m is not None: print(dict(seed=sd, what='step', t=int(m.time), unit=m.unit, kind='MV', det=1, T1=int(UNITS[int(sh[i].argmax())] in m.unit.split('|')), T3=int(res[i][0] in m.unit.split('|')), moved=int(moved[i])), flush=True)
    late = []                                       # spurious events: minutes since the last sensor fault, its kind and unit, and the unit named
    for i, ta in enumerate(ev):
        if i not in taken:
            f = [f for f in F if f['t'] <= ta][-1:]; late.append((int(ta - f[0]['t']), f[0]['kind'], f[0]['unit'], res[i][0]) if f else (int(ta), 'none', '', res[i][0]))
    print(dict(seed=sd, what='run', kind=MODE, spurious=len(late), late=late, graph=int(vg == truth_graph)), f'({time.time() - t0:.0f} s)', flush=True)
