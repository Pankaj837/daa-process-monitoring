import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr.py'), encoding='utf-8').read())
# full final pipeline on one noisy data set; returns counts
FARWIN = np.arange(4070, 4401)          # normal window for false-alarm rates: the same rows the limit is read from, so far is about 1 - LIM_Q by construction
def graphs(Xs, on, sg):
    with contextlib.redirect_stdout(io.StringIO()): cg = consensus_graph(Xs, verbose=False)
    cmb, gc = combined_graph(Xs, consensus_counts); og, _ = onset_graph(on, sg)
    return cg, cmb, og, vote_graph(cg, gc, og)
def final_eval(Xs, G=None):
    Zs = standardise(Xs); Ms = build_model(Zs); ev, Cs, cl = detect_events(Zs, Ms['Phi']); mt = match_truth(ev)
    sh, sg, _, _ = isolate(Zs, Ms, ev); Cu, Lu = unit_change_index(Zs, Ms); on = onset_times(Cu, Lu, ev)
    cg, cmb, og, vg = G if G is not None else graphs(Xs, on, sg)
    ok = lambda res: score_roots(res, mt)
    dl = [int(ta - m.time) for ta, m in zip(ev, mt) if m is not None]
    return dict(det=len({int(m.time) for m in mt if m is not None}), extra=sum(m is None for m in mt),
                delay=float(np.median(dl)) if dl else np.nan, far=float((np.nan_to_num(Cs[FARWIN]) > cl).mean()),
                n=sum(m is not None for m in mt),
                T1=sum(UNITS[int(s.argmax())] in m.unit.split('|') for s, m in zip(sh, mt) if m is not None),
                T3pc=ok(causal_root(sh, sg, cg)), T3pc_on=ok(causal_root_onset(sh, sg, on, cg)),
                T3final=ok(causal_root_onset(sh, sg, on, vg)), T3vote_rrbc=ok(causal_root(sh, sg, vg)),
                T3onset=ok(causal_root_onset(sh, sg, on, ALL_EDGES)), T3true=ok(causal_root(sh, sg, truth_graph)),
                pcflow=int(cg == truth_graph), ogflow=int(og == truth_graph), vflow=int(vg == truth_graph))
def add(T, r):
    for k, v in r.items():
        if k not in ('delay', 'far'): T[k] = T.get(k, 0) + v
