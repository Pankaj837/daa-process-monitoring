import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr3.py'), encoding='utf-8').read())
ymean=np.abs(raw[TRAIN].mean(0)); sdev=0.01*ymean
temp_idx=[5,12,19,142,148,323,329]+[31+13*i for i in range(9)]+[160+13*i for i in range(13)]+list(range(330,352))
pres_idx=[32+13*i for i in range(9)]+[161+13*i for i in range(13)]
sdev[temp_idx]=0.1; sdev[pres_idx]=0.001*ymean[pres_idx]
for label in ['0.1%','0.3%','1%','3%','realistic']:
    tS=tN=0
    for sd in [42,1,2,3,4,5]:
        if label=='realistic': Xs=raw+sdev*np.random.default_rng(sd).standard_normal(raw.shape)
        else: Xs,_=add_noise(sd,float(label[:-1])/100)
        s,n,miss,_=run_seed(Xs); tS+=s; tN+=n
        print(f'noise {label:<9} seed {sd:>2}: onset rule {s}/{n}  misses {miss}', flush=True)
    print(f'== noise {label}: onset rule TOTAL {tS}/{tN}', flush=True)
