import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr2.py'), encoding='utf-8').read())
recycle=truth_graph|{('Column1','Mixer')}
def onsets(Zs,Ms,ev):
    D0=delta_all(Zs,NB,0,WP); tr=np.arange(TRAIN[0]+NB,TRAIN[-1]-WP+2); out=[]
    Cu={}; Lu={}
    for u in UNITS:
        du=np.nan_to_num(D0[:,blk[u]]); Cu[u]=np.einsum('ij,jk,ik->i',du,Ms['loc'][u],du); Lu[u]=np.percentile(Cu[u][tr],99.9)
    for ta in ev:
        lo=ta-WP-15; o={}
        for u in UNITS:
            r=Cu[u][lo:ta+30]/Lu[u]
            # onset = first sample where the unit's index starts its final climb: first time it doubles its pre-event level and stays up 3 samples
            base=np.median(Cu[u][lo-30:lo])/Lu[u]
            hit=[t for t in range(len(r)-3) if (r[t:t+3]>max(1,2*base)).all()]
            o[u]=lo+hit[0] if hit else np.inf
        out.append(o)
    return out
def root_scc_onset(share,sig,on,edges):
    G=nx.DiGraph(); G.add_nodes_from(UNITS); G.add_edges_from(edges)
    comp={u:i for i,cc in enumerate(nx.strongly_connected_components(G)) for u in cc}; res=[]
    for sh,sg,o in zip(share,sig,on):
        A=[u for u,v in zip(UNITS,sg) if v>1]
        roots=[u for u in A if all(comp[a]==comp[u] for a in nx.ancestors(G,u)&set(A))]
        res.append((min(roots,key=lambda u:(o[u],-sh[UNITS.index(u)])) if roots else UNITS[int(sh.argmax())],A))
    return res
tot={}
for sd in [42,1,2,3,4,5]:
    Xs,_=add_noise(sd); Zs=standardise(Xs); Ms=build_model(Zs); ev,_,_=detect_events(Zs,Ms['Phi']); mt=match_truth(ev)
    sh,sg,_,_=isolate(Zs,Ms,ev); on=onsets(Zs,Ms,ev); n=sum(m is not None for m in mt)
    for nm,gg in [('true',truth_graph),('recycle',recycle),('fully connected',{(a,b) for a in UNITS for b in UNITS if a!=b})]:
        a=score_roots(causal_root_scc(sh,sg,gg),mt); b=score_roots(root_scc_onset(sh,sg,on,gg),mt)
        t=tot.setdefault(nm,[0,0,0]); t[0]+=a; t[1]+=b; t[2]+=n
        print(f'seed {sd:>2} {nm:<16} rRBC tie-break {a}/{n}   onset tie-break {b}/{n}', flush=True)
print('\nTOTALS:'); [print(f'  {k:<16} rRBC tie-break {a}/{n}   onset tie-break {b}/{n}') for k,(a,b,n) in tot.items()]
