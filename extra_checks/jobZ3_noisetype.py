import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr5.py'), encoding='utf-8').read())
from scipy.signal import lfilter
ym = np.abs(raw[TRAIN].mean(0))
def noise(kind, sd):
    rng = np.random.default_rng(sd); w = rng.standard_normal(raw.shape)
    if kind.startswith('AR'):
        phi = float(kind.split('=')[1]); w = lfilter([np.sqrt(1 - phi**2)], [1, -phi], w, axis=0)   # unit variance
    if kind == 't3 heavy tails': w = rng.standard_t(3, raw.shape) / np.sqrt(3)
    return raw + 0.01 * ym * w
for kind in ['white (baseline)', 'AR phi=0.5', 'AR phi=0.9', 't3 heavy tails']:
    T = {}; F = []; D = []
    for sd in [42, 1, 2, 3, 4, 5]:
        r = final_eval(noise(kind, sd)); add(T, r); F.append(r['far']); D.append(r['delay']); print(kind, sd, r, flush=True)
    print(f"== {kind:<18} detected {T['det']}/66 extra {T['extra']} far {np.mean(F):.4f} delay {np.median(D):.0f}  T1 {T['T1']}/{T['n']}  "
          f"T3 PC graph {T['T3pc']}/{T['n']}  T3 final {T['T3final']}/{T['n']}  T3 onset only {T['T3onset']}/{T['n']}  "
          f"T3 true {T['T3true']}/{T['n']}  PC=flow {T['pcflow']}/6  vote=flow {T['vflow']}/6", flush=True)
