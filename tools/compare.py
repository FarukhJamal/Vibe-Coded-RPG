"""Side by side: concept crop, model, face. python tools/compare.py out.jpg sheet.png x0,y0,x1,y1 id [id...with more crops]"""
import sys
from PIL import Image
o=sys.argv[1]; a=sys.argv[2:]; H=1150; S=[]
for i in range(0,len(a),3):
    c=Image.open(a[i]).convert('RGB').crop(tuple(int(v) for v in a[i+1].split(','))); S.append(c.resize((c.width*H//c.height,H),Image.LANCZOS)); m=Image.open(f'Shots/c_{a[i+2]}.png').convert('RGB'); S.append(m.resize((m.width*H//m.height,H),Image.LANCZOS))
    f=Image.open(f'Shots/f_{a[i+2]}.png').convert('RGB'); S.append(f.resize((H//2,H//2),Image.LANCZOS))
W=sum(s.width for s in S); im=Image.new('RGB',(W,H)); x=0
for s in S: im.paste(s,(x,0)); x+=s.width
im.save(o,quality=90); print(im.size)
