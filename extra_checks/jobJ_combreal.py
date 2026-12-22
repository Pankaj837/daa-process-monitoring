import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr2.py'), encoding='utf-8').read())

ymean=np.abs(raw[TRAIN].mean(0)); sdev=0.01*ymean
temp_idx=[5,12,19,142,148,323,329]+[31+13*i for i in range(9)]+[160+13*i for i in range(13)]+list(range(330,352))
pres_idx=[32+13*i for i in range(9)]+[161+13*i for i in range(13)]
sdev[temp_idx]=0.1; sdev[pres_idx]=0.001*ymean[pres_idx]
def seed_setup_real(sd):
    rng=np.random.default_rng(sd); Xs=raw+sdev*rng.standard_normal(raw.shape)
    Zs=standardise(Xs); Ms=build_model(Zs); ev,_,_=detect_events(Zs,Ms['Phi']); mt=match_truth(ev); sh,sg,_,_=isolate(Zs,Ms,ev)
    return Xs,sh,sg,mt,sum(m is not None for m in mt)
tot={}
for sd in [42,1,2,3,4,5]:
    Xs,sh,sg,mt,n=seed_setup_real(sd)
    with contextlib.redirect_stdout(io.StringIO()): pcg=consensus_graph(Xs,verbose=False)
    pcc=dict(consensus_counts); gc=granger_counts(Xs)
    gmaj={e for e,c in gc.items() if c>=3}
    graphs={
      'PC consensus':            pcg,
      'Granger majority':        gmaj,
      'PC ∩ Granger':            pcg & gmaj,
      'PC(≥4/12) ∩ Granger':     {e for e,c in pcc.items() if c>=4} & gmaj,
      'avg vote > 0.5':          {e for e in set(pcc)|set(gc) if (pcc.get(e,0)/12+gc.get(e,0)/4)/2>0.5},
      'Granger, PC direction':   {(a,b) for a,b in gmaj if pcc.get((a,b),0)>=pcc.get((b,a),0) and pcc.get((a,b),0)>0},
    }
    for name,gg in graphs.items():
        s=score_roots(causal_root(sh,sg,gg),mt); s2=score_roots(causal_root_scc(sh,sg,gg),mt)
        t=tot.setdefault(name,[0,0,0,0]); t[0]+=s; t[1]+=s2; t[2]+=n; t[3]+=gg==truth_graph
        print(f"seed {sd:>2} {name:<24} graph {fmt(gg):<34} T3 {s}/{n}  T3(scc rule) {s2}/{n}", flush=True)
print('\nTOTALS over 6 seeds:')
for k,(a,b,n,f) in tot.items(): print(f"  {k:<24} T3 {a}/{n}  T3(scc rule) {b}/{n}  graph=flowsheet {f}/6")
