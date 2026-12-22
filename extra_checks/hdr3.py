import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr2.py'), encoding='utf-8').read())
def unit_index(Zs,Ms):
    D0=delta_all(Zs,NB,0,WP); tr=np.arange(TRAIN[0]+NB,TRAIN[-1]-WP+2); Cu={}; Lu={}
    for u in UNITS:
        du=np.nan_to_num(D0[:,blk[u]]); Cu[u]=np.einsum('ij,jk,ik->i',du,Ms['loc'][u],du); Lu[u]=np.percentile(Cu[u][tr],99.9)
    return Cu,Lu
def onsets(Cu,Lu,ev,fac=2.0,pre=15,post=30,run=3,basewin=30):
    out=[]
    for ta in ev:
        lo=ta-WP-pre; o={}
        for u in UNITS:
            r=Cu[u][lo:ta+post]/Lu[u]; base=np.median(Cu[u][lo-basewin:lo])/Lu[u]
            hit=[t for t in range(len(r)-run) if (r[t:t+run]>max(1,fac*base)).all()]
            o[u]=lo+hit[0] if hit else np.inf
        out.append(o)
    return out
def onset_root(share,sig,on):
    res=[]
    for sh,sg,o in zip(share,sig,on):
        A=[u for u,v in zip(UNITS,sg) if v>1]
        res.append((min(A,key=lambda u:(o[u],-sh[UNITS.index(u)])) if A else UNITS[int(sh.argmax())],A))
    return res
def run_seed(Xs, **kw):
    Zs=standardise(Xs); Ms=build_model(Zs); ev,_,_=detect_events(Zs,Ms['Phi']); mt=match_truth(ev)
    sh,sg,_,_=isolate(Zs,Ms,ev); Cu,Lu=unit_index(Zs,Ms); on=onsets(Cu,Lu,ev,**kw)
    res=onset_root(sh,sg,on); n=sum(m is not None for m in mt)
    miss=[(int(m.time),r) for (r,_),m in zip(res,mt) if m is not None and r not in m.unit.split('|')]
    return score_roots(res,mt),n,miss,(sh,sg,mt,Cu,Lu,ev)
