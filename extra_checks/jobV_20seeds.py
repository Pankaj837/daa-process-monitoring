import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr4.py'), encoding='utf-8').read())
keys=['det','T1','T3 consensus','T3 combined','T3 comb+onset','T3 onset only','T3 true graph','pc=flow','comb=flow','n']; T={k:0 for k in keys}
for sd in range(100,120):
    Xs,_=add_noise(sd); Zs,Ms,ev,mt,sh,sg,Cu,Lu,on=full_seed(Xs); n=sum(m is not None for m in mt)
    with contextlib.redirect_stdout(io.StringIO()): cg=consensus_graph(Xs,verbose=False)
    cmb,_=combined_graph(Xs,consensus_counts)
    r={'det':len({int(m.time) for m in mt if m is not None}),
       'T1':sum(UNITS[int(s.argmax())] in m.unit.split('|') for s,m in zip(sh,mt) if m is not None),
       'T3 consensus':score_roots(causal_root(sh,sg,cg),mt),'T3 combined':score_roots(causal_root(sh,sg,cmb),mt),
       'T3 comb+onset':score_roots(causal_root_onset(sh,sg,on,cmb),mt),'T3 onset only':score_roots(causal_root_onset(sh,sg,on,ALL_EDGES),mt),
       'T3 true graph':score_roots(causal_root(sh,sg,truth_graph),mt),'pc=flow':int(cg==truth_graph),'comb=flow':int(cmb==truth_graph),'n':n}
    for k in keys: T[k]+=r[k]
    print(f'seed {sd}:', r, flush=True)
print('TOTALS over 20 seeds:', T)
