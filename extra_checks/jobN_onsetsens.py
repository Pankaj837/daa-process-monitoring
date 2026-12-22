import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr3.py'), encoding='utf-8').read())
cache={}
for sd in [42,1,2,3,4,5]:
    Xs,_=add_noise(sd); _,_,_,cache[sd]=run_seed(Xs)
base=dict(fac=2.0,pre=15,post=30,run=3,basewin=30)
grid=[('fac',v) for v in [1.0,1.5,2,3,5]]+[('pre',v) for v in [5,10,15,25]]+[('post',v) for v in [15,30,60]]+[('run',v) for v in [1,3,5]]+[('basewin',v) for v in [10,30,60]]
for k,v in grid:
    kw=dict(base); kw[k]=v; S=N=0; allmiss=[]
    for sd,(sh,sg,mt,Cu,Lu,ev) in cache.items():
        res=onset_root(sh,sg,onsets(Cu,Lu,ev,**kw)); S+=score_roots(res,mt); N+=sum(m is not None for m in mt)
        allmiss+=[(sd,int(m.time),r) for (r,_),m in zip(res,mt) if m is not None and r not in m.unit.split('|')]
    print(f'{k}={v:<5}: {S}/{N}  misses {allmiss}', flush=True)
# onset alone without the local significance test (all four units candidates)
S=N=0
for sd,(sh,sg,mt,Cu,Lu,ev) in cache.items():
    on=onsets(Cu,Lu,ev); res=[(min(UNITS,key=lambda u:(o[u],-s[UNITS.index(u)])),[]) for s,o in zip(sh,on)]
    S+=score_roots(res,mt); N+=sum(m is not None for m in mt)
print(f'no local test (all units candidates): {S}/{N}')
