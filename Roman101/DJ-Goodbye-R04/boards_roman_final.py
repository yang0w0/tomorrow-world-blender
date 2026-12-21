from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).resolve().parent
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def fit(b,f,xy,wh):
 f=f.convert('RGB');f.thumbnail(wh,Image.Resampling.LANCZOS)
 b.paste(f,(xy[0]+(wh[0]-f.width)//2,xy[1]+(wh[1]-f.height)//2))
def label(d,xy,t,s=18):d.text(xy,t,font=ImageFont.truetype(font,s),fill='#eef3fb')
versions={'DJ':'R04','Goodbye':'R04'}
for name,rev in versions.items():
 a=Image.new('RGB',(1500,553),'#222d3c');d=ImageDraw.Draw(a)
 label(d,(20,12),name+' | '+rev+' | four studio views',26);label(d,(20,51),'Editable candidate. Same virtual scene; no claim of calibrated photo matching.')
 for i,v in enumerate(('Front','Oblique','Side','Rear')):
  x=15+i*370
  fit(a,Image.open(p/f'{name}-{rev}-{v}.png'),(x,85),(350,410))
  label(d,(x,503),v)
 a.save(p/f'{name}-{rev}-Views.jpg',quality=91,subsampling=0)
b=Image.new('RGB',(1220,650),'#253242');d=ImageDraw.Draw(b)
label(d,(16,14),'Roman 101 | DJ R04 and Goodbye R04',26)
label(d,(16,52),'Photo trends only. Costumed pose, lens and scale not calibrated. Original evidence kept private.',16)
for i,(name,rev) in enumerate(versions.items()):
 x=i*605+12
 fr=Image.open(p/'evidence'/f'{name.lower()}-impression-first.jpg').crop((209,544,475,845))
 fit(b,fr,(x,87),(290,485))
 fit(b,Image.open(p/f'{name}-{rev}-Front.png'),(x+302,87),(285,485))
 label(d,(x+15,591),'Official first-frame photo | '+name,16)
 label(d,(x+310,591),'Editable model | front',16)
b.save(p/'DJ-R04-Goodbye-R04-Photo-Review-Private.jpg',quality=91,subsampling=0)

