"""Contact sheet: python tools/sheet.py out.jpg cols cellwidth files..."""
import sys, glob
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); f = [x for g in sys.argv[4:] for x in sorted(glob.glob(g))]
im = [Image.open(x).convert('RGB') for x in f]; h = w * im[0].height // im[0].width
s = Image.new('RGB', (w * c, h * ((len(im) + c - 1) // c)))
for i, x in enumerate(im): s.paste(x.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
s.save(o, quality=88); print(len(f), [x.split('tour_')[-1] for x in f])
