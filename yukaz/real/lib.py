import bpy, bmesh, math, random, os, numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler, noise as mn
R=os.path.dirname(os.path.abspath(__file__))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def obj(name,verts,faces,m=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=link(bpy.data.objects.new(name,me))
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    return o
def bevel(o,w=.002,seg=2):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; return o
def box(name,sx,sy,sz,m,loc=(0,0,0),bw=.002,rot=(0,0,0)):
    x,y,z=sx/2,sy/2,sz/2
    v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=obj(name,v,f,m); o.location=loc; o.rotation_euler=rot
    if bw: bevel(o,bw)
    return o
# ---------- node helper
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree
        s.t.nodes.clear(); s.o=s.n('ShaderNodeOutputMaterial'); s.b=s.n('ShaderNodeBsdfPrincipled'); s.l(s.b.outputs[0],s.o.inputs['Surface'])
    def n(s,t,**k):
        x=s.t.nodes.new(t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def set(s,**k):
        for a,b in k.items():
            i=s.b.inputs[a.replace('_',' ')]
            if hasattr(b,'is_output'): s.l(b,i)
            else: i.default_value=b
    def coord(s,k='Object',scale=(1,1,1)):
        c=s.n('ShaderNodeTexCoord'); m=s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value=scale; s.l(c.outputs[k],m.inputs[0]); return m.outputs[0]
    def noise(s,vec,scale,detail=4,rough=.55,dist=0):
        x=s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist; s.l(vec,x.inputs['Vector']); return x.outputs[0]
    def ramp(s,f,stops):
        r=s.n('ShaderNodeValToRGB'); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1) if len(c)==3 else c
        s.l(f,r.inputs[0]); return r.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode)
        ins=[i for i in x.inputs if i.enabled]
        for i,v in zip(ins,(f,a,b)):
            if hasattr(v,'is_output'): s.l(v,i)
            else: i.default_value=v if isinstance(v,(int,float)) else (*v,1)
        return [q for q in x.outputs if q.enabled][0]
    def math(s,op,a,b=0):
        x=s.n('ShaderNodeMath',operation=op)
        for i,v in zip(x.inputs,(a,b)):
            if hasattr(v,'is_output'): s.l(v,i)
            else: i.default_value=v
        return x.outputs[0]
    def bump(s,h,st=.3,dist=.001,prev=None):
        x=s.n('ShaderNodeBump'); x.inputs['Strength'].default_value=st; x.inputs['Distance'].default_value=dist; s.l(h,x.inputs['Height'])
        if prev is not None: s.l(prev,x.inputs['Normal'])
        s.l(x.outputs[0],s.b.inputs['Normal']); return x.outputs[0]
    def img(s,f,vec=None,cs='sRGB',ext='REPEAT'):
        x=s.n('ShaderNodeTexImage',extension=ext); x.image=bpy.data.images.load(f'{R}/tex/{f}',check_existing=True); x.image.colorspace_settings.name=cs
        if vec is not None: s.l(vec,x.inputs[0])
        return x
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
# ---------- materials
def m_kraft(tone='#B48F66',seed=0):
    k=N('kraft'); v=k.coord('Object'); 
    c=lin(tone); big=k.noise(v,6+seed,3); fib=k.noise(k.coord('Object',(1,1,6)),260,3,.7)
    col=k.mix(k.ramp(big,[(.3,(0,0,0)),(.75,(1,1,1))]),tuple(x*.82 for x in c),tuple(x*1.1 for x in c))
    col=k.mix(.35,col,k.ramp(fib,[(.3,tuple(x*.6 for x in c)),(.7,tuple(min(1,x*1.35) for x in c))]))
    # faint flute lines (corrugation telegraphing through the liner)
    w=k.n('ShaderNodeTexWave',bands_direction='X'); w.inputs['Scale'].default_value=48; w.inputs['Distortion'].default_value=.4; k.l(v,w.inputs[0])
    dent=k.noise(v,9,2)
    b=k.bump(w.outputs[1],.10,.0006); b=k.bump(fib,.25,.0004,b); k.bump(dent,.5,.012,b)
    k.set(Base_Color=col,Roughness=k.math('ADD',k.math('MULTIPLY',fib,.2),.68),Specular_IOR_Level=.3); return k.m
def m_edge():
    k=N('edge'); v=k.coord('Object'); f=k.noise(v,300,2)
    k.set(Base_Color=k.ramp(f,[(.35,lin('#5d4127')),(.65,lin('#c79a68'))]),Roughness=.95); return k.m
def m_wood():
    # oak herringbone-free long planks: brick mask per plank, stretched grain, varnish
    k=N('oak'); g=k.n('ShaderNodeTexCoord').outputs['Object']
    br=k.n('ShaderNodeTexBrick'); br.offset=.37; br.offset_frequency=2; br.squash=1
    for a,b in(('Scale',1),('Mortar Size',.0011),('Mortar Smooth',.3),('Bias',0),('Brick Width',.92),('Row Height',.118)): br.inputs[a].default_value=b
    br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(1,1,1,1); br.inputs['Mortar'].default_value=(.5,.5,.5,1)
    k.l(g,br.inputs['Vector'])
    rnd=br.outputs['Color']; gap=br.outputs['Fac']
    # offset grain per plank
    off=k.n('ShaderNodeVectorMath',operation='SCALE'); k.l(rnd,off.inputs[0]); off.inputs['Scale'].default_value=17
    ad=k.n('ShaderNodeVectorMath',operation='ADD'); k.l(g,ad.inputs[0]); k.l(off.outputs[0],ad.inputs[1])
    mp=k.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,14,1); k.l(ad.outputs[0],mp.inputs[0])
    gr=k.noise(mp.outputs[0],5,8,.62,.6); mp2=k.n('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(4,150,1); k.l(ad.outputs[0],mp2.inputs[0]); pore=k.noise(mp2.outputs[0],6,3,.6)
    a=k.ramp(gr,[(.28,lin('#6b4a30')),(.48,lin('#96704a')),(.72,lin('#bb9a72'))])
    a=k.mix(k.math('MULTIPLY',k.ramp(pore,[(.30,(1,1,1)),(.43,(0,0,0))]),.5),a,lin('#5b371c'))
    a=k.mix(.30,a,k.ramp(rnd,[(0,lin('#8a5a33')),(1,lin('#d8ae7c'))]),'SOFT_LIGHT')
    a=k.mix(gap,a,lin('#1d1009'))
    sm=k.noise(g,3.2,5,.65); r=k.math('ADD',k.math('MULTIPLY',sm,.30),.20); r=k.math('ADD',r,k.math('MULTIPLY',pore,.08))
    b=k.bump(k.math('SUBTRACT',1,gap),.6,.0012); k.bump(pore,.16,.0003,b)
    k.set(Base_Color=a,Roughness=r,Coat_Weight=.25,Coat_Roughness=.22); return k.m
def m_wall(c='#e6ddcf'):
    k=N('wall'); v=k.coord('Object'); n1=k.noise(v,1.5,4); n2=k.noise(v,140,3)
    c=lin(c); k.set(Base_Color=k.mix(n1,tuple(x*.86 for x in c),c),Roughness=.92); k.bump(n2,.25,.0008); return k.m
def m_simple(c,r=.5,**kw):
    k=N('s'); k.set(Base_Color=(*lin(c),1),Roughness=r,**kw); v=k.coord('Object'); k.bump(k.noise(v,40,3),.05,.001); return k.m
def m_porcelain():
    k=N('porcelain'); uv=k.coord('UV'); i=k.img('vase.png',uv); g=k.img('vase_gold.png',uv,'Non-Color')
    o=k.coord('Object'); wav=k.noise(o,28,2)
    k.set(Base_Color=k.mix(g.outputs[0],i.outputs[0],lin('#c8963c')),Metallic=g.outputs[0],Roughness=k.math('ADD',.09,k.math('MULTIPLY',g.outputs[0],.14)),Coat_Weight=.6,Coat_Roughness=.03,Subsurface_Weight=.08,Subsurface_Radius=(.01,.008,.006))
    k.bump(wav,.05,.004); return k.m
def m_biscuit():
    k=N('biscuit'); v=k.coord('Object'); n=k.noise(v,500,3); k.set(Base_Color=k.mix(n,lin('#d9d2c6'),lin('#f3eee6')),Roughness=.85); k.bump(n,.5,.0006); return k.m
def m_tape(c='#FF4C00'):
    k=N('tape'); v=k.coord('Object'); k.set(Base_Color=(*lin(c),1),Roughness=.26,Coat_Weight=.4,Coat_Roughness=.1); k.bump(k.noise(v,60,3),.25,.0012); return k.m
def m_print(f):
    k=N('print'); i=k.img(f+'.png',k.coord('UV'),ext='CLIP'); k.set(Base_Color=i.outputs[0],Alpha=i.outputs[1],Roughness=.75); return k.m
# ---------- vase
PROF=[(0,.0),(.052,0),(.056,.004),(.053,.012),(.055,.022),(.070,.05),(.088,.09),(.098,.13),(.100,.16),(.094,.195),(.078,.23),(.058,.256),(.044,.275),(.039,.292),(.040,.308),(.048,.322),(.058,.331),(.060,.334)]
def spl(p,n):
    from scipy.interpolate import PchipInterpolator, interp1d
    p=np.array(p); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; q=np.linspace(0,s[-1],n)
    return np.c_[PchipInterpolator(s,p[:,0])(q),PchipInterpolator(s,p[:,1])(q)]
def vase(mats,seg=96,n=64,th=.0055):
    out=spl(PROF,n); inn=[]
    t=np.gradient(out,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nor=np.c_[-t[:,1],t[:,0]]
    i=out+nor*th; i=i[(i[:,1]>.007)&(i[:,0]>.004)]; i=i[::-1]
    rim=[(out[-1,0]-.0015,out[-1,1]+.0022),(out[-1,0]-.0042,out[-1,1]+.0018)]
    P=np.r_[out[1:],rim,i]; nout=len(out)-1
    H=.336; v=[(0,0,0)]; f=[]
    for r,z in P:
        for a in range(seg): v.append((r*math.cos(2*math.pi*a/seg),r*math.sin(2*math.pi*a/seg),z))
    v.append((0,0,P[-1,1])); K=len(P); id=lambda k,a:1+k*seg+a%seg
    for a in range(seg): f.append((0,id(0,a+1),id(0,a)))
    for k in range(K-1):
        for a in range(seg): f.append((id(k,a),id(k,a+1),id(k+1,a+1),id(k+1,a)))
    for a in range(seg): f.append((id(K-1,a),id(K-1,a+1),len(v)-1))
    o=obj('vase',v,f,smooth=True)
    for m in mats: o.data.materials.append(m)
    uv=o.data.uv_layers.new(name='UVMap'); c=0
    for p in o.data.polygons:
        cen=p.center; inner=p.index>=seg*(1+nout+1)
        ang=[(math.atan2(o.data.vertices[o.data.loops[l].vertex_index].co.y,o.data.vertices[o.data.loops[l].vertex_index].co.x)/(2*math.pi))%1 for l in p.loop_indices]
        if max(ang)-min(ang)>.5: ang=[a+1 if a<.5 else a for a in ang]
        for l,a in zip(p.loop_indices,ang):
            co=o.data.vertices[o.data.loops[l].vertex_index].co
            uv.data[l].uv=(a,co.z/H if not inner else .925)
    return o
# ---------- carton (5 mm board, 4 flaps on top, real thickness)
def carton(sx,sy,sz,kr,ed,flaps=(100,100,95,110),print_=None,name='carton',tape=None,sag=.004,seed=0,floor=True,res=(14,10),fsag=None):
    """flaps: opening angle from closed (0) outward in degrees for -y,+y,-x,+x."""
    root=link(bpy.data.objects.new(name,None)); t=.005; rng=random.Random(seed)
    def panel(w,h,nm,sag=sag):
        nx,ny=res; v=[];f=[]
        for s in(0,1):
            for j in range(ny+1):
                for i in range(nx+1):
                    u,q=i/nx-.5,j/ny
                    bul=sag*math.sin(math.pi*(u+.5))*math.sin(math.pi*q)+.0012*mn.noise(Vector((u*4+seed,q*4,s*.01)))*(4*(.25-u*u))
                    v.append((u*w,-bul-(0 if s else -t),q*h))
        A=(nx+1)*(ny+1); I=lambda s,i,j:s*A+j*(nx+1)+i
        mi=[]
        for j in range(ny):
            for i in range(nx):
                f.append((I(0,i,j),I(0,i+1,j),I(0,i+1,j+1),I(0,i,j+1)));mi.append(0); f.append((I(1,i,j),I(1,i,j+1),I(1,i+1,j+1),I(1,i+1,j)));mi.append(0)
        for i in range(nx):
            f.append((I(0,i,0),I(1,i,0),I(1,i+1,0),I(0,i+1,0)));mi.append(1); f.append((I(0,i,ny),I(0,i+1,ny),I(1,i+1,ny),I(1,i,ny)));mi.append(1)
        for j in range(ny):
            f.append((I(0,0,j),I(0,0,j+1),I(1,0,j+1),I(1,0,j)));mi.append(1); f.append((I(0,nx,j),I(1,nx,j),I(1,nx,j+1),I(0,nx,j+1)));mi.append(1)
        o=obj(nm,v,f,kr); o.data.materials.append(ed)
        for p,m in zip(o.data.polygons,mi): p.material_index=m; p.use_smooth=(m==0)
        o.parent=root; return o
    W=[]
    for nm,w,loc,rz in(('f',sx,(0,-sy/2,0),0),('b',sx,(0,sy/2,0),math.pi),('l',sy,(-sx/2,0,0),-math.pi/2),('r',sy,(sx/2,0,0),math.pi/2)):
        o=panel(w-.001,sz,name+nm); o.location=loc; o.rotation_euler=(0,0,rz); W.append(o)
    if floor:
        b=box(name+'bot',sx-.012,sy-.012,.005,kr,(0,0,.004),0); b.parent=root
    FL=[]
    for i,(w,loc,rz,ln) in enumerate(((sx,(0,-sy/2,sz),0,sy/2),(sx,(0,sy/2,sz),math.pi,sy/2),(sy,(-sx/2,0,sz),-math.pi/2,min(sy/2,sx/2)),(sy,(sx/2,0,sz),math.pi/2,min(sy/2,sx/2)))):
        piv=link(bpy.data.objects.new(name+'pv%d'%i,None)); piv.parent=root; piv.location=(loc[0],loc[1],loc[2]+(.003 if i<2 else -.003)); piv.rotation_euler=(0,0,rz)
        h=link(bpy.data.objects.new(name+'h%d'%i,None)); h.parent=piv
        o=panel(w-.008,ln-.002,name+'fl%d'%i,sag if fsag is None else fsag); o.parent=h
        h.rotation_euler=(math.radians(flaps[i]-90),0,0) ; FL.append(h)
        # panel stands up (angle 90 open). closed = rotate towards +y local
        h['ang']=flaps[i]; h.rotation_euler=(-math.radians(90-flaps[i]),0,0)
    if print_:
        for (nm,w,loc,rz) in((print_,sx,(0,-sy/2,0),0),(print_,sy,(-sx/2,0,0),-math.pi/2),(print_,sy,(sx/2,0,0),math.pi/2)):
            pw=min(w*.86,sz*.86*2048/1400); ph=pw*1400/2048; nx=14
            v=[];f=[]
            for j in range(11):
                for i in range(nx+1):
                    x=(i/nx-.5)*pw; z=sz/2+(j/10-.5)*ph; u=x/w; q=z/sz
                    bul=sag*math.sin(math.pi*(u+.5))*math.sin(math.pi*q); v.append((x,-bul-.0016,z))
            for j in range(10):
                for i in range(nx): f.append((j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i))
            o=obj('pr',v,f,m_print(nm)); uv=o.data.uv_layers.new(name='UVMap')
            for l in o.data.loops: k=l.vertex_index; uv.data[l.index].uv=((k%(nx+1))/nx,(k//(nx+1))/10)
            o.location=loc; o.rotation_euler=(0,0,rz); o.parent=root; o.visible_shadow=False
    root['flaps']=[h.name for h in FL]
    return root,FL
def flap(h,ang): h.rotation_euler=(-math.radians(90-ang),0,0)
def tape_strip(root,sx,sy,sz,m,w=.05,drop=.07):
    v=[];f=[];pts=[(-sx/2-.0022,sz-drop),(-sx/2-.0022,sz+.004)]+[(-sx/2+sx*i/20,sz+.0092+.0004*math.sin(i*2.1)) for i in range(21)]+[(sx/2+.0022,sz+.004),(sx/2+.0022,sz-drop)]
    for x,z in pts:
        for y in(-w/2,w/2): v.append((x,y,z))
    for i in range(len(pts)-1): f.append((2*i,2*i+2,2*i+3,2*i+1))
    o=obj('tape',v,f,m,True); o.parent=root; return o
# ---------- set
def world(h,st=1,rz=0):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background'] if 'Background' in t.nodes else t.nodes.new('ShaderNodeBackground')
    e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{R}/hdri/{h}.exr'); c=t.nodes.new('ShaderNodeTexCoord'); m=t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,rz)
    t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=st
def sun(el,az,st,col=(1,.80,.58),ang=.9):
    l=bpy.data.lights.new('sun','SUN'); l.energy=st; l.color=col; l.angle=math.radians(ang); o=link(bpy.data.objects.new('sun',l))
    d=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),-math.sin(el))); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o,d
def area(loc,tgt,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=col; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
def window_wall(m,fm,x=-2.0,yc=.2,zc=1.55,w=1.7,h=1.7,L=7,H=3.2):
    """left wall at x with a real window opening + mullions: the sun paints it onto the floor"""
    y0,y1=yc-w/2,yc+w/2; z0,z1=zc-h/2,zc+h/2
    for a,b,c,d in((-L/2,y0,0,H),(y1,L/2,0,H),(y0,y1,0,z0),(y0,y1,z1,H)): box('wl',.18,b-a,d-c,m,(x-.09,(a+b)/2,(c+d)/2),0)
    for yy in(y0,yc,y1): box('mu',.06,.055,h,fm,(x-.06,yy,zc),.004)
    for zz in(z0,zc+.25,z1): box('mu',.06,w,.055,fm,(x-.06,yc,zz),.004)
    box('sill',.26,w+.1,.035,fm,(x+.02,yc,z0-.01),.006)
def room(wall='#e3d8c8',bk=1.9):
    fl=obj('floor',[(-3,-4,0),(4,-4,0),(4,3,0),(-3,3,0)],[(0,1,2,3)],m_wood()); w=m_wall(wall); white=m_simple('#efece6',.45)
    box('wb',8,.1,3.2,w,(0,bk+.05,1.6),0); box('bb',8,.018,.12,white,(0,bk-.009,.06),.004)
    window_wall(w,white); return fl
def camera(loc,tgt,lens=50,f=2.0,focus=None):
    c=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('cam',c)); bpy.context.scene.camera=o; c.lens=lens; c.sensor_width=36; c.sensor_fit='VERTICAL'; c.sensor_height=36
    c.dof.use_dof=True; c.dof.aperture_fstop=f; aim(o,loc,tgt,focus); return o
def aim(o,loc,tgt,focus=None,roll=0):
    loc,tgt=Vector(loc),Vector(tgt); o.location=loc; q=(tgt-loc).to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Quaternion((0,0,1),roll); o.data.dof.focus_distance=(Vector(focus or tgt)-loc).length
def shake(t,a=.004): return Vector((mn.noise(Vector((t*1.1,0,0))),mn.noise(Vector((0,t*1.3,5))),mn.noise(Vector((9,0,t*.9)))))*a
def render_cfg(w=720,h=1280,spp=32,exp=0,look='AgX - Medium High Contrast'):
    s=bpy.context.scene; r=s.render; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.fps=30
    c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.use_light_tree=False
    r.use_persistent_data=True; r.threads_mode='AUTO'
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exp
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'
def shoot(path):
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
def dust(n,c,sz,seed=1):
    """motes floating in the sun beam (instanced)"""
    rng=random.Random(seed); me=bpy.data.meshes.new('mote'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bm.to_mesh(me); bm.free(); k=N('mote'); k.set(Base_Color=(1,.95,.85,1),Roughness=1.,Emission_Color=(1,.85,.6,1),Emission_Strength=.6); me.materials.append(k.m); L=[]
    for i in range(n):
        o=link(bpy.data.objects.new('mote',me)); p=Vector([c[j]+(rng.random()-.5)*sz[j] for j in range(3)]); o.scale=[rng.uniform(.0004,.0011)]*3; o.location=p; o.visible_shadow=False; L.append((o,p,rng.random()*9))
    def upd(t):
        for o,p,s in L: o.location=p+Vector((mn.noise(Vector((t*.15,s,0))),mn.noise(Vector((s,t*.15,3))),mn.noise(Vector((3,s,t*.15)))))*.12
    return upd
def m_floor():
    k=N('floorb'); g=k.n('ShaderNodeTexCoord').outputs['Object']; m=k.n('ShaderNodeMapping'); m.inputs['Location'].default_value=(1.6/3.6,2.1/4.2,0); m.inputs['Scale'].default_value=(1/3.6,1/4.2,1); k.l(g,m.inputs[0])
    a=k.img('floor_c.png',m.outputs[0]); d=k.img('floor_d.png',m.outputs[0],'Non-Color'); sp=k.n('ShaderNodeSeparateColor'); k.l(d.outputs[0],sp.inputs[0])
    b=k.bump(sp.outputs[1],.6,.0012); k.bump(sp.outputs[2],.18,.0003,b); k.set(Base_Color=a.outputs[0],Roughness=sp.outputs[0],Coat_Weight=.2,Coat_Roughness=.2); return k.m
def room(wall='#e3d8c8',bk=1.9,win=True):
    fl=obj('floor',[(-3,-4,0),(4,-4,0),(4,3,0),(-3,3,0)],[(0,1,2,3)],m_floor()); w=m_simple(wall,.92); white=m_simple('#efece6',.45)
    box('wb',8,.1,3.2,w,(0,bk+.05,1.6),0); box('bb',8,.018,.12,white,(0,bk-.009,.06),.004)
    if win: window_wall(w,white)
    return fl
