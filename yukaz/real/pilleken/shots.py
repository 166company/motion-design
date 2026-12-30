# "Lift işləmir": s1 paltaryuyan pilləkəndən aşır → s2 meydançaya çırpılır → s3 örtük, kəmər, pilləkən arabası → s4 yeni hamam, işləyir
import sys,time,pickle; from wash import *
FPS=24
ease=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
SIM=pickle.load(open(R+'/out/sim.pkl','rb')) if os.path.exists(R+'/out/sim.pkl') else None
def pose(t):
    T=SIM['T'];D=SIM['D']; i=max(0,min(len(T)-2,int(t*240))); k=min(1,max(0,t*240-i)); a,b=D[i],D[i+1]; q=Quaternion(a[1]); r=Quaternion(b[1])
    if q.dot(r)<0: r.negate()
    return Vector(a[0]).lerp(Vector(b[0]),k),q.slerp(r,k)
TH=1.94   # the big crash
class Chips:
    """terrazzo + plaster splinters thrown by every hit, bouncing on the stair profile"""
    def __init__(s,ev,seed=3):
        rng=np.random.default_rng(seed); ms=[m_simple(c,.9) for c in('#a39c90','#d9d2c4','#6f6860')]; base=[]
        for i in range(9):
            p=rng.normal(0,1,(8,3))*np.array([1,.8,.45]); bm=bmesh.new(); [bm.verts.new(q) for q in p]; bmesh.ops.convex_hull(bm,input=bm.verts[:]); me=bpy.data.meshes.new('chip'); bm.to_mesh(me); bm.free(); me.materials.append(ms[i%3]); base.append(me)
        s.L=[]
        for (t0,p,n,sp) in ev:
            for i in range(n):
                z=float(np.clip(rng.lognormal(-6.2,.7),.0006,.012)); o=link(bpy.data.objects.new('ch',base[rng.integers(9)])); o.scale=(z,)*3; o.rotation_mode='QUATERNION'; a=rng.uniform(0,6.283); el=abs(rng.normal(.5,.4)); v=sp*rng.lognormal(0,.5)
                x=np.array(p)+rng.normal(0,.03,3); x[2]=max(x[2],prof(x[1])+.01); vv=np.array([math.cos(a)*math.cos(el)*v,math.sin(a)*math.cos(el)*v-.5,math.sin(el)*v*1.2]); tr=[x.copy()]; dt=1/240; sl=False
                for k in range(300):
                    if not sl:
                        vv[2]-=9.81*dt; x=x+vv*dt
                        if abs(x[0])>HW-.01 and x[1]>Y0: x[0]=np.sign(x[0])*(HW-.01); vv[0]*=-.3
                        g=float(prof(x[1]))+z*.4
                        if x[2]<g:
                            if g-x[2]>.06: x[1]-=vv[1]*dt; vv[1]*=-.3
                            else:
                                x[2]=g; vv[2]*=-.32; vv[:2]*=.6
                                if abs(vv[2])<.25: sl=True
                    tr.append(x.copy())
                s.L.append((o,t0,np.array(tr),Vector(rng.normal(0,1,3)).normalized(),rng.uniform(8,50),z))
    def upd(s,t):
        for o,t0,tr,ax,w,z in s.L:
            d=t-t0; o.hide_render=d<0; k=min(len(tr)-2,max(0,d*240)); i=int(k); p=tr[i]+(tr[i+1]-tr[i])*(k-i); o.location=p; mv=np.linalg.norm(np.diff(tr[:i+2],axis=0),axis=1).sum(); o.rotation_quaternion=Quaternion(ax,w*mv)
def evs():
    big={}
    return [(h[0],h[2],int(min(420,60+h[1]*.9)),min(2.6,.7+h[1]/200)) for h in SIM['hits']]
class Dents:
    """every part of the machine is pushed in together; the shell also gets a damage mask"""
    def __init__(s,r,skip):
        bpy.context.view_layer.update(); iR=r.matrix_world.inverted(); s.P=[]; s.n=-1
        for o in r.children_recursive:
            if o.type!='MESH' or any(a in skip for a in [o.parent]): continue
            M=np.array(iR@o.matrix_world); c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); s.P.append((o,np.linalg.inv(M),c@M[:3,:3].T+M[:3,3]))
            if o.name.startswith('shell'): s.sh=o; o.data.attributes.new('dmg','FLOAT','POINT')
    def set(s,hits):
        if len(hits)==s.n: return
        s.n=len(hits)
        for o,iM,p in s.P:
            q=p.copy(); W=np.zeros(len(p))
            for (c,r,d) in hits:
                e=p-np.array(c); L=np.linalg.norm(e*[1,1,.8],axis=1); w=np.exp(-(L/r)**2); inn=np.array([0,0,.42])-c; inn[2]*=.6; inn/=np.linalg.norm(inn); rip=1+.22*np.sin(e[:,2]*58+e[:,0]*31)*np.exp(-(L/r/1.2)**2); q+=np.outer(w*d*rip,inn); W=np.maximum(W,np.exp(-(L/r/.8)**2)*min(1,d/.03))
            o.data.vertices.foreach_set('co',(q@iM[:3,:3].T+iM[:3,3]).ravel()); o.data.update()
            if o is s.sh: o.data.attributes['dmg'].data.foreach_set('value',W)
def wm():
    r,H,sh,gl=machine(); DW=link(bpy.data.objects.new('DW',None)); DW.parent=r; DW.location=(-.192,-MD/2,.783)
    for o in list(r.children):
        if o.name.split('.')[0] in('dw','dwh'): o.parent=DW; o.location=Vector(o.location)-Vector((-.192,-MD/2,.783))
    return r,H,Dents(r,(H,DW)),DW
def dents(t):
    D=[(h[0],h[3],.075,.012+.010*min(1,h[1]/200)) for h in SIM['hits'] if h[0]<TH-.05]
    D+=[(TH,(.30,-.28,.03),.15,.075),(TH,(.30,.02,.40),.17,.050),(TH,(.29,-.28,.83),.12,.045),(TH,(-.29,-.28,.0),.09,.03)]
    return [d[1:] for d in D if t>=d[0]]
def door(t):
    # the latch gives way at the crash; swings, bounces on its hinge
    d=t-TH-.01
    return 0 if d<0 else 1.62*(1-math.exp(-d*9)*math.cos(d*13))
def tm1(f): return .50+.0204*f
def s1():
    stairwell(); day(); r,H,DN,DW=wm(); C=Chips([e for e in evs() if e[0]<TH-.02]); up=dust(60,(.1,-2.4,1.3),(1.1,2.6,1.6)); cam=camera((0,-1,1),(0,0,1),30,4.0)
    def u(f):
        t=tm1(f); x=f/FPS; p,q=pose(t); r.location=p; r.rotation_quaternion=q; H.rotation_euler=(0,0,0); C.upd(t); DN.set(dents(t)); c=p+q@Vector((0,0,.42)); k=ease(x/2.3)
        aim(cam,Vector(lerp((.22,-3.95,1.12),(.30,-4.12,.86),k))+shake(x,.022),lerp((.0,.0,1.92),(.02,-.4,1.62),k),c,.014*math.sin(x*1.5)); up(x)
    return u,54
def tm2(f):
    # comes in fast, slows as the door breaks loose
    return TH-.24+sum(.0285 if i<9 else .0285+(.0125-.0285)*ease((i-9)/5) if i<30 else .0125+(.040-.0125)*ease((i-28)/10) for i in range(int(f)))
def s2():
    stairwell(); day(); r,H,DN,DW=wm(); C=Chips(evs(),5); up=dust(60,(.1,-3.0,.7),(1.1,1.8,1.2),4); cam=camera((0,-1,1),(0,0,1),24,4.0)
    def u(f):
        t=tm2(f); x=f/FPS; p,q=pose(t); r.location=p; r.rotation_quaternion=q; H.rotation_euler=(0,0,-door(t)); C.upd(t); DN.set(dents(t)); g=1-math.exp(-max(0,t-TH)*10); DW.location=(-.192,-MD/2-.040*g,.783-.012*g); DW.rotation_euler=(.22*g,.10*g,-.16*g); H.rotation_euler[1]=.10*g
        c=p+q@Vector((0,-.2,.42)); j=math.exp(-max(0,t-TH)*9)*(t>=TH); k=ease(x/2.4)
        aim(cam,Vector(lerp((.40,-4.50,.72),(.42,-4.48,.98),k))+shake(x+4,.012)+Vector((0,0,.012*j*math.sin(f*2.6))),lerp((-.02,-2.5,.80),(-.20,-3.1,.62),k),c,.01*math.sin(x*2)+.012*j*math.sin(f*3.1)); up(x)
    return u,60
def climb(ax,arm,rw):
    """tri-star rolls down the flight: axle (y) → (z, angle) with real wheel contact"""
    N_=NS*TR
    def f(s):  # s = steps travelled
        i=math.floor(s); p=s-i; k=ease((p-.38)/.62); th=(i+k)*2*math.pi/3; y=-(i*TR+TR*(.38*0+ (p/.38*.10 if p<.38 else .10+(.90)*k)))   # roll a little on the tread, then step over the nose
        return y,th
    return f
def wheel_z(y,th,arm,rw,a0):
    """lowest axle height at which none of the three wheels enters the stairs"""
    zs=[]
    for i in range(3):
        a=a0+th+i*2*math.pi/3; wy=y+arm*math.cos(a); dz=arm*math.sin(a); s=np.linspace(-rw,rw,61); zs.append((prof(wy+s+.02)+np.sqrt(np.maximum(0,rw*rw-s*s))).max()-dz)
    return max(zs)
def s3():
    stairwell(); day(); par=link(bpy.data.objects.new('WMp',None)); par.rotation_mode='QUATERNION'; r,H,sh,gl=machine(); r.parent=par; r.rotation_mode='QUATERNION'; packed(r); C,AX,ARM,RW=dolly(r); up=dust(60,(.1,-1.6,1.2),(1.1,2.2,1.4),7); cam=camera((0,-1,1),(0,0,1),35,3.2)
    A0=math.radians(-90+60+8); ys=-.62; f_=climb(AX,ARM,RW); LEAN=math.radians(33); n=62
    Z=[];S=[]
    for i in range(-6,n+7): s=max(0,(i-0)/24*1.02)+.15; S.append(s); y,th=f_(s); Z.append(wheel_z(ys+y,th,ARM,RW,A0))
    Z=np.array(Z); K=np.exp(-.5*(np.arange(-2,3)/.8)**2); K/=K.sum(); Zs=np.maximum(Z,np.convolve(np.pad(Z,2,'edge'),K,'valid')-.0)
    Z0L=float(np.mean([Zs[i]+RI*(S[i]-.15) for i in range(len(S))]))
    def u(f):
        x=f/FPS; y,th=f_(S[f+6]); z=Zs[f+6]; lean=LEAN+.018*math.sin(x*5.1)+.02*math.sin(th*3); M=Matrix.Translation((.0,ys+y,z))@Matrix.Rotation(.0,4,'Z')@Matrix.Rotation(-lean,4,'X')@Matrix.Translation(-AX); par.location=M.translation; par.rotation_quaternion=M.to_quaternion()
        for c,W in C:
            c.rotation_euler=(A0+th+lean,0,0)
            for i,w in enumerate(W): w.rotation_euler=((y*-1)/RW*.6,0,0)
        k=x/2.75; sl=S[f+6]; ol=Vector((0,ys-TR*(sl-.10)*.94,Z0L-RI*(sl-.15)*.94)); o=ol; aim(cam,o+Vector(lerp((.34,-1.78,.98),(.20,-1.92,.80),k))+shake(x+7,.010),o+Vector(lerp((.02,-.28,.13),(.0,-.28,.12),k)),o+Vector((0,-.40,.38)),0); up(x)
    return u,n
def s4():
    room=None; ter=m_terrazzo('#c9c3b6',('#efeae0','#8f8a82','#c79c7a','#a9a59c'),.12,60); obj('floor',[(-2,-3,0),(3,-3,0),(3,.6,0),(-2,.6,0)],[(0,1,2,3)],ter); tiles(-1.5,1.9,0,2.6,.50,cols=('#a67862','#9c6e59','#ad806a','#956852')); wl=m_simple('#ddd3c2',.92)
    window_wall(wl,m_simple('#f0eee8',.45),-1.25,-.55,1.62,1.2,1.5); box('rw',.1,5,3,wl,(1.95,-1,1.5),0); box('bk',4,.1,3,wl,(.4,-3.4,1.5),0); box('ce',4,4.5,.1,m_simple('#efece6',.9),(.4,-1.2,2.75),0)
    world('apartment',1.0,1.0); area((.6,-2.6,2.2),(.1,.2,.6),1.6,26,(1,.93,.84)); sun(math.radians(30),math.radians(35),8.5,(1,.80,.56),1.2)
    w=N('oak'); g=w.noise(w.coord('Object',(1.2,14,14)),4,7,.6,.7); w.set(Base_Color=w.ramp(g,[(.3,lin('#8a5d36')),(.7,lin('#c29a68'))]),Roughness=.38,Coat_Weight=.2); w.bump(g,.12,.001); W=w.m
    box('ctop',1.62,.64,.040,W,(.32,.17,.905),.004); box('cs',.034,.60,.885,W,(-.46,.17,.4425),.003); box('cs',.034,.60,.885,W,(.36,.17,.4425),.003); box('cs',.034,.60,.885,W,(1.10,.17,.4425),.003); 
    for z in(.20,.56): box('sh',.72,.58,.025,W,(.73,.18,z),.003)
    r,H,sh,gl=machine('on'); r.location=(-.05,.155,.016); r.rotation_quaternion=Quaternion()
    # laundry: tumbles in the drum behind the glass
    F=-MD/2; D=link(bpy.data.objects.new('drm',None)); D.parent=r; D.location=(0,F+.17,DC[1]); D.rotation_mode='XYZ'; cols=('#e9e4d8','#c4553a','#35557a','#e3b24a','#efeae0','#7f9d8f'); CL=[]
    for i,c in enumerate(cols): CL.append(cloth(m_simple(c,.85,Sheen_Weight=.3),(0,0,0),(.098,.085,.084),i*3.7,r))
    lp=bpy.data.lights.new('dl','POINT'); lp.energy=.9; lp.shadow_soft_size=.02; lo=link(bpy.data.objects.new('dl',lp)); lo.parent=r; lo.location=(.05,F+.03,DC[1]+.13)
    # on the counter: folded towels, glass bottle, plant; on the floor: folded blanket + orange strap
    rng=random.Random(4); z=.927
    for i,(c,h) in enumerate((('#e8dfcf',.052),('#c9714a',.046),('#8fa79a',.050))):
        k=N('twl'); v=k.coord('Object'); k.set(Base_Color=(*lin(c),1),Roughness=1.,Sheen_Weight=.6); k.bump(k.noise(v,260,3),.9,.004); 
        for q in range(2): o=box('tw',.34-rng.random()*.01,.24,h/2,k.m,(.72+rng.uniform(-.006,.006),.18,z+h/4),.011,(0,0,rng.uniform(-.03,.03))); o.modifiers['b'].segments=4; z+=h/2
    bt=lathe([(.001,0),(.036,0),(.040,.006),(.040,.12),(.034,.142),(.016,.158),(.014,.20),(.017,.204),(.012,.204),(.011,.158),(.030,.14),(.035,.118),(.035,.012),(.001,.010)],m_glass((.55,.36,.18),.04)); bt.location=(.36,.24,.925); bt.visible_shadow=False
    p=plant((-.24,.28,.925)); 
    q=m_quilt(); zz=0
    for i in range(4): o=box('fb',.44-.012*i,.34-.01*i,.032,q,(.71,.16,.2125+.016+zz),.015,(0,0,rng.uniform(-.03,.03))); o.modifiers['b'].segments=4; zz+=.0325
    web=m_web(); P=[]
    for i in range(170): a=i/170*2*math.pi*7; rr=.022+.0046*a/(2*math.pi)*1.; P.append(((rr*math.cos(a),0,rr*math.sin(a)),(math.cos(a),0,math.sin(a))))
    o=ribbon(P,web,.05,.0028); o.rotation_euler=(math.pi/2,0,0); o.location=(.71,.12,.573+.027)
    bk=lathe([(.001,0),(.15,0),(.17,.02),(.185,.24),(.19,.26),(.18,.26),(.165,.03),(.001,.02)],None and 0 or m_simple('#c6a272',.9)); bk.location=(-.86,.16,0)
    up=dust(50,(-.2,-.3,1.0),(1.3,1.0,1.2),5); cam=camera((0,-1,1),(0,0,1),42,2.6)
    def u(f):
        x=f/FPS; a=x*4.6
        for i,o in enumerate(CL):
            ph=a+i*1.047; # carried up one side, falls across
            c=(ph%(2*math.pi))/(2*math.pi); 
            if c<.60: an=-2.2+c/.60*3.3; px,pz=.095*math.cos(an),.095*math.sin(an)
            else: s=(c-.60)/.40; a1=-2.2+3.3; X0,Z0=.095*math.cos(a1),.095*math.sin(a1); X1,Z1=.095*math.cos(-2.2),.095*math.sin(-2.2); px=X0+(X1-X0)*s; pz=Z0+(Z1-Z0)*s*s
            o.location=(px,F+.13+.035*(i%3),DC[1]+pz); o.rotation_euler=(.4*i,ph*1.0,.3*i)
        k=ease(x/2.75); vb=.0006*math.sin(f*2.2); r.location=(-.05+vb,.155,.016); aim(cam,Vector(lerp((.50,-1.98,1.05),(.30,-1.68,.95),k))+shake(x,.005),lerp((.10,.1,.80),(.05,.1,.83),k),(-.05,-.12,.5)); up(x)
    return u,62
def plant(loc,h=.55,seed=3):
    rng=random.Random(seed); p=lathe([(.001,0),(.055,0),(.070,.11),(.074,.125),(.066,.125),(.060,.10),(.001,.10)],m_simple('#c9b9a2',.7),40); p.location=loc; k=N('leaf'); vv=k.coord('Object'); k.set(Base_Color=k.ramp(k.noise(vv,8,3),[(.3,lin('#2b4d2b')),(.7,lin('#5f8a45'))]),Roughness=.4); v=[];f=[];n=12
    for i in range(n+1):
        t=i/n; w=.030*math.sin(math.pi*min(1,t*.96+.04))**.7
        for s in(-1,0,1): v.append((s*w,.5*t*t*.62,t*.62-.34*t*t*t-(0 if s else .008)))
    for i in range(n):
        for s in(0,1): f.append((i*3+s,i*3+s+1,i*3+s+4,i*3+s+3))
    me=obj('leafm',v,f,k.m,True); me.hide_render=True
    for i in range(24): o=link(bpy.data.objects.new('lf',me.data)); o.parent=p; o.location=(rng.uniform(-.02,.02),rng.uniform(-.02,.02),.10); s=rng.uniform(.7,1.3)*h; o.scale=(s,s*rng.uniform(.5,1.1),s); o.rotation_euler=(rng.uniform(-.15,.1),0,i*2.4)
    return p
if __name__=='__main__':
    sh=sys.argv[1]; fr=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 360; spp=int(sys.argv[4]) if len(sys.argv)>4 else 10
    reset(); u,n=globals()[sh](); render_cfg(w,w*16//9,spp,float(os.environ.get('EV','.15' if sh=='s4' else '-.05'))); s=bpy.context.scene; c=s.cycles; c.max_bounces=4; c.diffuse_bounces=int(os.environ.get('DB','2')); c.glossy_bounces=2; c.transmission_bounces=4; c.adaptive_threshold=float(os.environ.get('AT','.05'))
    fs=range(n) if fr=='all' else [int(x) for x in fr.split(',')]; d=f'{R}/out/{sh}_{w}'; os.makedirs(d,exist_ok=True); s.view_layers[0].update(); prev={}
    mv=[o for o in bpy.data.objects if o.name in('WM','WMp','WMdoor','DW','cam','drm') or o.name.startswith(('clu','whl','cl.')) or o.name=='cl' or (o.name.startswith('ch') and o.name[2:3] in('','.'))]
    if sh!='s1' or 1:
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
