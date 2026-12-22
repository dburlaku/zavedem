# PNG -> webp with shadow edges faded, so no seam where the shadow leaves the frame
import sys,glob,os
import numpy as np
from PIL import Image
os.chdir(sys.argv[1] if len(sys.argv)>1 else '.')
for p in sorted(glob.glob('g/*.png')):
    n,f=os.path.basename(p)[:-4].rsplit('_',1);anim=n in('home','small','medium','order')
    out=f'site/img/{n}/{f}.webp' if anim else f'site/img/{n}.webp'
    if os.path.exists(out):continue
    try:a=np.array(Image.open(p).convert('RGBA'))
    except Exception:continue
    h,w=a.shape[:2];e=lambda m:np.clip(np.minimum(np.arange(m),np.arange(m)[::-1])/(m*(.2 if n=='order' else .09)),0,1)
    fade=e(h)[:,None]*e(w)[None];al=a[...,3].astype(np.float32);soft=al<200;fade=fade*(.6 if n=='order' else 1)
    al=np.where(soft,al*fade,al);al[al<4]=0;a[...,3]=al
    os.makedirs(os.path.dirname(out),exist_ok=True);i=Image.fromarray(a);i.save(out,quality=80 if anim else 88,method=4,alpha_quality=80)
    if anim and f=='00' and n in('small','medium'):i.save(f'site/img/{n}.webp',quality=88)
