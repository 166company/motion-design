# Yağış dəsti: yaş asfalt (real displacement + gölməçə), su dairələri, yağış, sıçrayış, islanan karton
from lib import *
class Rain:
    """deterministic rain: streak mesh + ground splashes + ripple height image (tile 1.2 m)"""
    def __init__(s,box,rate=1.0,n=800,seed=1,ground=None,tops=(),vel=7.5,L=.16,r=.0009,glow=1.0,rip=130,spl=170):
        s.b=box; s.rng=np.random.default_rng(seed); s.n=n; s.v=vel; s.L=L; s.r=r; g=s.rng
        x0,x1,y0,y1,z0,z1=box; s.P=np.c_[g.uniform(x0,x1,n),g.uniform(y0,y1,n),g.uniform(0,1,n)]; s.sp=g.uniform(.85,1.15,n); s.ln=g.uniform(.6,1.3,n); s.w=g.uniform(.6,1.4,n)
        k=N('streak'); k.m.cycles.emission_sampling='NONE'; tr=k.n('ShaderNodeBsdfTransparent'); em=k.n('ShaderNodeEmission'); em.inputs[0].default_value=(.80,.88,1,1); em.inputs[1].default_value=.22*glow; tl=k.n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(1,1,1,1); ad=k.n('ShaderNodeAddShader'); k.l(em.outputs[0],ad.inputs[0]); k.l(tl.outputs[0],ad.inputs[1]); mx=k.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.34; k.l(tr.outputs[0],mx.inputs[1]); k.l(ad.outputs[0],mx.inputs[2]); k.l(mx.outputs[0],k.o.inputs[0]); s.m=k.m
        s.o=s.mesh('rain',n,4,[(0,1,2,3)],s.m); s.o.visible_shadow=False; s.o.visible_diffuse=False
        s.spl=spl; s.gr=ground or box[:4]; s.tops=list(tops); s.per=.24
        M=spl*7; s.D=M; s.ds=s.mesh('splash',M,6,[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],water(.35)); s.ds.visible_shadow=False; s.ds.visible_diffuse=False
        s.S=np.c_[g.uniform(0,1,spl)]; s.rip=rip; s.RT=g.uniform(0,1,rip); s.img=bpy.data.images.get('ripple')
    @staticmethod
    def mesh(nm,n,k,faces,m):
        f=(np.array(faces)[None]+(np.arange(n)*k)[:,None,None]).reshape(-1,len(faces[0])); me=bpy.data.meshes.new(nm); me.from_pydata(np.zeros((n*k,3)).tolist(),[],f.tolist()); me.materials.append(m); me.shade_smooth(); return link(bpy.data.objects.new(nm,me))
    def upd(s,t,cam,rate=1.0,dens=1.0):
        """t: real time. rate<1: slow motion → shorter streaks"""
        x0,x1,y0,y1,z0,z1=s.b; H=z1-z0; ph=s.P[:,2]+t*s.v*s.sp/H; cyc=np.floor(ph); z=z1-(ph-cyc)*H
        h=lambda a:np.modf(np.abs(np.sin(cyc*12.9898+np.arange(s.n)*78.233+a)*43758.5453))[0]
        x=x0+(x1-x0)*h(1.3)+.05*(z-z0); y=y0+(y1-y0)*h(5.1); c=np.c_[x,y,z]
        d=np.array([.05,0,1.]); d/=np.linalg.norm(d); L=s.L*s.ln*(.30+.70*rate); cv=np.array(cam)-c; dist=np.linalg.norm(cv,axis=1); sd=np.cross(cv,d); sd/=np.linalg.norm(sd,axis=1)[:,None]; w=(s.r*s.w)*(dist>.35)*(h(9.7)<dens)
        a=c+d*(L/2)[:,None]; b=c-d*(L/2)[:,None]; W=sd*w[:,None]; v=np.stack([a-W*.35,a+W*.35,b+W,b-W],1).reshape(-1,3); s.o.data.vertices.foreach_set('co',v.ravel()); s.o.data.update()
        # splashes
        g0,g1,g2,g3=s.gr; ph=s.S[:,0]+t/s.per; cyc=np.floor(ph); tt=(ph-cyc)*s.per; i=np.arange(s.spl); H1=lambda a:np.modf(np.abs(np.sin(cyc*3.17+i*41.37+a)*24634.63))[0]
        px=g0+(g1-g0)*H1(.7); py=g2+(g3-g2)*H1(3.3); pz=np.full(s.spl,.003)
        for (tx0,tx1,ty0,ty1,tz) in s.tops: q=(px>tx0)&(px<tx1)&(py>ty0)&(py<ty1); pz[q]=tz
        big=.6+.9*H1(8.8); V=[]
        for k in range(7):
            an=k/7*6.283+H1(k+.1)*1.2; sp=(.16+.22*H1(k+20.))*big; vz=(.55+.65*H1(k+30.))*big; r=(.0007+.0011*H1(k+40.)**2)*big; X=px+np.cos(an)*sp*tt; Y=py+np.sin(an)*sp*tt; Z=pz+vz*tt-4.905*tt*tt; r=np.where(Z>pz,r,0)*np.clip(H1(77.)<dens,0,1); V.append(np.c_[X,Y,Z,r])
        s.oct(s.ds,np.concatenate(V))
        # ripples
        if s.img is None: return
        n_=512; T=.62; ph=s.RT+t/T; cyc=np.floor(ph); tt=(ph-cyc)*T; i=np.arange(s.rip); H2=lambda a:np.modf(np.abs(np.sin(cyc*7.71+i*19.19+a)*35412.17))[0]; A=np.zeros((n_,n_),'f4'); px=(H2(.2)*n_).astype(int); py=(H2(4.4)*n_).astype(int); am=.5+.7*H2(6.)
        for a in range(s.rip):
            R_=.012+.24*tt[a]; q=int(min(n_//2-1,(R_+.02)/1.2*n_+2)); y,x=np.ogrid[-q:q+1,-q:q+1]; d=np.sqrt(x*x+y*y)*(1.2/n_); wv=np.sin((d-R_)*2*np.pi/.0125)*np.exp(-((d-R_+.006)/.011)**2)*am[a]*np.exp(-tt[a]/.22)*min(1,tt[a]/.03)*dens
            A[np.ix_((np.arange(-q,q+1)+py[a])%n_,(np.arange(-q,q+1)+px[a])%n_)]+=wv
        px4=np.ones((n_*n_,4),'f4'); px4[:,:3]=(.5+.22*A).clip(0,1).reshape(-1,1); s.img.pixels.foreach_set(px4.ravel()); s.img.update()
    @staticmethod
    def oct(o,V,ax=None):
        O=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1.25),(0,0,-1.1)]); v=(V[:,None,:3]+O[None]*V[:,None,3:4]).reshape(-1,3); o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
def water(glow=.0):
    k=N('water'); k.m.cycles.emission_sampling='NONE'; k.set(Base_Color=(.93,.97,1,1),Roughness=.02,IOR=1.33,Transmission_Weight=1.,Specular_IOR_Level=.8,Emission_Color=(.8,.9,1,1),Emission_Strength=glow*.10); return k.m
class Burst:
    """ballistic water: bursts at (point, time, strength, spread-axis)"""
    def __init__(s,B,seed=3):
        g=np.random.default_rng(seed); P=[];V=[];T=[];R_=[]
        for (p,t0,n,st,ln) in B:
            an=g.uniform(0,6.283,n); el=np.radians(np.clip(g.normal(48,17,n),8,86)); sp=st*g.lognormal(0,.42,n); u=g.uniform(-.5,.5,n)
            P.append(np.c_[p[0]+np.cos(an)*.03+ln[0]*u,p[1]+np.sin(an)*.03+ln[1]*u,np.full(n,.004)]); V.append(np.c_[np.cos(an)*np.cos(el)*sp,np.sin(an)*np.cos(el)*sp,np.sin(el)*sp]); T.append(np.full(n,t0)+abs(g.normal(0,.02,n))); R_.append(np.clip(g.lognormal(-6.75,.55,n),.0004,.0052)*np.clip(1.6-sp/st*.45,.5,1.4))
        s.P,s.V,s.T,s.R=map(np.concatenate,(P,V,T,R_)); n=len(s.R)
        S,Q=8,5; pts=[(0,0,1)]+[(math.sin(math.pi*j/Q)*math.cos(6.2832*i/S),math.sin(math.pi*j/Q)*math.sin(6.2832*i/S),math.cos(math.pi*j/Q)) for j in range(1,Q) for i in range(S)]+[(0,0,-1)]
        f=[(0,1+i,1+(i+1)%S) for i in range(S)]; 
        for j in range(Q-2): f+=[t for i in range(S) for t in((1+j*S+i,1+(j+1)*S+i,1+(j+1)*S+(i+1)%S),(1+j*S+i,1+(j+1)*S+(i+1)%S,1+j*S+(i+1)%S))]
        L=1+(Q-2)*S; f+=[(len(pts)-1,L+(i+1)%S,L+i) for i in range(S)]
        s.U=np.array(pts); s.o=Rain.mesh('burst',n,len(pts),f,water(.5)); s.o.visible_shadow=False; s.o.visible_diffuse=False
    def upd(s,t):
        d=t-s.T; q=s.P+s.V*d[:,None]; q[:,2]-=4.905*d*d; r=np.where((d>0)&(q[:,2]>.002),s.R,0); v=s.V.copy(); v[:,2]-=9.81*d; sp=np.linalg.norm(v,axis=1)+1e-6; ax=v/sp[:,None]; st=1+np.clip(sp*.45,0,1.6)*np.exp(-np.clip(d,0,9)*3)
        a=s.U@np.eye(3); P=a[None]*r[:,None,None]; along=(P*ax[:,None]).sum(2,keepdims=True); P=P+ax[:,None]*along*(st[:,None,None]-1); s.o.data.vertices.foreach_set('co',(P+q[:,None]).ravel()); s.o.data.update()
def asphalt(c=(0,0),size=3.0,puds=((.62,-.12,.52),),res=.0095,seed=0,lvl=-.0008):
    """displaced near patch with real puddle basins + a far plane; attribute 'pud' = water mask"""
    if bpy.data.images.get('ripple') is None: im=bpy.data.images.new('ripple',512,512,float_buffer=True,is_data=True); im.pixels.foreach_set(np.full(512*512*4,.5,'f4'))
    n=int(size/res); g=np.linspace(-size/2,size/2,n+1); X,Y=np.meshgrid(g+c[0],g+c[1]); rng=np.random.default_rng(seed)
    def ns(sc,s0):
        m=int(size*sc)+4; from_=rng.random((m,m)); from scipy.ndimage import map_coordinates; return map_coordinates(from_,[(Y-c[1]+size/2)*sc+1,(X-c[0]+size/2)*sc+1],order=3,mode='nearest')-.5
    z=ns(1.7,0)*.010+ns(5,0)*.0045+ns(26,1)*.0016+ns(75,2)*.0024
    for px,py,pr in puds: d=np.sqrt((X-px)**2+((Y-py)*1.25)**2)/pr; z-=.012*np.exp(-(d**4))
    z+=.0035; pud=np.clip((lvl-z)/.0012,0,1); z=np.where(z<lvl,lvl,z); e=np.clip(np.minimum.reduce([X-X.min(),X.max()-X,Y-Y.min(),Y.max()-Y])/.12,0,1); z=z*e-.0*(1-e)
    I=np.arange((n+1)**2).reshape(n+1,n+1); f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); m=m_asphalt(); o=obj('road',np.c_[X.ravel(),Y.ravel(),z.ravel()].tolist(),f.tolist(),m,True)
    a=o.data.attributes.new('pud','FLOAT','POINT'); a.data.foreach_set('value',pud.ravel().astype('f4'))
    q=size/2-.001; x0,x1,y0,y1=c[0]-q,c[0]+q,c[1]-q,c[1]+q; B=30
    v=[(-B,-B,0),(B,-B,0),(B,B,0),(-B,B,0),(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]; obj('roadfar',v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def H(x,y): return float(z[np.clip(int(round((y-c[1]+size/2)/res)),0,n),np.clip(int(round((x-c[0]+size/2)/res)),0,n)])
    return H
def m_asphalt():
    k=N('asphalt'); g=k.coord('Object'); at=k.n('ShaderNodeAttribute',attribute_name='pud'); far=k.ramp(k.noise(g,1.1,3,.5),[(.50,(0,0,0)),(.56,(1,1,1))]); fm=k.n('ShaderNodeSeparateXYZ'); k.l(g,fm.inputs[0])
    pud=at.outputs['Fac']; vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=130; k.l(g,vo.inputs['Vector']); st=vo.outputs['Distance']; rc=k.n('ShaderNodeSeparateColor'); k.l(vo.outputs['Color'],rc.inputs[0]); fine=k.noise(g,420,3)
    col=k.mix(k.math('MULTIPLY',rc.outputs[0],.8),lin('#1c1d1f'),lin('#4b4a48')); col=k.mix(k.ramp(k.noise(g,.9,4),[(.35,(0,0,0)),(.7,(1,1,1))]),col,k.mix(.5,col,lin('#26272a'))); col=k.mix(k.math('MULTIPLY',pud,.75),col,lin('#0b0c0e'))
    mp=k.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/1.2,1/1.2,1); k.l(g,mp.inputs[0]); im=k.n('ShaderNodeTexImage',extension='REPEAT',interpolation='Cubic'); im.image=bpy.data.images['ripple']; k.l(mp.outputs[0],im.inputs[0])
    inv=k.math('SUBTRACT',1,pud); h=k.math('ADD',k.math('MULTIPLY',k.math('SUBTRACT',1,st),1.4),k.math('MULTIPLY',fine,.35)); h=k.math('MULTIPLY',h,inv); h=k.math('ADD',h,k.math('MULTIPLY',im.outputs[0],k.math('ADD',k.math('MULTIPLY',pud,1.7),.25)))
    k.bump(h,.75,.0024); r=k.math('ADD',k.math('MULTIPLY',inv,k.math('ADD',.16,k.math('MULTIPLY',fine,.30))),.025); k.set(Base_Color=col,Roughness=r,Specular_IOR_Level=.55); return k.m
def m_wet(tone='#B48F66',seed=0,wet=0.,h=.36,top=False):
    """kraft that soaks: spots → vertical run-down → full. returns (material, value node)"""
    k=N('kraftwet'); v=k.coord('Object'); c=lin(tone); W=k.n('ShaderNodeValue'); W.outputs[0].default_value=wet; w=W.outputs[0]
    big=k.noise(v,6+seed,3); fib=k.noise(k.coord('Object',(1,1,6)),260,3,.7); col=k.mix(k.ramp(big,[(.3,(0,0,0)),(.75,(1,1,1))]),tuple(x*.82 for x in c),tuple(x*1.1 for x in c)); col=k.mix(.3,col,k.ramp(fib,[(.3,tuple(x*.6 for x in c)),(.7,tuple(min(1,x*1.3) for x in c))]))
    ob=k.n('ShaderNodeMapping'); ob.inputs['Location'].default_value=(seed*3.1,seed*1.7,0); k.l(k.n('ShaderNodeTexCoord').outputs['Object'],ob.inputs[0]); q=ob.outputs[0]
    run=k.n('ShaderNodeMapping'); run.inputs['Scale'].default_value=(9,9,1.1); k.l(q,run.inputs[0]); n1=k.noise(run.outputs[0],1.6,5,.6,.4); n2=k.noise(q,7,5,.6); sx=k.n('ShaderNodeSeparateXYZ'); k.l(v,sx.inputs[0]); z=k.math('DIVIDE',sx.outputs[2],h)
    wick=k.math('MULTIPLY',k.math('POWER',k.math('SUBTRACT',1.0,k.math('MINIMUM',z,1)),4),.42); drip=k.math('MULTIPLY',k.math('POWER',k.math('MINIMUM',k.math('MAXIMUM',z,0),1),2),.26)
    fld=k.math('ADD',k.math('ADD',k.math('MULTIPLY',n1,.55),k.math('MULTIPLY',n2,.45)),k.math('ADD',wick,drip)); lim=k.math('SUBTRACT',1.05,k.math('MULTIPLY',w,1.0)); m=k.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); k.l(k.math('SUBTRACT',fld,lim),m.inputs[0]); m.inputs[1].default_value=-.035; m.inputs[2].default_value=.05
    vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=46; k.l(q,vo.inputs['Vector']); rc=k.n('ShaderNodeSeparateColor'); k.l(vo.outputs['Color'],rc.inputs[0]); rad=k.math('MULTIPLY',k.math('SUBTRACT',k.math('MULTIPLY',w,1.7),rc.outputs[0]),.42); sp=k.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); k.l(k.math('SUBTRACT',rad,vo.outputs['Distance']),sp.inputs[0]); sp.inputs[1].default_value=-.03; sp.inputs[2].default_value=.06
    M=k.math('MAXIMUM',m.outputs[0],k.math('MULTIPLY',sp.outputs[0],.85)); dk=k.mix(k.ramp(n2,[(.35,(0,0,0)),(.7,(1,1,1))]),lin('#6b4a2c'),lin('#8c6641')); col=k.mix(M,col,dk)
    wv=k.n('ShaderNodeTexWave',bands_direction='X'); wv.inputs['Scale'].default_value=48; wv.inputs['Distortion'].default_value=.4; k.l(v,wv.inputs[0]); bd=k.n('ShaderNodeTexVoronoi'); bd.inputs['Scale'].default_value=95; k.l(q,bd.inputs['Vector']); bead=k.math('MULTIPLY',k.ramp(bd.outputs['Distance'],[(.0,(1,1,1)),(.33,(0,0,0))]),M)
    b=k.bump(wv.outputs[1],.22,.0008); b=k.bump(fib,.2,.0004,b); b=k.bump(k.noise(v,9,3),.6,.014,b); k.bump(bead,.5,.0011,b)
    k.set(Base_Color=col,Roughness=k.math('SUBTRACT',.80,k.math('MULTIPLY',M,.42)),Specular_IOR_Level=.45,Coat_Weight=k.math('MULTIPLY',M,.35),Coat_Roughness=.16); return k.m,W
def lathe(P,mats,seg=64,name='lathe',mi=None):
    v=[(r*math.cos(6.28318*a/seg),r*math.sin(6.28318*a/seg),z) for r,z in P for a in range(seg)]; f=[(k*seg+a,k*seg+(a+1)%seg,(k+1)*seg+(a+1)%seg,(k+1)*seg+a) for k in range(len(P)-1) for a in range(seg)]
    o=obj(name,v,f,None,True); [o.data.materials.append(m) for m in mats]
    if mi: 
        for p in o.data.polygons: p.material_index=mi[p.index//seg]
    return o
def lamp(on=False,glaze='#1f5a50'):
    """table lamp 0.42 m: glazed ribbed base + linen shade. returns root, bulb light, shade material nodes"""
    k=N('glaze'); v=k.coord('Object'); n=k.noise(v,7,4); k.set(Base_Color=k.mix(k.ramp(n,[(.3,(0,0,0)),(.7,(1,1,1))]),lin(glaze),tuple(x*1.9 for x in lin(glaze))),Roughness=.14,Coat_Weight=.7,Coat_Roughness=.04); k.bump(k.noise(v,30,2),.06,.002); br=m_simple('#b08a4a',.28,Metallic=1.)
    base=[]; R0=spl([(.001,0),(.062,0),(.070,.006),(.078,.03),(.092,.075),(.088,.115),(.062,.155),(.034,.180),(.022,.196),(.021,.205)],70)
    base=[(r*(1+.022*math.sin(z*260)) if .02<z<.16 else r,z) for r,z in R0]; b=lathe(base,[k.m],72,'lampb'); nk=lathe([(.012,.20),(.013,.215),(.009,.22),(.009,.27),(.001,.27)],[br],24,'neck')
    q=N('linen'); u=q.coord('Object'); a=q.noise(q.coord('Object',(1,1,30)),40,2); c=q.noise(q.coord('Object',(14,14,1)),40,2); wv=q.math('ADD',a,c); q.b.inputs['Base Color'].default_value=(*lin('#e9dcc2'),1); tr=q.n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(*lin('#f1d9ae'),1); mx=q.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.45; q.l(q.b.outputs[0],mx.inputs[1]); q.l(tr.outputs[0],mx.inputs[2]); q.set(Roughness=.95); q.bump(wv,.5,.0008)
    em=q.n('ShaderNodeEmission'); em.inputs[0].default_value=(1,.56,.22,1); sz=q.n('ShaderNodeSeparateXYZ'); q.l(u,sz.inputs[0]); f=q.n('ShaderNodeMapRange'); q.l(sz.outputs[2],f.inputs[0]); f.inputs[1].default_value=.23; f.inputs[2].default_value=.43; f.inputs[3].default_value=1.25; f.inputs[4].default_value=.55; st=q.n('ShaderNodeValue'); st.outputs[0].default_value=0; q.l(q.math('MULTIPLY',q.math('MULTIPLY',f.outputs[0],q.math('ADD',.75,q.math('MULTIPLY',wv,.25))),st.outputs[0]),em.inputs[1]); ad=q.n('ShaderNodeAddShader'); q.l(mx.outputs[0],ad.inputs[0]); q.l(em.outputs[0],ad.inputs[1]); q.l(ad.outputs[0],q.o.inputs[0])
    s=lathe([(.150,.232),(.1515,.232),(.1515,.240),(.150,.241),(.105,.424),(.1065,.425),(.1065,.432),(.105,.432)],[q.m],72,'shade'); r=link(bpy.data.objects.new('lamp',None)); [setattr(o,'parent',r) for o in(b,nk,s)]
    sp=[]
    for a in range(3): o=box('sp',.106,.0025,.0025,br,(.053*math.cos(a*2.094),.053*math.sin(a*2.094),.425),0,(0,0,a*2.094)); o.parent=r
    o=lathe([(.004,.27),(.004,.426),(.001,.43)],[br],12,'rod'); o.parent=r
    l=bpy.data.lights.new('bulb','POINT'); l.energy=0; l.color=(1,.60,.28); l.shadow_soft_size=.03; lo=link(bpy.data.objects.new('bulb',l)); lo.location=(0,0,.33); lo.parent=r
    return r,l,st
def book(w,d,h,c,seed=0):
    """origin at centre; curved spine side -y? simple hardcover with recessed pages"""
    cv=m_simple(c,.5); pg=N('pg'); v=pg.coord('Object',(1,1,1)); w_=pg.n('ShaderNodeTexWave',bands_direction='Z'); w_.inputs['Scale'].default_value=260; pg.l(v,w_.inputs[0]); pg.set(Base_Color=pg.mix(w_.outputs[1],lin('#cfc2a4'),lin('#efe6d2')),Roughness=.9); r=link(bpy.data.objects.new('book',None))
    for o in(box('b',w,d,.003,cv,(0,0,h/2-.0015),.001),box('b',w,d,.003,cv,(0,0,-h/2+.0015),.001),box('b',.004,d,h,cv,(-w/2+.002,0,0),.0015),box('b',w-.012,d-.010,h-.006,pg.m,(-.002,0,0),.001)): o.parent=r
    gd=m_simple('#c59a4e',.35,Metallic=1.); 
    for y in(-d*.3,d*.3): o=box('b',.0006,.004,h*.9,gd,(-w/2-.0003,y,0),0); o.parent=r
    return r
def bokeh(L,seed=4):
    """far street: dark blocks with lit windows, lamps (all far out of focus)"""
    rng=random.Random(seed); dk=m_simple('#1b1e24',.8); ms=[]
    for c,e in(((1,.55,.22),9),((1,.78,.48),7),((.75,.88,1),6),((1,.10,.04),7),((1,.42,.10),12)):
        k=N('em'); k.set(Base_Color=(0,0,0,1),Emission_Color=(*c,1),Emission_Strength=e); k.m.cycles.emission_sampling='NONE'; ms.append(k.m)
    mw=[]
    for c,e in(((1,.62,.30),1.6),((.8,.88,1),1.1)):
        k=N('ew'); k.set(Base_Color=(0,0,0,1),Emission_Color=(*c,1),Emission_Strength=e); k.m.cycles.emission_sampling='NONE'; mw.append(k.m)
    me=[]
    for m in ms: x=bpy.data.meshes.new('b'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.to_mesh(x); bm.free(); x.materials.append(m); me.append(x)
    def dot(p,r,i): o=link(bpy.data.objects.new('dot',me[i])); o.location=p; o.scale=(r,r,r); return o
    for(x,y,w,d,h) in L:
        box('bld',w,d,h,dk,(x,y,h/2),0)
        for i in range(int(w*h*.16)):
            if rng.random()<.22: b=box('win',.34,.05,.5,mw[rng.choice([0,0,0,1])],(x-w/2+.8+rng.randrange(int(max(1,(w-1)/1.6)))*1.6,y-d/2-.03,1.8+rng.randrange(int(max(1,(h-2)/2.8)))*2.8),0)
    return dot
