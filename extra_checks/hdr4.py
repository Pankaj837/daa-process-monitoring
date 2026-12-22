import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'hdr.py'), encoding='utf-8').read())
def full_seed(Xs, boot=False):
    Zs=standardise(Xs); Ms=build_model(Zs); ev,Cs,cl=detect_events(Zs,Ms['Phi']); mt=match_truth(ev)
    sh,sg,_,_=isolate(Zs,Ms,ev); Cu,Lu=unit_change_index(Zs,Ms); on=onset_times(Cu,Lu,ev)
    return Zs,Ms,ev,mt,sh,sg,Cu,Lu,on
