# painted textures: vase ornament, carton prints
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math
F='/home/claude/ym/public/fonts/Unbounded.ttf'
def font(s,w=700):
    f=ImageFont.truetype(F,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
# ---- vase: u around, v up. cobalt on porcelain, gold lines
W,H=4096,2048
im=Image.new('RGB',(W,H),(238,236,230)); d=ImageDraw.Draw(im)
gold=Image.new('L',(W,H),0); g=ImageDraw.Draw(gold)
C=(22,48,118); C2=(62,98,170)
def band(v0,v1,c): d.rectangle([0,H*(1-v1),W,H*(1-v0)],fill=c)
def gl(v,t=9): g.rectangle([0,H*(1-v)-t,W,H*(1-v)+t],fill=255)
def buta(cx,cy,s,flip=1,col=C,lw=10):
    pts=[]
    for i in range(80):
        t=i/79*2*math.pi
        r=1; x=math.sin(t)*0.62*math.sin(t/2)**1.1*1.35; y=math.cos(t)*1.0
        x+=0.42*max(0,(y*0.5+0.5))**3
        pts.append((cx+flip*x*s,cy-y*s))
    d.polygon(pts,fill=col)
    pts2=[(cx+(px-cx)*.74,cy+(py-cy)*.74+s*.06) for px,py in pts]; d.polygon(pts2,fill=(238,236,230))
    pts3=[(cx+(px-cx)*.52,cy+(py-cy)*.52+s*.14) for px,py in pts]; d.polygon(pts3,fill=C2)
    for k in range(7):
        a=k/7*2*math.pi; d.ellipse([cx+math.cos(a)*s*.17-s*.05,cy+s*.3+math.sin(a)*s*.17-s*.05,cx+math.cos(a)*s*.17+s*.05,cy+s*.3+math.sin(a)*s*.17+s*.05],fill=(238,236,230))
band(0,.07,C); gl(.075); 
n=28
for i in range(n):
    x=(i+.5)*W/n; y=H*(1-.13); d.polygon([(x-60,H*(1-.085)),(x+60,H*(1-.085)),(x,H*(1-.19))],fill=C2)
gl(.205,5)
n=8
for i in range(n):
    buta((i+.5)*W/n,H*(1-.40),300,1)
    x=i*W/n; y=H*(1-.40)
    for k in range(8):
        a=k/8*2*math.pi; d.ellipse([x+math.cos(a)*70-30,y+math.sin(a)*70-30,x+math.cos(a)*70+30,y+math.sin(a)*70+30],fill=C)
    d.ellipse([x-34,y-34,x+34,y+34],fill=C2)
    for s in(-1,1):
        d.line([(x,y+s*110),(x,y+s*280)],fill=C,width=9)
        for q in range(3):
            for e in(-1,1):
                yy=y+s*(140+q*52); d.ellipse([x+e*34-26,yy-13,x+e*34+26,yy+13],fill=C2)
gl(.595,6); band(.61,.69,C)
n=36
for i in range(n):
    x=(i+.5)*W/n;y=H*(1-.65); d.polygon([(x,y-52),(x+38,y),(x,y+52),(x-38,y)],fill=(238,236,230)); d.ellipse([x-12,y-12,x+12,y+12],fill=C2)
gl(.705,6)
n=20
for i in range(n):
    x=(i+.5)*W/n; d.line([(x,H*(1-.73)),(x,H*(1-.9))],fill=C2,width=8); d.ellipse([x-22,H*(1-.9)-22,x+22,H*(1-.9)+22],fill=C)
gl(.945,8); band(.955,1,C)
arr=np.asarray(im.filter(ImageFilter.GaussianBlur(1.3))).astype(float)
rng=np.random.default_rng(3)
m=np.asarray(Image.fromarray((rng.random((64,128))*255).astype('uint8')).resize((W,H),3)).astype(float)/255
arr*= (0.95+0.07*m)[...,None]
Image.fromarray(arr.clip(0,255).astype('uint8')).save('tex/vase.png'); gold.save('tex/vase_gold.png')
# ---- carton prints (alpha)
def cube(d,cx,cy,s,ct,cl,cr):
    a=s*.866; k=s*.07
    d.polygon([(cx,cy-s),(cx+a,cy-s/2),(cx,cy),(cx-a,cy-s/2)],fill=ct)
    d.polygon([(cx-a,cy-s/2+k),(cx-k*.7,cy+k),(cx-k*.7,cy+s),(cx-a,cy+s/2)],fill=cl)
    d.polygon([(cx+a,cy-s/2+k),(cx+k*.7,cy+k),(cx+k*.7,cy+s),(cx+a,cy+s/2)],fill=cr)
O=(236,48,0,255);K=(32,28,25,255)
def side(name,frag):
    im=Image.new('RGBA',(2048,1400),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=font(230); cube(d,390,470 if frag else 700,170,O,(110,104,98,255),O); y=470 if frag else 700
    x=640; d.text((x,y),'yük',font=f,fill=K,anchor='lm'); w=d.textlength('yük',font=f); d.ellipse([x+w+18,y-4,x+w+70,y+48],fill=O); d.text((x+w+92,y),'az',font=f,fill=K,anchor='lm')
    if frag:
        d.rounded_rectangle([230,830,1820,1200],40,outline=O,width=16)
        d.text((640,1015),'KÖVRƏK',font=font(190,800),fill=O,anchor='lm')
        gx,gy=430,1015
        d.polygon([(gx-75,gy-125),(gx+75,gy-125),(gx+55,gy-10),(gx,gy+30),(gx-55,gy-10)],fill=O); d.rectangle([gx-9,gy+20,gx+9,gy+110],fill=O); d.rectangle([gx-60,gy+100,gx+60,gy+122],fill=O)
        d.line([(gx+15,gy-125),(gx-12,gy-80),(gx+18,gy-55),(gx-2,gy-15)],fill=(200,154,104,255),width=12)
    a=np.asarray(im).copy(); n=np.asarray(Image.fromarray((rng.random((350,512))*255).astype('uint8')).resize((2048,1400),2)).astype(float)/255
    a[...,3]=(a[...,3]*np.clip(.72+.5*n,0,1)).astype('uint8')
    Image.fromarray(a).save(f'tex/{name}.png')
side('logo',False); side('kovrek',True)
