import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr.py'), encoding='utf-8').read())
base=dict(K=3, WP=10, NB=60)
grid=[('K',v) for v in [1,2,3,5,8]]+[('WP',v) for v in [5,10,15,20]]+[('NB',v) for v in [30,60,90,120]]
for name,v in grid:
    cfg=dict(base); cfg[name]=v
    WP=cfg['WP']; NB=cfg['NB']; GAP=WP+2
    for sd in [42,1,2]:
        Xs,_=add_noise(sd); r=evaluate(Xs,k=cfg['K'])
        print(f"{name}={v:<4} seed {sd:>2}: detected {r['det']}/11 extra {r['extra']} delay {r['delay']} far {r['far']} T1 {r['T1']} T3(true graph) {r['T3true']}", flush=True)
