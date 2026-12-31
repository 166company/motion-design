# "Televizor": s1 qapı televizoru itələyir, üzüstə düşür → s2 yandıranda: çat və zolaqlar → s3 köpük künclük, qutu, kəmər → s4 yeni ev, ekran yanır
import sys,time,pickle; from tv import *; import rbd
FPS=24
ease=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
SIM=pickle.load(open(R+'/out/sim.pkl','rb')); THIT=SIM['hits'][0][0]
def samp(K,t):
    T=SIM['T'];D=SIM[K]; i=max(0,min(len(T)-2,int(t*240))); k=min(1,max(0,t*240-i)); a,b=D[i],D[i+1]; q=Quaternion(a[1]); r=Quaternion(b[1])
    if q.dot(r)<0: r.negate()
    return Vector(a[0]).lerp(Vector(b[0]),k),q.slerp(r,k)
def tm1(f): # opens with the door already moving, a touch slower in the last instant before the hit
    g=lambda i:.0417 if i<11 else .0417+(.026-.0417)*ease((i-11)/5) if i<20 else .026+(.0417-.026)*ease((i-27)/6)
    return .36+sum(g(i) for i in range(int(f)))+(f-int(f))*g(int(f))
class Bits:
    """glass splinters shot out from under the edge of the screen, bouncing and sliding on the tiles"""
    def __init__(s,n=260,seed=3):
        rng=np.random.default_rng(seed); gl=m_glass((.80,.88,.88),.03); dk=m_simple('#15171a',.15); base=[]
        for i in range(8):
            p=rng.normal(0,1,(6,3))*np.array([1,.75,.16]); bm=bmesh.new(); [bm.verts.new(q) for q in p]; bmesh.ops.convex_hull(bm,input=bm.verts[:]); me=bpy.data.meshes.new('chip'); bm.to_mesh(me); bm.free(); me.materials.append(gl if i%3 else dk); base.append(me)
        P,Q=samp('D',THIT+.01); s.L=[]
        for i in range(n):
            e=rng.random(); x=rng.uniform(-TW/2,TW/2); z=TH_ if e<.62 else rng.uniform(.1,TH_); 
            if e>=.62: x=np.sign(rng.random()-.5)*TW/2
            p=P+Q@Vector((x,-.004,z)); out=(Q@Vector((np.sign(x)*.9 if e>=.62 else rng.normal(0,.45),0,1. if e<.62 else rng.normal(.2,.4)))); out.z=0; out.normalize(); v=rng.lognormal(.05,.55); vv=np.array([out.x*v,out.y*v,abs(rng.normal(.55,.5))]); q=np.array([p.x,p.y,.006]); sz=float(np.clip(rng.lognormal(-5.9,.55),.0010,.0095)); tr=[q.copy()]; dt=1/240; sl=False
            for k in range(420):
                if not sl:
                    vv[2]-=9.81*dt; q=q+vv*dt
                    if q[2]<sz*.2: q[2]=sz*.2; vv[2]*=-.35; vv[:2]*=.72; sl=abs(vv[2])<.2
                else: vv[2]=0; sp=np.hypot(*vv[:2]); vv[:2]*=max(0,1-3.0*dt/max(sp,1e-4)); q=q+vv*dt; q[2]=sz*.2
                tr.append(q.copy())
            o=link(bpy.data.objects.new('ch',base[rng.integers(8)])); o.scale=(sz,)*3; o.rotation_mode='QUATERNION'; fl=Quaternion((0,0,1),rng.uniform(0,6.28)); s.L.append((o,np.array(tr),Vector(rng.normal(0,1,3)).normalized(),fl,rng.uniform(15,60)))
    def upd(s,t):
        for o,tr,ax,fl,w in s.L:
            d=t-THIT; o.hide_render=d<0; k=min(len(tr)-2,max(0,d*240)); i=int(k); p=tr[i]+(tr[i+1]-tr[i])*(k-i); o.location=p; h=tr[:i+2,2]; air=min(1,(p[2])/.02); o.rotation_quaternion=fl@Quaternion(ax,air*w*min(d,.6))
def box_plain(sx,sy,sz,loc,rz,seed,KR,ED,tp):
    a,_=carton(sx,sy,sz,KR,ED,(2,1,0,0),name='bx%d'%seed,seed=seed,sag=.008); a.location=loc; a.rotation_euler[2]=rz; tape_strip(a,sx,sy,sz,tp); return a
def m_oak():
    w=N('oakd'); c=w.coord('Object',(9,9,.8)); g=w.noise(c,3.2,8,.62,.9); p=w.noise(w.coord('Object',(90,90,3)),3,3,.6); a=w.ramp(g,[(.28,lin('#54351f')),(.5,lin('#7a5232')),(.74,lin('#9a6e47'))]); a=w.mix(w.math('MULTIPLY',w.ramp(p,[(.32,(1,1,1)),(.44,(0,0,0))]),.45),a,lin('#3a2212')); w.set(Base_Color=a,Roughness=w.math('ADD',.30,w.math('MULTIPLY',g,.16)),Coat_Weight=.2,Coat_Roughness=.18); w.bump(p,.18,.0005); return w.m
def hall():
    fl=obj('floor',[(-4,-5,0),(4,-5,0),(4,3,0),(-4,3,0)],[(0,1,2,3)],m_tilefloor()); fl.location=(.17,-.02,0); wl=m_paint('#b9c1ae'); wh=N('lacq'); v=wh.coord('Object'); wh.set(Base_Color=(*lin('#e9e5da'),1),Roughness=wh.math('ADD',.30,wh.math('MULTIPLY',wh.noise(v,5,5,.7),.14))); wh.bump(wh.noise(v,55,3),.06,.0012); W=m_oak(); br=m_steel('#b08d57',.26)
    x0,x1=DX-.012,DX+DW+.012; H=2.05
    box('wl',2.6,.14,3.2,wl,(x0-1.3,.07,1.6),0); box('wl',2.6,.14,3.2,wl,(x1+1.3,.07,1.6),0); box('wl',x1-x0,.14,1.2,wl,((x0+x1)/2,.07,H+.6),0)
    for x in(x0-.035,x1+.035): box('arch',.085,.022,H+.075,W,(x,-.011,(H+.075)/2),.006); 
    box('arch',x1-x0+.155,.022,.085,W,((x0+x1)/2,-.011,H+.040),.006)
    for x,w in((x0-.0775-1.2,2.4),(x1+.0775+1.2,2.4)): box('sk',w,.016,.095,W,(x,-.008,.0475),.005)
    for x in(x0-.004,x1+.004): box('jamb',.02,.14,H,W,(x,.07,H/2),.002)
    # light switch
    sw=x1+.22; box('sw',.082,.009,.082,m_simple('#f0eee8',.35),(sw,-.0045,1.0),.006); box('sw2',.056,.006,.056,m_simple('#f4f2ec',.3),(sw,-.0105,1.0),.004,(.06,0,0))
    # the room behind the door: bright
    rm=m_simple('#efe6d6',.9); box('rb',5,.1,3.2,rm,(0,3.0,1.6),0); box('rl',.1,3,3.2,rm,(-2.4,1.6,1.6),0); area((-.7,2.2,1.9),(.3,0,.4),1.0,330,(1,.78,.52))
    return wl,W
def s1():
    hall(); d=door(bpy.data.objects['arch'].data.materials[0],m_steel('#b08d57',.26)); d.rotation_mode='XYZ'
    KR,ED=m_kraft(),m_edge(); tp=m_tape('#a8743c'); box_plain(.42,.34,.34,(-.86,-.30,0),.10,1,KR,ED,tp); box_plain(.36,.30,.28,(-.85,-.28,.352),-.12,7,KR,ED,tp); box_plain(.40,.34,.36,(.90,-.27,0),-.10,4,KR,ED,tp)
    r,_=tv('off',feet=False); rm=remote((0,0,0)); B=Bits(); up=dust(60,(.1,-.9,.6),(1.4,1.4,1.1))
    world('apartment',.22,.6); area((-2.1,-1.9,2.0),(.1,-.3,.25),.9,82,(.88,.94,1)); area((1.8,-3.2,2.4),(.2,-.2,.4),1.2,9,(1,.88,.74)); cam=camera((0,-1,1),(0,0,1),35,3.2)
    def u(f):
        t=tm1(f); x=f/FPS; p,q=samp('D',t); r.location=p; r.rotation_quaternion=q; p2,q2=samp('Q',t); rm.location=p2-Vector((0,0,.0087)); rm.rotation_quaternion=q2; d.rotation_euler=(0,0,-math.radians(rbd.alpha(t))); B.upd(t); c=p+q@Vector((0,0,.35)); k=ease((x-.55)/1.3); j=math.exp(-max(0,t-THIT)*9)*(t>=THIT)
        aim(cam,Vector(lerp((.36,-2.50,.62),(.30,-2.34,.72),ease(x/2.4)))+shake(x,.014)+Vector((0,0,.012*j*math.sin(f*2.6))),lerp((.05,-.15,.66),(.04,-.35,.47),k),lerp((c.x,c.y-.02,c.z),(c.x,c.y-.25,.05),k),.012*math.sin(x*1.6)+.010*j*math.sin(f*3.1)); up(x)
    return u,60
FLK=[0,0,0,0,.05,.55,1.0,.25,.0,.0,.7,1.05,.95,.4,.9,1.,1.,.97,1.,1.02,.55,.98,1.,1.,1.,.96,1.,1.,1.03,1.,.7,1.,1.,.98]
def s2():
    obj('floor',[(-4,-5,0),(4,-5,0),(4,3,0),(-4,3,0)],[(0,1,2,3)],m_tilefloor(rough=.12)); wl=m_paint('#a9a79c'); box('wb',8,.1,3.2,wl,(0,.40,1.6),0); box('sk',8,.016,.095,m_simple('#d9d5ca',.45),(0,.342,.0475),.004)
    KR,ED=m_kraft(),m_edge(); tp=m_tape('#a8743c'); box_plain(.60,.42,.40,(-.315,.10,0),.012,3,KR,ED,tp); box_plain(.62,.44,.40,(.312,.095,0),-.02,6,KR,ED,tp); box_plain(.40,.34,.36,(.98,.02,0),-.16,4,KR,ED,tp)
    r,sc=tv('br',feet=False); r.location=(0,-.03,.414); r.rotation_quaternion=Quaternion((1,0,0),-.075); rm=remote((.30,-.09,.411),-.5)
    world('dawn',.10,2.); desat(.15); area((-2.0,-2.4,1.7),(0,0,.4),1.0,10,(.42,.62,1)); area((1.9,-1.4,2.2),(.2,0,.7),.5,2.2,(1,.76,.5)); cam=camera((0,-1,1),(0,0,1),45,2.8); up=dust(40,(.0,-.4,.8),(1.2,.7,.8),4)
    C=Vector((.115*SW,-.05,.414+.018+.57*SH))
    def u(f):
        x=f/FPS; pw=FLK[f] if f<len(FLK) else (1+.03*math.sin(f*2.1)); sc.pow.outputs[0].default_value=pw*1.75; sc.alt.outputs[0].default_value=1. if f in(6,10,20,21,30,41,42) else 0.
        k=ease((x-.55)/1.65); aim(cam,Vector(lerp((.30,-.72,.86),(.10,-2.02,.98),k))+shake(x,.007),lerp(tuple(C),(.03,0,.80),k),lerp(tuple(C),(.05,-.05,.75),k),.03*(1-k)); up(x)
    return u,58
def strip(P,m,w,name): # ribbon that can be laid progressively
    o=ribbon(P,m,w,.0022,name); vs=[v.co.copy() for v in o.data.vertices]; n=len(vs)//2; L=[0]
    for i in range(1,n): L.append(L[-1]+(vs[2*i]-vs[2*i-2]).length)
    def lay(q):
        q*=L[-1]; o.hide_render=q<=.002; j=max(0,min(n-2,int(np.searchsorted(L,q,'right'))-1)); g=min(1,(q-L[j])/max(1e-6,L[j+1]-L[j]))
        for i in range(n):
            for s in(0,1): o.data.vertices[2*i+s].co=vs[2*i+s] if L[i]<=q else vs[2*j+s].lerp(vs[2*j+2+s],g)
        o.data.update()
    return o,lay
def m_pad(c,n):
    k=N('pad'); v=k.coord('Object'); p=k.n('ShaderNodeSeparateXYZ'); k.l(v,p.inputs[0]); s_=lambda op:k.math('ABSOLUTE',k.math('SINE',k.math('MULTIPLY',k.math(op,p.outputs[0],p.outputs[1]),n))); q=k.math('POWER',k.math('MULTIPLY',s_('ADD'),s_('SUBTRACT')),.35); k.set(Base_Color=k.mix(q,tuple(x*.55 for x in lin(c)),lin(c)),Roughness=.95,Sheen_Weight=.5); k.bump(k.noise(v,300,2),.5,.0015,k.bump(q,.8,.007)); return k.m
def s3():
    obj('floor',[(-4,-5,0),(4,-5,0),(4,4,0),(-4,4,0)],[(0,1,2,3)],m_tilefloor(('#c3b8a6','#ddd4c5'),.8,rough=.2)); wl=m_paint('#7f9093'); wh=m_simple('#f0ede6',.45); window_wall(wl,wh,-2.0,-.75,1.5,1.7,1.8); box('wb',8,.1,3.2,wl,(1.4,1.55,1.6),0); box('sk',8,.016,.095,wh,(1.4,1.492,.0475),.004); world('apartment',.62); sun(math.radians(33),math.radians(24),7.5)
    area((1.6,-2.6,2.2),(0,0,.5),1.5,26,(1,.95,.88))
    # moving blanket under everything, foam sill
    q=m_pad('#3f4f66',46.); n=70; v=[];ff=[]
    for j in range(n+1):
        for i in range(n+1): a,b=(i/n-.5)*1.9,(j/n-.5)*1.15; v.append((a,b,.012+.010*mn.fractal(Vector((a*3,b*3,2)),1.,2.,3)*min(1,max(0,(abs(b)-.12)/.15))+.004))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; ff.append((a,a+1,a+n+2,a+n+1))
    o=obj('bl',v,ff,q,True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.010; o.rotation_euler[2]=.05
    fm=m_foam(); Z=.052; r,_=tv('off',feet=False,cable=False); r.location=(0,0,Z)
    F=[]
    for sx in(-1,1):
        for sz in(-1,1): c=foam_corner(fm,sx,sz); c.location=(sx*TW/2,0,Z+(TH_ if sz>0 else 0)); F.append((c,sx,sz,c.location.copy()))
    KR,ED=m_kraft(),m_edge(); BX,BY,BZ=1.075,.165,.668; b,_f=carton(BX,BY,BZ,KR,ED,(0,0,0,0),print_='tvbox',name='y',seed=3,sag=.003,floor=False); BO=.018; 
    # sealed top: tape along the seam comes with the sleeve
    tp=m_tape(); tape_strip(b,BX,BY,BZ,tp,.05,.09)
    web=m_web(); ST=[]
    for x in(-.405,.405):
        P=[];h=BZ+.012;d_=BY/2+.007; pts=[(-d_,.004),(-d_,h-.012),(-d_+.012,h),(d_-.012,h),(d_,h-.012),(d_,.004)]
        for i in range(len(pts)-1):
            (y0,z0),(y1,z1)=pts[i],pts[i+1]; L=math.hypot(y1-y0,z1-z0); m_=max(1,int(L/.02)); nn=(0,-(z1-z0)/L*-1*-1,(y1-y0)/L)
            for a in range(m_): k=a/m_; P.append(((x,y0+(y1-y0)*k,z0+(z1-z0)*k),nn))
        P.append(((x,)+pts[-1],nn)); o,lay=strip(P,web,.045,'strap'); o.parent=b; ST.append(lay)
    met=m_steel('#a9adb0',.32); blk=m_simple('#17181a',.45); RT=[]
    for x in(-.405,.405): g=ratchet((x,-BY/2-.012,.30),met,blk); g.rotation_euler=(0,math.pi/2,0); g.parent=b; RT.append(g)
    # ready stack of the crew + plant behind
    for (sx,sy,sz,loc,rz,sd) in((.52,.42,.38,(-.62,1.02,0),.08,5),(.46,.38,.34,(-.60,1.03,.392),-.06,6),(.50,.42,.40,(.72,1.05,0),-.10,8),(.42,.36,.30,(.70,1.04,.412),.07,9)):
        a,_=carton(sx,sy,sz,KR,ED,(0,0,0,0),print_='logo',name='z%d'%sd,seed=sd,sag=.003); a.location=loc; a.rotation_euler[2]=rz; tape_strip(a,sx,sy,sz,tp)
    up=dust(60,(.0,-.3,.8),(1.5,1.2,1.0),7); cam=camera((0,-1,1),(0,0,1),38,2.8)
    def u(f):
        x=f/FPS
        for i,(c,sx,sz,l0) in enumerate(F):
            if sz<0: continue
            k=ease((x-(.10 if sx<0 else .26))/.34); e=1-k; c.location=l0+Vector((sx*.10*e,-.02*e*0,.30*e)); c.rotation_euler=(0,sx*.35*e,0)
        k=max(0,min(1,(x-.50)/.84)); k2=k*k*(3-2*k); sq=.004*math.sin(max(0,x-1.34)*40)*math.exp(-max(0,x-1.34)*12)*(x>1.34); b.location=(0,.017,BO+1.62*(1-k2)+max(0,sq)); b.rotation_euler=(.02*(1-k2),.035*(1-k2)*math.sin(x*4),0); b_h=x<.50
        for o in [b]+list(b.children_recursive):
            if o.name.startswith('strap') or o.parent in RT: continue
            o.hide_render=b_h
        for i,lay in enumerate(ST): lay(ease((x-(1.50+.16*i))/.42))
        for i,g in enumerate(RT):
            k=ease((x-(1.90+.14*i))/.16); g.scale=(1,1,1)
            g.location.y=-BY/2-.012-.10*(1-k)
            for o in g.children: o.hide_render=k<=.02
        k=ease(x/2.5); aim(cam,Vector(lerp((.52,-2.05,.88),(.24,-2.30,.66),k))+shake(x+7,.007),lerp((.02,0,.52),(.0,0,.50),k),lerp((.1,-.05,.45),(0,-.09,.40),k)); up(x)
    return u,70
def leafplant(loc,h,seed,pot='#d8d0c4',n=26):
    rng=random.Random(seed); p=lathe([(.001,0),(.11,0),(.145,.26),(.155,.28),(.142,.28),(.13,.24),(.001,.24)],m_simple(pot,.7),48); p.location=loc; k=N('leaf'); vv=k.coord('Object'); k.set(Base_Color=k.ramp(k.noise(vv,8,3),[(.3,lin('#23401f')),(.7,lin('#4c7038'))]),Roughness=.38); v=[];f=[];m=12
    for i in range(m+1):
        t=i/m; w=.05*math.sin(math.pi*min(1,t*.96+.04))**.7*(1-t*.2)
        for s in(-1,0,1): v.append((s*w,.5*t*t*.62,t*.62-.28*t*t*t-(0 if s else .010)))
    for i in range(m):
        for s in(0,1): f.append((i*3+s,i*3+s+1,i*3+s+4,i*3+s+3))
    me=obj('leafm',v,f,k.m,True); me.hide_render=True
    for i in range(n): o=link(bpy.data.objects.new('lf',me.data)); o.parent=p; o.location=(rng.uniform(-.04,.04),rng.uniform(-.04,.04),.24); s=rng.uniform(.75,1.35)*h; o.scale=(s*.9,s*rng.uniform(.5,1.1),s); o.rotation_euler=(rng.uniform(-.15,.1),0,i*2.4)
    return p
def m_walnut():
    w=N('walnut'); c=w.coord('Object',(1.1,11,11)); g=w.noise(c,4,7,.62,.8); w.set(Base_Color=w.ramp(g,[(.3,lin('#4a2d1a')),(.7,lin('#8f6340'))]),Roughness=.36,Coat_Weight=.2,Coat_Roughness=.2); w.bump(g,.12,.001); return w.m
def s4():
    wl=m_paint('#7d9488'); wh=m_simple('#e9e5dc',.45); box('wb',8,.1,3.4,wl,(0,.50,1.7),0); box('sk',8,.016,.11,wh,(0,.442,.055),.004)
    obj('floor',[(-4,-5,0),(4,-5,0),(4,3,0),(-4,3,0)],[(0,1,2,3)],m_tilefloor(('#a89a86','#c2b6a3'),.8,'#7d7466',.22))
    k=N('rug'); v=k.coord('Object'); n1=k.noise(v,3,4); ws=k.n('ShaderNodeTexWave',bands_direction='X'); ws.inputs['Scale'].default_value=70; ws.inputs['Distortion'].default_value=1.5; k.l(v,ws.inputs[0]); k.set(Base_Color=k.mix(n1,lin('#b9a88f'),lin('#e3d8c5')),Roughness=1.,Sheen_Weight=.4); k.bump(k.noise(v,240,2),.8,.004,k.bump(ws.outputs[1],.6,.004)); box('rug',2.6,1.7,.016,k.m,(.1,-1.25,.008),.006)
    W=m_walnut(); X=1.36; box('ct',X,.40,.028,W,(0,.20,.476),.004); box('cb',X,.40,.028,W,(0,.20,.176),.004)
    for x in(-X/2+.014,-.215,.215,X/2-.014): box('cs',.028,.385,.272,W,(x,.205,.326),.003)
    box('cbk',X-.03,.01,.28,m_simple('#2a1c12',.7),(0,.392,.326),0)
    for x in(-.452,.452): box('dr',.440,.018,.262,W,(x,.008,.326),.003); kn=flat(lathe([(.001,.020),(.010,.020),(.012,.016),(.006,.008),(.006,0)],m_steel('#b08d57',.28),24)); kn.location=(x*.66,-.001,.38)
    for x in(-.58,.58):
        for y in(.06,.34): tube([(x,y,.165),(x*1.03,y+(.02 if y>.2 else -.02),.0)],.013,m_simple('#1b1512',.4),14)
    # on the shelf: books, small bowl
    z=.190
    rng=random.Random(5); xx=-.17
    for i,c in enumerate(('#8c3b2a','#2c4658','#d2c1a0','#4b6353','#a87b43')): w_=rng.uniform(.018,.032); h_=rng.uniform(.17,.215); box('bk',w_,.145,h_,m_simple(c,.6),(xx+w_/2,.12,z+h_/2),.002); xx+=w_+.0015
    bw=lathe([(.001,0),(.035,0),(.075,.04),(.082,.058),(.077,.058),(.068,.04),(.001,.008)],m_simple('#cfc4b2',.35)); bw.location=(.10,.13,z)
    r,sc=tv('ok',feet=True); r.location=(0,.19,.4905+.056)
    # floor lamp with a linen shade (left), plant (right)
    lx,ly=-.69,.05; blk=m_simple('#1a1a1a',.35); tube([(lx,ly,.02),(lx,ly,1.42)],.008,blk,14); b=lathe([(.001,.022),(.12,.020),(.13,.012),(.13,0)],blk); b.location=(lx,ly,0)
    k=N('shade'); v=k.coord('Object'); ln=k.noise(k.coord('Object',(1,1,.15)),170,2); k.set(Base_Color=(*lin('#e6d3b2'),1),Roughness=.95,Emission_Color=(1,.62,.30,1),Emission_Strength=.95); k.bump(ln,.5,.001); sh=lathe([(.175,0),(.125,.24),(.123,.24),(.173,0)],k.m,64); sh.location=(lx,ly,1.30)
    for zz,e in((1.40,24),): lp=bpy.data.lights.new('lp','POINT'); lp.energy=e; lp.color=(1,.66,.36); lp.shadow_soft_size=.05; o=link(bpy.data.objects.new('lp',lp)); o.location=(lx,ly,zz)
    sh.visible_shadow=True
    leafplant((.77,.02,0),1.25,3,'#c9b9a2')
    # coffee table in front, out of focus: mug + remote
    box('tb',.80,.42,.026,W,(.05,-1.02,.40),.006)
    for x in(-.31,.41):
        for y in(-1.18,-.86): tube([(x,y,.39),(x,y,.016)],.011,blk,12)
    remote((.20,-1.05,.413),.55); mg=lathe([(.001,0),(.036,0),(.040,.006),(.041,.09),(.0385,.092),(.036,.088),(.036,.010),(.001,.008)],m_simple('#d9643a',.28,Coat_Weight=.4)); mg.location=(-.14,-1.0,.413); hd=tube(smooth([(-.179,-1.0,.413+.072),(-.206,-1.0,.413+.066),(-.206,-1.0,.413+.032),(-.178,-1.0,.413+.022)],20),.0055,mg.data.materials[0],10)
    world('dawn',.10,1.2); area((2.4,-2.6,2.2),(0,0,.8),1.4,30,(.60,.74,1)); area((-1.6,-2.9,2.4),(0,-.4,.4),1.2,30,(1,.78,.55)); up=dust(40,(0,-.5,1.0),(1.3,.9,1.0),5); cam=camera((0,-1,1),(0,0,1),38,2.6)
    def u(f):
        x=f/FPS; pw=ease((x-.30)/.35); sc.pow.outputs[0].default_value=1.55*pw+.004; k=ease(x/2.6); aim(cam,Vector(lerp((.20,-2.66,1.12),(.05,-2.36,1.06),k))+shake(x,.005),lerp((.0,.1,.92),(.0,.1,.90),k),(0,.18,.82)); up(x)
    return u,60
if __name__=='__main__':
    sh=sys.argv[1]; fr=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 360; spp=int(sys.argv[4]) if len(sys.argv)>4 else 10
    reset(); u,n=globals()[sh](); render_cfg(w,w*16//9,spp,float(os.environ.get('EV',{'s1':.1,'s2':.1,'s3':.1,'s4':.2}[sh]))); s=bpy.context.scene; c=s.cycles; c.max_bounces=4; c.diffuse_bounces=int(os.environ.get('DB','2')); c.glossy_bounces=2; c.transmission_bounces=4; c.adaptive_threshold=float(os.environ.get('AT','.05'))
    fs=range(n) if fr=='all' else [int(x) for x in fr.split(',')]; d=f'{R}/out/{sh}_{w}'; os.makedirs(d,exist_ok=True); s.view_layers[0].update(); prev={}
    mv=[o for o in bpy.data.objects if o.name in('TV','cam','door','remote','y') or o.name.startswith('foam') or (o.name.startswith('ch') and o.name[2:3] in('','.'))]
    for f in range(n):
        u(f)
        for o in mv:
            if o.rotation_mode=='QUATERNION':
                q=o.rotation_quaternion.copy()
                if o.name in prev and q.dot(prev[o.name])<0: q.negate(); o.rotation_quaternion=q
                prev[o.name]=q; o.keyframe_insert('rotation_quaternion',frame=f)
            else: o.keyframe_insert('rotation_euler',frame=f)
            o.keyframe_insert('location',frame=f)
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    print('setup ok',n,flush=True)
    for f in fs:
        p=f'{d}/{f:04d}.png'
        if fr=='all' and os.path.exists(p): continue
        t=time.time(); s.frame_set(f); u(f); shoot(p); print('F',f,round(time.time()-t,1),flush=True)
