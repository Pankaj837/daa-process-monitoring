import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr5.py'), encoding='utf-8').read())
TRAIN0, dk0, K0, WP0, GAP0 = TRAIN, delta_kernel, K_PC, WP, GAP
def dk_plain(nb, gap, wpost):        # baseline mean only: no trend correction
    return np.r_[np.full(nb, -1 / nb), np.zeros(gap), np.full(wpost, 1 / wpost)]
def build_model_85(Z, k=None):       # 85%-variance rule per unit (as in the earlier notebooks)
    Pb, loc = [], {}
    for u in UNITS:
        idx = blk[u]; Zu = Z[TRAIN][:, idx]
        ev_, V = np.linalg.eigh(np.cov(Zu.T)); o = ev_.argsort()[::-1]; ev_, V = ev_[o], V[:, o]
        ku = int(np.searchsorted(np.cumsum(ev_) / ev_.sum(), 0.85) + 1)
        Pu = np.zeros((p, ku)); Pu[idx] = V[:, :ku]; Pb.append(Pu)
        Pk = V[:, :ku]; t2 = ((Zu @ Pk)**2 / ev_[:ku]).sum(1); q = ((Zu - Zu @ Pk @ Pk.T)**2).sum(1)
        loc[u] = Pk @ np.diag(1 / ev_[:ku]) @ Pk.T / np.percentile(t2, 99) + (np.eye(len(idx)) - Pk @ Pk.T) / max(np.percentile(q, 99), 1e-12)
    Pm = np.hstack(Pb); T_ = Z @ Pm
    lam, W = scipy.linalg.eigh(np.cov(np.diff(T_[TRAIN], axis=0).T), np.cov(T_[TRAIN].T) + 1e-9 * np.eye(Pm.shape[1]))
    S = (T_ - T_[TRAIN].mean(0)) @ W; R = Z - T_ @ Pm.T
    SPE = {u: (R[:, blk[u]]**2).sum(1) for u in UNITS}
    tT, tQ = np.percentile((S**2).sum(1)[TRAIN], 99), np.percentile(sum(SPE.values())[TRAIN], 99)
    return dict(Phi=Pm @ W @ W.T @ Pm.T / tT + (np.eye(p) - Pm @ Pm.T) / tQ, loc=loc)
bm0 = build_model
variants = ['baseline (final method)', 'old normal window rows 0-99', '85%-variance PCA', 'no trend correction',
            'long-window isolation (200 min)', 'no local anomaly test', 'graph without onset tie-break']
Tall = {v: {} for v in variants}; FAR = {v: [] for v in variants}; DL = {v: [] for v in variants}
for sd in [42, 1, 2, 3, 4, 5]:
    Xs, _ = add_noise(sd)
    # graphs from the baseline run (graph learning does not use the monitoring model)
    Zs = standardise(Xs); Ms = build_model(Zs); ev, _, _ = detect_events(Zs, Ms['Phi'])
    _, sg0, _, _ = isolate(Zs, Ms, ev); Cu, Lu = unit_change_index(Zs, Ms); G = graphs(Xs, onset_times(Cu, Lu, ev), sg0)
    for v in variants:
        TRAIN, delta_kernel, build_model, WP, GAP = TRAIN0, dk0, bm0, WP0, GAP0
        if v.startswith('old normal'): TRAIN = np.arange(0, 100)
        if v.startswith('85%'): build_model = build_model_85
        if v.startswith('no trend'): delta_kernel = dk_plain
        if v.startswith('long-window'):
            Zs = standardise(Xs); Ms = build_model(Zs); ev, Cs, cl = detect_events(Zs, Ms['Phi']); mt = match_truth(ev)
            WP, GAP = 200, 12; sh, sg, _, _ = isolate(Zs, Ms, ev); WP, GAP = WP0, GAP0
            r = dict(n=sum(m is not None for m in mt), T1=sum(UNITS[int(s.argmax())] in m.unit.split('|') for s, m in zip(sh, mt) if m is not None))
            add(Tall[v], r); print(sd, v, r, flush=True); continue
        try:
            r = final_eval(Xs, G)
            if v.startswith('no local'):
                Zs = standardise(Xs); Ms = build_model(Zs); ev, _, _ = detect_events(Zs, Ms['Phi']); mt = match_truth(ev)
                sh, sg, _, _ = isolate(Zs, Ms, ev); Cu, Lu = unit_change_index(Zs, Ms); on = onset_times(Cu, Lu, ev)
                r['T3final'] = score_roots(causal_root_onset(sh, np.full_like(sg, 2.0), on, G[3]), mt)
            if v.startswith('graph without'): r['T3final'] = r['T3vote_rrbc']
        except Exception as e:
            print(sd, v, 'FAILED', repr(e)[:200], flush=True); continue
        FAR[v].append(r['far']); DL[v].append(r['delay']); add(Tall[v], r); print(sd, v, r, flush=True)
TRAIN, delta_kernel, build_model, WP, GAP = TRAIN0, dk0, bm0, WP0, GAP0
print('\nABLATION TOTALS (6 seeds)')
for v in variants:
    t = Tall[v]; f = f"{np.mean(FAR[v]):.4f}" if FAR[v] else '-'; d = f"{np.median(DL[v]):.0f}" if DL[v] else '-'
    print(f"{v:<34} detected {t.get('det','-')}/66 extra {t.get('extra','-')} far {f} delay {d}  T1 {t.get('T1')}/{t.get('n')}  T3 final {t.get('T3final','-')}/{t.get('n')}", flush=True)
