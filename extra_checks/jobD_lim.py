import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr.py'), encoding='utf-8').read())
for q in [0.99, 0.995, 0.999, 0.9999]:
    LIM_Q = q
    for sd in [42,1,2]:
        Xs,_=add_noise(sd); r=evaluate(Xs)
        print(f"LIM_Q={q:<6} seed {sd:>2}: detected {r['det']}/11 extra {r['extra']} delay {r['delay']} far {r['far']} T1 {r['T1']} T3(true graph) {r['T3true']}", flush=True)
