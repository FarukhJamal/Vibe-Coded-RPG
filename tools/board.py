"""Contact sheet of concept shots. python tools/board.py out.jpg prefix id id ..."""
import sys
from PIL import Image
o,p,*ids=sys.argv[1:]; H=760; S=[Image.open(f'Shots/{p}_{i}.png').convert('RGB') for i in ids]
S=[s.crop((int(s.width*.12),0,int(s.width*.88),s.height)) if p=='c' else s for s in S]; S=[s.resize((s.width*H//s.height,H),Image.LANCZOS) for s in S]; n=6; W=S[0].width
im=Image.new('RGB',(W*n,H*((len(S)+n-1)//n))); [im.paste(s,(i%n*W,i//n*H)) for i,s in enumerate(S)]; im.save(o,quality=90); print(im.size)
