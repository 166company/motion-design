# lift elanı (əl yazısı) + paltaryuyan panelinin yazıları
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
A=lambda s:(ImageFont.truetype('f/cav-latin.ttf',s),ImageFont.truetype('f/cav-latin-ext.ttf',s))
rng=np.random.default_rng(5)
im=Image.new('RGB',(1000,1400),(240,238,230)); d=ImageDraw.Draw(im)
for i in range(1): pass
def hand(txt,cx,y,s,c=(28,34,92),w=9):
    a,b=A(s); f=lambda ch:b if ch in'İƏŞı' else a
    W=sum(f(c_).getlength(c_) for c_ in txt); W+=(len(txt)-1)*s*.05; x=cx-W/2
    for ch in txt: d.text((x,y+rng.normal(0,5)),ch,font=f(ch),fill=c,anchor='ls',stroke_width=w,stroke_fill=c); x+=f(ch).getlength(ch)+s*.05
hand('LİFT',500,560,400,w=11); hand('İŞLƏMİR',500,960,236,w=9)
d.line([(120,1060),(500,1048),(880,1066)],fill=(28,34,92),width=16)
a=np.asarray(im.filter(ImageFilter.GaussianBlur(1.2))).astype(float); n=np.asarray(Image.fromarray((rng.random((14,10))*255).astype('uint8')).resize((1000,1400),3)).astype(float)/255; a*=(.90+.12*n)[...,None]
Image.fromarray(a.clip(0,255).astype('uint8')).save('tex/sign.png')
