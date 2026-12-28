import json,urllib.request,subprocess,numpy as np,os
U="https://raw.githubusercontent.com/166company/motion-design/reels-library/"
d=json.load(urllib.request.urlopen(U+"music.json")); used={h.get('music') for h in json.load(open('/home/claude/ym/yukaz/history.json'))}
for m in d:
    if m['genre'] not in('cinematic','chill') or m['file'] in used or not 70<m['bpm']<131: continue
    p='mus/'+m['id']+'.mp3'
    if not os.path.exists(p): urllib.request.urlretrieve(U+m['file'],p)
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','22050','-f','f32le','-'],capture_output=True).stdout,'f4'); r=lambda x,y:np.sqrt((a[int(max(0,x)*22050):int(y*22050)]**2).mean()+1e-9)
    def cen(x,y):
        s=a[int(x*22050):int(y*22050)]; F=abs(np.fft.rfft(s)); f=np.fft.rfftfreq(len(s),1/22050); return (F*f).sum()/F.sum()
    print(m['id'],m['genre'],m['bpm'],[(s,round(20*np.log10(r(s,s+8)/r(s-7,s)),1),int(cen(s,s+8)),round(float(r(s,s+8)),3)) for s in m['starts']])
