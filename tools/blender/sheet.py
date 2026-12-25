import sys
from PIL import Image, ImageDraw
def sheet(rows, out, h=640):
    R=[]
    for r in rows:
        I=[]
        for lab,f in r:
            i=Image.open(f).convert('RGB'); i=i.resize((int(i.width*h/i.height),h),Image.LANCZOS); ImageDraw.Draw(i).text((8,6),lab,fill=(20,20,20)); I.append(i)
        s=Image.new('RGB',(sum(i.width for i in I)+6*(len(I)-1),h),(255,255,255)); x=0
        for i in I: s.paste(i,(x,0)); x+=i.width+6
        R.append(s)
    S=Image.new('RGB',(max(r.width for r in R),(h+6)*len(R)),(255,255,255))
    for k,r in enumerate(R): S.paste(r,(0,k*(h+6)))
    S.save(out,quality=90)
