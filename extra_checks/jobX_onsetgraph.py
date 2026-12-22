import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr4.py'), encoding='utf-8').read())
# Task 2 from event timing: a->b if, over events where both units rise freshly, a rises >=2 min before b more often than the reverse
def onset_graph(on, sig, lead=2, min_votes=2):
    v={}
    for o,sg in zip(on,sig):
        A=[u for u,s in zip(UNITS,sg) if s>1 and np.isfinite(o[u])]
        for a,b in itertools.permutations(A,2):
            if o[b]-o[a]>=lead: v[(a,b)]=v.get((a,b),0)+1
    E={e for e,c in v.items() if c>=min_votes and c>v.get((e[1],e[0]),0)}
    G=nx.DiGraph(E); G.add_nodes_from(UNITS)
    return (set(nx.transitive_reduction(G).edges()) if nx.is_directed_acyclic_graph(G) else E), v
for seeds,label in [([42,1,2,3,4,5],'seeds 42,1-5'),(list(range(100,120)),'seeds 100-119')]:
    flow=0; cnt={}
    for sd in seeds:
        Xs,_=add_noise(sd); Zs,Ms,ev,mt,sh,sg,Cu,Lu,on=full_seed(Xs); g,v=onset_graph(on,sg)
        flow+=g==truth_graph
        for e in g: cnt[e]=cnt.get(e,0)+1
        print(f'seed {sd}: onset graph {sorted(g)}', flush=True)
    print(f'== {label}: onset graph = flowsheet {flow}/{len(seeds)}; edge counts {cnt}', flush=True)
