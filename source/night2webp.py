"""Рендеры из папки renders в img: night_00.png в img/night/00.webp, w_mark_00.png в img/w_mark.webp"""
import glob,os
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
for p in glob.glob('renders/*_??.png'):
    n,f=os.path.basename(p)[:-4].rsplit('_',1);film=n=='night'
    Image.open(p).save(f'img/night/{f}.webp' if film else f'img/{n}.webp',quality=80 if film else 88,method=4)
