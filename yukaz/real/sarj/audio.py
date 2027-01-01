import numpy as np,subprocess,glob
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=350/24; N=int(SR*DUR); rng=np.random.default_rng(5)
def load(name,st=1.0,rev=False,trim=True):
    f=name if name.startswith('mus') else sorted(glob.glob('sfx/p/**/'+name,recursive=True))[0]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
    if st!=1: n=int(len(a)/st); x=np.arange(n)*st; a=np.c_[np.interp(x,np.arange(len(a)),a[:,0]),np.interp(x,np.arange(len(a)),a[:,1])]
    a=a/(abs(a).max()+1e-9)
    if trim: th=np.argmax(abs(a).max(1)>.04); a=a[max(0,th-60):]
    return a[::-1] if rev else a
def flt(a,k,f): return sosfilt(butter(2,f,k,fs=SR,output='sos'),a,axis=0)
fx=np.zeros((N,2))
def put(t,a,g=1,pan=0,bus=None):
    b=fx if bus is None else bus; i=int(t*SR)
    if i<0: a=a[-i:]; i=0
    m=min(len(a),len(b)-i)
    if m>0: b[i:i+m]+=a[:m]*g*np.array([min(1,1-pan),min(1,1+pan)])
def noise(d): return rng.normal(0,1,(int(d*SR),2))
S2,S3,S4,END=54/24,120/24,192/24,250/24
T=np.arange(N)/SR; env=lambda *p:np.interp(T,*zip(*p))[:,None]
def verb(d,lp):
    ir=noise(d*5)*np.exp(-np.arange(int(d*5*SR))/SR/d)[:,None]; ir=flt(ir,'lowpass',lp); return ir/np.sqrt((ir**2).sum(0)).max()
HALL=verb(.16,5000); ROOM=verb(.09,5000)
def room(a,w,ir=HALL): return a+w*np.c_[fftconvolve(a[:,0],ir[:,0])[:len(a)],fftconvolve(a[:,1],ir[:,1])[:len(a)]]
def nrm(a): return a/(abs(a).max()+1e-9)
def cb(w=1.,d=.32):
    n=int(d*SR);t=np.arange(n)/SR; return nrm(flt(noise(d),'lowpass',1500)[:n]*np.exp(-t/.02)[:,None]*2+(np.sin(2*np.pi*118/w*t)*np.exp(-t/.06))[:,None]*.7)
def fade(a,d,o=.03): a=a[:int(d*SR)].copy(); k=int(o*SR); a[-k:]*=np.linspace(1,0,k)[:,None]; return a
bed=lambda:flt(noise(DUR)[:N],'lowpass',420)
# S1: phone buzzing on a hollow box, twice; box resonates
d=np.zeros((N,2)); P=lambda t,a,g,p=0: put(t,a,g,p,d)
vb=load('phone-vibrate-table.wav'); print('vib',len(vb)/SR)
box=lambda a:a+1.1*flt(flt(a,'lowpass',420),'highpass',90)
for t,L in((.0,.46),(.62,.50)): P(t,fade(box(vb),L,.06),.95); P(t,cb(1.2)*.5,.28)
P(.30,load('whoosh-slow-soft.wav',.9),.20,-.2); P(1.62,load('digital-signal-drop.wav',1.)*0,0)
fx+=room(d,.25)*np.clip((S2+.05-T)/.1,0,1)[:,None]
# S2: torch click, rummaging, two whips, torch dies
d=np.zeros((N,2)); P=lambda t,a,g,p=0: put(S2+t,a,g,p,d)
P(.0,load('mechanical-switch-heavy.wav',1.0),.60); P(.12,load('metalPot2.mp3',.85),.42,-.3); P(.34,load('metalPot1.mp3',1.0),.26,-.1); P(.20,load('foley-paper-slide.wav',.9),.30,.2); P(.52,load('paper-2.mp3',.9),.22,-.2)
P(18/24-.03,load('whoosh-fast-soft.wav',.85),.42,0); P(25/24,load('bookPlace2.mp3',.85),.60,.1); P(1.24,load('bookFlip2.mp3',1.),.42,-.1); P(1.42,load('bookPlace1.mp3',.95),.42,.2)
P(39/24-.03,load('whoosh-fast-soft.wav',.78),.42,.1); P(46/24,load('foley-fabric-slide.wav',.9),.42,0); P(2.02,load('cloth2.mp3',.9),.38,.1)
for f,g in((56,.34),(58,.22),(61,.40),(62,.2),(64,.62)): P(f/24-.01,load('mechanical-switch-light.wav',.9+.03*(f%3)),g,.1)
fx+=room(d,.28)*np.clip((S3+.02-T)/.05,0,1)[:,None]
# S3: charger lands on cloth, flaps, tape, label
d=np.zeros((N,2)); P=lambda t,a,g,p=0: put(S3+t,a,g,p,d)
P(.0,load('whoosh-fast-soft.wav',1.1),.12); P(.235,load('impactSoft_medium_003.mp3',1.25),.60); P(.24,load('foley-plastic-touch.wav',.95),.50,.1); P(.39,load('plastic-2.mp3',1.1),.22,.2); P(.50,load('foley-fabric-touch.wav',1.),.25)
for t,p,w in((.78,-.4,1.),(.86,.4,1.05),(1.10,0,1.2),(1.20,0,1.1)): P(t,load('card-slide-%d.mp3'%(1+int(t*10)%7),.62),.26,p); P(t+.335,cb(w),.46,p); P(t+.33,load('foley-card-touch.wav',.75),.38,p)
tp=load('props-tape.wav',1.); print('tape',len(tp)/SR); P(1.57,fade(tp,.42,.05),.72); P(1.96,load('impactSoft_medium_001.mp3',1.3),.30,.2)
P(1.80,load('foley-paper-slide.wav',1.1),.22,-.1); P(47/24,fade(flt(tp,'highpass',900),.36,.08),.14); P(56/24-.03,load('foley-paper-touch.wav',.9),.60); P(56/24-.02,cb(.9),.34)
fx+=room(d,.22,ROOM)*np.clip((S4+.05-T)/.15,0,1)[:,None]
# S4: lamp switch, cable, quiet room
d=np.zeros((N,2)); P=lambda t,a,g,p=0: put(S4+t,a,g,p,d)
P(4/24,load('click-rocker-firm.wav',.85),.60,.2); P(.62,load('foley-fabric-slide.wav',.7),.12,-.3)
fx+=room(d,.25,ROOM)
put(S4-.16,load('whoosh-slow-soft.wav',1.),.20); put(END-.26,load('whoosh-medium-soft.wav',.85),.24); put(END+.1,load('impact-deep-firm.wav',.9),.28); put(END+1.45,load('impactSoft_medium_002.mp3',1.2),.28)
fx+=bed()*.006*env((0,1),(S3,1),(S3+.1,.4),(END,.4),(DUR,0))
# music: muffled night, opens on S3 at a beat
B=.6037; st=38.89; k=np.ceil(S3/B); s0=st+k*B-S3; mu=load('mus/763.mp3',trim=False)
m=mu[int(s0*SR):int((s0+DUR)*SR)].copy()[:N]; m=np.r_[m,np.zeros((N-len(m),2))]; m/=np.sqrt((m[int(S3*SR):int(12*SR)]**2).mean()); m=m-.3*flt(m,'lowpass',90); lp=flt(m,'lowpass',700)
mus=lp*env((0,.34),(S2,.42),(S3-.35,.46),(S3-.16,.05),(S3,0),(DUR,0))+m*env((0,.16),(S3-.4,.22),(S3-.16,.02),(S3-.01,1),(DUR-1.6,1),(DUR-.04,0),(DUR,0))
e=np.sqrt(sosfilt(butter(1,9,'lowpass',fs=SR,output='sos'),(fx**2).mean(1)).clip(0)); duck=1/(1+2.2*e)
mix=fx*1.25+mus*duck[:,None]*.15
q=lambda a,b,x:round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-6),1)
print('mus start',s0,len(mu)/SR,[(a,q(a,b,fx),q(a,b,mus*.15)) for a,b in((0,.46),(.6,1.1),(1.2,2.2),(2.3,3),(3,4.9),(5,6),(6,7.6),(8,10.3),(10.5,14))])
mix=np.tanh(mix*1.1); mix/=abs(mix).max()/.9
import wave
with wave.open('out/mix_raw.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
