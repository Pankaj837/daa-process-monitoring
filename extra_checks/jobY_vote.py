import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr4.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(__file__), 'jobX_onsetgraph.py'),encoding='utf-8').read().split('for seeds,label')[0].split("read())\n",1)[1])
for seeds,label in [([42,1,2,3,4,5],'seeds 42,1-5'),(list(range(100,120)),'seeds 100-119')]:
    T={k:[0,0] for k in ['PC consensus','combined (PC+Granger)','onset graph','vote 2 of 3']}; n_=0
    for sd in seeds:
        Xs,_=add_noise(sd); Zs,Ms,ev,mt,sh,sg,Cu,Lu,on=full_seed(Xs); n=sum(m is not None for m in mt); n_+=n
        with contextlib.redirect_stdout(io.StringIO()): pcg=consensus_graph(Xs,verbose=False)
        cmb,gc=combined_graph(Xs,consensus_counts); gmaj={e for e,c in gc.items() if c>=3}; og,_=onset_graph(on,sg)
        vote={e for e in pcg|gmaj|og if (e in pcg)+(e in gmaj)+(e in og)>=2}
        for k,g in [('PC consensus',pcg),('combined (PC+Granger)',cmb),('onset graph',og),('vote 2 of 3',vote)]:
            T[k][0]+=g==truth_graph; T[k][1]+=score_roots(causal_root_onset(sh,sg,on,g),mt)
        print(f'seed {sd}: vote {sorted(vote)}', flush=True)
    for k,(f,s) in T.items(): print(f'== {label} {k:<24} graph=flowsheet {f}/{len(seeds)}  T3 (graph + onset tie-break) {s}/{n_}', flush=True)
