# TV ekranı: bütöv mənzərə, sınıq matris (ləkə, sütunlar, çat), çatın normal xəritəsi, qutu çapı
import numpy as np, math
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
from scipy import ndimage as nd
import tex as T
W,H=3200,1800; rng=np.random.default_rng(11)
def nz(sc,seed,oct=4,wh=(W,H)):
    r=np.random.default_rng(seed); o=0;a=1;s=0
    for i in range(oct):
        k=sc*2**i; o=o+a*np.asarray(Image.fromarray((r.random((max(2,int(k*wh[1]/wh[0]))+2,k+2))*255).astype('uint8')).resize(wh,3)).astype('f4')/255; s+=a; a*=.5
    return o/s
L=Image.open('tex/land.png').convert('RGB').resize((W,H),3); a=np.asarray(L).astype('f4')/255; a=np.clip(a*1.45,0,None); a=a/(1+.22*a); Y=a.mean(2,keepdims=True); a=np.clip(Y+(a-Y)*1.5,0,1); Image.fromarray((a*255).astype('uint8')).save('tex/tv_ok.png')
CX,CY=.615*W,.43*H
yy,xx=np.mgrid[0:H,0:W].astype('f4'); dx,dy=xx-CX,yy-CY; R=np.hypot(dx,dy); 
im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); wd=Image.new('L',(W,H),0); d2=ImageDraw.Draw(wd)
def ray(a,r0,r1,w,j=.10):
    P=[];r=r0;an=a
    while r<r1: P.append((CX+math.cos(an)*r,CY+math.sin(an)*r)); st=rng.uniform(18,70)*(1+r/600); r+=st; an+=rng.normal(0,j)*st/max(60,r)+ (a-an)*.15
    for i in range(len(P)-1):
        k=i/len(P); d.line([P[i],P[i+1]],fill=255,width=max(1,int(w*(1-.65*k)))); 
    return P
rays=[]; A=np.sort(np.arange(30)/30*2*math.pi+rng.normal(0,.06,30))
for i,q in enumerate(A):
    far=rng.random()<.42; r1=rng.uniform(1500,2600) if far else rng.uniform(260,760); P=ray(q,6,r1,7 if far else 5,.30); rays.append(P)
    if far:
        for _ in range(rng.integers(1,4)):   # forks
            k=rng.integers(len(P)//5,max(len(P)//5+1,len(P)-3)); p=P[k]; an=math.atan2(P[k+1][1]-p[1],P[k+1][0]-p[0])+rng.choice([-1,1])*rng.uniform(.25,.7); n=rng.integers(4,16)
            for _ in range(n):
                q2=(p[0]+math.cos(an)*rng.uniform(25,75),p[1]+math.sin(an)*rng.uniform(25,75)); d.line([p,q2],fill=230,width=2); p=q2; an+=rng.normal(0,.14)
def at(P,r):
    for i in range(len(P)-1):
        r0=math.hypot(P[i][0]-CX,P[i][1]-CY); r1=math.hypot(P[i+1][0]-CX,P[i+1][1]-CY)
        if r0<=r<=r1: k=(r-r0)/(r1-r0+1e-6); return (P[i][0]+(P[i+1][0]-P[i][0])*k,P[i][1]+(P[i+1][1]-P[i][1])*k)
for r in np.cumsum(np.geomspace(16,150,15)):
    for i in range(30):
        if rng.random()>max(.16,.95-r/900): continue
        p,q=at(rays[i],r*rng.uniform(.93,1.07)),at(rays[(i+1)%30],r*rng.uniform(.93,1.07))
        if p and q: m=((p[0]+q[0])/2+rng.normal(0,5),(p[1]+q[1])/2+rng.normal(0,5)); d.line([p,m,q],fill=235,width=3 if r<300 else 2)
ln=np.asarray(im.filter(ImageFilter.GaussianBlur(.8))).astype('f4')/255
lab,n=nd.label(np.asarray(im)<60); amp=np.where(rng.random(n+1)<.9,1,2.2); tx=(rng.normal(0,.030,n+1)*amp)[lab]*np.exp(-R/900); ty=(rng.normal(0,.030,n+1)*amp)[lab]*np.exp(-R/900)
crush=np.exp(-(R/70)**2); tx+=crush*(nz(400,5,2)-.5)*.6; ty+=crush*(nz(400,6,2)-.5)*.6
Image.fromarray((np.clip(np.stack([.5+tx,.5-ty,np.ones_like(tx)],2),0,1)*255).astype('uint8')).save('tex/crack_n.png'); 
white=np.clip(ln*1.0+np.exp(-(R/34)**2)*nz(300,7,2)*1.1,0,1); Image.fromarray((white*255).astype('uint8')).save('tex/crack_l.png')
def broken(seed,sh=1.):
    r=np.random.default_rng(seed); b=a.copy(); 
    # right of the hit: rows torn apart, colours drifting
    for y0 in range(0,H,10):
        if r.random()<.0: pass
    band=(nz(3,seed+1,1,(W,H))>.62)
    s=int(60*sh); m=(xx>CX+30); g=np.roll(b,s,1); g[...,0]=np.roll(b[...,0],s+46,1); g[...,2]=np.roll(b[...,2],s-40,1); b=np.where((m&band)[...,None],g*.8,b)
    col=[(1,.05,.75),(.1,1,.35),(.15,.55,1),(1,1,1),(0,0,0),(0,0,0),(.0,1,1),(1,.85,.1)]
    xs=np.concatenate([CX+r.normal(0,60,16),CX+r.exponential(330,34),CX-r.exponential(160,12)])
    for x in xs:
        x=int(np.clip(x,0,W-20)); w=int(r.choice([3,3,4,6,6,10,22],p=[.25,.2,.2,.15,.1,.07,.03])); c=np.array(col[r.integers(8)],'f4'); y0,y1=(0,int(CY)) if r.random()<.35 else ((int(CY),H) if r.random()<.3 else (0,H)); b[y0:y1,x:x+w]=b[y0:y1,x:x+w]*.12+c*.88*r.uniform(.5,1)
    for _ in range(7): y=int(np.clip(CY+r.normal(0,330),0,H-9)); h=int(r.choice([3,4,8])); b[y:y+h,int(CX):]=b[y:y+h,int(CX):]*.2+np.array(col[r.integers(4)],'f4')*.6
    b[:, W-430:W-150]*=.10; b[:, W-430:W-424]=(.2,.9,1)
    # leaked liquid crystal: black pool with violet rim, crawling along the cracks
    f=np.full((H,W),0.,'f4'); near=np.asarray(im.resize((W//8,H//8)).filter(ImageFilter.GaussianBlur(5)).resize((W,H),3)).astype('f4')/255
    q=1.18-R/(330+520*nz(7,21,5))+near*.85*np.exp(-R/800)+(nz(16,22,5)-.5)*1.1; blob=np.clip((q-.42)/.05,0,1); rim=np.clip((q-.20)/.22,0,1)*(1-blob)
    b=b*(1-.55*rim[...,None])+rim[...,None]*np.array([.20,.04,.42])*.9; b*=(1-blob*.985)[...,None]
    q2=nz(5,33,5)-np.hypot(xx/W,(yy-H)/H)*1.25+.34; b2=np.clip((q2-.42)/.04,0,1); b*=(1-.97*b2)[...,None]
    b=b+white[...,None]*np.array([.75,.85,1.])*.42*np.exp(-R/1300)[...,None]
    return Image.fromarray((np.clip(b,0,1)*255).astype('uint8'))
broken(3).save('tex/tv_br.png'); broken(4,2.6).save('tex/tv_br2.png')
# carton print: middle column only, straps run at the sides
im=Image.new('RGBA',(2048,1400),(0,0,0,0)); d=ImageDraw.Draw(im); O,K=T.O,T.K
f=T.font(190); T.cube(d,560,330,142,O,(110,104,98,255),O); x=765; d.text((x,330),'yük',font=f,fill=K,anchor='lm'); w=d.textlength('yük',font=f); d.ellipse([x+w+15,327,x+w+58,370],fill=O); d.text((x+w+76,330),'az',font=f,fill=K,anchor='lm')
d.rounded_rectangle([420,640,1630,1130],40,outline=O,width=16)
for x in(560,730): d.polygon([(x-62,860),(x,730),(x+62,860)],fill=O); d.rectangle([x-23,858,x+23,1010],fill=O)
d.rectangle([490,1030,800,1050],fill=O); d.text((870,800),'KÖVRƏK',font=T.font(134,800),fill=O,anchor='lm'); d.text((874,975),'DİK SAXLA',font=T.font(98,700),fill=K,anchor='lm')
b=np.asarray(im).copy(); n=np.asarray(Image.fromarray((rng.random((350,512))*255).astype('uint8')).resize((2048,1400),2)).astype(float)/255; b[...,3]=(b[...,3]*np.clip(.74+.5*n,0,1)).astype('uint8'); Image.fromarray(b).save('tex/tvbox.png')
c=Image.new('RGB',(1600,1750),(170,140,105)); c.paste(Image.open('tex/tv_br.png').resize((1600,900)),(0,0)); q=Image.open('tex/tvbox.png').resize((1200,820)); c.paste(q,(200,915),q); c.save('out/t.png')
