import sys,time,pickle; from lib import *; from frac import *
FPS=24
ease=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def carpet_mat():
    k=N('carpet'); v=k.coord('Object'); w=k.n('ShaderNodeTexWave',bands_direction='Z',wave_profile='SAW'); w.inputs['Scale'].default_value=2.2; k.l(v,w.inputs[0])
    c=k.n('ShaderNodeTexChecker'); c.inputs['Scale'].default_value=26; k.l(v,c.inputs[0]); c.inputs[1].default_value=(*lin('#7a1f1a'),1); c.inputs[2].default_value=(*lin('#a3372a'),1)
    col=k.mix(k.ramp(w.outputs[1],[(.0,(0,0,0)),(.12,(1,1,1)),(.2,(0,0,0))]),c.outputs[0],lin('#d9c39a')); f=k.noise(v,320,2); k.set(Base_Color=col,Roughness=1.,Sheen_Weight=.4); k.bump(f,.8,.003); return k.m
def books(z,x,y,rot=0,seed=2):
    rng=random.Random(seed); cols=['#6d2f2a','#27405a','#c9b48c','#3d5245','#8b6a3f']; out=z
    pg=m_simple('#e9e0cc',.9)
    for i in range(3):
        w,d,h=rng.uniform(.2,.25),rng.uniform(.15,.18),rng.uniform(.022,.036); r=rot+rng.uniform(-.25,.25); m=m_simple(cols[(i+seed)%5],.55)
        for a,b,hh,mm in((w,d,.003,m),(w-.008,d-.008,h-.006,pg),(w,d,.003,m)):
            o=box('bk',a,b,hh,mm,(x,y,out+hh/2),.0012,(0,0,r)); out+=hh
    return out
def rug_roll(loc,rot,L=1.7,r=.095):
    v=[];f=[];n=150; m=carpet_mat()
    for i in range(n):
        a=i/n*2*math.pi*4.5; q=.022+(r-.022)*i/n
        for s,z in((0,0),(0,L)): v.append((q*math.cos(a),q*math.sin(a),z))
    for i in range(n-1): f.append((2*i,2*i+2,2*i+3,2*i+1))
    o=obj('rug',v,f,m,True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.010; o.location=loc; o.rotation_euler=rot; return o
def frame_art(loc,rot,w=.62,h=.82):
    fr=m_simple('#2a211b',.35); g=link(bpy.data.objects.new('fr',None)); g.location=loc; g.rotation_euler=rot
    k=N('art'); v=k.coord('Object',(1,1,1)); n=k.noise(v,2.4,2,.4,1.2); k.set(Base_Color=k.ramp(n,[(.35,lin('#e9dfcf')),(.47,lin('#d0906a')),(.52,lin('#7f8f8a')),(.62,lin('#e4d6bf'))]),Roughness=.8)
    for o in(box('a',w,.02,h,k.m,(0,.008,h/2),0),box('t',w+.05,.035,.03,fr,(0,0,h),.003),box('b',w+.05,.035,.03,fr,(0,0,0),.003),box('l',.03,.035,h+.03,fr,(-w/2-.01,0,h/2),.003),box('r',.03,.035,h+.03,fr,(w/2+.01,0,h/2),.003)): o.parent=g
    return g
def plant(loc,h=1.1,seed=3):
    rng=random.Random(seed); pot=m_simple('#d8d0c4',.7); v=[];f=[]
    prof=[(.0,.0),(.12,0),(.15,.28),(.165,.30),(.15,.30),(.14,.26),(0,.26)]; S=32
    for r,z in prof:
        for a in range(S): v.append((r*math.cos(a/S*6.2832),r*math.sin(a/S*6.2832),z))
    for k in range(len(prof)-1):
        for a in range(S): f.append((k*S+a,k*S+(a+1)%S,(k+1)*S+(a+1)%S,(k+1)*S+a))
    p=obj('pot',v,f,pot,True); p.location=loc; bevel(p,.004)
    k=N('leaf'); vv=k.coord('Object'); k.set(Base_Color=k.ramp(k.noise(vv,8,3),[(.3,lin('#23401f')),(.7,lin('#4c7038'))]),Roughness=.38,Subsurface_Weight=.0); lm=k.m
    # long arching leaf mesh (instanced)
    v=[];f=[];n=12
    for i in range(n+1):
        t=i/n; w=.045*math.sin(math.pi*min(1,t*.96+.04))**.7*(1-t*.2)
        for s in(-1,0,1): v.append((s*w,.0+.5*t*t*.62,t*.62-.28*t*t*t-(0 if s else .010)))
    for i in range(n):
        for s in(0,1): f.append((i*3+s,i*3+s+1,i*3+s+4,i*3+s+3))
    me=obj('leafm',v,f,lm,True); me.hide_render=True
    for i in range(26):
        o=link(bpy.data.objects.new('lf',me.data)); o.parent=p; o.location=(rng.uniform(-.04,.04),rng.uniform(-.04,.04),.26); s=rng.uniform(.75,1.35)*h; o.scale=(s*.9,s*rng.uniform(.5,1.1),s); o.rotation_euler=(rng.uniform(-.15,.1),0,i*2.4)
def base_set():
    room(win=False); window_wall(m_simple('#e3d8c8',.92),m_simple('#efece6',.45),-2.0,-.92); world('apartment',.6); sun(math.radians(32),math.radians(22),8)
    frame_art((.95,1.72,.02),(-.13,0,.05)); rug_roll((-.62,1.62,.0),(-.10,.07,.4)); plant((1.45,1.35,0),1.15)
KR=ED=None
def mats():
    global KR,ED; KR=m_kraft(); ED=m_edge()
def stack():
    a,_=carton(.56,.42,.36,KR,ED,(2,1,0,0),name='a',seed=1,sag=.010); a.location=(-.10,.42,0); a.rotation_euler[2]=.10
    b,F=carton(.50,.38,.33,KR,ED,(4,3,0,0),name='b',seed=7,sag=.009); b.location=(-.07,.41,.372); b.rotation_euler[2]=-.12; b.rotation_euler[1]=.018
    brown=m_tape('#a8743c'); tape_strip(a,.56,.42,.36,brown); 
    c,_=carton(.44,.36,.40,KR,ED,(118,140,120,95),name='c',seed=9,sag=.006); c.location=(-.72,.62,0); c.rotation_euler[2]=.35
    white=m_simple('#e9e4da',.95); 
    return books(.712,-.06,.36,.2)
def topple(t):
    """vase base-frame matrix for real time t. rocks, tips over the edge, falls."""
    top=STK; r=.054; px=.035
    if t<.95: th=math.radians(3.6)*math.sin(2*math.pi*t/.95)*(1 if t<.95 else 0)*(.55+.6*t); 
    else: th=0
    t1=.95; k=5.2; tr=t1+math.log(66/2.6)/k
    if t>=t1: th=math.radians(2.6)*(math.exp(k*(min(t,tr)-t1))-1)*66/63.4
    pv=Vector((px+(r if th>=0 else -r),.36,top)); M=Matrix.Translation(pv)@Matrix.Rotation(th,4,'Y')@Matrix.Translation((-(r if th>=0 else -r),0,0))
    if t>tr:
        dt=t-tr; w=math.radians(66)*k*.62; com=Vector((0,0,.16)); c0=M@com; v0=Vector((.60,-.12,-.40)); c=c0+v0*dt+Vector((0,0,-4.905))*dt*dt
        M=Matrix.Translation(c)@Matrix.Rotation(math.radians(66)+w*dt,4,'Y')@Matrix.Rotation(-.25*dt,4,'X')@Matrix.Translation(-com)
    return M,tr
def s1():
    global STK; mats(); base_set(); STK=stack(); v=vase([m_porcelain()]); up=dust(70,(.2,.2,.7),(1.6,1.4,1.3)); cam=camera((0,-1,1),(0,0,1),42,2.4)
    spin=Matrix.Rotation(.6,4,'Z')
    def u(f):
        x=f/FPS; t=x if x<1.62 else 1.62+(x-1.62)*.42; M,tr=topple(t); v.matrix_world=M@spin
        c=M@Vector((0,0,.16)); k=ease((x-1.3)/1.3); foc=c.copy()
        aim(cam,Vector(lerp((.52,-1.62,.98),(.60,-1.50,.78),ease(x/2.7)))+shake(x,.012),Vector((.05,.3,.88)).lerp(Vector((.22,.3,c.z*.75+.17)),k),foc,.012*math.sin(x*1.3)); up(x)
    return u,55
def impact():
    # vase pose at impact: lying, rim slightly down
    M=Matrix.Rotation(math.radians(101),4,'Y')@Matrix.Rotation(.6,4,'Z'); 
    return M
def s2():
    mats(); base_set(); global STK; STK=stack()
    P=[m_porcelain(),m_biscuit()]; v=vase(P); M=impact(); co=[(M@x.co) for x in v.data.vertices]; low=min(co,key=lambda p:p.z); zoff=-low.z
    contact=tuple(M.inverted()@low); sh=fracture(v,contact)
    T0=Matrix.Translation((.44,-.02,zoff+.0005))@M; VEL=Vector((.45,-.12,-3.35)); OM=Vector((0,3.0,0)); C=T0@Vector((0,0,.16)); rng=np.random.default_rng(4); cw=T0@Vector(contact)
    pts=[];pos=[];quat=[];vel=[];om=[]; objs=[]
    for s in sh:
        s.data.transform(T0); a=np.array([tuple(x.co) for x in s.data.vertices]); c=(a.min(0)+a.max(0))/2; s.data.transform(Matrix.Translation(-Vector(c))); s.matrix_world=Matrix(); sharp(s)
        d=Vector(c)-cw; h=Vector((c[0]-C.x,c[1]-C.y,0)); near=math.exp(-d.length/.10); 
        r=Vector(c)-C; vv=VEL*(1-.80*near)+OM.cross(r); vv+=h.normalized()*rng.uniform(.4,1.5)*(1+1.3*near)+Vector((0,0,rng.uniform(.5,2.3)+2.0*near)); 
        pts.append(a-c);pos.append(c);quat.append((1,0,0,0));vel.append(tuple(vv));om.append(tuple(rng.normal(0,5+9*near,3)));objs.append(s)
    # chips: hundreds of small splinters, instanced from six meshes (+ glaze on one face)
    chips=[]; bis=P[1]; gl=m_simple('#e9e6df',.12)
    base=[]
    for i in range(6):
        p=rng.normal(0,1,(7,3))*np.array([1,.8,.28]); bm=bmesh.new(); [bm.verts.new(q) for q in p]; bmesh.ops.convex_hull(bm,input=bm.verts[:]); me=bpy.data.meshes.new('chip'); bm.to_mesh(me); bm.free(); me.materials.append(bis); me.materials.append(gl)
        for q in me.polygons: q.material_index=int(abs(q.normal.z)>.8)
        base.append(me)
    for i in range(420):
        o=link(bpy.data.objects.new('ch',base[i%6])); z=float(np.clip(rng.lognormal(-6.35,.65),.0005,.0085)); o.scale=(z,z,z); a=rng.uniform(0,6.283); sp=rng.lognormal(.25,.55); el=abs(rng.normal(.35,.38))
        chips.append((o,Vector((cw.x+rng.normal(0,.02),cw.y+rng.normal(0,.02),.004+rng.uniform(0,.03))),Vector((math.cos(a)*math.cos(el)*sp+.3,math.sin(a)*math.cos(el)*sp,math.sin(el)*sp*1.25)),Vector(rng.normal(0,1,3)).normalized(),rng.uniform(10,60)))
    cache=R+'/out/sim.pkl'
    S=Sim(pts,pos,quat,vel,om); S.run(.62)
    def chip(o,p,vv,ax,w,t):
        z=p.z+vv.z*t-4.905*t*t; tb=(vv.z+math.sqrt(vv.z**2+19.62*p.z))/9.81
        if t<tb: q=p+vv*t; q.z=z; ang=w*t
        else:
            t2=t-tb; vz=.3*(9.81*tb-vv.z); td=2*vz/9.81; s=min(t2,td); hz=Vector((vv.x,vv.y,0)); q=p+hz*tb+hz*.45*(1-math.exp(-t2*7))/7*1.0; q.z=max(o.scale[0]*.3,vz*s-4.905*s*s+o.scale[0]*.3) if t2<td else o.scale[0]*.3; ang=w*tb+w*.4*s
        o.location=q; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Quaternion(ax,ang)
    FI=12
    def rt(f):
        g=f-FI
        if g<0: return g*.0085
        a=.0062; return a*g if g<20 else a*20+sum(a+(.0145-a)*ease((i-20)/14) for i in range(20,int(g)))+0
    up=dust(60,(.4,-.2,.35),(1.2,1.2,.8),3); cam=camera((0,-1,1),(0,0,1),50,2.8)
    def u(f):
        t=rt(f); hit=t>=0; v.hide_render=hit
        for o in objs: o.hide_render=not hit
        for c in chips:
            c[0].hide_render=not hit
            if hit: chip(*c,t)
        if not hit:
            A=C+VEL*t+Vector((0,0,-4.905*t*t)); v.matrix_world=Matrix.Translation(A)@Matrix.Rotation(OM.y*t,4,'Y')@Matrix.Translation(-C)@T0
            for o,p in zip(objs,pos): o.matrix_world=Matrix.Translation(p)
            for c in chips: chip(*c,0)
        else:
            x,q=S.at(t)
            for o,p,r in zip(objs,x,q): o.matrix_world=Matrix.Translation(p)@r.to_matrix().to_4x4()
        x=f/FPS; j=math.exp(-max(0,f-FI)*.22)*(1 if hit else 0)
        aim(cam,Vector(lerp((.60,-1.42,.17),(.54,-1.26,.21),ease(f/62)))+shake(x,.006)+Vector((0,0,.006*j*math.sin(f*2.6))),(.52,.0,.215),(.46,-.05,.08)); up(x)
    return u,62
def paper_nest(cx,cy,z0,z1,hx,hy,hole,n=2600,seed=1,par=None):
    rng=random.Random(seed); m1=m_simple('#c9a372',.9); m2=m_simple('#dcbd90',.9); meshes=[]
    for k in range(9):
        v=[];f=[];L=rng.uniform(.05,.10); cur=rng.uniform(20,70); tw=rng.uniform(-30,30); a=0;p=Vector((0,0,0)); n_=16
        for i in range(n_+1):
            s=i/n_; d=Vector((math.cos(a),math.sin(a),.35*math.sin(a*1.7+k))); p=p+d*L/n_; a+=cur*L/n_+rng.uniform(-.25,.25); w=Vector((0,0,1)).lerp(Vector((-math.sin(a),math.cos(a),0)),.5+.5*math.sin(tw*s*.1)).normalized()*.0021
            v+= [tuple(p-w),tuple(p+w)]
        for i in range(n_): f.append((2*i,2*i+2,2*i+3,2*i+1))
        me=bpy.data.meshes.new('st'); me.from_pydata(v,[],f); me.shade_smooth(); me.materials.append((m1,m2)[k%2]); meshes.append(me)
    c=0
    while c<n:
        x,y=rng.uniform(-hx,hx),rng.uniform(-hy,hy); d=math.hypot(x,y)
        if d<hole: continue
        z=z0+(z1-z0)*rng.random()**.35+.018*mn.noise(Vector((x*14,y*14,0)))+.03*math.exp(-((d-hole)/.03)**2)*rng.random()
        o=link(bpy.data.objects.new('p',meshes[c%9])); s=rng.uniform(.7,1.25); o.scale=(s,s,s); o.location=(cx+x*.94,cy+y*.94,z); o.rotation_euler=(rng.gauss(0,.45),rng.gauss(0,.45),rng.uniform(0,6.283)); o.parent=par; c+=1
def s4():
    mats(); base_set(); sx,sy,sz=.44,.40,.40; b,F=carton(sx,sy,sz,KR,ED,(128,150,140,128),print_='kovrek',name='y',seed=3,sag=.003)
    d,_=carton(.5,.4,.36,KR,ED,(0,0,0,0),print_='logo',name='z',seed=5,sag=.003); d.location=(-.56,.62,0); d.rotation_euler[2]=.18; tp=m_tape(); tape_strip(d,.5,.4,.36,tp)
    e,_=carton(.44,.36,.30,KR,ED,(0,0,0,0),print_='logo',name='w',seed=6,sag=.003); e.location=(-.58,.63,.372); e.rotation_euler[2]=.05; tape_strip(e,.44,.36,.30,tp)
    v=vase([m_porcelain()]); v.location=(0,0,.035); v.rotation_euler=(0,0,.35)
    paper_nest(0,0,.17,.245,sx/2-.03,sy/2-.03,.088,2600,1,b); box('fill',sx-.03,sy-.03,.02,m_simple('#a98455',1),(0,0,.17),0).parent=b
    n=40; T=tape_strip(b,sx,sy,sz,tp,.055,.085); vs=[x.co.copy() for x in T.data.vertices]; N2=len(vs)//2
    # arc-length parameter so the strip can be laid from left to right
    L=[0]
    for i in range(1,N2): L.append(L[-1]+(vs[2*i]-vs[2*i-2]).length)
    up=dust(60,(.1,-.1,.6),(1.2,1.0,.9),5); cam=camera((0,-1,1),(0,0,1),45,2.8); b.rotation_euler[2]=-.30; v.rotation_euler[2]=.05
    def u(f):
        x=f/FPS
        for i,(t0,a) in enumerate(((1.42,128),(1.54,150),(1.02,140),(1.12,128))):
            k=max(0,min(1,(x-t0)/.42)); k2=k*k*(2.2-1.2*k); set_=1.5*math.sin(max(0,x-t0-.42)*38)*math.exp(-max(0,x-t0-.42)*11)*(x>t0+.42)
            flap(F[i],a*(1-k2)+(1 if i<2 else 0)+abs(set_))
        q=ease((x-2.02)/.42)*L[-1]; T.hide_render=q<=.002
        for i in range(N2):
            for s in(0,1):
                if L[i]<=q: p=vs[2*i+s]
                else:
                    j=max(0,max([m for m in range(N2) if L[m]<=q])); g=min(1,(q-L[j])/max(1e-6,(L[min(N2-1,j+1)]-L[j]))); p=vs[2*j+s].lerp(vs[2*min(N2-1,j+1)+s],g)
                T.data.vertices[2*i+s].co=p
        T.data.update()
        k=ease((x-.2)/2.6); aim(cam,Vector(lerp((.10,-.98,1.22),(.16,-1.62,.56),k))+shake(x,.006),lerp((.0,.06,.46),(-.04,.05,.36),k),lerp((0,0,.33),(0,-.2,.25),k),0); up(x)
    return u,78
def stem(m,lm,p0,d,L,rng,nl=22):
    # eucalyptus: bent stem + round leaves (instances)
    v=[];f=[];p=Vector(p0);dr=Vector(d).normalized();n=24;S=6;pts=[]
    for i in range(n+1):
        pts.append((p.copy(),dr.copy())); dr=(dr+Vector((rng.gauss(0,.03),rng.gauss(0,.03),-.022))+Vector((d[0],d[1],0))*.02).normalized(); p=p+dr*L/n
    for i,(q,t) in enumerate(pts):
        u=t.orthogonal().normalized(); w=t.cross(u); r=.0022*(1-.6*i/n)
        for a in range(S): v.append(tuple(q+(u*math.cos(a*6.283/S)+w*math.sin(a*6.283/S))*r))
    for i in range(n):
        for a in range(S): f.append((i*S+a,i*S+(a+1)%S,(i+1)*S+(a+1)%S,(i+1)*S+a))
    obj('stem',v,f,m,True)
    for i in range(nl):
        k=.28+.72*i/nl; q,t=pts[int(k*n)]; a=i*1.57+rng.gauss(0,.2)
        for s in(0,math.pi):
            u=t.orthogonal().normalized(); w=t.cross(u); o_=(u*math.cos(a+s)+w*math.sin(a+s)); dirv=(o_+t*.55).normalized(); o=link(bpy.data.objects.new('l',lm)); z=(.030-.014*k)*rng.uniform(.8,1.15); o.scale=(z,z,z); o.location=q; o.rotation_mode='QUATERNION'; o.rotation_quaternion=dirv.to_track_quat('Y','Z')@Quaternion((0,1,0),rng.gauss(0,.5))
def s5():
    mats(); room('#efe8db',.62,False); window_wall(m_simple('#efe8db',.92),m_simple('#f2f0ea',.45),-1.5,-.55,1.55,1.5,1.7); world('apartment',.75,1.0); sun(math.radians(27),math.radians(24),8.5,(1,.78,.54),1.3)
    w=N('walnut'); c=w.coord('Object',(1,9,9)); g=w.noise(c,4,6,.6,.8); w.set(Base_Color=w.ramp(g,[(.3,lin('#3c2415')),(.7,lin('#7b5233'))]),Roughness=.36,Coat_Weight=.2); W=w.m
    box('top',1.15,.36,.035,W,(.10,.40,.78),.004); box('ap',1.05,.30,.12,W,(.10,.41,.70),.004)
    for x in(-.40,.60):
        for y in(.27,.53): box('leg',.04,.04,.76,W,(x,y,.38),.004)
    v=vase([m_porcelain()]); v.location=(-.04,.38,.7978); v.rotation_euler=(0,0,.12)
    rng=random.Random(8); sm=m_simple('#6b5a3e',.7); k=N('euc'); vv=k.coord('Object'); k.set(Base_Color=k.ramp(k.noise(vv,1.2,2),[(.3,lin('#5f7a63')),(.7,lin('#93a68c'))]),Roughness=.6); q=[];ff=[]
    S=12
    q.append((0,1.0,.10))
    for a in range(S): q.append((.92*math.sin(a/S*6.283),1-math.cos(a/S*6.283),0.10*math.cos(a/S*6.283)**2))
    for a in range(S): ff.append((0,1+a,1+(a+1)%S))
    lm=obj('lm',q,ff,k.m,True); lm.hide_render=True
    for i in range(9): a=i*2.4; s=rng.uniform(.2,.55); stem(sm,lm.data,(-.04+.02*math.cos(a),.38+.02*math.sin(a),1.08),(math.cos(a)*s,math.sin(a)*s*.7-.05,1),rng.uniform(.30,.44),rng)
    z=books(.7978,.40,.38,.1,4); 
    fr=frame_art((.42,.585,1.18),(0,0,0),.40,.52)
    b,F=carton(.42,.36,.34,KR,ED,(125,150,130,118),print_='logo',name='y',seed=3,sag=.003); b.location=(.22,-.14,0); b.rotation_euler[2]=-.22; paper_nest(0,0,.2,.30,.165,.135,0,900,1,b)
    up=dust(60,(0,.0,1.0),(1.3,.9,1.0),5); cam=camera((0,-1,1),(0,0,1),50,2.2)
    def u(f):
        x=f/FPS; k=ease(x/2.4); aim(cam,Vector(lerp((.36,-1.75,1.12),(.18,-1.42,1.10),k))+shake(x,.006),lerp((.06,.35,1.12),(.02,.35,1.22),k),(-.04,.32,.97)); up(x)
    return u,52
if __name__=='__main__':
    sh=sys.argv[1]; fr=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 360; spp=int(sys.argv[4]) if len(sys.argv)>4 else 10
    reset(); u,n=globals()[sh](); render_cfg(w,w*16//9,spp,.15); s=bpy.context.scene
    fs=range(n) if fr=='all' else [int(x) for x in fr.split(',')]; d=f'{R}/out/{sh}_{w}'; os.makedirs(d,exist_ok=True)
    s.view_layers[0].update(); prev={}
    if sh in('s1','s2'):  # motion blur needs keyed transforms
        mv=[o for o in bpy.data.objects if o.name.startswith(('vase','sh0','sh1','sh2','sh3','sh4','ch','cam'))]
        for f in range(n):
            u(f)
            for o in mv:
                if o.rotation_mode!='QUATERNION':
                    M=o.matrix_world.copy(); o.rotation_mode='QUATERNION'; o.matrix_world=M
                q=o.rotation_quaternion.copy()
                if o.name in prev and q.dot(prev[o.name])<0: q.negate(); o.rotation_quaternion=q
                prev[o.name]=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    print('setup ok',n,flush=True)
    for f in fs:
        p=f'{d}/{f:04d}.png'
        if fr=='all' and os.path.exists(p): continue
        t=time.time(); s.frame_set(f); u(f); shoot(p); print('F',f,round(time.time()-t,1),flush=True)
