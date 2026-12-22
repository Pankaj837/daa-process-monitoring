import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr4.py'), encoding='utf-8').read())
def gated_root(share,sig,ons,edges):
    G=nx.DiGraph(); G.add_nodes_from(UNITS); G.add_edges_from(edges)
    comp={u:i for i,cc in enumerate(nx.strongly_connected_components(G)) for u in cc}; out=[]
    for sh,sg,o in zip(share,sig,ons):
        A=[u for u,v in zip(UNITS,sg) if v>1 and np.isfinite(o[u])] or [u for u,v in zip(UNITS,sg) if v>1]
        R=[u for u in A if all(comp[a]==comp[u] for a in nx.ancestors(G,u)&set(A))]
        out.append((min(R,key=lambda u:(o[u],-sh[UNITS.index(u)])) if R else UNITS[int(sh.argmax())],A))
    return out
ymean=np.abs(raw[TRAIN].mean(0)); sdev=0.01*ymean
temp_idx=[5,12,19,142,148,323,329]+[31+13*i for i in range(9)]+[160+13*i for i in range(13)]+list(range(330,352))
pres_idx=[32+13*i for i in range(9)]+[161+13*i for i in range(13)]
sdev[temp_idx]=0.1; sdev[pres_idx]=0.001*ymean[pres_idx]
sets=[('1% seeds 42,1-5',0.01,[42,1,2,3,4,5]),('1% seeds 100-119',0.01,list(range(100,120))),('0.3% seeds 42,1-5',0.003,[42,1,2,3,4,5]),
      ('3% seeds 42,1-5',0.03,[42,1,2,3,4,5]),('realistic seeds 42,1-5','real',[42,1,2,3,4,5])]
for name,frac,seeds in sets:
    T={'comb+onset':0,'comb+onset gated':0,'true+onset gated':0,'onset only gated':0,'n':0}; miss=[]
    for sd in seeds:
        Xs=raw+sdev*np.random.default_rng(sd).standard_normal(raw.shape) if frac=='real' else add_noise(sd,frac)[0]
        Zs,Ms,ev,mt,sh,sg,Cu,Lu,on=full_seed(Xs)
        with contextlib.redirect_stdout(io.StringIO()): consensus_graph(Xs,verbose=False)
        cmb,_=combined_graph(Xs,consensus_counts); n=sum(m is not None for m in mt)
        T['comb+onset']+=score_roots(causal_root_onset(sh,sg,on,cmb),mt); r=gated_root(sh,sg,on,cmb); T['comb+onset gated']+=score_roots(r,mt)
        T['true+onset gated']+=score_roots(gated_root(sh,sg,on,truth_graph),mt); T['onset only gated']+=score_roots(gated_root(sh,sg,on,ALL_EDGES),mt); T['n']+=n
        miss+=[(sd,int(m.time),x) for (x,_),m in zip(r,mt) if m is not None and x not in m.unit.split('|')]
    print(f'{name:<24}', T, ' gated misses', miss, flush=True)
