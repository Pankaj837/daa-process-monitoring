COMP=['A','DAA','MO','W']
def yname(y):
    fixed={1:'fresh-feed flow (V1)',6:'fresh-feed T',7:'mixer holdup',8:'mixer->reactor flow (V2)',13:'mixer outlet T',14:'reactor holdup',
           15:'reactor->C1 flow (V3)',20:'reactor T',138:'C1 distillate flow',143:'C1 distillate T',144:'C1 bottoms flow',149:'C1 bottoms T',
           319:'C2 distillate flow',324:'C2 distillate T',325:'C2 bottoms flow',330:'C2 bottoms T'}
    if y in fixed: return fixed[y]
    if 2<=y<=5: return f'x_{COMP[y-2]} fresh feed'
    if 9<=y<=12: return f'x_{COMP[y-9]} mixer outlet'
    if 16<=y<=19: return f'x_{COMP[y-16]} reactor outlet'
    if 139<=y<=142: return f'x_{COMP[y-139]} C1 distillate'
    if 145<=y<=148: return f'x_{COMP[y-145]} C1 bottoms'
    if 320<=y<=323: return f'x_{COMP[y-320]} C2 distillate'
    if 326<=y<=329: return f'x_{COMP[y-326]} C2 bottoms'
    for col,start,n in [('C1',21,9),('C2',150,13)]:
        if start<=y<start+13*n:
            i,k=divmod(y-start,13); i+=1
            return {0:f'{col} stage {i} holdup',1:f'{col} stage {i} liquid flow',2:f'{col} stage {i} vapour flow',11:f'{col} stage {i} T',12:f'{col} stage {i} P'}.get(k,
                   f'{col} stage {i} '+('x_' if k<7 else 'y_')+COMP[(k-3)%4])
    d={353:'feed molar density',354:'mixer molar density',355:'reactor molar density',356:'C1 D molar density',357:'C1 B molar density',358:'C2 D molar density',359:'C2 B molar density',
       360:'feed mass density',361:'mixer mass density',362:'reactor mass density',363:'C1 D mass density',364:'C1 B mass density',365:'C2 D mass density',366:'C2 B mass density',
       367:'CV2 valve',368:'CV3 valve',369:'CV4 valve',370:'CV5 valve',371:'CV6 valve',372:'CV7 valve'}
    return d.get(y,f'Y{y}')
