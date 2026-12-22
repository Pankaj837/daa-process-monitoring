import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr.py'), encoding='utf-8').read())
ymean=np.abs(raw[TRAIN].mean(0))
sdev=0.01*ymean
temp_idx=[5,12,19,142,148,323,329]+[31+13*i for i in range(9)]+[160+13*i for i in range(13)]+list(range(330,352))
pres_idx=[32+13*i for i in range(9)]+[161+13*i for i in range(13)]
sdev[temp_idx]=0.1                     # 0.1 K thermocouple-class noise
sdev[pres_idx]=0.001*ymean[pres_idx]   # 0.1% on pressures
print('check: temperature means', raw[0,temp_idx[:5]].round(1), ' pressure means', raw[0,pres_idx[:3]].round(3), flush=True)
for sd in [42,1,2,3,4,5]:
    rng=np.random.default_rng(sd); Xs=raw+sdev*rng.standard_normal(raw.shape)
    cg=consensus_graph(Xs,verbose=False); r=evaluate(Xs,graph=cg)
    print(f"realistic noise seed {sd:>2}: detected {r['det']}/11 extra {r['extra']} delay {r['delay']} far {r['far']} T1 {r['T1']} graph={'flowsheet' if cg==truth_graph else sorted(cg)} T3(consensus) {r['T3graph']} T3(true) {r['T3true']}", flush=True)
