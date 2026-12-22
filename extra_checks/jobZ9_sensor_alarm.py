# Check Z9: an optional extra alarm for ONE faulty sensor, for the faults the main alarm misses (jobZ8). The main method is not changed.
# Args: design NB    -> grid of settings on the design seeds 42, 1-5 (NB = baseline length in minutes)
#       design2 GATE -> long baseline while the main alarm is quiet + short baseline always, on the same seeds
#       test seeds... -> the frozen settings below on fresh seeds
#       noise KIND seeds... -> the same with correlated or heavy-tailed noise (AR0.5, AR0.9, t3)
# Idea: z_j(t) = trend-corrected change of sensor j (WP minutes against the NB minutes before) / its normal std. A sensor is flagged when
# |z_j| > T for 3 minutes in a row after 20 minutes below T. W minutes later the alarm is given only if at most
# MAXV sensors were flagged within W minutes of it: a process change flags many sensors, a sensor fault one or two. Repeats of one sensor within 120 min are merged.
# Data per seed: run0 = simulation without sensor faults (every alarm is false), run = simulation + one sensor fault per MV step at a random time
# (40 min after the step to 60 min before the next one), flat = normal operation + 24 faults.
import os, sys, itertools
try:
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)   # below normal
except Exception: pass
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
os.environ['HDR_SKIP'] = 'bfreq|Gv = nx|offs = np.arange|axs = plt.subplots(1, len(events)|show = [('; bgraph = set()
__file__ = os.path.abspath(__file__); _d = os.path.dirname(__file__); exec(open(os.path.join(_d, 'hdr5.py'), encoding='utf-8').read())
_s = open(os.path.join(_d, 'jobZ8_sensor_faults.py'), encoding='utf-8').read(); exec(_s[_s.index('KINDS = '):_s.index('for sd in SEEDS')])   # KINDS, SIG, inject
LONG, SHORT, MAXV_, WAIT, GATE_ = (60, 5, 5), (20, 10, 8), 1, 20, 20      # FROZEN before the test seeds were run: (NB, WP, T), (NB, WP, T), MAXV, W, quiet minutes
# Choice rule, set before the second design round: most faults found (main or extra alarm) with at most 1 false alarm per simulation run; tie -> fewest false alarms.
if ARGS[0] == 'noise':
    KIND = ARGS.pop(1); add_noise = lambda sd: (coloured_noise(KIND, sd), None); print('noise', KIND)
TT = sorted(int(t) for t in TRUTH.time); NEXT = TT[1:] + [4000]
def zscore(Zs, nb, wp):                                            # indexed by the last minute of the post window
    D = delta_all(Zs, nb, 0, wp); sd_ = D[TRAIN[0] + nb:TRAIN[-1] - wp + 2].std(0)
    z = np.zeros_like(D); z[wp - 1:] = np.nan_to_num(D / sd_)[:len(D) - wp + 1]; return z
def alarms(z, T, maxv, W):
    A = np.abs(z) > T; R3 = A.copy(); R3[2:] = A[2:] & A[1:-1] & A[:-2]; R3[:2] = False
    cs = np.vstack([np.zeros((1, A.shape[1]), int), np.cumsum(A, 0)]); n = len(A); t = np.arange(n)
    prev = cs[np.maximum(t - 2, 0)] - cs[np.maximum(t - 22, 0)]     # minutes over T in the 20 min before the run of three
    F = R3 & (prev == 0); cf = np.vstack([np.zeros((1, A.shape[1]), int), np.cumsum(F, 0)])
    out, last = [], {}
    for tt, j in zip(*np.where(F)):
        if tt < 130 or tt + W >= 4000: continue
        near = cf[tt + W + 1] - cf[max(tt - W, 0)]
        if (near > 0).sum() > maxv: continue
        if tt - last.get(j, -999) > 120: out.append((int(tt), int(j)))
        last[j] = tt
    return out
def datasets(sd):
    rng = np.random.default_rng(20000 + sd); Xn, _ = add_noise(sd); Xf = Xn - raw + raw[TRAIN].mean(0)
    slots = [int(rng.integers(a + 40, b - 60)) if b - a > 100 else a + 150 for a, b in zip(TT, NEXT)]
    return dict(run0=(Xn, []), run=inject(Xn, slots, rng), flat=inject(Xf, 200 + 150 * np.arange(24), rng))
def score(al, F):                                                  # found faults (right sensor), false alarms (other sensor, or no fault)
    found = {}; used = set()
    for q, f in enumerate(F):
        for i, (t, j) in enumerate(al):
            if order[j] == f['col'] and t >= f['t']:
                used.add(i)                                        # repeats in the faulty sensor are not false alarms
                if q not in found and t - f['t'] <= (100 if f['kind'] == 'drift20' else 40): found[q] = t - f['t']
    return found, [al[i] for i in range(len(al)) if i not in used]
def hybrid(LONG, SHORT, on_, gate):                                # keep long-baseline alarms only if C was below its limit in the gate minutes before
    L = [(t, j) for t, j in LONG if on_[max(t - 12, 0)] - on_[max(t - 12 - gate, 0)] == 0]; out, last = [], {}
    for t, j in sorted(L + SHORT):
        if t - last.get(j, -999) > 120: out.append((t, j))
        last[j] = t
    return out
def main_found(ev, mt, F):                                         # faults found by the main alarm (as in jobZ8)
    taken = {i for i, m in enumerate(mt) if m is not None}; got = set()
    for q, f in enumerate(F):
        i = next((i for i, ta in enumerate(ev) if i not in taken and 0 <= ta - f['t'] <= (100 if f['kind'] == 'drift20' else 40)), None)
        if i is not None: taken.add(i); got.add(q)
    return got
if ARGS[0] == 'design':
    nb = int(ARGS[1]); DATA = {sd: datasets(sd) for sd in [42, 1, 2, 3, 4, 5]}; rows = []
    for wp in (5, 10):
        Zz = {(sd, d): (zscore(standardise(X), nb, wp), F) for sd, ds in DATA.items() for d, (X, F) in ds.items()}
        for T, mv_, W in itertools.product([5, 6, 7, 8, 10], [1, 2, 3], [5, 10, 20]):
            r = dict(NB=nb, WP=wp, T=T, MAXV=mv_, W=W)
            for d in ('run0', 'run', 'flat'):
                S = [score(alarms(Zz[sd, d][0], T, mv_, W), Zz[sd, d][1]) for sd in DATA]
                r[d + '_found'] = sum(len(a) for a, _ in S); r[d + '_false'] = sum(len(b) for _, b in S)
            rows.append(r)
    df = pd.DataFrame(rows); df['false'] = df.run0_false + df.run_false + df.flat_false
    print('faults: run 66, flat 144'); print(df.drop(columns='run0_found').sort_values(['run0_false', 'run_found'], ascending=[True, False]).head(25).to_string(index=False))
    print('best found at any false rate'); print(df.drop(columns='run0_found').sort_values('run_found', ascending=False).head(8).to_string(index=False))
elif ARGS[0] == 'design2':                                          # long baseline only while the main alarm is quiet + short baseline always
    GATE = int(ARGS[1]); rows = []; ACC = {}
    for sd in [42, 1, 2, 3, 4, 5]:
        for d, (X, F) in datasets(sd).items():
            Zs = standardise(X); Ms = build_model(Zs); ev, Cs, cl = detect_events(Zs, Ms['Phi']); mt = match_truth(ev) if d != 'flat' else [None] * len(ev)
            mf = main_found(ev, mt, F); on_ = np.r_[0, np.cumsum(np.nan_to_num(Cs) > cl)]; Zc = {}
            def al(nb, wp, T):
                if (nb, wp) not in Zc: Zc[nb, wp] = zscore(Zs, nb, wp)
                return alarms(Zc[nb, wp], T, 1, 20)
            for lg, sh_ in itertools.product([None, (60, 10, 7), (60, 10, 8), (60, 5, 5), (60, 5, 6), (30, 5, 6)], [None, (20, 5, 6), (20, 10, 8), (30, 5, 10)]):
                A = hybrid(al(*lg) if lg else [], al(*sh_) if sh_ else [], on_, GATE); found, false = score(A, F)
                q = ACC.setdefault((str(lg), str(sh_)), {}); 
                for k, v in ((d + '_found', len(found)), (d + '_main', len(mf)), (d + '_either', len(set(found) | mf)), (d + '_false', len(false))): q[k] = q.get(k, 0) + v
    df = pd.DataFrame([dict(long=k[0], short=k[1], **v) for k, v in ACC.items()]).drop(columns=['run0_found', 'run0_main', 'run0_either'])
    print('gate', GATE, 'min; faults: run 66, flat 144'); print(df.sort_values('run_either', ascending=False).to_string(index=False))
else:
    print('frozen settings', LONG, SHORT, MAXV_, WAIT, GATE_, flush=True)
    for sd in map(int, ARGS[1:]):
        for d, (X, F) in datasets(sd).items():
            Zs = standardise(X); Ms = build_model(Zs); ev, Cs, cl = detect_events(Zs, Ms['Phi']); mt = match_truth(ev) if d != 'flat' else [None] * len(ev)
            on_ = np.r_[0, np.cumsum(np.nan_to_num(Cs) > cl)]; mf = main_found(ev, mt, F)
            A = hybrid(*[alarms(zscore(Zs, nb, wp), T, MAXV_, WAIT) for nb, wp, T in (LONG, SHORT)], on_, GATE_); found, false = score(A, F)
            for q, f in enumerate(F):
                print(dict(seed=sd, data=d, what='fault', t=f['t'], unit=f['unit'], kind=f['kind'], main=int(q in mf), extra=int(q in found),
                           delay=int(found[q] + WAIT) if q in found else None, before=int(on_[f['t']] - on_[f['t'] - 20])), flush=True)
            print(dict(seed=sd, data=d, what='run', false=[(t, int(order[j]) + 1) for t, j in false]), flush=True)
