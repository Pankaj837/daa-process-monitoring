import os, sys, io, contextlib, itertools, time
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import matplotlib; matplotlib.use('Agg')
import json as _json
_nb=_json.load(open('NYS_corrected.ipynb',encoding='utf-8'))
_src='\n\n'.join(''.join(c['source']).replace('plt.show()','plt.close("all")').replace('display(','print(')
                   for c in _nb['cells'] if c['cell_type']=='code'
                   and not any(k in ''.join(c['source']) for k in ['rob = pd.DataFrame','SUMMARY','noise_rows'] + [k for k in os.environ.get('HDR_SKIP','').split('|') if k]))   # HDR_SKIP: more cells to leave out, e.g. 'bfreq|Gv = nx'
# skip the heavy seed-42 bootstrap cell outputs is fine; just run everything quietly
with contextlib.redirect_stdout(io.StringIO()): exec(_src)
def evaluate(Xs, k=None, graph=None):
    Zs=standardise(Xs); Ms=build_model(Zs, k or K_PC)
    ev,Cs,cl=detect_events(Zs,Ms['Phi']); mt=match_truth(ev); sh,sg,_,_=isolate(Zs,Ms,ev)
    hit=sum(m is not None for m in mt); det=len({int(m.time) for m in mt if m is not None})
    dl=[int(ta-m.time) for ta,m in zip(ev,mt) if m is not None]
    ok1=sum(UNITS[int(s.argmax())] in m.unit.split('|') for s,m in zip(sh,mt) if m is not None)
    okt=score_roots(causal_root(sh,sg,truth_graph),mt)
    out=dict(det=det, extra=sum(m is None for m in mt), delay=int(np.median(dl)) if dl else None,
             far=round(float((np.nan_to_num(Cs[TRAIN])>cl).mean()),4), T1=f'{ok1}/{hit}', T3true=f'{okt}/{hit}')
    if graph is not None: out['T3graph']=f'{score_roots(causal_root(sh,sg,graph),mt)}/{hit}'
    return out
