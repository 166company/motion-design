import numpy as np,subprocess,glob,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=342/24; N=int(SR*DUR); rng=np.random.default_rng(2)
P='sfx/p/'
def load(name,st=1.0,rev=False):
    f=name if name.startswith('mus') else sorted(g for g in glob.glob(P+'**/'+name,recursive=True))[0]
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
S2,S3,S4,END=54/24,114/24,176/24,238/24
T=np.arange(N)/SR; env=lambda *p:np.interp(T,*zip(*p))[:,None]
def verb(d,lp):
    ir=noise(d*5)*np.exp(-np.arange(int(d*5*SR))/SR/d)[:,None]; ir=flt(ir,'lowpass',lp); return ir/np.sqrt((ir**2).sum(0)).max()
STAIR=verb(.42,4200); BATH=verb(.13,7000)      # concrete stairwell rings, the small tiled room is short
def room(a,w,ir=STAIR): return a+w*np.c_[fftconvolve(a[:,0],ir[:,0])[:len(a)],fftconvolve(a[:,1],ir[:,1])[:len(a)]]
def drumshell(f=74,d=1.1,br=1.):
    """the sheet-metal body and the steel drum inside it, struck"""
    n=int(d*SR);t=np.arange(n)/SR; s=sum(a*np.sin(2*np.pi*f*r*t*(1-.02*np.minimum(t*8,1))+r*3)*np.exp(-t/q) for r,a,q in((1,1,.13),(1.71,.7,.10),(2.63,.55*br,.16),(4.17,.40*br,.12),(6.4,.26*br,.10),(9.3,.16*br,.07))); s=np.c_[s,np.roll(s,37)]+flt(noise(d),'lowpass',3000)[:n]*np.exp(-t/.016)[:,None]*1.6; return s/abs(s).max()
def rattle(d,g0=1):
    b=np.zeros((int(d*SR),2)); t=0
    while t<d-.1: put(t,load('impactMetal_light_00%d.mp3'%rng.integers(5),rng.uniform(.8,1.3)),g0*rng.uniform(.3,1)*(1-t/d)**1.5,rng.uniform(-.4,.4),b); t+=rng.exponential(.045)+.015
    return b
dry=np.zeros((N,2)); G=json.load(open('out/geo.json'))
# S1: creak of the overhanging machine, scrape on the nosing, two knocks, tumbling
put(.02,load('creak1.mp3',.62),.30,-.1,dry); put(.35,load('creak3.mp3',.55),.34,.1,dry); sc=flt(noise(1.0),'bandpass',(500,2600))*(np.hanning(int(1.0*SR))**1.3*(.55+.45*np.sign(np.sin(2*np.pi*38*np.arange(int(1.0*SR))/SR))*.5))[:,None]; put(.25,sc/abs(sc).max(),.26,0,dry)
for i,o in enumerate(G['s1']):
    t=o['f']/24; g=min(1,o['a']/150)
    put(t,drumshell(82+9*i,.9),.62*g,.1*(i%2),dry); put(t,load('impactPlate_heavy_00%d.mp3'%(i%5),.8),.55*g,-.1,dry); put(t,load('impactPunch_heavy_00%d.mp3'%i,.75),.55*g,0,dry); put(t,load('impactWood_heavy_00%d.mp3'%i,.7),.35*g,0,dry); put(t+.02,rattle(.5),.22*g,0,dry)
# S2: the crash
H=S2+9/24; put(H-.42,load('whoosh-slow-medium.wav',.8),.30,.1,dry)
for n,s,g,p in(('car_crash-1.mp3',.9,.50,0),('impactPlate_heavy_002.mp3',.62,.95,-.1),('impactMetal_heavy_001.mp3',.7,.7,.15),('impactPunch_heavy_002.mp3',.6,.95,0),('boom-hit-strong.wav',.9,.55,0),('metalPot3.mp3',.7,.35,.2)): put(H,load(n,s),g,p,dry)
put(H,drumshell(61,1.5,1.2),1.,0,dry); put(H+.03,rattle(1.1),.34,0,dry); put(H+.07,load('mechanical-latch-heavy.wav',.8),.4,-.3,dry); put(H+.10,load('impactGlass_heavy_001.mp3',.8),.32,-.4,dry); put(H+.33,load('impactPlate_medium_001.mp3',.9),.30,-.45,dry); put(H+.5,load('creak2.mp3',.7),.24,-.4,dry)
for i in range(26): put(H+.08+rng.exponential(.28),load('impactMetal_light_00%d.mp3'%rng.integers(5),rng.uniform(1.8,2.8)) if i%4==0 else flt(load('impactWood_light_00%d.mp3'%rng.integers(5),rng.uniform(1.9,3.2)),'highpass',900),.07*rng.uniform(.4,1),rng.uniform(-.6,.6),dry)
put(H+1.0,load('creak1.mp3',.5),.22,0,dry); L=S2+55/24-.02
put(L,drumshell(70,1.0),.62,0,dry); put(L,load('impactPlate_heavy_003.mp3',.75),.5,0,dry); put(L,load('impactPunch_heavy_001.mp3',.7),.55,0,dry); put(L+.03,rattle(.4),.2,0,dry)
w=np.tanh(room(dry,.42)*.95); cut=np.clip((S3+.10-T)/.22,0,1)[:,None]; fx+=w*cut*.9
# S3: rubber wheels step down, strap creak, calm
d3=np.zeros((N,2)); S=[max(0,i/24*1.02)+.15 for i in range(62)]
def rub(g):
    n=int(.32*SR);t=np.arange(n)/SR; s=(np.sin(2*np.pi*(68-18*np.minimum(t*9,1))*t)*np.exp(-t/.055))[:,None]+flt(noise(.32),'lowpass',750)[:n]*np.exp(-t/.022)[:,None]*1.5; return s/abs(s).max()*g
for k in range(1,4):
    i=next((j for j,s in enumerate(S) if s%1>.93 and int(s)==k-1),None)
    if i is None: continue
    t=S3+i/24; put(t,rub(1),.60,0,d3); put(t+.012,load('impactSoft_heavy_00%d.mp3'%k,.8),.42,.12,d3); put(t+.02,load('beltHandle1.mp3' if k%2 else 'clothBelt.mp3',.8),.20,.1,d3); put(t+.05,load('impactMetal_light_00%d.mp3'%k,.8),.05,.3,d3)
rl=flt(flt(noise(62/24),'lowpass',420),'highpass',70); rl/=abs(rl).max(); ph=np.interp(np.arange(len(rl))/SR,np.arange(62)/24,[1 if (s%1)<.42 else .35 for s in S]); put(S3,rl*ph[:,None],.16,0,d3); put(S3+.03,load('mechanical-ratchet-heavy.wav',.9),.30,-.25,d3)
fx+=room(d3,.25)*np.clip((S4+.06-T)/.15,0,1)[:,None]
# S4: the machine works: motor hum, wash slosh each turn, birds of a quiet room are left out
d4=np.zeros((N,2)); t=T-S4; on=env((0,0),(S4-.02,0),(S4+.12,1),(END,1),(END+1.0,.35),(DUR-.6,.25),(DUR,0))
hum=sum(a*np.sin(2*np.pi*f*T+p) for f,a,p in((50,.5,0),(100,1,.4),(150,.35,1),(212,.22,2),(300,.12,.3)))*(1+.15*np.sin(2*np.pi*.73*T)); wash=flt(flt(noise(DUR)[:N],'lowpass',1300),'highpass',180); wash/=abs(wash).max(); sl=(.35+.65*np.clip(np.sin(4.6*t*1.0),0,1)**1.5)
d4+=np.c_[hum,hum]*.020+(wash*sl[:,None])*.20; wf=load('water_flow-1.mp3'); wf=np.tile(wf,(int(N/len(wf))+2,1))[:N]; d4+=wf*sl[:,None]*.10; fx+=1.6*room(d4*on,.3,BATH)
for k in range(5): put(S4+.25+k*.455,flt(load('impactSoft_medium_00%d.mp3'%k,.8),'lowpass',900),.14,.05)
put(S4-.02,load('click-rocker-firm.wav',.85),.30)
put(END-.28,load('whoosh-medium-medium.wav',.85),.26); put(END+.1,load('impact-deep-firm.wav',.9),.32); put(END+1.45,load('impactSoft_medium_002.mp3',1.2),.28)
fx+=flt(noise(DUR)[:N],'lowpass',500)*.0025*env((0,1),(S4,1),(END,.5),(DUR,0))
# music: thin and dark through the fall, dips out at the crash, opens on the solution
mu=load('mus/331.mp3'); raw=json.load(open('out/mus.json')); s0=raw['start']; m=mu[int(s0*SR):int((s0+DUR)*SR)].copy()[:N]; m=np.r_[m,np.zeros((N-len(m),2))]; m/=np.sqrt((m[int(S3*SR):int(12*SR)]**2).mean())
m=m-.45*flt(m,'lowpass',95); lp=flt(m,'lowpass',900)
mus=lp*env((0,1.2),(H-.05,1.5),(H+.02,.35),(L,.8),(S3-.1,1.),(S3,0),(DUR,0))+m*env((0,.35),(H-.05,.45),(H+.02,.05),(L,.2),(S3-.12,.3),(S3-.02,1),(DUR-1.6,1),(DUR-.04,0),(DUR,0))
e=np.sqrt(sosfilt(butter(1,9,'lowpass',fs=SR,output='sos'),(fx**2).mean(1)).clip(0)); duck=1/(1+2.4*e)
mix=fx*.95+mus*duck[:,None]*.15
print([(a,round(20*np.log10(np.sqrt((fx[int(a*SR):int(b*SR)]**2).mean())+1e-6),1),round(20*np.log10(.15*np.sqrt((mus[int(a*SR):int(b*SR)]**2).mean())+1e-6),1)) for a,b in((0,1),(1,2.2),(2.6,3.4),(3.5,4.4),(4.8,7.2),(7.4,9.8),(10,13))])
mix=np.tanh(mix*1.1); mix/=abs(mix).max()/.9
import wave
with wave.open('out/mix_raw.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
