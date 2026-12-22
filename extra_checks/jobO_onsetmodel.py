import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr3.py'), encoding='utf-8').read())
K0,WP0,NB0=K_PC,WP,NB
for name,v in [('K',2),('K',5),('WP',5),('WP',15),('NB',30),('NB',90)]:
    K_PC,WP,NB=K0,WP0,NB0
    if name=='K': K_PC=v
    if name=='WP': WP=v
    if name=='NB': NB=v
    GAP=WP+2; tS=tN=0; ms=[]
    for sd in [42,1,2]:
        Xs,_=add_noise(sd); s,n,miss,_=run_seed(Xs); tS+=s; tN+=n; ms+=[(sd,)+m for m in miss]
    print(f'{name}={v}: onset rule {tS}/{tN}  misses {ms}', flush=True)
