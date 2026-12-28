import numpy as np,subprocess,glob
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=16.0; N=int(SR*DUR); rng=np.random.default_rng(2)
P='sfx/p/'
def load(name,st=1.0,rev=False):
    f=name if '/' in name and name.startswith('mus') else sorted(g for g in glob.glob(P+'**/'+name,recursive=True))[0]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
    if st!=1: n=int(len(a)/st); x=np.arange(n)*st; a=np.c_[np.interp(x,np.arange(len(a)),a[:,0]),np.interp(x,np.arange(len(a)),a[:,1])]
    a=a/(abs(a).max()+1e-9); return a[::-1] if rev else a
def flt(a,k,f): return sosfilt(butter(2,f,k,fs=SR,output='sos'),a,axis=0)
fx=np.zeros((N,2))
def put(t,a,g=1,pan=0,bus=None):
    b=fx if bus is None else bus; i=int(t*SR); 
    if i<0: a=a[-i:]; i=0
    m=min(len(a),len(b)-i)
    if m>0: b[i:i+m]+=a[:m]*g*np.array([min(1,1-pan),min(1,1+pan)])
def noise(d): return rng.normal(0,1,(int(d*SR),2))
IMP=2.292+12/24; FZ=4.875; RW=5.125; S4=7.125; S5=10.375; END=12.54
# --- ambience: sunny flat: air + birds outside the window
air=flt(flt(noise(DUR),'lowpass',420),'highpass',70); fx+=air/abs(air).max()*.035
for t,n,g,p in((.1,'bird-1.mp3',.05,-.7),(7.6,'bird-2.mp3',.05,-.6),(10.5,'bird-4.mp3',.07,-.5),(11.4,'bird-5.mp3',.04,.5)): put(t,flt(load(n),'lowpass',5200),g,p)
# --- S1: porcelain foot rocking on a book, sliding, going over
def ceramic(f0,d=.25,br=1.):
    n=int(d*SR);t=np.arange(n)/SR; s=np.zeros(n)
    for r,a,q in((1,1,.09),(1.58,.7,.07),(2.31,.6,.05),(3.17,.45,.035),(4.42,.3,.022),(5.9,.22,.014)):
        s+=a*br**(r-1)*np.sin(2*np.pi*f0*r*(1+rng.normal(0,.012))*t+rng.uniform(0,6))*np.exp(-t/(q*rng.uniform(.6,1.4)))
    c=rng.normal(0,1,n)*np.exp(-t/.0015)*1.2; s=s+c; s/=abs(s).max(); return np.c_[s,s]
for t,g in((.23,.10),(.47,.13),(.70,.16),(.93,.2),(1.02,.12)): put(t,flt(ceramic(620*rng.uniform(.96,1.05),.2,.5),'lowpass',3800),g,-.05); put(t,load('impactWood_light_00%d.mp3'%rng.integers(0,5),.9),g*1.2,-.05)
put(1.2,load('foley-glass-slide.wav',.8),.12,.1)
wh=load('whoosh-slow-medium.wav',.8); put(1.75,wh,.32,.2)
r=load('riser-1s-strong.wav',.95); put(IMP-len(r)/SR,flt(r,'lowpass',5000),.16)
# --- the smash (built once, reused reversed for the rewind)
D=3.0; sm=np.zeros((int(D*SR),2)); pt=lambda t,a,g,p=0: put(t,a,g,p,sm)
pt(0,load('031-glass-break.wav',.62),.95); pt(.004,load('032-glass-break.wav',.8),.85,.1); pt(0,load('impactPlate_heavy_000.mp3',.8),.8); pt(.006,load('impactPlate_heavy_002.mp3',1.1),.6,-.2); pt(.012,load('impactGlass_heavy_002.mp3',.75),.6,.2)
pt(0,load('impactWood_heavy_001.mp3',.7),.8); pt(0,load('boom-hit-strong.wav',.9),.55); pt(0,load('dishes-3.mp3',.85),.7,-.1); pt(.05,load('dishes-4.mp3',.9),.5,.25)
b=flt(noise(.09),'highpass',2200)*np.exp(-np.arange(int(.09*SR))/SR/.016)[:,None]; pt(0,b/abs(b).max(),.55)
for i in range(150): # shards landing and skittering: dense, thinning out, slightly low-pitched (slow motion)
    t=.03+rng.exponential(.42); 
    if t>2.3: continue
    f=np.exp(rng.uniform(np.log(1100),np.log(5200)))*(1-.12*min(1,t)); g=.30*np.exp(-t/.75)*rng.lognormal(-.4,.6); p=rng.uniform(-.8,.8)
    pt(t,ceramic(f,rng.uniform(.05,.2),.9),min(.34,g),p)
for t,n,g,p in((.34,'impactGlass_light_001.mp3',.3,.5),(.52,'dishes-2.mp3',.3,-.5),(.8,'impactPlate_light_002.mp3',.28,.4),(1.15,'impactGlass_light_003.mp3',.2,-.6),(1.5,'impactPlate_light_004.mp3',.14,.3)): pt(t,load(n,.9),g,p)
ir=noise(.9)*np.exp(-np.arange(int(.9*SR))/SR/.16)[:,None]; ir=flt(ir,'lowpass',6500); ir/=np.sqrt((ir**2).sum(0)).max()
def room(a,w): return a+w*np.c_[fftconvolve(a[:,0],ir[:,0])[:len(a)],fftconvolve(a[:,1],ir[:,1])[:len(a)]]
sm=np.tanh(room(sm,.33)*1.15); put(IMP,sm*np.clip((D-np.arange(len(sm))/SR)/.5,0,1)[:,None],1.0)
# --- freeze + rewind
put(FZ,load('impact-deep-soft.wav',.8),.25)
rv=sm[:int(2.35*SR)][::-1]; k=2.35/1.05; x=np.arange(int(len(rv)/k))*k; rv=np.c_[np.interp(x,np.arange(len(rv)),rv[:,0]),np.interp(x,np.arange(len(rv)),rv[:,1])]; tb=RW+(62-12)/2/24; put(tb-len(rv)/SR,rv,.62)
d=2.0;t=np.arange(int(d*SR))/SR; tape=flt(noise(d),'bandpass',[900,5200])*(.55+.45*np.sign(np.sin(2*np.pi*(17*t+9*t*t))))[:,None]*np.clip(t/.08,0,1)[:,None]*np.clip((d-t)/.1,0,1)[:,None]; put(RW,tape/abs(tape).max(),.075)
w=load('reverse-whoosh-long-strong.wav',.72); put(S4-len(w)/SR,w,.5)
# --- packing
put(S4,load('impact-deep-soft.wav'),.3)
for t,n,s,g,p in((.05,'paper-1.mp3',.8,.32,-.2),(.42,'paper-3.mp3',.85,.26,.2),(.75,'paper-5.mp3',.8,.2,0)): put(S4+t,load(n,s),g,p)
def cb(w=1): # cardboard flap: dull slap + board resonance
    n=int(.28*SR);t=np.arange(n)/SR; s=flt(noise(.28),'lowpass',1500)[:n]*np.exp(-t/.018)[:,None]*2+(np.sin(2*np.pi*128/w*t)*np.exp(-t/.05))[:,None]*.6; return s/abs(s).max()
for t0,g,p in((1.02,.42,-.35),(1.12,.42,.35),(1.42,.6,-.1),(1.54,.66,.1)):
    put(S4+t0+.02,load('foley-card-slide.wav',.8),.12,p); put(S4+t0+.40,cb(1.1),g,p); put(S4+t0+.40,load('impactSoft_medium_00%d.mp3'%rng.integers(0,5)),g*.7,p)
tp=load('props-tape.wav',.95); put(S4+2.02,tp,.75,.0); rp=flt(load('163-paper-tear.wav',1.6),'highpass',900)[:int(.44*SR)]; put(S4+2.02,rp*np.clip((.44-np.arange(len(rp))/SR)/.03,0,1)[:,None],.33,.1)
put(S4+2.50,cb(1.3),.6,.1); put(S4+2.5,load('impactSoft_heavy_001.mp3'),.55)
# --- new home
put(S5-.25,load('whoosh-medium-soft.wav',.85),.35); put(S5+.12,load('impactPlate_light_000.mp3',.75),.30,-.05); put(S5+.12,load('impactWood_medium_001.mp3',.8),.34,-.05); put(S5+.16,ceramic(540,.35,.45),.10)
put(END-.30,load('whoosh-medium-medium.wav',.85),.42); put(END+.1,load('impact-deep-firm.wav',.9),.38); put(END+1.45,load('impactSoft_medium_002.mp3',1.2),.35)
# --- music: thin, muffled before the fall; cut by the smash; comes back in full with the packing
mu=load('mus/797.mp3'); s0=45.05-S4; m=mu[int(s0*SR):int((s0+DUR)*SR)].copy(); m/=np.sqrt((m[int(7.2*SR):int(12*SR)]**2).mean()); T=np.arange(len(m))/SR
lp=flt(m,'lowpass',900); g=lambda pts:np.interp(T,*zip(*pts))[:,None]
mus=lp*g([(0,.0),(.25,1.5),(IMP-.02,1.7),(IMP+.03,.0),(RW,.0),(S4-.1,.9),(S4,0),(DUR,0)])+m*g([(0,0),(S4-.02,0),(S4,1),(DUR-1.4,1),(DUR-.05,0),(DUR,0)])
env=np.sqrt(sosfilt(butter(1,9,'lowpass',fs=SR,output='sos'),(fx**2).mean(1)).clip(0)); duck=1/(1+4.0*env)
mus=mus[:N]
mix=fx*.95+mus*duck[:,None]*.15
mix=np.tanh(mix*1.1); mix/=abs(mix).max()/.9
import wave
with wave.open('out/mix_raw.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
