import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr.py'), encoding='utf-8').read())
from scipy import stats as st
def granger_graph(X, B=10, lags=2, alpha=0.001):
    V=X[:,ccols]; nb=len(V)//B
    D=np.diff(V[:nb*B].reshape(nb,B,-1).mean(1),axis=0); D=(D-D.mean(0))/D.std(0); n,m=D.shape
    Y=D[lags:]; L=np.hstack([D[lags-l:n-l] for l in range(1,lags+1)])   # lagged regressors, all vars
    cols_of=lambda u:[l*m+k for l in range(lags) for k in range(m) if cunit[k]==u]
    full=np.c_[np.ones(len(Y)),L]; rss_f=((Y-full@np.linalg.lstsq(full,Y,rcond=None)[0])**2).sum(0)
    edges=set(); pv={}
    for a in UNITS:
        drop=cols_of(a); keep=[c for c in range(L.shape[1]) if c not in drop]
        red=np.c_[np.ones(len(Y)),L[:,keep]]; rss_r=((Y-red@np.linalg.lstsq(red,Y,rcond=None)[0])**2).sum(0)
        df1=len(drop); df2=len(Y)-full.shape[1]
        F=((rss_r-rss_f)/df1)/(rss_f/df2); p=st.f.sf(F,df1,df2)
        for b in UNITS:
            if a==b: continue
            tg=[k for k in range(m) if cunit[k]==b]; pb=p[tg].min()*len(tg)       # Bonferroni within target unit
            pv[(a,b)]=pb
            if pb<alpha: edges.add((a,b))
    return edges, pv
for sd in [42,1,2,3,4,5]:
    Xs,_=add_noise(sd)
    for B,lags in [(10,1),(10,2),(5,2),(5,4)]:
        g,_=granger_graph(Xs,B,lags)
        print(f"seed {sd:>2} B={B:<2} lags={lags}: {'= flowsheet' if g==truth_graph else sorted(g)}", flush=True)
