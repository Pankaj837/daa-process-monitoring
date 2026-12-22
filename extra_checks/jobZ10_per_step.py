# Check Z10: the hold-out test of jobZ1 broken down by step and by graph edge. Args: lo hi (seed range [lo, hi)). Nothing is tuned.
# The 50 seeds are 50 noise realisations of the SAME simulation, so the 550 events are 11 distinct steps seen 50 times each.
import os, sys
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
os.environ['HDR_SKIP'] = 'bfreq|Gv = nx|offs = np.arange|axs = plt.subplots(1, len(events)|show = [('; bgraph = set()     # bootstrap and plot cells, not needed here
__file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr5.py'), encoding='utf-8').read())
for sd in range(int(ARGS[0]), int(ARGS[1])):
    Xs, _ = add_noise(sd); Zs = standardise(Xs); Ms = build_model(Zs); ev, _, _ = detect_events(Zs, Ms['Phi']); mt = match_truth(ev)
    sh, sg, _, _ = isolate(Zs, Ms, ev); Cu, Lu = unit_change_index(Zs, Ms); on = onset_times(Cu, Lu, ev)
    with contextlib.redirect_stdout(io.StringIO()): cg = consensus_graph(Xs, verbose=False)
    _, gc = combined_graph(Xs, consensus_counts); og, _ = onset_graph(on, sg); vg = vote_graph(cg, gc, og); gm = {e for e, c in gc.items() if c >= 3}
    R = dict(T1=[UNITS[int(s.argmax())] for s in sh], T3pc=[r for r, _ in causal_root(sh, sg, cg)], T3final=[r for r, _ in causal_root_onset(sh, sg, on, vg)], T3true=[r for r, _ in causal_root(sh, sg, truth_graph)])
    for t, unit in zip(TRUTH.time, TRUTH.unit):
        i = next((i for i, m in enumerate(mt) if m is not None and m.time == t), None)
        print(dict(seed=sd, step=int(t), unit=unit, delay=None if i is None else int(ev[i] - t), **({} if i is None else {k: v[i] for k, v in R.items()})), flush=True)
    print(dict(seed=sd, graphs={k: sorted(f'{a}>{b}' for a, b in g) for k, g in dict(PC=cg, Granger=gm, onset=og, vote=vg).items()}), flush=True)
