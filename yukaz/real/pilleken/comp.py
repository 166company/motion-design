import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
RW_=int(os.environ.get('SRC','648')); F='/home/claude/ym/public/fonts/Unbounded.ttf'; W,H=1080,1920; FPS=24
_f={}
def font(s,w):
    if (s,w) not in _f:
        f=ImageFont.truetype(F,s); f.set_variation_by_axes([w]); _f[(s,w)]=f
    return _f[(s,w)]
# ---- edit list
E=[('s1',i) for i in range(54)]+[('s2',i) for i in range(60)]+[('s3',i) for i in range(62)]+[('s4',i) for i in range(62)]
C=[0]+[i for i in range(1,len(E)) if E[i][0]!=E[i-1][0]]
END=len(E); TOT=END+104
OR=(255,76,0); WH=(255,255,255)
o3=lambda k:1-(1-max(0,min(1,k)))**3
import json; GEO=json.load(open('out/geo.json')); S2,S3,S4=C[1:4]; IM=S2+max(GEO['s2'],key=lambda o:o['a'])['f']; HT=[(o['f'],o['a']) for o in GEO['s1']]+[(S2+o['f'],o['a']) for o in GEO['s2']]
# text: (in,out,[(line,colour)],sub,y,where the shade sits)
TX=[(-6,S2-7,[('5-ci mərtəbə.',WH),('Lift işləmir.',WH)],None,276,'t'),
    (IM+7,S3-8,[('Bir səhv addım.',WH),('Texnika getdi.',WH)],'Pilləkən ağır yükü bağışlamır',276,'t'),
    (S3+5,S4-8,[('Biz endiririk.',WH),('Pillə-pillə.',WH)],'Örtük, kəmər və pulsuz sığorta ilə',1150,'b'),
    (S4+4,END-3,[('Sağ-salam',WH),('yerində.',WH)],None,242,'t')]
def line(lay,x,y,s,f,col,k,out=0):
    """masked rise per line"""
    if k<=0: return
    h=int(f.size*1.34); w=int(f.getlength(s))+30; t=Image.new('RGBA',(w,h),(0,0,0,0)); dy=(1-o3(k))*h*1.05-out*h*.35
    d=ImageDraw.Draw(t); ac=s[-1] in'.?' and col==WH and f.size>60; d.text((8,int(f.size*1.02+dy)),s[:-1] if ac else s,font=f,fill=(*col,255),anchor='ls')
    if ac: d.text((8+f.getlength(s)-f.getlength(s[-1]),int(f.size*1.02+dy)),s[-1],font=f,fill=(*OR,255),anchor='ls')
    if out>0: t.putalpha(t.getchannel('A').point(lambda a:int(a*(1-out))))
    lay.alpha_composite(t,(int(x-8),int(y)))
def fade(lay,x,y,s,f,col,k,dy=18):
    if k<=0: return
    k=o3(k); ImageDraw.Draw(lay).text((x,y+(1-k)*dy),s,font=f,fill=(*col,int(255*k)),anchor='ls') if k>=1 else lay.alpha_composite(_t(lay.size,x,y+(1-k)*dy,s,f,col,k))
def _t(sz,x,y,s,f,col,k):
    t=Image.new('RGBA',sz,(0,0,0,0)); ImageDraw.Draw(t).text((x,y),s,font=f,fill=(*col,int(255*k)),anchor='ls'); return t
yy,xx=np.mgrid[0:H,0:W].astype('f4'); VIG=1-.20*np.clip((((xx-W/2)/(W*.78))**2+((yy-H/2)/(H*.66))**2),0,1.6)**1.4
TOP=np.clip(1-(yy-260)/640,0,1)**1.2; BOT=np.clip((yy-980)/330,0,1)
rng=np.random.default_rng(1); GR=[np.asarray(Image.fromarray(rng.normal(128,38,(H*2//3+40,W*2//3+40)).clip(0,255).astype('uint8')).resize((W+60,H+60),3)).astype('f4')/128-1 for _ in range(5)]
cache={}
def src(s,i):
    p=f'out/{s}_{RW_}/{i:04d}.png'
    if not os.path.exists(p):
        fs=sorted(os.listdir(f'out/{s}_{RW_}')); p=f'out/{s}_{RW_}/'+min(fs,key=lambda q:abs(int(q[:4])-i))
    im=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,70,2))
    return im
def grade(im,n,dark=0.,rew=0.,mode='',sh=TOP):
    a=np.asarray(im).astype('f4')/255
    sm=im.resize((W//6,H//6),3); b=np.asarray(sm).astype('f4')/255; l=b.max(2,keepdims=True); b=b*np.clip((l-.74)/.24,0,1)
    g=sum(np.asarray(Image.fromarray((b*255).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)).resize((W,H),2)).astype('f4')/255 for r in(5,18))
    a=1-(1-a)*(1-np.clip(g*np.array([1,.86,.66])*.20,0,1))
    Y=(a*[.2126,.7152,.0722]).sum(2,keepdims=True); a=Y+(a-Y)*(1.17 if not rew else .72)            # saturation
    a=a*(1-.10*(1-Y))*[1.012,1.0,.985]+np.array([-.004,.0,.010])*(1-Y); a=np.clip(a,0,1); a=a*a*(3-2*a)*.42+a*.58   # filmic S + split tone
    if rew: # playback look while the time runs back
        k=int(5*rew); a=np.stack([np.roll(a[...,0],k,1),a[...,1],np.roll(a[...,2],-k,1)],2); a*=(1-.07*rew*((yy.astype(int)//4)%2))[...,None]
        by=(n*173)%(H+300)-150; a+=(.10*rew*np.exp(-((yy-by)/46)**2))[...,None]
    if mode=='s3': a=1-(1-a.clip(0,1))**1.38
    m=(np.clip((a[...,0]-a[...,1]-.42)/.18,0,1)*np.clip((.45-a[...,2])/.2,0,1)) if mode=='s3' else 0*a[...,0]; a[...,1]+=m*.12*a[...,0]   # print/tape red → brand orange
    hl=np.clip((a.min(2)-.62)/.25,0,1) if 0 else 0   # lights stay lights under the title shade
    a*=VIG[...,None]; a*=(1-.60*sh*dark*(1-.85*hl))[...,None]
    gr=GR[n%5]; ox,oy=(n*37)%60,(n*53)%60; a+=(gr[oy:oy+H,ox:ox+W]*.016)[...,None]
    return Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'))
def cube(d,x,y,s,a,b,c):
    q=s*.866;k=s*.07; d.polygon([(x,y-s),(x+q,y-s/2),(x,y),(x-q,y-s/2)],fill=a); d.polygon([(x-q,y-s/2+k),(x-k,y+k),(x-k,y+s),(x-q,y+s/2)],fill=b); d.polygon([(x+q,y-s/2+k),(x+k,y+k),(x+k,y+s),(x+q,y+s/2)],fill=c)
def lock(lay,x,y,sz,k=1):
    t=Image.new('RGBA',lay.size,(0,0,0,0)); d=ImageDraw.Draw(t); f=font(sz,600); s=sz*.62; cube(d,x+s*.87,y,s,OR,(170,164,158),OR); x+=s*2+sz*.12; d.text((x,y),'yük',font=f,fill=WH,anchor='lm'); w=f.getlength('yük'); r=sz*.11; d.ellipse([x+w+r*.9,y+sz*.02,x+w+r*2.9,y+sz*.02+2*r],fill=OR); d.text((x+w+r*3.9,y),'az',font=f,fill=WH,anchor='lm')
    if k<1: t.putalpha(t.getchannel('A').point(lambda a:int(a*k)))
    lay.alpha_composite(t)
def shadowed(base,lay):
    al=lay.getchannel('A').resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(7)).resize((W,H)).point(lambda a:int(a*.55)); sh=Image.new('RGBA',(W,H),(12,8,5,0)); sh.putalpha(al)
    b=base.convert('RGBA'); b.alpha_composite(sh); b.alpha_composite(lay); return b.convert('RGB')
PHONE='<svg/>'
endbg=None
PF=None
def dust(im,n):
    """plaster dust kicked up where the machine strikes: soft lit puffs that swell and thin out"""
    global PF
    if n>=S3: return im
    if PF is None:
        r=np.random.default_rng(8); PF=[]; q=np.hypot(*np.mgrid[-1:1:256j,-1:1:256j])
        for i in range(8):
            f=sum(np.asarray(Image.fromarray((r.random((k,k))*255).astype('uint8')).resize((256,256),3)).astype('f4')/255*w for k,w in((5,.5),(11,.3),(25,.2))); PF.append(Image.fromarray((np.clip((f-.34)*2.2,0,1)*np.clip(1-q,0,1)**1.1*255).astype('uint8')))
    A=np.zeros((H//4,W//4),'f4'); s,i=E[n]
    for o in GEO[s]:
        d=i-o['f']
        if d<0: continue
        x,y,z=o['P'][i]; r=np.random.default_rng(int(o['t']*100)); m=min(1,o['a']/276); sc=1080/z*.9
        for k in range(26):
            an=r.uniform(-.3,3.45); g=1-np.exp(-d/9); R=(.05+.16*g*r.uniform(.6,1.3))*sc*m**.5; px=x+np.cos(an)*g*.34*sc*r.uniform(.2,1)*m; py=y-np.sin(an)*g*.16*sc*r.uniform(.1,1)*m-d*.5
            t=PF[(k*3)%8].rotate(r.uniform(0,360)+d*.8).resize((max(4,int(R/2)),max(4,int(R/2*.8)))); T=Image.new('L',(W//4,H//4)); T.paste(t,(int(px/4-t.size[0]/2),int(py/4-t.size[1]/2))); al=(1.0 if s=='s2' else .18)*m*min(1,(d+1)/2)*np.exp(-d/17); A=1-(1-A)*(1-np.asarray(T).astype('f4')/255*al)
    if A.max()<.004: return im
    A=np.asarray(Image.fromarray(A).resize((W,H),2))[...,None].clip(0,.75); a=np.asarray(im).astype('f4'); return Image.fromarray((a*(1-A)+np.array([222,213,198],'f4')*A).clip(0,255).astype('uint8'))
def frame(n):
    global endbg
    if n<END:
        s,i=E[n]; rew=0
        im=src(s,i); act=[t for t in TX if t[0]<=n<t[1]+8]; dk=max([min(1,(n-t[0])/8)*(1-max(0,(n-t[1])/8)) for t in act]+[0])
        # camera kick + flash on impact, light sweep at the cut to packing
        kk=max([(h+7-n)/7*min(1,a/276)**1.5 for h,a in HT if h<=n<h+7]+[0])
        if kk>0: k=kk; z=1+.020*k; w,h=int(W*z),int(H*z); im=im.resize((w,h),3); dx=int((w-W)/2+5*k*np.sin(n*5)); dy=int((h-H)/2+4*k*np.cos(n*7)); im=im.crop((dx,dy,dx+W,dy+H))
        im=dust(im,n); out=grade(im,n,(.25 if s!='s3' else 0)+(.75 if s!='s3' else 1)*dk,rew,s,BOT if s=='s3' else TOP)
        lay=Image.new('RGBA',(W,H),(0,0,0,0))
        for a,b,ls,sub,y,_w in act:
            o=max(0,(n-b)/8); fz=min(36,int(36*836/font(36,500).getlength(sub or 'a')))
            fs=min(96,int(96*836/max(font(96,700).getlength(t) for t,_ in ls)))
            for j,(t,c) in enumerate(ls): line(lay,90,y,t,font(fs,700),c,(n-a-j*3)/13,o); y+=122
            if sub and o==0: fade(lay,92,y+58,sub,font(fz,500),WH,(n-a-8)/10)
            elif sub: lay.alpha_composite(_t((W,H),92,y+58,sub,font(fz,500),WH,1-o))
        return shadowed(out,lay)
    m=n-END
    if endbg is None:
        g=src('s4',61); endbg=g.resize((270,480)).filter(ImageFilter.GaussianBlur(9)).resize((W,H),3)
    z=1+.0006*m; w,h=int(W*z),int(H*z); bg=endbg.resize((w,h),2).crop(((w-W)//2,(h-H)//2,(w-W)//2+W,(h-H)//2+H)); a=np.asarray(grade(bg,n)).astype('f4')
    k=o3(m/10); tint=np.array([26,18,13],'f4'); mixk=(.72*k)*(1-.22*np.exp(-(((xx-W*.95)/520)**2+((yy-H*.15)/620)**2)))[...,None]; a=a*(1-mixk)+tint*mixk; out=Image.fromarray(a.clip(0,255).astype('uint8'))
    if m<6: out=Image.blend(grade(src('s4',61),n,.35),out,o3(m/6))
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); lock(lay,90,470,56,o3((m-5)/10) if m>5 else 0)
    for j,(t,c) in enumerate((('Lift yoxdur?',WH),('Biz varıq.',OR))): line(lay,90,590+j*140,t,font(108,700),c,(m-8-j*5)/14)
    fade(lay,92,980,'Yükünüz bizə əmanət!',font(40,500),WH,(m-28)/10)
    p=(m-34)/12
    if p>0:
        k=o3(p); t=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(t); y=1040+int((1-k)*36); d.rounded_rectangle([90,y,90+800,y+134],67,fill=(*OR,255)); d.ellipse([106,y+16,208,y+118],fill=(255,255,255,255))
        # handset
        hs=Image.new('RGBA',(400,400),(0,0,0,0)); q=ImageDraw.Draw(hs); q.arc([70,-60,330,300],35,145,fill=(*OR,255),width=52); q.rounded_rectangle([62,150,140,250],26,fill=(*OR,255)); q.rounded_rectangle([260,150,338,250],26,fill=(*OR,255)); hs=hs.rotate(-45,resample=3,center=(200,200)).resize((84,84),3); t.alpha_composite(hs,(115,y+25))
        d.text((240,y+67),'050 209 62 99',font=font(60,700),fill=(255,255,255,255),anchor='lm')
        if k<1: t.putalpha(t.getchannel('A').point(lambda v:int(v*k)))
        lay.alpha_composite(t)
    fade(lay,92,1246,'Zəng edin və ya WhatsApp-da yazın',font(36,500),WH,(m-42)/10); fade(lay,92,1296,'Qiymət təklifi pulsuzdur',font(36,500),WH,(m-45)/10)
    fade(lay,92,1408,'yuk.az   ·   7/24   ·   Bütün Azərbaycan üzrə',font(28,500),(255,190,160),(m-50)/10)
    b=out.convert('RGBA'); b.alpha_composite(lay); return b.convert('RGB')
if __name__=='__main__':
    print('cuts',C,'end',END,'total',TOT,TOT/FPS)
    if sys.argv[1]=='all':
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i','out/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest','out/reel.mp4'],stdin=subprocess.PIPE)
        for n in range(TOT):
            p.stdin.write(frame(n).tobytes())
            if n%40==0: print(n,flush=True)
        p.stdin.close(); p.wait(); print('OK')
    elif sys.argv[1]=='cover':
        c,f=os.environ.get('CV','s2:12').split(':'); n0=(0 if c=='s1' else S2)+int(f); g=grade(dust(src(c,int(f)),n0),3,.9,mode=c); a=np.asarray(g).astype('f4'); a*=(1-.40*np.clip(1-abs(yy-600)/430,0,1))[...,None]; lay=Image.new('RGBA',(W,H),(0,0,0,0)); lock(lay,90,452,46)
        for j,t in enumerate(('Lift','işləmir?')): line(lay,90,490+j*120,t,font(104,700),WH,2)
        shadowed(Image.fromarray(a.clip(0,255).astype('uint8')),lay).save('out/cover.jpg',quality=94)
    else:
        for n in map(int,sys.argv[1].split(',')): frame(n).save(f'out/c{n:03d}.png')
