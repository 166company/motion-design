# "Köç günü yağış": s1 islanan qutular → s2 karton əzilir, əşyalar gölməçəyə → s3 bağlı furqon → s4 quru ev
import sys,time,pickle; from wet import *
FPS=24
ease=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
AX,AY,AZ=.56,.42,.38; Z0=.352; BX,BY,BZ=.48,.38,.30
def limestone(x0,x1,y,h=3.2):
    k=N('stone'); v=k.coord('Object'); br=k.n('ShaderNodeTexBrick'); mp=k.n('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); k.l(v,mp.inputs[0]); k.l(mp.outputs[0],br.inputs[0])
    for a,b in(('Scale',1),('Mortar Size',.006),('Brick Width',.42),('Row Height',.21)): br.inputs[a].default_value=b
    br.inputs['Color1'].default_value=(*lin('#8d7a5c'),1); br.inputs['Color2'].default_value=(*lin('#a8946f'),1); br.inputs['Mortar'].default_value=(*lin('#5b5042'),1); n=k.noise(v,24,5,.65); k.set(Base_Color=k.mix(k.math('MULTIPLY',n,.5),br.outputs[0],lin('#5e5040')),Roughness=.6); k.bump(n,.7,.006,k.bump(k.math('SUBTRACT',1,br.outputs[1]),.8,.006)); box('wall',x1-x0,.2,h,k.m,((x0+x1)/2,y+.1,h/2),0)
def street(hard=True):
    world('city',.16,2.2); w=bpy.context.scene.world.node_tree; bg=[n for n in w.nodes if n.type=='BACKGROUND'][0]; e=bg.inputs[0].links[0].from_socket; mx=w.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; I=[i for i in mx.inputs if i.enabled]; I[0].default_value=1; w.links.new(e,I[1]); I[2].default_value=(.42,.62,1,1); w.links.new([o for o in mx.outputs if o.enabled][0],bg.inputs[0])
    dot=bokeh([(-7,21,9,4,14),(4,25,10,4,18),(15,20,8,4,12)])
    for p,r,i in(((-2.6,9,3.0),.10,4),((1.9,12,3.6),.12,4),((4.6,10,3.0),.09,1),((.75,8,.62),.055,2),((1.12,8,.62),.055,2),((-1.0,11,.7),.05,3),((-.7,11,.7),.05,3),((3.3,7,.8),.05,3),((-3.8,14,2.4),.12,1),((.2,15,2.0),.10,0),((2.7,16,1.5),.12,1),((-1.9,17,1.2),.12,0)): dot(p,r,i)
def lights(kick=1.0):
    # sodium lamp behind (rim + lights the rain), cool sky fill from the front
    a=area((1.7,2.6,2.7),(.1,.1,.3),.35,230*kick,(1,.60,.28)); b=area((-1.9,1.2,2.2),(0,.1,.4),.9,60*kick,(.62,.78,1)); c=area((-.2,-2.7,2.4),(.1,.2,.45),1.6,95*kick,(.70,.82,1)); return a,b,c
def flash():
    l=bpy.data.lights.new('fl','SUN'); l.energy=0; l.color=(.80,.88,1); l.angle=.05; o=link(bpy.data.objects.new('fl',l)); o.rotation_euler=(math.radians(52),0,math.radians(-25)); return l
def cargo(W):
    """soaked stack: lower carton A (deformable), upper open carton B with books + lamp"""
    ka,wa=m_wet(seed=1,wet=W,h=AZ); kb,wb=m_wet(seed=4,wet=W,h=BZ,tone='#B8946A'); ed=m_edge()
    kd,wd=m_wet(seed=6,wet=W,h=.34); E_,_=carton(.60,.44,.34,kd,ed,(2,1,0,0),name='E',seed=5,sag=.014,fsag=.002); E_.location=(-.07,.33,0); E_.rotation_euler[2]=.03
    A,_=carton(AX,AY,AZ,ka,ed,(2,1,0,0),name='A',seed=1,sag=.012,res=(56,40),fsag=.002); A.location=(-.05,.32,Z0); A.rotation_euler[2]=.10
    B,F=carton(BX,BY,BZ,kb,ed,(168,150,112,118),name='B',seed=7,sag=.011,res=(24,16)); B.rotation_mode='QUATERNION'
    return A,B,F,(wa,wb,wd)
def crush(t):
    """0..1 collapse of the lower carton, real time s"""
    return .10*ease(t/.35)+.90*ease((t-.18)/.52)**1.15
def top_plane(c):
    """height at the left/right edge of A for collapse c"""
    return AZ*(1-.04*c),AZ*(1-.90*c)
class Soft:
    def __init__(s,A):
        s.P=[]; bpy.context.view_layer.update(); iA=A.matrix_world.inverted()
        for o in bpy.data.objects:
            if o.type=='MESH' and o.name.startswith('A') and len(o.data.vertices)>500:
                M=np.array(iA@o.matrix_world); c=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); s.P.append((o,np.linalg.inv(M),c@M[:3,:3].T+M[:3,3]))
        rng=np.random.default_rng(5); s.nz=[mn.noise]
    def set(s,c):
        for o,iM,p in s.P:
            q=p.copy(); x,y,z=p.T; l,r=top_plane(c); k=(x/AX+.5).clip(0,1); h=l+(r-l)*k; q[:,2]=z*h/AZ; u=z/AZ; sq=1-h/AZ
            ph=u*(2.1+.5*np.sin(x*7+1))*np.pi+.9*np.sin(x*9.+y*6)+.5*np.sin(y*17-x*5); tri=2/np.pi*np.arcsin(np.sin(ph*1.55)); b=sq*(.075*np.sin(np.pi*u.clip(0,1)).clip(0)**.8+.034*tri*np.sin(np.pi*u.clip(0,1)).clip(0)**.5)*(u<1.001)
            dx=np.clip((abs(x)-(AX/2-.02))/.02,0,1)*np.sign(x); dy=np.clip((abs(y)-(AY/2-.02))/.02,0,1)*np.sign(y); q[:,0]+=dx*b*1.0; q[:,1]+=dy*b; q[:,2]+=(u>.99)*(-.010*c*np.sin(np.pi*k)*np.cos(y/AY*np.pi)+.004*c*np.sin(x*21+y*9)); q[:,2]=np.maximum(q[:,2],.001)
            o.data.vertices.foreach_set('co',(q@iM[:3,:3].T+iM[:3,3]).ravel()); o.data.update()
BOOKS=[(.235,.165,.034,'#7a2f28'),(.225,.155,.028,'#27405a'),(.21,.15,.036,'#c0a66e'),(.23,.16,.026,'#3d5a48'),(.20,.145,.030,'#8b5a34'),(.215,.15,.027,'#6b2f4a'),(.19,.14,.032,'#d8cfbb')]
def place():
    """rest pose of the contents in B's frame"""
    L=Matrix.Translation((-.080,.02,.070)); P=[]; z=.012
    P.append(Matrix.Translation((.118,-.03,z+.017))@Matrix.Rotation(.05,4,'Z')); z+=.0345
    P.append(Matrix.Translation((.118,-.02,z+.014))@Matrix.Rotation(-.08,4,'Z')); z+=.0285
    P.append(Matrix.Translation((.118,-.03,z+.018))@Matrix.Rotation(.12,4,'Z')); z+=.0365
    P.append(Matrix.Translation((.118,-.02,z+.013))@Matrix.Rotation(-.04,4,'Z')); z+=.0265
    P.append(Matrix.Translation((.118,-.03,z+.015))@Matrix.Rotation(.2,4,'Z')); P.append(Matrix.Translation((.118,-.02,z+.0440))@Matrix.Rotation(-.1,4,'Z')); P.append(Matrix.Translation((.112,-.03,z+.0740))@Matrix.Rotation(.16,4,'Z')); return L,P
OFF=.175
def B0(c):
    # carton B rests on A's (tilting) top, shoved too far to the right
    l,r=top_plane(c); return Matrix.Translation((-.05,.32,Z0+(l+r)/2+.013))@Matrix.Rotation(math.atan2(l-r,AX),4,'Y')@Matrix.Translation((OFF,-.01,0))@Matrix.Rotation(-.06,4,'Z')
def items():
    r,l,st=lamp(); r.rotation_mode='QUATERNION'; bk=[book(*b) for b in BOOKS]; [setattr(b,'rotation_mode','QUATERNION') for b in bk]; return r,bk
def fill_block():
    # hidden crumpled paper base that keeps the lamp up
    return None
def sim():
    f=R+'/out/sim_yagis.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    import subprocess; subprocess.run([sys.executable,R+'/rbd.py'],check=True); return pickle.load(open(f,'rb'))
def quilt(k,v,n=11.):
    # diamond quilting: |sin|*|sin| pillows
    p=k.n('ShaderNodeSeparateXYZ'); k.l(v,p.inputs[0]); h=k.math('ADD',p.outputs[0],p.outputs[1]); a=k.math('ABSOLUTE',k.math('SINE',k.math('MULTIPLY',k.math('ADD',h,p.outputs[2]),n))); b=k.math('ABSOLUTE',k.math('SINE',k.math('MULTIPLY',k.math('SUBTRACT',h,p.outputs[2]),n))); return k.math('POWER',k.math('MULTIPLY',a,b),.45)
def dress(H=None):
    """background things: a leaning mattress, a third box"""
    k=N('matt'); v=k.coord('Object'); qh=quilt(k,v); n=k.noise(k.coord('Object',(3,3,.6)),2.4,4); wet=k.ramp(n,[(.45,(0,0,0)),(.58,(1,1,1))]); k.set(Base_Color=k.mix(wet,lin('#aeaca6'),lin('#74716a')),Roughness=.8); k.bump(qh,.8,.022)
    m=box('matt',1.0,.19,1.85,k.m,(-.95,1.42,.93),.055,(-.12,0,.12)); m.modifiers['b'].segments=5; pi=m_simple('#5a6d86',.7)
    kc,_=m_wet(seed=2,wet=.62,h=.4); C,_=carton(.46,.38,.40,kc,m_edge(),(3,2,0,0),name='C',seed=9,sag=.010,fsag=.002); C.location=(.62,1.02,0); C.rotation_euler[2]=-.35
def s1():
    street(); H=asphalt((.15,.1),3.2,((.66,-.02,.40),(-.55,-.55,.35))); lights(); limestone(-6,-.35,1.62); dress(); A,B,F,W=cargo(.2); lp,bk=items(); fl=flash(); L,P=place(); soft=Soft(A)
    rn=Rain((-1.6,1.7,-1.0,4.2,0,2.7),n=1500,ground=(-.9,1.3,-.9,1.6),tops=((-.33,.23,.11,.53,Z0+AZ),),spl=330); cam=camera((0,-1,1),(0,0,1),45,2.2)
    def u(f):
        x=f/FPS; w=.26+.40*ease(x/2.6); W[0].outputs[0].default_value=w; W[1].outputs[0].default_value=w+.05; W[2].outputs[0].default_value=w+.03
        fl.energy={9:3,10:6,11:3,12:1,14:4,15:1.5}.get(f,0)
        c=.16*ease((x-1.35)/1.15); soft.set(c); l,r=top_plane(c); M=B0(c); B.matrix_world=M; lp.matrix_world=M@L@Matrix.Rotation(.10,4,'X'); [setattr(b,'matrix_world',M@p) for b,p in zip(bk,P)]
        k=ease(x/2.5); loc=Vector(lerp((.82,-.92,1.62),(1.02,-1.62,1.16),k))+shake(x,.010); aim(cam,loc,lerp((.10,.30,1.00),(.05,.28,.74),k),lerp((.10,.25,.98),(.08,.16,.85),k),.010*math.sin(x*1.4)); rn.upd(x+3,loc)
    return u,60
RT0=.0
def rt2(f):  # frame → real seconds (slow motion through the splash)
    return sum(.030 if i<14 else .030+(.0135-.030)*ease((i-14)/8) for i in range(int(f)))
def s2():
    street(); asphalt((.35,.0),3.2,((.72,-.02,.50),(-.55,-.75,.30))); lights(); limestone(-6,-.35,1.62); dress(); A,B,F,W=cargo(.69); W[1].outputs[0].default_value=.71; lp,bk=items(); soft=Soft(A); S=sim(); D=S['D']; T=S['T']
    hit=S['hit']; tl=S['tl']; bs=Burst([((.45,.22),tl,2600,2.1,(.03,.42)),((.62,.04),tl+.13,2400,1.7,(.36,.03)),((.78,.22),tl+.13,1500,1.6,(.03,.36)),((.70,.05),tl+.20,500,1.2,(.2,.05))])
    rn=Rain((-1.5,2.0,-1.0,4.2,0,2.7),n=1500,ground=(-.7,1.6,-.9,1.5),spl=330,seed=2); cam=camera((0,-1,1),(0,0,1),45,2.6)
    def at(n,t):
        i=max(0,min(len(T)-2,int(t/(T[1]-T[0])))); k=min(1,max(0,(t-T[i])/(T[1]-T[0]))); a,b=D[n][i],D[n][i+1]; return Matrix.Translation(Vector(a[0]).lerp(Vector(b[0]),k))@Quaternion(a[1]).slerp(Quaternion(b[1]),k).to_matrix().to_4x4()
    def u(f):
        t=rt2(f); x=f/FPS; soft.set(.16+.84*crush(t)); M=at('B',t); B.matrix_world=M; lp.matrix_world=at('lamp',t); [setattr(b,'matrix_world',at('bk%d'%i,t)) for i,b in enumerate(bk)]
        k=ease((t-.12)/.4); flap(F[3],118-27*k); flap(F[2],112+50*ease((t-.3)/.4)); flap(F[0],168-14*k); flap(F[1],150-6*k)
        q=math.exp(-max(0,t-tl)*7)*(t>tl); k=ease(x/2.3); loc=Vector(lerp((1.50,-1.52,.52),(1.90,-1.38,.46),k))+shake(x+4,.008)+Vector((0,0,.006*q*math.sin(f*2.5))); aim(cam,loc,lerp((.16,.27,.70),(.90,.24,.29),k),lerp((.12,.15,.8),(.70,.12,.18),ease((t-.2)/.4)),0); rn.upd(2+t,loc,.30 if f>18 else .30+.7*(1-ease((f-12)/6))); bs.upd(t)
    return u,64
def ply():
    k=N('ply'); g=k.noise(k.coord('Object',(9,1,1)),5,6,.6,.7); sc=k.noise(k.coord('Object',(1,22,1)),3,3); v=k.coord('Object'); k.set(Base_Color=k.mix(k.math('MULTIPLY',k.ramp(sc,[(.60,(0,0,0)),(.66,(1,1,1))]),.35),k.ramp(g,[(.3,lin('#4a3524')),(.7,lin('#7c5d40'))]),lin('#a08a70')),Roughness=k.math('ADD',.34,k.math('MULTIPLY',g,.25))); k.bump(g,.2,.001); return k.m
def strap(P,m,w=.04,th=.0022):
    """webbing along a polyline of (point, normal)"""
    v=[];f=[]
    for i,(p,n) in enumerate(P):
        a=Vector(P[max(0,i-1)][0]); b=Vector(P[min(len(P)-1,i+1)][0]); t=(b-a).normalized(); s=t.cross(Vector(n)).normalized()*w/2; p=Vector(p)+Vector(n)*.004; v+=[tuple(p-s),tuple(p+s)]
    for i in range(len(P)-1): f.append((2*i,2*i+2,2*i+3,2*i+1))
    o=obj('strap',v,f,m); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; return o
def m_web():
    k=N('web'); v=k.coord('Object'); a=k.n('ShaderNodeTexChecker'); a.inputs['Scale'].default_value=420; k.l(v,a.inputs[0]); k.set(Base_Color=(*lin('#F04800'),1),Roughness=.62,Sheen_Weight=.3); k.bump(k.noise(v,500,2),.6,.0008); return k.m
def wrapped_strap(xa,xb,yf,z,yb,m,met):
    P=[]
    for i in range(6): P.append(((xa,yb+(yf-yb)*i/5,z),(-1,0,0)))
    for i in range(15): P.append(((xa+(xb-xa)*i/14,yf-.003*math.sin(i*1.1),z+.004*math.sin(i*.45)),(0,-1,0)))
    for i in range(6): P.append(((xb,yf+(yb-yf)*i/5,z),(1,0,0)))
    for i in range(5): P.append(((xb+(xa-xb)*i/4,yb+.004,z),(0,1,0)))
    strap(P,m)
def ratchet(p,met,web):
    r=link(bpy.data.objects.new('rt',None)); r.location=p
    for o in(box('r',.10,.012,.060,met,(0,-.010,0),.003),box('r',.036,.030,.066,met,(.030,-.022,0),.006),box('r',.085,.010,.050,met,(-.022,-.034,0),.004,(0,0,.14)),box('r',.012,.012,.080,met,(-.062,-.040,0),.004)): o.parent=r
def s3():
    street(); asphalt((0,3.1),3.0,((.25,2.6,.5),)); FL=ply(); white=m_simple('#d9dbdc',.38); rib=m_simple('#c4c7c9',.34); al=m_simple('#b9bcc0',.30,Metallic=1.); rub=m_simple('#15161a',.7); W_,H_,Y0,Y1=.93,2.02,-2.6,1.30; ZF=.0
    # raise: van floor at z=0, street lies .62 below
    for o in bpy.data.objects:
        if o.name.startswith(('road',)): o.location.z=-.62
    box('fl',2*W_,Y1-Y0,.03,FL,(0,(Y0+Y1)/2,-.015),0); box('ce',2*W_,Y1-Y0,.04,white,(0,(Y0+Y1)/2,H_+.02),0)
    for s in(-1,1):
        box('w',.04,Y1-Y0,H_,white,(s*(W_+.02),(Y0+Y1)/2,H_/2),0)
        for i in range(9): box('rb',.018,.055,H_,rib,(s*(W_-.007),Y0+.3+i*.44,H_/2),.006)
        for z in(.55,1.12): 
            box('et',.014,Y1-Y0,.11,al,(s*(W_-.018),(Y0+Y1)/2,z),.003)
            for i in range(26): box('sl',.004,.022,.055,rub,(s*(W_-.0255),Y0+.15+i*.15,z),0)
        box('fr',.07,.07,H_,al,(s*(W_-.0),Y1-.02,H_/2),.006)
    box('fr',2*W_,.07,.07,al,(0,Y1-.02,H_-.02),.006); box('thr',2*W_,.09,.012,al,(0,Y1-.04,.003),.003)
    ld=N('led'); ld.m.cycles.emission_sampling='NONE'; ld.set(Base_Color=(0,0,0,1),Emission_Color=(1,.90,.76,1),Emission_Strength=9)
    for x in(-.45,.45): box('led',.035,2.6,.012,ld.m,(x,-.45,H_-.006),0)
    a1=area((0,-.4,H_-.05),(0,-.3,0),1.2,17,(1,.86,.68)); a1.data.shape='RECTANGLE'; a1.data.size=1.1; a1.data.size_y=2.4; area((.3,-2.4,1.7),(-.1,.2,.6),.7,9,(1,.88,.74))
    # doors (hinged at the rear corners, open outwards)
    DR=[]
    for s in(-1,1):
        h=link(bpy.data.objects.new('dr',None)); h.location=(s*(W_+.005),Y1+.03,0); w=W_+.0
        for o in(box('d',w,.045,H_,white,(-s*w/2,0,H_/2),.006),box('dp',w-.16,.012,H_*.40,rib,(-s*w/2,-.028,H_*.27),.012),box('dp',w-.16,.012,H_*.40,rib,(-s*w/2,-.028,H_*.73),.012),box('gk',.012,.055,H_,rub,(-s*(w-.008),-.004,H_/2),.006),box('gk',w,.02,.03,rub,(-s*w/2,-.026,.02),.006),box('gk',w,.02,.03,rub,(-s*w/2,-.026,H_-.05),.006)): o.parent=h
        if s==1:
            for z in(.10,H_-.12): o=box('br',.05,.03,.12,al,(-s*(w-.10),-.045,z),.006); o.parent=h
            for q in(box('rod',.018,.018,H_-.2,al,(-s*(w-.10),-.050,H_/2),.006),box('hd',.16,.022,.034,al,(-s*(w-.17),-.062,1.02),.008)): q.parent=h
        DR.append(h)
    # cargo: taped logo cartons left, wrapped mattress + blanket-covered armchair right
    kr=m_kraft(); ed=m_edge(); tp=m_tape(); 
    def bx(x,y,z,sx,sy,sz,pr,r,seed): b,_=carton(sx,sy,sz,kr,ed,(0,0,0,0),print_=pr,name='q%d'%seed,seed=seed,sag=.003); b.location=(x,y,z); b.rotation_euler[2]=r; tape_strip(b,sx,sy,sz,tp); return b
    bx(-.61,.02,0,.58,.46,.44,'logo',.0,11); bx(-.61,.02,.452,.56,.44,.40,'logo',.03,12); bx(-.62,.03,.864,.48,.40,.34,'kovrek',-.05,13); bx(-.62,.60,0,.56,.48,.46,'logo',0,14); bx(-.62,.60,.472,.54,.46,.44,'logo',.02,15); bx(-.05,-.0,0,.46,.42,.40,'kovrek',.10,16)
    k=N('film'); v=k.coord('Object'); cr=k.noise(k.coord('Object',(2,2,7)),5,6,.65,1.2); qh=quilt(k,v); k.set(Base_Color=(*lin('#dfe2e2'),1),Roughness=.22,Coat_Weight=.9,Coat_Roughness=.10); k.bump(cr,.8,.016,k.bump(qh,.5,.016)); m=box('mt',.20,1.75,1.45,k.m,(.77,.22,.735),.05); m.modifiers['b'].segments=5
    # quilted moving blanket over a chest of drawers
    k=N('blk'); v=k.coord('Object',(1,1,1)); k.set(Base_Color=(*lin('#3a4656'),1),Roughness=.95,Sheen_Weight=.5); k.bump(k.noise(v,260,2),.5,.002,k.bump(quilt(k,v,20.),.9,.012))
    c=box('kom',.44,.80,.80,k.m,(.42,.42,.402),.03); c.modifiers['b'].segments=4
    web=m_web(); wrapped_strap(-.905,-.318,-.216,1.02,.82,web,al) if False else None
    for z,xb,yf in((.28,-.312,-.214),(.66,-.322,-.204)): wrapped_strap(-.90,xb,yf,z,.86,web,al)
    ratchet((-.60,-.222,.66),al,web); wrapped_strap(.194,.655,.012,.52,.9,web,al); ratchet((.42,.006,.52),al,web)
    rn=Rain((-1.5,1.5,1.55,5.5,-.62,2.6),n=1300,ground=(-1.2,1.2,1.7,4.2),spl=200,seed=5); rn.ds.location.z=-.62; area((1.3,5.2,2.6),(0,1.8,-.2),.35,170,(1,.60,.28)); area((-1.4,4.0,2.4),(0,2,-.3),.8,40,(.62,.78,1))
    cam=camera((0,-1,1),(0,0,1),31,2.8)
    def u(f):
        x=f/FPS; ql=ease((x-.12)/.95); qr=ease((x-.42)/.98); bn=lambda t:.012*math.sin(max(0,t)*40)*math.exp(-max(0,t)*14)*(t>0)
        DR[0].rotation_euler[2]=-math.radians(-112*(1-ql**1.6))+bn(x-1.35)*0; DR[1].rotation_euler[2]=-math.radians(112*(1-qr**1.6))
        k=ease(x/2.9); loc=Vector(lerp((.20,-2.05,1.18),(.16,-1.72,.90),k))+shake(x+2,.008)+Vector((0,0,.004*math.sin(x*60)*math.exp(-abs(x-1.40)*16)*(x>1.38))); aim(cam,loc,lerp((-.12,.4,.98),(-.24,.4,.78),k),lerp((0,1.3,1.0),(-.45,-.2,.75),ease((x-.6)/1.0)),0); rn.upd(x+1,loc)
    return u,70
def curtain(x0,x1,y,h,m,seed=1):
    n=260; v=[];f=[]; K=14
    for j in range(K+1):
        z=h*j/K; a=.030*(1-.35*j/K)
        for i in range(n+1): u=i/n; ph=u*(x1-x0)*52+.8*math.sin(u*9+seed)+.25*math.sin(j*.35+u*5); v.append((x0+(x1-x0)*u+.012*math.sin(ph*2),y+a*math.sin(ph)+.010*math.sin(ph*.37+j*.2),z))
    for j in range(K):
        for i in range(n): f.append((j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i))
    return obj('curt',v,f,m,True)
def s4():
    street(); wl=m_simple('#c9b79d',.92); white=m_simple('#e7e2d8',.4); fl=obj('floor',[(-3,-4,0),(4,-4,0),(4,1.2,0),(-3,1.2,0)],[(0,1,2,3)],m_floor()); y=1.1
    x0,x1,z0,z1=-.62,.95,.86,2.35
    for a,b,c,d in((-3,x0,0,3),(x1,4,0,3),(x0,x1,0,z0),(x0,x1,z1,3)): box('w',b-a,.24,d-c,wl,((a+b)/2,y+.12,(c+d)/2),0)
    for xx in(x0+.03,(x0+x1)/2+.10,x1-.03): box('m',.06,.07,z1-z0,white,(xx,y+.124,(z0+z1)/2),.006)
    for zz in(z0+.03,z1-.03): box('m',x1-x0,.07,.06,white,((x0+x1)/2,y+.13,zz),.006)
    box('sill',x1-x0+.14,.30,.035,white,((x0+x1)/2,y+.02,z0-.005),.008); box('sk',7,.018,.10,white,(.5,y-.009,.05),.004)
    # beads + trickles on the pane
    rng=random.Random(6); wm=water(.0); me=bpy.data.meshes.new('bead'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.to_mesh(me); bm.free(); me.materials.append(wm); me.shade_smooth(); RD=[]
    for i in range(1500):
        o=link(bpy.data.objects.new('bd',me)); r=min(.0075,rng.lognormvariate(-6.1,.55)); o.scale=(r,r*.38,r*rng.uniform(1.,1.5)); o.location=(rng.uniform(x0,x1),y+.15,rng.uniform(z0,z1)); o.visible_shadow=False
    for i in range(26): o=link(bpy.data.objects.new('run',me)); r=rng.uniform(.0045,.0065); o.scale=(r,r*.42,r*1.7); o.visible_shadow=False; RD.append((o,rng.uniform(x0+.08,x1-.08),rng.uniform(0,1),rng.uniform(.10,.34),rng.random()*9))
    k=N('lin'); q=k.coord('Object'); k.b.inputs['Base Color'].default_value=(*lin('#d8c8ae'),1); tr=k.n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(*lin('#c9b48f'),1); mx=k.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.3; k.l(k.b.outputs[0],mx.inputs[1]); k.l(tr.outputs[0],mx.inputs[2]); k.l(mx.outputs[0],k.o.inputs[0]); k.set(Roughness=.95); k.bump(k.noise(k.coord('Object',(60,60,8)),14,2),.4,.001); curtain(-1.05,-.28,y-.09,2.6,k.m); curtain(.98,1.55,y-.09,2.6,k.m,3); 
    # round oak side table with the lamp, dry books, open carton
    w=N('oak2'); c=w.coord('Object',(1,10,10)); g=w.noise(c,4,6,.6,.8); w.set(Base_Color=w.ramp(g,[(.3,lin('#6a4526')),(.7,lin('#a97a4a'))]),Roughness=.34,Coat_Weight=.2); W=w.m
    t=lathe([(.001,.60),(.33,.60),(.340,.606),(.342,.618),(.338,.630),(.330,.634),(.001,.634)],[W],96,'tt'); t.location=(.12,.58,0)
    for a in range(3): an=a*2.094+.5; o=box('lg',.034,.034,.62,W,(.12+.20*math.cos(an),.58+.20*math.sin(an),.30),.012,(-.16*math.sin(an),.16*math.cos(an),0))
    lp,bl,st=lamp(); lp.location=(.03,.62,.634); z=.634
    for i,(a,b) in enumerate(((0,.1),(1,-.12),(3,.22))): d=BOOKS[a]; o=book(*d); o.location=(.27,.50,z+d[2]/2); o.rotation_euler[2]=math.pi+.5+b; z+=d[2]+.0004
    b,F=carton(.44,.38,.36,m_kraft(),m_edge(),(125,150,132,118),print_='logo',name='y',seed=3,sag=.003); b.location=(-.37,.30,.372); b.rotation_euler[2]=.30
    b2,_=carton(.48,.42,.36,m_kraft(),m_edge(),(0,0,0,0),print_='kovrek',name='y2',seed=8,sag=.003); b2.location=(-.41,.32,0); b2.rotation_euler[2]=.22; tape_strip(b2,.48,.42,.36,m_tape())
    for i in(2,4): o=book(*BOOKS[i]); o.location=(-.40+(i-3)*.05,.30,.672+.03*(i==4)); o.rotation_euler=(.9 if i==4 else 0,.3,.3*i)
    m=box('fill',.41,.35,.02,m_simple('#b99566',1),(0,0,.27),0); m.parent=b
    area((-1.0,-2.0,2.4),(0,.6,.7),1.6,11,(.70,.80,1)); a2=area((1.6,-1.0,2.2),(0,.6,.6),1.0,0,(1,.72,.45)); area((.3,4,2.6),(.1,.6,1.0),.8,60,(1,.62,.32))
    rn=Rain((-1.6,2.0,1.6,5.0,0,3.2),n=900,ground=(-1,1,2,4),spl=20,seed=8); up=dust(40,(.1,.4,1.0),(.9,.7,.8),5); cam=camera((0,-1,1),(0,0,1),42,2.0)
    def u(f):
        x=f/FPS; on=0 if f<13 else (.55 if f==13 else min(1,.75+.25*(f-13)/6)); bl.energy=11*on; st.outputs[0].default_value=(.62)*on; a2.data.energy=13*on
        for o,xx,p,v,s in RD:
            q=(p+x*v*.5+.02*math.sin(x*5+s))%1; o.location=(xx+.012*mn.noise(Vector((q*7,s,0))),y+.15,z1-(z1-z0)*q)
        k=ease(x/2.4); loc=Vector(lerp((.42,-1.45,1.20),(.26,-1.12,1.06),k))+shake(x,.006); aim(cam,loc,lerp((-.06,.6,1.10),(-.13,.6,.98),k),(.06,.55,.86)); rn.upd(x+1,loc); up(x)
    return u,54
if __name__=='__main__':
    sh=sys.argv[1]; fr=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 360; spp=int(sys.argv[4]) if len(sys.argv)>4 else 10
    reset(); u,n=globals()[sh](); render_cfg(w,w*16//9,spp,.15); s=bpy.context.scene; c=s.cycles; c.transparent_max_bounces=8; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=3; c.adaptive_threshold=float(os.environ.get('AT','.05')); c.use_light_tree=os.environ.get('LT','0')=='1'
    fs=range(n) if fr=='all' else [int(x) for x in fr.split(',')]; d=f'{R}/out/{sh}_{w}'; os.makedirs(d,exist_ok=True); s.view_layers[0].update(); prev={}
    if 1:
        mv=[o for o in bpy.data.objects if o.name in('B','lamp','cam') or o.name.startswith(('book','dr'))]
        for f in range(n):
            u(f)
            for o in mv:
                if o.rotation_mode!='QUATERNION':
                    q=o.rotation_euler.to_quaternion(); 
                else: q=o.rotation_quaternion.copy()
                if o.name in prev and q.dot(prev[o.name])<0: q.negate()
                prev[o.name]=q
                if o.rotation_mode=='QUATERNION': o.rotation_quaternion=q; o.keyframe_insert('rotation_quaternion',frame=f)
                else: o.keyframe_insert('rotation_euler',frame=f)
                o.keyframe_insert('location',frame=f)
        s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    print('setup ok',n,flush=True)
    for f in fs:
        p=f'{d}/{f:04d}.png'
        if fr=='all' and os.path.exists(p): continue
        t=time.time(); s.frame_set(f); u(f); shoot(p); print('F',f,round(time.time()-t,1),flush=True)
