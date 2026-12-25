from sheet import sheet
b='renders/p1_before/'; a='renders/p1_after/'
def rows(vs, k):
    if k=='wire': return [[(v+' | retopo before',f'{b}{v}_low_wire.png') for v in vs],[(v+' | repaired',f'{a}{v}_fix_wire.png') for v in vs]]
    return [[(v+' | original high-poly',f'{b}{v}_high_{k}.png') for v in vs],[(v+' | retopo before',f'{b}{v}_low_{k}.png') for v in vs],[(v+' | repaired',f'{a}{v}_fix_{k}.png') for v in vs]]
for name,vs,h in (('body',('front','three','side','back'),900),('head',('head_front','head_three','head_side','head_back'),760),('face',('face','face_three'),980)):
    for k in ('clay','tex','wire'): sheet(rows(vs,k),f'renders/gate_{name}_{k}.jpg',h)
