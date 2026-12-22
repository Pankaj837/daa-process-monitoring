import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr4.py'), encoding='utf-8').read())
cache={}
for sd in [42,1,2,3,4,5]:
    Xs,_=add_noise(sd); cache[sd]=full_seed(Xs)+(Xs,)
# 1) diagnosis speed: onset search window ends 'post' minutes after detection
for post in [0,3,5,10,15,30]:
    tS=tN=0; miss=[]
    for sd,(Zs,Ms,ev,mt,sh,sg,Cu,Lu,on,Xs) in cache.items():
        o=onset_times(Cu,Lu,ev,post=post); res=causal_root_onset(sh,sg,o,ALL_EDGES)
        tS+=score_roots(res,mt); tN+=sum(m is not None for m in mt)
        miss+=[(sd,int(m.time),r) for (r,_),m in zip(res,mt) if m is not None and r not in m.unit.split('|')]
    print(f'onset window ends {post:>2} min after detection: {tS}/{tN}  misses {miss}', flush=True)
# 2) seed 4: why does the combined graph lose an event that onset alone gets right?
Zs,Ms,ev,mt,sh,sg,Cu,Lu,on,Xs=cache[4]
with contextlib.redirect_stdout(io.StringIO()): consensus_graph(Xs,verbose=False)
cmb,_=combined_graph(Xs,consensus_counts); print('seed 4 combined graph:', sorted(cmb))
a=causal_root_onset(sh,sg,on,cmb); b=causal_root_onset(sh,sg,on,ALL_EDGES)
for (ra,A),(rb,_),m,ta,o,s_,g_ in zip(a,b,mt,ev,on,sh,sg):
    if m is not None and ra!=rb:
        print(f'  event {int(m.time)} ({m.unit}) graph rule -> {ra}, onset-only -> {rb}; anomalous {A}; local index/limit {dict(zip(UNITS,np.round(g_,1)))}; onsets { {u:(o[u]-ta) for u in A} }; rRBC {dict(zip(UNITS,np.round(s_,2)))}')
