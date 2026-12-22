import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr2.py'), encoding='utf-8').read())
windows={'all (11 steps)':(0,4401),'first half 0-1800 (6 steps)':(0,1800),'second half 1800-4401 (5 steps)':(1800,4401),
         '0-3000 (8 steps)':(0,3000),'1000-4401 (7 steps)':(1000,4401)}
for wname,(a,b) in windows.items():
    flow_pc=flow_c=0; cnt={}
    for sd in [42,1,2,3,4,5]:
        Xs,_=add_noise(sd); Xw=Xs[a:b]
        with contextlib.redirect_stdout(io.StringIO()): pcg=consensus_graph(Xw,verbose=False)
        gc=granger_counts(Xw); cmb={e for e,c in gc.items() if c>=3}&{e for e,c in consensus_counts.items() if c>=4}
        flow_pc+=pcg==truth_graph; flow_c+=cmb==truth_graph
        for e in cmb: cnt[e]=cnt.get(e,0)+1
        print(f'{wname:<34} seed {sd:>2}: PC {fmt(pcg):<30} combined {fmt(cmb)}', flush=True)
    print(f'== {wname}: PC consensus = flowsheet {flow_pc}/6, combined = flowsheet {flow_c}/6, combined edge counts {cnt}', flush=True)
