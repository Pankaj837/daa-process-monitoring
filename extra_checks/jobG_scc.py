import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr2.py'), encoding='utf-8').read())
# cycle-tolerant rule on every individual Granger graph and on recycle-like graphs (true graph + a C1->Mixer recycle edge)
recycle=truth_graph|{('Column1','Mixer')}
tot={'granger old':0,'granger scc':0,'recycle old':0,'recycle scc':0,'true old':0,'true scc':0,'n':0,'ng':0}
for sd in [42,1,2,3,4,5]:
    Xs,sh,sg,mt,n=seed_setup(sd); tot['n']+=n
    for B,l in GSET:
        g=granger_graph(Xs,B,l); a=score_roots(causal_root(sh,sg,g),mt); b=score_roots(causal_root_scc(sh,sg,g),mt)
        tot['granger old']+=a; tot['granger scc']+=b; tot['ng']+=n
        print(f"seed {sd:>2} Granger B={B} lags={l}: cyclic={not nx.is_directed_acyclic_graph(nx.DiGraph(list(g)))}  T3 old rule {a}/{n}  scc rule {b}/{n}", flush=True)
    for nm,g in [('true',truth_graph),('recycle',recycle)]:
        a=score_roots(causal_root(sh,sg,g),mt); b=score_roots(causal_root_scc(sh,sg,g),mt); tot[nm+' old']+=a; tot[nm+' scc']+=b
        print(f"seed {sd:>2} {nm} graph: old rule {a}/{n}  scc rule {b}/{n}", flush=True)
print('\nTOTALS:', tot)
