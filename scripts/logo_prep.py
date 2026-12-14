from PIL import Image
import numpy as np
import os
B=os.environ['WORK']
im=Image.open(B+'/../branding/logo.png').convert('RGBA')
a=np.asarray(im).copy(); alpha=a[...,3]
def make(rgb,name):
    out=np.zeros_like(a); out[...,0]=rgb[0]; out[...,1]=rgb[1]; out[...,2]=rgb[2]; out[...,3]=alpha
    img=Image.fromarray(out,'RGBA'); img=img.crop(img.getbbox()); img.save(name); print(name,img.size)
make((14,98,48),B+'/build/logo_green.png'); make((255,255,255),B+'/build/logo_white.png')
