import numpy as np,subprocess,glob
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=14.17; N=int(SR*DUR); rng=np.random.default_rng(2)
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
S2=2.5; HIT=S2+29/24; SL=S2+38/24; LH=S2+54/24; S3=5.167; S4=8.083; SW=S4+13/24; END=10.333
T=np.arange(N)/SR; env=lambda *p:np.interp(T,*zip(*p))[:,None]
ir=noise(.9)*np.exp(-np.arange(int(.9*SR))/SR/.16)[:,None]; ir=flt(ir,'lowpass',6500); ir/=np.sqrt((ir**2).sum(0)).max()
def room(a,w): return a+w*np.c_[fftconvolve(a[:,0],ir[:,0])[:len(a)],fftconvolve(a[:,1],ir[:,1])[:len(a)]]
# --- rain: two real recordings; outside / through the van doors / behind the window
def bed(n,o=0):
    a=load(n)[int(o*SR):]; a=a/np.sqrt((a**2).mean()); q=int(.6*SR); out=a
    while len(out)<N: f=np.linspace(0,1,q)[:,None]; out=np.concatenate([out[:-q],out[-q:]*np.sqrt(1-f)+a[:q]*np.sqrt(f),a[q:]])
    return np.clip(out[:N],-6,6)
r1=bed('rain-1.mp3',.6); r2=bed('rain-2.mp3',.3); full=r2*.7+r1*.45
drum=flt(flt(bed('rain-2.mp3',2.5),'lowpass',950),'highpass',130)            # drops on the steel roof, heard inside
glass=flt(bed('rain-1.mp3',3),'lowpass',1500)
fx+=full*env((0,.0),(.06,.085),(S2+.9,.085),(HIT,.075),(S3-.02,.07),(S3,.050),(S3+.8,.040),(S3+1.42,.008),(S3+1.6,0),(DUR,0))
fx+=drum*env((0,0),(S3-.01,0),(S3+.02,.030),(S3+1.4,.042),(S4-.03,.036),(S4,0),(DUR,0))
fx+=glass*env((0,0),(S4-.01,0),(S4+.05,.040),(END,.030),(END+.8,.020),(DUR-.8,.016),(DUR,0))
# --- S1: lightning + thunder, drops on cardboard
th=load('146-thunder.wav'); put(.52,th[:int(3.2*SR)]*np.clip((3.2-np.arange(int(3.2*SR))/SR)/1.2,0,1)[:,None],.62); put(.60,load('thunder-1.mp3'),.40,.2)
def cb(w=1,d=.28):
    n=int(d*SR);t=np.arange(n)/SR; s=flt(noise(d),'lowpass',1500)[:n]*np.exp(-t/.018)[:,None]*2+(np.sin(2*np.pi*128/w*t)*np.exp(-t/.05))[:,None]*.6; return s/abs(s).max()
t=.05
while t<S2+.9:
    q=cb(rng.uniform(.5,.9),.07); put(t,flt(q,'lowpass',2600),rng.lognormal(-3.1,.5),rng.uniform(-.6,.6)); t+=rng.exponential(.045)
# --- S2: soaked board folds, slides, box slams into the puddle
for a,n,s,g,p in((-.55,'creak2.mp3',.8,.10,-.2),(.0,'creak1.mp3',.7,.14,0),(.10,'paper-3.mp3',.55,.34,-.1),(.34,'paper-5.mp3',.6,.42,0),(.55,'foley-card-slide.wav',.6,.34,.1),(.70,'cloth3.mp3',.8,.22,.1)): put(S2+a,load(n,s),g,p)
put(S2+.52,cb(1.6),.35); put(HIT-.62,load('whoosh-slow-medium.wav',.8),.26,.1)
D=2.4; sm=np.zeros((int(D*SR),2)); pt=lambda t,a,g,p=0: put(t,a,g,p,sm)
for t,n,s,g,p in((0,'splash-2.mp3',.72,1.,-.1),(.02,'splash-5.mp3',.8,.7,.15),(.0,'boom-hit-strong.wav',.9,.35,0),(0,'impactSoft_heavy_001.mp3',.8,.9,0),(SL-HIT,'splash-3.mp3',.9,.85,.1),(SL-HIT+.01,'splash-2.mp3',.6,.8,.2),(SL-HIT,'impactSoft_heavy_003.mp3',.7,.8,0),
    (SL-HIT+.16,'bookPlace1.mp3',.8,.6,.1),(SL-HIT+.30,'bookPlace2.mp3',.85,.5,.2),(SL-HIT+.40,'bookPlace3.mp3',.8,.45,.1),(SL-HIT+.46,'splash-1.mp3',.9,.35,.1),
    (LH-HIT,'impactPlate_heavy_001.mp3',.8,.42,.4),(LH-HIT+.01,'splash-1.mp3',.8,.6,.4),(LH-HIT+.10,'impactWood_light_002.mp3',.8,.3,.45)): pt(t,load(n,s),g,p)
pt(0,cb(1.8),.9); pt(SL-HIT,cb(2.),.8)
dr=load('drip-2.mp3')[:int(1.2*SR)]; pt(1.0,dr,.12,-.2)
sm=np.tanh(room(sm,.22)*1.05); sm*=np.clip((S3+.06-HIT-np.arange(len(sm))/SR)/.25,0,1)[:,None]; put(HIT,sm,.95)
# --- S3: van doors, straps, bar lock
def steel(f=62,d=.6):
    n=int(d*SR);t=np.arange(n)/SR; s=sum(a*np.sin(2*np.pi*f*r*t+r)*np.exp(-t/q) for r,a,q in((1,1,.16),(2.3,.6,.11),(3.9,.4,.08),(6.1,.25,.05))); s=np.c_[s,s]/2+flt(noise(d),'lowpass',2200)[:n]*np.exp(-t/.02)[:,None]*1.2; return s/abs(s).max()
put(S3+.05,load('148-door-open.wav',.7),.16,-.4); put(S3+.12,load('whoosh-slow-medium.wav',.75),.22,-.3)
v=np.zeros((int(2.6*SR),2)); vt=lambda t,a,g,p=0: put(t,a,g,p,v)
for t,g,p,f in((1.05,.75,-.25,66),(1.38,1.,.2,58)): vt(t,steel(f),g,p); vt(t,load('150-door-close.wav',.72)[int(.24*SR/.72):],g*.9,p); vt(t,load('doorClose_4.mp3',.7)[int(.10*SR):],g*.5,p)
vt(1.62,load('mechanical-latch-heavy.wav',.75),.7,.2); vt(1.70,load('metalLatch.mp3',.8),.6,.2); vt(1.72,load('impactMetal_medium_002.mp3',.7),.3,.2)
vt(2.05,load('mechanical-ratchet-heavy.wav',.9),.28,-.4)
put(S3,room(v,.38),.62)
# --- S4: home: switch, warmth, one far thunder
put(SW-.012,load('click-rocker-firm.wav',.85),.55,.05); put(SW,load('switch12.mp3',.9),.22,.05)
put(S4+.95,flt(load('thunder-1.mp3',.8),'lowpass',260),.30,.3)
put(END-.30,load('whoosh-medium-medium.wav',.85),.30); put(END+.1,load('impact-deep-firm.wav',.9),.34); put(END+1.45,load('impactSoft_medium_002.mp3',1.2),.32)
# --- music: muffled under the storm, thins at the fall, opens up once the doors shut
mu=load('mus/64.mp3'); L=S3+1.40; s0=72.17-L; m=mu[int(s0*SR):int((s0+DUR)*SR)].copy()[:N]; m/=np.sqrt((m[int(7.2*SR):int(12*SR)]**2).mean())
lp=flt(m,'lowpass',1100)
mus=lp*env((0,.5),(.4,1.5),(HIT-.05,1.6),(HIT+.02,1.0),(S3,1.2),(L,1.0),(L+.02,0),(DUR,0))+m*env((0,.15),(HIT-.05,.3),(HIT,.15),(S3,.3),(L-.03,.4),(L+.02,1),(DUR-1.5,1),(DUR-.04,0),(DUR,0))
e=np.sqrt(sosfilt(butter(1,9,'lowpass',fs=SR,output='sos'),(fx**2).mean(1)).clip(0)); duck=1/(1+2.6*e)
mix=fx*.95+mus*duck[:,None]*.15
print('rms fx/mus per part',[(a,round(20*np.log10(np.sqrt((fx[int(a*SR):int(b*SR)]**2).mean())+1e-6),1),round(20*np.log10(.15*np.sqrt((mus[int(a*SR):int(b*SR)]**2).mean())+1e-6),1)) for a,b in((0,2.5),(2.5,3.7),(3.7,5.1),(5.2,6.5),(6.6,8),(8.1,10.3),(10.4,13))])
mix=np.tanh(mix*1.1); mix/=abs(mix).max()/.9
import wave
with wave.open('out/mix_raw.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
