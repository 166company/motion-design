# telefon ekranları, əllə yazılmış etiketlər, qutu çapı ("Şarj cihazı hansı qutuda?")
import tex as T, numpy as np, math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
U=T.font; FN='/home/claude/fnt/'
class Hand:
    """Caveat Brush = latin + latin-ext subsets: pick per character, slight per-glyph wobble like a real marker"""
    def __init__(s,sz,fam='caveat-brush'):
        s.f=[]
        for sub in('latin','latin-ext'):
            p=f'{FN}{fam}/package/files/{fam}-{sub}-400-normal.woff2'; t=TTFont(p); t.flavor=None; q=f'{FN}{fam}-{sub}.ttf'; t.save(q); s.f.append((set(t.getBestCmap()),ImageFont.truetype(q,sz)))
        s.sz=sz
    def draw(s,im,x,y,txt,col,rng,cx=None,sp=0):
        fs=[next(f for c,f in s.f if ord(ch) in c) for ch in txt]; w=sum(f.getlength(ch)+sp for f,ch in zip(fs,txt))
        if cx is not None: x=cx-w/2
        for f,ch in zip(fs,txt):
            t=Image.new('L',(s.sz*2,s.sz*2)); ImageDraw.Draw(t).text((s.sz//2,int(s.sz*1.4)),ch,font=f,fill=255,anchor='ls'); t=t.rotate(rng.normal(0,1.5),center=(s.sz*.8,s.sz),resample=3)
            im.paste(Image.new('RGB',t.size,col),(int(x-s.sz//2),int(y-s.sz*1.4+rng.normal(0,s.sz*.012))),t); x+=f.getlength(ch)+sp
        return w
def label(name,txt,sub=None,sz=300):
    rng=np.random.default_rng(len(txt)*7+ord(txt[0])); W,H=1560,840; im=Image.new('RGB',(W,H),(244,241,233)); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,150],fill=(240,60,0)); f=U(74,700); d.text((70,76),'yük',font=f,fill=(255,255,255),anchor='lm'); w=d.textlength('yük',font=f); d.ellipse([70+w+9,80,70+w+27,98],fill=(255,255,255)); d.text((70+w+36,76),'az',font=f,fill=(255,255,255),anchor='lm'); d.text((W-70,78),'OTAQ / QUTU',font=U(40,500),fill=(255,226,210),anchor='rm')
    for y in((738,) if sub else (640,)): d.line([(80,y),(W-80,y)],fill=(190,184,172),width=4)
    h=Hand(sz)
    while True:
        t=Image.new('RGB',(10,10)); w=h.draw(t,0,0,txt,(0,0,0),rng,sp=6)
        if w<W-170: break
        sz-=10; h=Hand(sz)
    h.draw(im,0,490 if sub else 560,txt,(24,26,38),rng,cx=W/2,sp=6)
    if sub: Hand(130).draw(im,0,668,sub,(24,26,38),rng,cx=W/2,sp=2)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(1.1))).astype('f4'); n=np.asarray(Image.fromarray((rng.random((210,390))*255).astype('uint8')).resize((W,H),3)).astype('f4')/255; a*=(.95+.08*n)[...,None]; Image.fromarray(a.clip(0,255).astype('uint8')).save(f'tex/lb_{name}.png')
label('metbex','MƏTBƏX'); label('usaq','UŞAQ OTAĞI'); label('yataq','YATAQ OTAĞI'); label('ilk','İLK GÜN','şarj, açar, çay',290); label('kitab','KİTABLAR')
def scr(name,clock,chg):
    W,H=1080,2280; yy,xx=np.mgrid[0:H,0:W].astype('f4'); g=np.exp(-(((xx-W*.8)/700)**2+((yy-H*.9)/900)**2))[...,None]; g2=np.exp(-(((xx-W*.1)/800)**2+((yy-H*.35)/800)**2))[...,None]
    a=np.array([10,13,22])+g*(np.array([20,62,58]) if chg else np.array([52,26,40]))+g2*(np.array([14,34,52]) if chg else np.array([22,28,62])); im=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im); WH=(245,246,250)
    d.text((W/2,420),clock,font=U(250,500),fill=WH,anchor='mm'); d.ellipse([W/2-22,58,W/2+22,102],fill=(0,0,0))
    d.text((90,82),clock,font=U(42,500),fill=WH,anchor='lm'); col=(70,220,120) if chg else (255,52,40); p=.64 if chg else .03
    bx,by=W-170,60; d.rounded_rectangle([bx,by,bx+84,by+44],12,outline=WH,width=5); d.rounded_rectangle([bx+9,by+9,bx+9+max(12,66*p),by+35],5,fill=col); d.rounded_rectangle([bx+88,by+14,bx+95,by+30],3,fill=WH)
    cy=1120
    if chg:
        d.arc([240,cy-300,840,cy+300],0,360,fill=(38,58,60),width=46); d.arc([240,cy-300,840,cy+300],-90,-90+360*p,fill=col,width=46); d.text((W/2,cy+30),'64%',font=U(138,700),fill=WH,anchor='mm'); q=[(18,-62),(-34,10),(-4,10),(-18,62),(34,-12),(4,-12)]; d.polygon([(W/2+x*1.3,cy-150+y*1.3) for x,y in q],fill=col); d.text((W/2,cy+440),'Şarj olunur',font=U(84,600),fill=WH,anchor='mm')
    else:
        d.rounded_rectangle([170,cy-230,850,cy+150],70,outline=WH,width=24); d.rounded_rectangle([870,cy-110,912,cy+30],16,fill=WH); d.rounded_rectangle([222,cy-178,290,cy+98],22,fill=col); d.text((W/2+40,cy-38),'3%',font=U(220,800),fill=col,anchor='mm'); d.text((W/2,cy+290),'Batareya bitir',font=U(96,700),fill=WH,anchor='mm'); d.text((W/2,cy+420),'Şarj cihazını qoşun',font=U(58,500),fill=(190,194,206),anchor='mm')
    d.rounded_rectangle([W/2-160,H-60,W/2+160,H-48],6,fill=(200,200,210)); im.save(f'tex/{name}.png')
scr('ph_low','23:47',False); scr('ph_chg','22:10',True)
# carton print: logo in the upper third so the sticker has room
im=Image.new('RGBA',(2048,1400),(0,0,0,0)); d=ImageDraw.Draw(im); rng=np.random.default_rng(5); O,K=T.O,T.K; f=U(190); T.cube(d,560,270,140,O,(110,104,98,255),O); x=765; d.text((x,270),'yük',font=f,fill=K,anchor='lm'); w=d.textlength('yük',font=f); d.ellipse([x+w+15,267,x+w+58,310],fill=O); d.text((x+w+76,270),'az',font=f,fill=K,anchor='lm')
b=np.asarray(im).copy(); n=np.asarray(Image.fromarray((rng.random((350,512))*255).astype('uint8')).resize((2048,1400),2)).astype(float)/255; b[...,3]=(b[...,3]*np.clip(.74+.5*n,0,1)).astype('uint8'); Image.fromarray(b).save('tex/logo2.png')
c=Image.new('RGB',(1900,1350),(150,120,90)); 
for i,n in enumerate(('metbex','usaq','yataq','ilk','kitab')): c.paste(Image.open(f'tex/lb_{n}.png').resize((620,334)),(20+(i%2)*640,20+(i//2)*350))
for i,n in enumerate(('ph_low','ph_chg')): c.paste(Image.open(f'tex/{n}.png').resize((300,633)),(1300+i*305,20))
c.save('out/t.png')
