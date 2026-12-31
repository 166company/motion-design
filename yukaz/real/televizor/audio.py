import numpy as np,subprocess,glob,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=348/24; N=int(SR*DUR); rng=np.random.default_rng(2)
P='sfx/p/'
def load(name,st=1.0,rev=False):
    f=name if name.startswith('mus') else sorted(g for g in glob.glob('sfx/p/**/'+name,recursive=True))[0]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
    if st!=1: n=int(len(a)/st); x=np.arange(n)*st; a=np.c_[np.interp(x,np.arange(len(a)),a[:,0]),np.interp(x,np.arange(len(a)),a[:,1])]
    a=a/(abs(a).max()+1e-9); th=np.argmax(abs(a).max(1)>.04); a=a[max(0,th-60):]; return a[::-1] if rev else a
def flt(a,k,f): return sosfilt(butter(2,f,k,fs=SR,output='sos'),a,axis=0)
fx=np.zeros((N,2))
def put(t,a,g=1,pan=0,bus=None):
    b=fx if bus is None else bus; i=int(t*SR)
    if i<0: a=a[-i:]; i=0
    m=min(len(a),len(b)-i)
    if m>0: b[i:i+m]+=a[:m]*g*np.array([min(1,1-pan),min(1,1+pan)])
def noise(d): return rng.normal(0,1,(int(d*SR),2))
S2,S3,S4,END=60/24,118/24,188/24,248/24; HIT,H2,H3=24/24,31/24,33/24
T=np.arange(N)/SR; env=lambda *p:np.interp(T,*zip(*p))[:,None]
def verb(d,lp):
    ir=noise(d*5)*np.exp(-np.arange(int(d*5*SR))/SR/d)[:,None]; ir=flt(ir,'lowpass',lp); return ir/np.sqrt((ir**2).sum(0)).max()
HALL=verb(.20,6000); ROOM=verb(.10,5000)
def room(a,w,ir=HALL): return a+w*np.c_[fftconvolve(a[:,0],ir[:,0])[:len(a)],fftconvolve(a[:,1],ir[:,1])[:len(a)]]
def nrm(a): return a/(abs(a).max()+1e-9)
def cb(w=1.,d=.32): # big hollow carton
    n=int(d*SR);t=np.arange(n)/SR; return nrm(flt(noise(d),'lowpass',1500)[:n]*np.exp(-t/.02)[:,None]*2+(np.sin(2*np.pi*118/w*t)*np.exp(-t/.06))[:,None]*.7)
def panel(f=96,d=.6): # wide thin plastic+metal back slapping air on tiles
    n=int(d*SR);t=np.arange(n)/SR; s=sum(a*np.sin(2*np.pi*f*r*t+r)*np.exp(-t/q) for r,a,q in((1,1,.07),(1.63,.8,.055),(2.4,.6,.05),(3.9,.4,.03),(6.1,.3,.02))); return nrm(np.c_[s,np.roll(s,29)]+flt(noise(d),'lowpass',4200)[:n]*np.exp(-t/.012)[:,None]*1.8)
def shard(f,d=.12):
    n=int(d*SR);t=np.arange(n)/SR; s=sum(a*np.sin(2*np.pi*f*r*(1+rng.normal(0,.01))*t+rng.uniform(0,6))*np.exp(-t/(q*rng.uniform(.6,1.4))) for r,a,q in((1,1,.03),(1.58,.7,.022),(2.31,.5,.016),(3.4,.4,.010))); s=s+rng.normal(0,1,n)*np.exp(-t/.0012); return nrm(np.c_[s,s])
d1=np.zeros((N,2)); P=lambda t,a,g,p=0: put(t,a,g,p,d1)
# S1 door handle, hinge, glass sliding off the door, fall, slam
P(.0,load('doorOpen_1.mp3',.95),.55,.25); P(.05,load('creak3.mp3',.80),.34,-.3); P(.22,load('foley-plastic-slide.wav',.7),.30,0); P(.30,load('foley-glass-slide.wav',.75),.18,.1); P(.60,load('whoosh-medium-medium.wav',.8),.30,0)
sm=np.zeros((int(1.9*SR),2)); q=lambda t,a,g,p=0: put(t,a,g,p,sm)
for n,sp,g,p in(('031-glass-break.wav',.66,.62,.1),('impactGlass_heavy_002.mp3',.7,.75,-.15),('impactGlass_heavy_000.mp3',.85,.6,.2),('impactPlate_heavy_001.mp3',.7,.5,0),('impactPunch_heavy_002.mp3',.7,.8,0),('impactWood_heavy_001.mp3',.65,.55,0),('boom-hit-strong.wav',.95,.45,0)): q(0,load(n,sp),g,p)
q(0,panel(),1.0); b=flt(noise(.06),'highpass',2400)*np.exp(-np.arange(int(.06*SR))/SR/.010)[:,None]; q(0,nrm(b),.5)
for i in range(70):
    t=.02+rng.exponential(.26)
    if t<1.5: q(t,shard(np.exp(rng.uniform(np.log(1900),np.log(6500)))),min(.22,.20*np.exp(-t/.6)*rng.lognormal(-.4,.6)),rng.uniform(-.8,.8))
for t,g in((H2-HIT,.42),(H3-HIT,.36)): q(t,panel(118,.35),g,.2); q(t,load('impactGlass_medium_001.mp3',.9),g*.5,-.2)
q(.55,load('impactGlass_light_002.mp3',.9),.2,.5); P(HIT,sm,1.75); P(HIT+.16,load('doorClose_2.mp3',.8),.22,.2)
w=np.tanh(room(d1,.36)*1.15)*1.25; fx+=w*np.clip((S2+.10-T)/.2,0,1)[:,None]*.95
# S2 broken panel: mains buzz + crackle that follow the flicker
FL=[0,0,0,0,.05,.55,1.0,.25,.0,.0,.7,1.05,.95,.4,.9,1.,1.,.97,1.,1.02,.55,.98,1.,1.,1.,.96,1.,1.,1.03,1.,.7,1.,1.,.98]; pw=np.interp(T-S2,np.arange(34)/24,FL,left=0,right=1.)*np.clip((S3-T)/.08,0,1)*(T>=S2)
bz=sum(a*np.sin(2*np.pi*f*T+f) for f,a in((100,1),(200,.6),(300,.45),(400,.25),(700,.14),(1100,.07))); bz=flt(np.c_[bz,np.roll(bz,40)],'highpass',90); d2=nrm(bz)*(pw*.075)[:,None]
put(S2+.02,load('click-rocker-firm.wav',.85),.42,.1,d2); el=load('electric-1.mp3',.9); put(S2+.19,flt(el,'bandpass',(300,7000))[:int(.30*SR)],.30,-.1,d2); put(S2+.42,flt(el,'bandpass',(300,7000))[int(.2*SR):int(.62*SR)],.26,.15,d2)
for f in(5,6,10,13,20,30): put(S2+f/24,flt(shard(rng.uniform(2500,5000),.05),'highpass',1500),.16,rng.uniform(-.5,.5),d2)
put(S2+.20,load('impact-deep-soft.wav',.8),.40,0,d2); fx+=room(d2,.22,ROOM)
# S3 packing
d3=np.zeros((N,2)); P=lambda t,a,g,p=0: put(S3+t,a,g,p,d3)
for t,p in((.44,-.5),(.60,.5)): P(t-.20,load('foley-fabric-slide.wav',1.1),.16,p); P(t-.02,load('impactSoft_medium_00%d.mp3'%(2 if p<0 else 4),1.05),.55,p); P(t-.02,flt(noise(.05),'bandpass',(500,3000))*np.exp(-np.arange(int(.05*SR))/SR/.012)[:,None],.10,p)
sl=load('foley-card-slide.wav',.62); P(.68,sl,.55,0); P(.80,load('foley-paper-slide.wav',.7),.40,.1); P(1.33,cb(1.35),.85); P(1.33,load('impactSoft_heavy_001.mp3',.8),.7); P(1.36,load('impactWood_medium_001.mp3',.6),.18)
for i,p in((0,-.4),(1,.4)): P(1.50+.16*i,load('clothBelt.mp3' if i==0 else 'clothBelt2.mp3',.95),.50,p); P(1.52+.16*i,load('foley-fabric-slide.wav',.9),.22,p); P(2.03+.14*i,load('mechanical-ratchet-heavy.wav',1.0+.06*i),.50,p); P(2.06+.14*i,load('click-latch-firm.wav',.9),.34,p)
fx+=room(d3,.22,ROOM)*np.clip((S4+.05-T)/.15,0,1)[:,None]
# S4 remote click, the set wakes, calm
d4=np.zeros((N,2)); put(S4+.24,load('click-button-firm.wav',.8),.50,.15,d4); put(S4+.32,load('impact-deep-soft.wav',.9),.28,0,d4); lap=flt(flt(noise(DUR)[:N],'lowpass',900),'highpass',160); lap=nrm(lap)*(.45+.55*np.clip(np.sin(2*np.pi*.42*(T-S4)),0,1))[:,None]; d4+=lap*.045*env((0,0),(S4+.35,0),(S4+.8,1),(END,1),(END+.8,0),(DUR,0)); fx+=room(d4,.25,ROOM)*1.7
put(S4-.16,load('whoosh-slow-soft.wav',1.),.22); put(END-.26,load('whoosh-medium-soft.wav',.85),.26); put(END+.1,load('impact-deep-firm.wav',.9),.30); put(END+1.45,load('impactSoft_medium_002.mp3',1.2),.28)
fx+=flt(noise(DUR)[:N],'lowpass',500)*.0025*env((0,1),(S4,1),(END,.5),(DUR,0))
# music: a beat lands on S3
B=.6966; st=39.64; k=np.ceil(S3/B); s0=st+k*B-S3; mu=load('mus/767.mp3'); raw=0
m=mu[int(s0*SR):int((s0+DUR)*SR)].copy()[:N]; m=np.r_[m,np.zeros((N-len(m),2))]; m/=np.sqrt((m[int(S3*SR):int(12*SR)]**2).mean()); m=m-.35*flt(m,'lowpass',90); lp=flt(m,'lowpass',850)
mus=lp*env((0,.50),(HIT-.05,.58),(HIT+.02,.12),(S2-.1,.55),(S3-.1,.9),(S3,0),(DUR,0))+m*env((0,.35),(HIT-.05,.4),(HIT+.02,.05),(S2,.22),(S3-.12,.30),(S3-.02,1),(DUR-1.6,1),(DUR-.04,0),(DUR,0))
e=np.sqrt(sosfilt(butter(1,9,'lowpass',fs=SR,output='sos'),(fx**2).mean(1)).clip(0)); duck=1/(1+2.4*e)
mix=fx*.95+mus*duck[:,None]*.155
print('mus start',s0,len(mu)/SR,[(a,round(20*np.log10(np.sqrt((fx[int(a*SR):int(b*SR)]**2).mean())+1e-6),1),round(20*np.log10(.155*np.sqrt((mus[int(a*SR):int(b*SR)]**2).mean())+1e-6),1)) for a,b in((0,.95),(1,1.6),(2.5,3.4),(3.5,4.8),(5,7.6),(7.9,10.2),(10.5,14))])
mix=np.tanh(mix*1.1); mix/=abs(mix).max()/.9
import wave
with wave.open('out/mix_raw.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
