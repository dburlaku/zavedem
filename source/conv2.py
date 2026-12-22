import glob,os
import numpy as np
from PIL import Image,ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
for p in sorted(glob.glob('renders/*.png')):
    n,f=os.path.basename(p)[:-4].rsplit('_',1);fl=n=='flow'
    out=f'img/flow/{f}.webp' if fl else f'img/{n}.webp'
    a=np.array(Image.open(p).convert('RGBA'));h,w=a.shape[:2]
    e=lambda m:np.clip(np.minimum(np.arange(m),np.arange(m)[::-1])/(m*.14),0,1)
    al=a[...,3].astype(np.float32);sh=(al<235)&(a[...,:3].max(-1)<40)
    s=np.where(sh,al,0);s=np.clip(s-30,0,None)*1.12;s=s*e(h)[:,None]*e(w)[None]
    b=np.array(Image.fromarray(s.astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)),np.float32)
    al=np.where(sh,np.where(al>120,s,b),al);a[...,3]=al
    Image.fromarray(a).save(out,quality=84 if fl else 90,method=3,alpha_quality=90)
