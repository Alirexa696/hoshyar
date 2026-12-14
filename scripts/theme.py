import os, glob, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
B=os.environ['WORK']
SRC=B+'/ex/assets'; OUT=B+'/build/assets'; os.makedirs(OUT,exist_ok=True)
RES=B+'/build/res_drawable'; os.makedirs(RES,exist_ok=True)
LOGO_G=Image.open(B+'/build/logo_green.png'); LOGO_W=Image.open(B+'/build/logo_white.png')
FA=B+'/ex/assets/dubai-medium.ttf'; LAT=B+'/ex/assets/montserrat-extrabold.ttf'
GREEN=(14,98,48)

def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rgb2hsv(rgb):
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    mx=rgb.max(-1); mn=rgb.min(-1); d=mx-mn
    s=np.where(mx>0,d/np.maximum(mx,1e-6),0)
    h=np.zeros_like(mx); m=d>1e-6
    i=m&(mx==r); h[i]=((g-b)[i]/d[i])%6
    i=m&(mx==g); h[i]=((b-r)[i]/d[i])+2
    i=m&(mx==b); h[i]=((r-g)[i]/d[i])+4
    return h*60,s,mx
def hsv2rgb(h,s,v):
    h=(h%360)/60; c=v*s; x=c*(1-np.abs(h%2-1)); m=v-c
    z=np.zeros_like(h); r=np.select([h<1,h<2,h<3,h<4,h<5],[c,x,z,z,x],c)
    g=np.select([h<1,h<2,h<3,h<4,h<5],[x,c,c,x,z],z)
    b=np.select([h<1,h<2,h<3,h<4,h<5],[z,z,x,c,c],x)
    return np.stack([r+m,g+m,b+m],-1)
def recolor(img,skip_box=None):
    im=img.convert('RGBA'); a=np.asarray(im).astype(np.float64)/255
    rgb=a[...,:3]; h,s,v=rgb2hsv(rgb)
    w=smooth(h,4,10)*(1-smooth(h,60,70))*smooth(s,0.07,0.2)
    if skip_box:
        x0,y0,x1,y1=skip_box; w[y0:y1,x0:x1]=0
    nh=148+(h-27)*0.35
    ns=np.clip(s*1.12,0,1)
    nv=v*(1-0.42*np.clip((s-0.1)/0.5,0,1))
    new=hsv2rgb(nh,ns,nv)
    out=rgb*(1-w[...,None])+new*w[...,None]
    res=np.concatenate([out,a[...,3:]],-1)
    return Image.fromarray((np.clip(res,0,1)*255+0.5).astype(np.uint8),'RGBA'), float(w.mean())

EXCL={'ssg14.png','denger000.png','denger111.png','callinsta.png','callt.png','icon.png','logoax.png','asliset1 back.png'}
changed=[]
for f in sorted(os.listdir(SRC)):
    if not f.lower().endswith(('.png','.jpg')) or f in EXCL: continue
    im=Image.open(os.path.join(SRC,f))
    box=(150,838,350,890) if f=='aslil copy.png' else None
    out,frac=recolor(im,box)
    if frac>0.002:
        if f.lower().endswith('.jpg'): out.convert('RGB').save(os.path.join(OUT,f),quality=95)
        else: out.save(os.path.join(OUT,f))
        changed.append((f,round(frac,3)))
print('recolored',len(changed)); print(changed)

# ---- login background: replace HKH header with new logo
def fa_text(draw,xy,text,font,fill,anchor='mm'):
    draw.text(xy,text,font=font,fill=fill,anchor=anchor,direction='rtl',language='fa',features=['-liga'] if False else None)
p=os.path.join(OUT,'aslil copy.png'); im=Image.open(p).convert('RGBA')
bg=im.getpixel((8,100))
d=ImageDraw.Draw(im); d.rectangle((60,40,445,200),fill=bg)
lw=LOGO_W.copy(); lh=118; lw=lw.resize((int(lw.width*lh/lw.height),lh),Image.LANCZOS)
im.alpha_composite(lw,(251-lw.width//2,38))
d=ImageDraw.Draw(im)
f1=ImageFont.truetype(FA,40); d.text((251,190),'هوشیار',font=f1,fill=(255,255,255,255),anchor='mm',direction='rtl',language='fa')
f2=ImageFont.truetype(LAT,13)
t='H O S H Y A R'; d.text((251,222),t,font=f2,fill=(255,255,255,210),anchor='mm')
im.save(p)

# ---- logoax.png (230x106): green logo + names, transparent
la=Image.new('RGBA',(230,106),(0,0,0,0)); lg=LOGO_G.copy(); lg=lg.resize((int(lg.width*92/lg.height),92),Image.LANCZOS)
la.alpha_composite(lg,(10,7)); d=ImageDraw.Draw(la)
d.text((170,44),'هوشیار',font=ImageFont.truetype(FA,34),fill=GREEN+(255,),anchor='mm',direction='rtl',language='fa')
d.text((170,76),'HOSHYAR',font=ImageFont.truetype(LAT,14),fill=(70,90,78,255),anchor='mm')
la.save(os.path.join(OUT,'logoax.png'))

# ---- launcher icon 512x512
S=512; ic=Image.new('RGBA',(S*2,S*2),(0,0,0,0))
grad=np.zeros((S*2,S*2,4),np.uint8)
yy,xx=np.mgrid[0:S*2,0:S*2]; t=(xx+yy)/(2*S*2-2)
c0=np.array([22,128,66]); c1=np.array([8,62,31])
for k in range(3): grad[...,k]=(c0[k]*(1-t)+c1[k]*t).astype(np.uint8)
grad[...,3]=255
g=Image.fromarray(grad,'RGBA'); m=Image.new('L',(S*2,S*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,S*2-1,S*2-1),radius=210,fill=255)
ic.paste(g,(0,0),m)
lw2=LOGO_W.copy(); H=int(S*2*0.64); lw2=lw2.resize((int(lw2.width*H/lw2.height),H),Image.LANCZOS)
ic.alpha_composite(lw2,((S*2-lw2.width)//2,int(S*2*0.14)))
ic=ic.resize((S,S),Image.LANCZOS); ic.save(RES+'/icon.png')

# ---- settings/inner background: light mint gradient + faint circuit pattern (502x1001)
W,Hh=502,1001; K=3
base=np.zeros((Hh*K,W*K,3),np.float32)
yy=np.linspace(0,1,Hh*K)[:,None]; 
top=np.array([246,250,247]); bot=np.array([218,234,224])
for k in range(3): base[...,k]=top[k]*(1-yy)+bot[k]*yy
img=Image.fromarray(base.astype(np.uint8),'RGB').convert('RGBA')
ov=Image.new('RGBA',img.size,(0,0,0,0)); dd=ImageDraw.Draw(ov); random.seed(7)
def trace(x,y,steps):
    dirs=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
    di=random.randrange(8); pts=[(x,y)]
    for _ in range(steps):
        L=random.randint(30,110)*K
        di=(di+random.choice([-1,0,0,1]))%8
        dx,dy=dirs[di]; n=math.hypot(dx,dy)
        x+=dx/n*L; y+=dy/n*L; pts.append((x,y))
    return pts
for _ in range(70):
    pts=trace(random.uniform(0,W*K),random.uniform(0,Hh*K),random.randint(2,5))
    col=(14,98,48,34)
    dd.line(pts,fill=col,width=3*K//2,joint='curve')
    for (px,py) in (pts[0],pts[-1]):
        r=5*K; dd.ellipse((px-r,py-r,px+r,py+r),outline=col,width=3*K//2)
img.alpha_composite(ov)
# soft green glow at top & bottom edge
glow=Image.new('RGBA',img.size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
for i in range(60*K):
    a=int(46*(1-i/(60*K))**2); gd.line((0,i,W*K,i),fill=(14,98,48,a))
img.alpha_composite(glow)
img=img.resize((W,Hh),Image.LANCZOS).convert('RGBA'); img.save(os.path.join(OUT,'asliset1 back.png'))
print('done')
