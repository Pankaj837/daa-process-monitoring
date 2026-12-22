import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr3.py'), encoding='utf-8').read())
ymean=np.abs(raw[TRAIN].mean(0)); sdev=0.01*ymean
temp_idx=[5,12,19,142,148,323,329]+[31+13*i for i in range(9)]+[160+13*i for i in range(13)]+list(range(330,352))
pres_idx=[32+13*i for i in range(9)]+[161+13*i for i in range(13)]
sdev[temp_idx]=0.1; sdev[pres_idx]=0.001*ymean[pres_idx]
for label in ['0.1%','0.3%','1%','3%','realistic']:
    tot_={'comb':0,'comb+onset':0,'onset':0,'true+onset':0,'n':0,'flow':0}
    for sd in [42,1,2,3,4,5]:
        Xs=raw+sdev*np.random.default_rng(sd).standard_normal(raw.shape) if label=='realistic' else add_noise(sd,float(label[:-1])/100)[0]
        _,n,_,(sh,sg,mt,Cu,Lu,ev)=run_seed(Xs); on=onsets(Cu,Lu,ev)
        with contextlib.redirect_stdout(io.StringIO()): consensus_graph(Xs,verbose=False)
        gc=granger_counts(Xs); cmb={e for e,c in gc.items() if c>=3}&{e for e,c in consensus_counts.items() if c>=4}
        a=score_roots(causal_root(sh,sg,cmb),mt); b=score_roots(root_scc_onset(sh,sg,on,cmb),mt) if False else None
        G=nx.DiGraph(); G.add_nodes_from(UNITS); G.add_edges_from(cmb)
        comp={u:i for i,cc in enumerate(nx.strongly_connected_components(G)) for u in cc}
        res=[]
        for s_,g_,o in zip(sh,sg,on):
            A=[u for u,v in zip(UNITS,g_) if v>1]; R=[u for u in A if all(comp[x]==comp[u] for x in nx.ancestors(G,u)&set(A))]
            res.append((min(R,key=lambda u:(o[u],-s_[UNITS.index(u)])) if R else UNITS[int(s_.argmax())],A))
        b=score_roots(res,mt); c=score_roots(onset_root(sh,sg,on),mt)
        tot_['comb']+=a; tot_['comb+onset']+=b; tot_['onset']+=c; tot_['n']+=n; tot_['flow']+=cmb==truth_graph
        print(f'noise {label:<9} seed {sd:>2}: combined graph {fmt(cmb):<30} T3 comb {a}/{n}  comb+onset {b}/{n}  onset only {c}/{n}', flush=True)
    print(f"== noise {label}: combined=flowsheet {tot_['flow']}/6  T3 comb {tot_['comb']}/{tot_['n']}  comb+onset {tot_['comb+onset']}/{tot_['n']}  onset only {tot_['onset']}/{tot_['n']}", flush=True)
