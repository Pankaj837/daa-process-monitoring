import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr.py'), encoding='utf-8').read())
def propagation_graph(Xs, min_lead=2, min_votes=2):
    Zs=standardise(Xs); Ms=build_model(Zs); ev,_,_=detect_events(Zs,Ms['Phi'])
    D0=delta_all(Zs,NB,0,WP); tr=np.arange(TRAIN[0]+NB,TRAIN[-1]-WP+2)
    Cu={};Lu={}
    for u in UNITS:
        du=np.nan_to_num(D0[:,blk[u]]); Cu[u]=np.einsum('ij,jk,ik->i',du,Ms['loc'][u],du); Lu[u]=np.percentile(Cu[u][tr],99.9)
    votes={}; orders=[]
    for ta in ev:
        start=ta-WP-15; first={}
        for u in UNITS:
            al=Cu[u]>Lu[u]
            if al[start-10:start].any(): continue          # unit already disturbed before this event: no clean onset
            hit=[t for t in range(start, ta+60) if al[t:t+3].all()]
            if hit: first[u]=hit[0]
        orders.append((int(ta), {u:first[u]-ta for u in first}))
        for a,b in itertools.permutations(first,2):
            if first[b]-first[a]>=min_lead: votes[(a,b)]=votes.get((a,b),0)+1
    prec={(a,b) for (a,b),v in votes.items() if v>=min_votes and v>votes.get((b,a),0)}
    G=nx.DiGraph(); G.add_nodes_from(UNITS); G.add_edges_from(prec)
    red=set(nx.transitive_reduction(G).edges()) if nx.is_directed_acyclic_graph(G) else prec
    return red, votes, orders
for sd in [42,1,2,3,4,5]:
    Xs,_=add_noise(sd); g,v,o=propagation_graph(Xs)
    print(f"seed {sd:>2}: graph {'= flowsheet' if g==truth_graph else sorted(g)}  votes {dict(sorted(v.items(), key=lambda kv:-kv[1]))}", flush=True)
    if sd==42:
        for ta,d in o: print('    event',ta,'first-crossing offsets (min):',d, flush=True)
