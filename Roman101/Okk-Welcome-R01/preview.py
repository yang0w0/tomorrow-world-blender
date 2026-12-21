from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
def build(n):
 thumb=(260,302)
 view=['Front','ThreeQuarter','Side','Back']
 out=Image.new('RGB',(1090,440),'#171c23');dr=ImageDraw.Draw(out)
 fonts='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
 a=ImageFont.truetype(fonts,28);b=ImageFont.truetype(fonts,16)
 dr.text((16,11),f'Roman101 | {n} · R01',font=a,fill='#f5f5f5')
 dr.text((16,47),'Editable single-view candidate. Unobserved depth is inferred; no photo-calibrated clearance.',font=b,fill='#d5d7e0')
 for k,name in enumerate(view):
  im=Image.open(P/f'{n}-{name}.png').convert('RGB');im.thumbnail(thumb,Image.Resampling.LANCZOS)
  x=15+k*268
  out.paste(im,(x,77));dr.text((x,392),name,font=b,fill='#f5f5f5')
 out.save(P/f'{n}-R01-Review.jpg',quality=94,subsampling=0)
for name in ['Okk','Welcome']:build(name)
