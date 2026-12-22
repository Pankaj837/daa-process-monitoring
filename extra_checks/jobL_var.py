import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr2.py'), encoding='utf-8').read())
cols=np.array(order)   # kept column (0-based) for each model variable
for sd in [42,1]:
    Xs,_=add_noise(sd); Zs=standardise(Xs); Ms=build_model(Zs); ev,_,_=detect_events(Zs,Ms['Phi']); mt=match_truth(ev)
    sh,sg,Dg,_=isolate(Zs,Ms,ev); roots=causal_root(sh,sg,truth_graph)
    trw=np.arange(TRAIN[0]+NB+GAP,TRAIN[-1]-WP+2)
    PD=np.nan_to_num(Dg)@Ms['Phi']; d=np.diag(Ms['Phi'])
    V=PD**2/d                                # single-variable RBC for every variable and time
    Ev=V[trw].mean(0)                        # its expected value in normal operation
    for ta,m,(r,_) in zip(ev,mt,roots):
        if m is None: continue
        idx=blk[r]; rr=V[ta,idx]/Ev[idx]; top=np.argsort(-rr)[:5]
        print(f"seed {sd} step {int(m.time)} {m.MV:<40} root {r:<8} top vars: "+', '.join(f"Y{cols[idx[k]]+1}({rr[k]:.0f})" for k in top), flush=True)
