import os, sys; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr5.py'), encoding='utf-8').read())
lo, hi = int(sys.argv[1]), int(sys.argv[2])            # seed range [lo, hi)
T = {}
for sd in range(lo, hi):
    Xs, _ = add_noise(sd); r = final_eval(Xs); add(T, r); print(f'seed {sd}:', r, flush=True)
print('TOTALS', T, flush=True)
