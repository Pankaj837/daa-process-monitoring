import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr2.py'), encoding='utf-8').read())
S=[seed_setup(sd)[1:] for sd in [42,1,2,3,4,5]]
def score(g): return sum(score_roots(causal_root(sh,sg,g),mt) for sh,sg,mt,n in S), sum(n for *_,n in S)
print('true graph:', score(truth_graph))
allpairs=[(a,b) for a in UNITS for b in UNITS if a!=b]
rows=[]
for e in sorted(truth_graph):
    rows.append((f'remove {e[0]}->{e[1]}', score(truth_graph-{e})))
    rows.append((f'reverse {e[0]}->{e[1]}', score((truth_graph-{e})|{(e[1],e[0])})))
for e in allpairs:
    if e in truth_graph or (e[1],e[0]) in truth_graph: continue
    rows.append((f'add {e[0]}->{e[1]}', score(truth_graph|{e})))
for name,(s,n) in sorted(rows,key=lambda r:r[1][0]): print(f'  {name:<28} {s}/{n}', flush=True)
