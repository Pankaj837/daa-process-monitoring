# Full pipeline (Tasks 1-3) with a chosen detection calibration. Args: noise kind, prefilter (none|med3), limit (emp|mom|ar|dv), seeds...
# e.g. python jobZ5_calib_full.py AR=0.9 med3 dv 300 301 ... 319   (old method: none emp)
import os, sys
KIND, PRE, LIM = sys.argv[1], sys.argv[2], sys.argv[3]; SEEDS = [int(s) for s in sys.argv[4:]]
sys.argv = [sys.argv[0], KIND]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobZ4_calib_bench.py'), encoding='utf-8').read().split('OOS = np.arange')[0]; exec(src)
kind = KIND            # the notebook code loaded above also uses the name `kind`; restore the requested noise type
def detect_events(Z, Phi):                         # replaces the notebook's version (same event rule)
    Zf = Z if PRE == 'none' else med3(Z); C = Cser(Zf, Phi); cl = LIMS[LIM](C, Zf, Phi)
    return events_from(C, cl), C, cl
T = {}; D = []
for sd in SEEDS:
    r = final_eval(noise(kind, sd)); add(T, r); D.append(r['delay']); print(kind, PRE, LIM, sd, r, flush=True)
n = T['n']
print(f"== {kind} {PRE} {LIM} seeds {SEEDS[0]}..{SEEDS[-1]} ({len(SEEDS)}): detected {T['det']}/{11*len(SEEDS)} extra {T['extra']} "
      f"delay {np.nanmedian(D):.0f}  T1 {T['T1']}/{n}  T3 PC {T['T3pc']}/{n}  T3 final {T['T3final']}/{n}  "
      f"T3 true {T['T3true']}/{n}  vote=flow {T['vflow']}/{len(SEEDS)}", flush=True)
