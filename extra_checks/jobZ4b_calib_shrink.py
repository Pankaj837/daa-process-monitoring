# Check Z4b: does shrinking the correlation matrix in the dv limit help? (arg: noise kind)
# dv = sample correlation (chosen), dvlw = Ledoit-Wolf shrunk, dvi = independent variables. Same bench as jobZ4. Answer: no.
import os, sys, time
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hdr5.py')
exec(open(__file__, encoding='utf-8').read())
from scipy.signal import lfilter
ym = np.abs(raw[TRAIN].mean(0))
def noise(kind, sd, base=None):
    base = raw if base is None else base
    rng = np.random.default_rng(sd); w = rng.standard_normal(base.shape)
    if kind.startswith('AR'):
        phi = float(kind.split('=')[1]); w = lfilter([np.sqrt(1 - phi**2)], [1, -phi], w, axis=0)
    if kind == 't3': w = rng.standard_t(3, base.shape) / np.sqrt(3)
    return base + 0.01 * ym * w
FLAT = np.tile(raw[TRAIN].mean(0), (raw.shape[0], 1))          # normal operation only, no steps
def med3(Z):                                                     # causal median of the last 3 samples
    Zp = np.vstack([Z[:1], Z[:1], Z]); return np.median(np.stack([Zp[:-2], Zp[1:-1], Zp[2:]]), 0)
def Cser(Zf, Phi):
    D0 = delta_all(Zf, NB, 0, WP); C = np.full(N, np.nan); C[WP - 1:] = quad(D0, Phi)[:N - WP + 1]; return C
TR = TRAIN[TRAIN >= TRAIN[0] + NB + WP]
def lim_emp(C, Zf, Phi): return np.nanpercentile(C[TR], 100 * LIM_Q)
def lim_mom(C, Zf, Phi):
    m, v = np.mean(C[TR]), np.var(C[TR]); return v / (2 * m) * stats.chi2.ppf(LIM_Q, 2 * m * m / v)
def lim_ar(C, Zf, Phi):
    Y = Zf[TRAIN] - Zf[TRAIN].mean(0); phi = np.clip((Y[1:] * Y[:-1]).sum(0) / (Y * Y).sum(0), -.98, .98)
    h = delta_kernel(NB, 0, WP); n = len(h); c = np.array([h[:n - d] @ h[d:] for d in range(n)])
    X = (phi[:, None] + phi[None, :]) / 2; F = np.full_like(X, c[-1])
    for d in range(n - 2, 0, -1): F = F * X + c[d]
    F = c[0] + 2 * X * F
    A = Phi @ (np.cov(Y.T) * F); E = np.trace(A); V = 2 * (A * A.T).sum()
    return V / (2 * E) * stats.chi2.ppf(LIM_Q, 2 * E * E / V)
def lim_dv(C, Zf, Phi):                     # per-variable Delta variance from the normal window + Gaussian theory
    Dt = np.nan_to_num(delta_all(Zf, NB, 0, WP)[TR - WP + 1]); sv = np.sqrt((Dt**2).mean(0))
    A = Phi @ (np.corrcoef(Zf[TRAIN].T) * np.outer(sv, sv)); E = np.trace(A); V = 2 * (A * A.T).sum()
    return V / (2 * E) * stats.chi2.ppf(LIM_Q, 2 * E * E / V)
def _dvR(Zf, Phi, R):
    Dt = np.nan_to_num(delta_all(Zf, NB, 0, WP)[TR - WP + 1]); sv = np.sqrt((Dt**2).mean(0))
    A = Phi @ (R * np.outer(sv, sv)); E = np.trace(A); V = 2 * (A * A.T).sum()
    return V / (2 * E) * stats.chi2.ppf(LIM_Q, 2 * E * E / V)
def lim_dvlw(C, Zf, Phi):                   # as dv, Ledoit-Wolf shrunk correlation
    from sklearn.covariance import ledoit_wolf
    Y = Zf[TRAIN]; Y = (Y - Y.mean(0)) / Y.std(0); return _dvR(Zf, Phi, ledoit_wolf(Y, assume_centered=True)[0])
def lim_dvi(C, Zf, Phi): return _dvR(Zf, Phi, np.eye(Zf.shape[1]))   # as dv, variables independent
LIMS = dict(dv=lim_dv, dvlw=lim_dvlw, dvi=lim_dvi)
def events_from(C, climit):
    al = np.nan_to_num(C) > climit; events, last = [], -10**9
    for t in range(NB + WP, N - 2):
        if not al[t:t + 3].all(): continue
        quiet = not al[max(0, t - 20):t].any()
        ref = np.median(C[max(NB + WP, t - 60):max(NB + WP + 1, t - 10)])
        surge = C[t:t + 3].min() > 5 * max(ref, climit)
        if quiet or (surge and t - last >= 60): events.append(t); last = t
    return np.array(events)
OOS = np.arange(130, 4000)                                         # out-of-sample rows for the flat runs
kind = sys.argv[1]; t0 = time.time(); out = []
for data, seeds in [('real', [42, 1, 2, 3, 4, 5]), ('flat', list(range(1000, 1010)))]:
    for sd in seeds:
        Zs = standardise(noise(kind, sd, None if data == 'real' else FLAT)); Ms = build_model(Zs)
        for pre in ['none', 'med3']:
            Zf = Zs if pre == 'none' else med3(Zs); C = Cser(Zf, Ms['Phi'])
            for ln, lf in LIMS.items():
                cl = lf(C, Zf, Ms['Phi']); ev = events_from(C, cl)
                if data == 'real':
                    mt = match_truth(ev); dl = [int(ta - m.time) for ta, m in zip(ev, mt) if m is not None]
                    r = dict(det=len({int(m.time) for m in mt if m is not None}), extra=sum(m is None for m in mt),
                             delay=float(np.median(dl)) if dl else np.nan)
                else:
                    r = dict(fev=int(((ev >= OOS[0]) & (ev <= OOS[-1])).sum()), exc=float((np.nan_to_num(C[OOS]) > cl).mean()))
                r.update(kind=kind, data=data, seed=sd, pre=pre, lim=ln, cl=float(cl), meanC=float(np.mean(C[TR])))
                out.append(r); print(r, flush=True)
import pandas as pd
df = pd.DataFrame(out)
re = df[df.data == 'real'].groupby(['pre', 'lim']).agg(det=('det', 'sum'), extra=('extra', 'sum'), delay=('delay', 'median'))
fl = df[df.data == 'flat'].groupby(['pre', 'lim']).agg(false_events=('fev', 'sum'), exceed=('exc', 'mean'))
print(f'== {kind}  ({time.time() - t0:.0f} s)\n', re.join(fl).to_string(), flush=True)
