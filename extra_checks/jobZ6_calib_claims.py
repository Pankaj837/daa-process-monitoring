# Check Z6: two claims about the recalibrated detection (med3 + dv). Args: mode (where | flat), noise kind.
# where: hold-out seeds 300-319. For every spurious detection, its time and how large C is on the NOISE-FREE data at that
#        moment, filtered and scaled the same way, relative to the limit. Ratio near/above 1 = real process movement; near 0 = noise.
# flat : normal operation only, FRESH noise seeds 2000-2019 (seeds 1000-1009 were used to choose the design), old vs new.
import os, sys
_mode, _kind = sys.argv[1], sys.argv[2]; sys.argv = [sys.argv[0], _kind]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobZ4_calib_bench.py'), encoding='utf-8').read().split('OOS = np.arange')[0]; exec(src)
OOS = np.arange(130, 4000); METHODS = [('none', 'emp'), ('med3', 'dv')]
def run(X, pre, ln):
    Zs = standardise(X); Ms = build_model(Zs); Zf = med3(Zs) if pre == 'med3' else Zs
    C = Cser(Zf, Ms['Phi']); cl = LIMS[ln](C, Zf, Ms['Phi']); return Ms, C, cl, events_from(C, cl)
if _mode == 'flat':
    for pre, ln in METHODS:
        F, E = [], []
        for sd in range(2000, 2020):
            _, C, cl, ev = run(noise(_kind, sd, FLAT), pre, ln)
            F.append(int(((ev >= OOS[0]) & (ev <= OOS[-1])).sum())); E.append(float((np.nan_to_num(C[OOS]) > cl).mean()))
        print(f'== flat {_kind} {pre} {ln}: false events {sum(F)} over {len(F)} runs {F}  time over limit {100*np.mean(E):.3f}%  per-run max {100*max(E):.2f}%', flush=True)
else:
    tt = np.array(sorted(TRUTH.time.astype(int)))
    for pre, ln in METHODS:
        R = []
        for sd in range(300, 320):
            X = noise(_kind, sd); Ms, C, cl, ev = run(X, pre, ln)
            Xo = X[:, order]; Z0 = (raw[:, order] - Xo[TRAIN].mean(0)) / Xo[TRAIN].std(0, ddof=1)      # noise-free, same scaling
            C0 = Cser(med3(Z0) if pre == 'med3' else Z0, Ms['Phi'])
            for t, m in zip(ev, match_truth(ev)):
                if m is None:
                    last = tt[tt <= t].max() if (tt <= t).any() else 0
                    R.append((sd, int(t), int(last), int(t - last), round(float(C0[t:t + 3].max() / cl), 3)))
        print(f'-- {_kind} {pre} {ln}: (seed, minute, last step, minutes since, noise-free C / limit)'); print(R)
        r = np.array([x[4] for x in R]); af = np.array([x[2] == 1801 or x[2] == 1800 for x in R]); d = np.array([x[3] for x in R])
        print(f'== where {_kind} {pre} {ln}: {len(R)} spurious; after the 1800 step {int(af.sum())}, of them 240-360 min after {int((af & (d >= 240) & (d <= 360)).sum())}; '
              f'noise-free C/limit: median {np.median(r):.2f}, >=1 {int((r >= 1).sum())}, 0.5-1 {int(((r >= .5) & (r < 1)).sum())}, 0.1-0.5 {int(((r >= .1) & (r < .5)).sum())}, <0.1 {int((r < .1).sum())}', flush=True)
