"""Ren's textures for Unity, from BlenderSource/Ren. Run from the repository root."""
import os
from PIL import Image
OUT = 'EclipsedBloodlines/Assets/Art/Ren/'; os.makedirs(OUT, exist_ok=True)
# ---- textures: colour, normal, and metal + smoothness in one picture
S = 'BlenderSource/Ren/Ren_'
for n, cs, ns in (('Body', 4096, 2048), ('Face', 4096, 2048), ('Hair', 2048, 2048), ('Eye', 1024, 1024)):
    Image.open(f'{S}{n}_BaseColor.png').convert('RGB').resize((cs, cs), Image.LANCZOS).save(f'{OUT}Ren_{n}_Color.png', optimize=True); Image.open(f'{S}{n}_Normal.png').convert('RGB').resize((ns, ns), Image.LANCZOS).save(f'{OUT}Ren_{n}_Normal.png', optimize=True)
    r = Image.open(f'{S}{n}_Roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS); m = Image.open(f'{S}{n}_Metallic.png').convert('L').resize((1024, 1024), Image.LANCZOS) if os.path.exists(f'{S}{n}_Metallic.png') else Image.new('L', (1024, 1024)); Image.merge('RGBA', (m, m, m, r.point(lambda v: 255-v))).save(f'{OUT}Ren_{n}_Mask.png', optimize=True)
Image.open(S+'Cornea_BaseColor.png').save(OUT+'Ren_Cornea.png', optimize=True)
