import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr.py'), encoding='utf-8').read())
from scipy import stats as _st
def granger_graph(X, B=10, lags=2, alpha=0.001):
    V=X[:,ccols]; nb=len(V)//B
    D=np.diff(V[:nb*B].reshape(nb,B,-1).mean(1),axis=0); D=(D-D.mean(0))/D.std(0); n,m=D.shape
    Y=D[lags:]; L=np.hstack([D[lags-l:n-l] for l in range(1,lags+1)])
    cols_of=lambda u:[l*m+k for l in range(lags) for k in range(m) if cunit[k]==u]
    full=np.c_[np.ones(len(Y)),L]; rss_f=((Y-full@np.linalg.lstsq(full,Y,rcond=None)[0])**2).sum(0)
    edges=set()
    for a in UNITS:
        drop=cols_of(a); keep=[c for c in range(L.shape[1]) if c not in drop]
        red=np.c_[np.ones(len(Y)),L[:,keep]]; rss_r=((Y-red@np.linalg.lstsq(red,Y,rcond=None)[0])**2).sum(0)
        df1=len(drop); df2=len(Y)-full.shape[1]
        p=_st.f.sf(((rss_r-rss_f)/df1)/(rss_f/df2),df1,df2)
        for b in UNITS:
            if a==b: continue
            tg=[k for k in range(m) if cunit[k]==b]
            if p[tg].min()*len(tg)<alpha: edges.add((a,b))
    return edges
GSET=[(10,1),(10,2),(5,2),(5,4)]
def granger_counts(X):
    c={}
    for B,l in GSET:
        for e in granger_graph(X,B,l): c[e]=c.get(e,0)+1
    return c
def causal_root_scc(share, sig, edges):
    """Cycle-tolerant: treat each strongly connected component as one node; a unit is a root if every
    anomalous ancestor lies in its own component. Ties (incl. within a component) broken by rRBC share."""
    G=nx.DiGraph(); G.add_nodes_from(UNITS); G.add_edges_from(edges)
    comp={u:i for i,cc in enumerate(nx.strongly_connected_components(G)) for u in cc}
    out=[]
    for sh,sg in zip(share,sig):
        A=[u for u,v in zip(UNITS,sg) if v>1]
        roots=[u for u in A if all(comp[a]==comp[u] for a in nx.ancestors(G,u)&set(A))]
        out.append((max(roots,key=lambda u:sh[UNITS.index(u)]) if roots else UNITS[int(sh.argmax())],A))
    return out
def seed_setup(sd):
    Xs,_=add_noise(sd); Zs=standardise(Xs); Ms=build_model(Zs)
    ev,_,_=detect_events(Zs,Ms['Phi']); mt=match_truth(ev); sh,sg,_,_=isolate(Zs,Ms,ev)
    return Xs,sh,sg,mt,sum(m is not None for m in mt)
fmt=lambda g: '= flowsheet' if g==truth_graph else ', '.join(f'{a[:2] if a!="Column1" and a!="Column2" else "C"+a[-1]}>{b[:2] if b!="Column1" and b!="Column2" else "C"+b[-1]}' for a,b in sorted(g))
