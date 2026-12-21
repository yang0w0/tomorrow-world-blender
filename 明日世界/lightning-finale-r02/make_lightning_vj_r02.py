#!/usr/bin/env python3
"""Author original Lightning VJ proxy artwork from witnessed colour and layout.
No sampled frames are used. Ends are neutral IMAG placeholders.
Requires Pillow and NumPy. Full-width textures stay geometrically uniform on arc UV.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import numpy as np, math, random, argparse

p=argparse.ArgumentParser();p.add_argument('--out-dir',default=str(Path(__file__).resolve().parent));a=p.parse_args()
W,H=2048,512
DIR=Path(a.out_dir); DIR.mkdir(parents=True,exist_ok=True)
X,Y=np.meshgrid(np.linspace(0,1,W,dtype=np.float32),np.linspace(0,1,H,dtype=np.float32))
spots=[(.51,.55,.29,.38,1.),(.30,.52,.16,.24,.5),(.72,.37,.12,.19,.6),(.50,.89,.24,.13,.3)]
cloud=np.zeros_like(X)
for x,y,sx,sy,w in spots:cloud+=np.exp(-(((X-x)/sx)**2+((Y-y)/sy)**2))*w
cloud*=.73+.13*np.sin(44*X+9*np.sin(19*Y))+.11*np.cos(29*Y+6*X)
cloud=np.clip(cloud,0,1)
smoke=Image.new('L',(W,H));smoke=Image.fromarray((cloud*180).astype(np.uint8),'L');smoke=smoke.filter(ImageFilter.GaussianBlur(13))
rng=random.Random(80619)
def zig(points,levels,jitter):
    for i in range(levels):
        q=[points[0]]
        for l,r in zip(points,points[1:]):
            dx=r[0]-l[0];dy=r[1]-l[1];norm=math.hypot(dx,dy) or 1.;t=rng.uniform(.39,.61)
            rad=rng.uniform(-1,1)*min(norm*.21,jitter/(1+i*.65))
            q.extend([(l[0]+t*dx-rad*dy/norm,l[1]+t*dy+rad*dx/norm),r])
        points=q
    return points
arcs=[]
orig=(1025,331)
for i,target in enumerate([(930,-20),(810,75),(463,33),(360,165),(424,342),(553,500),(850,545),(1360,539),(1520,454),(1700,375),(1710,179),(1506,122),(1260,40)]):
    mids=[orig,((2*orig[0]+target[0])/3+rng.randint(-78,78),(2*orig[1]+target[1])/3+rng.randint(-26,26)),((orig[0]+2*target[0])/3+rng.randint(-58,58),(orig[1]+2*target[1])/3+rng.randint(-28,28)),target]
    pts=zig(mids,5,62)
    arcs.append((pts,rng.randint(3,8)))
    for j in range(6):
        at=rng.randrange(8,len(pts)-4);src=pts[at]
        end=(src[0]+rng.randint(-188,188),src[1]+rng.randint(-88,88))
        arcs.append((zig([src,end],4,31),rng.randint(1,3)))
for mode in ('blue','rose'):
    early=mode=='blue'
    back=(3,11,28) if early else (13,2,24)
    color=(19,56,116) if early else (112,8,85)
    orig_im=ImageOps.colorize(smoke,back,color).convert('RGB')
    path=Image.new('L',(W,H));d=ImageDraw.Draw(path)
    for pts,r in arcs:
        d.line(pts,fill=238 if r>=4 else 166,width=r,joint='curve')
    if not early:
        ring=[]
        for k in range(220):
            v=2*math.pi*k/219
            fuzz=1.2*math.sin(v*27)+1.9*math.cos(v*43)+1.3*math.sin(v*11)
            x=1024+(215+fuzz)*math.cos(v)+13*math.sin(v)
            y=282+(67+fuzz)*math.sin(v)-27*math.cos(v)
            ring.append((x,y))
        d.line(ring,fill=251,width=10,joint='curve')
        for start,end in [((1037,153),(1012,511)),((840,285),(1211,254))]:
            d.line(zig([start,end],6,19),fill=210,width=5,joint='curve')
    orb=Image.new('L',(W,H));o=ImageDraw.Draw(orb)
    for _ in range(1650):
        x=rng.gauss(1024,400);y=rng.gauss(305,135);r=rng.choice([.4,.6,.8,1.15,1.3])
        if 340<x<1710 and 0<y<512:o.ellipse((x-r,y-r,x+r,y+r),fill=rng.randint(40,190))
    im=orig_im
    def tint(mask,colour):
        return Image.composite(Image.new('RGB',(W,H),colour),im,mask)
    im=tint(path.filter(ImageFilter.GaussianBlur(24)).point(lambda z:min(118,2*z)),((65,154,255) if early else (255,3,115)))
    im=tint(path.filter(ImageFilter.GaussianBlur(7)).point(lambda z:min(200,2*z)),((124,207,255) if early else (255,34,171)))
    im=tint(path.filter(ImageFilter.GaussianBlur(1.2)),((227,246,255) if early else (255,170,221)))
    im=tint(orb.filter(ImageFilter.GaussianBlur(.45)),((112,189,238) if early else (235,87,188)))
    # Simulate separately fed end image zones without fabricating a live singer.
    masks=np.clip((.23-np.minimum(X,1-X))/(.055),0,1)*np.clip((.72-.24*abs(Y-.47)),0,1)
    bands=(.80+.16*np.cos(9*Y+18*X))*.78
    base=np.asarray(im,dtype=np.float32).copy()
    bg_lo=(11,51,88) if early else (61,11,53)
    bg_hi=(53,122,159) if early else (139,40,98)
    card=np.stack([bg_lo[i]+(bg_hi[i]-bg_lo[i])*bands for i in range(3)],axis=-1)
    result=Image.fromarray(np.uint8(np.clip(base*(1-masks[...,None])+card*masks[...,None],0,255)),'RGB')
    result.save(DIR/f'Lightning-VJ-Original-{mode}.jpg',quality=92,subsampling=0,optimize=True)
