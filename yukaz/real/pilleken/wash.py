# Pilləkən qəfəsi, lift qapısı, paltaryuyan, örtük, araba, kafel (hamısı metrlə)
from lib import *
import bmesh
RI,TR,NS,Y0,HW=.16,.30,9,-2.40,.625; ZT=RI*NS
def prof(y): return np.clip(np.floor((np.asarray(y)-Y0)/TR)+1,0,NS)*RI
def lathe(P,m,seg=72,name='lathe'):
    v=[(r*math.cos(2*math.pi*a/seg),r*math.sin(2*math.pi*a/seg),z) for r,z in P for a in range(seg)]; f=[(k*seg+a,k*seg+(a+1)%seg,(k+1)*seg+(a+1)%seg,(k+1)*seg+a) for k in range(len(P)-1) for a in range(seg)]
    return obj(name,v,f,m,True)
def smooth(P,n=60):
    from scipy.interpolate import splprep,splev
    k,_=splprep(np.array(P).T,s=0); return [tuple(p) for p in np.array(splev(np.linspace(0,1,n),k)).T]
def tube(P,r,m,seg=10,name='tube'):
    v=[];f=[]; P=[Vector(p) for p in P]; u=None
    for i,p in enumerate(P):
        t=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized(); u=(t.orthogonal() if u is None else u-t*u.dot(t)).normalized(); w=t.cross(u)
        v+=[tuple(p+(u*math.cos(a*2*math.pi/seg)+w*math.sin(a*2*math.pi/seg))*r) for a in range(seg)]
    for i in range(len(P)-1):
        for a in range(seg): f.append((i*seg+a,i*seg+(a+1)%seg,(i+1)*seg+(a+1)%seg,(i+1)*seg+a))
    f+= [tuple(range(seg-1,-1,-1)),tuple(range(len(v)-seg,len(v)))]
    return obj(name,v,f,m,True)
# ---- materials
def m_terrazzo(base='#a39c90',chips=('#e6e0d2','#6d6862','#b98f6e','#8d8a84'),grime=1.,sc=95):
    k=N('terr'); v=k.coord('Object'); vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=sc; vo.inputs['Randomness'].default_value=1; k.l(v,vo.inputs[0]); sp=k.n('ShaderNodeSeparateColor'); k.l(vo.outputs['Color'],sp.inputs[0])
    chip=k.ramp(sp.outputs[0],[(.0,lin(chips[0])),(.35,lin(chips[1])),(.6,lin(chips[2])),(.85,lin(chips[3]))]); thr=k.math('ADD',k.math('MULTIPLY',sp.outputs[1],.34),.12); ins=k.math('LESS_THAN',vo.outputs['Distance'],thr)
    col=k.mix(ins,lin(base),chip); g=k.noise(v,2.3,6,.65); g2=k.noise(v,17,4,.7); col=k.mix(k.math('MULTIPLY',k.ramp(g,[(.38,(1,1,1)),(.62,(0,0,0))]),.42*grime),col,lin('#4a4137')); col=k.mix(k.math('MULTIPLY',k.ramp(g2,[(.62,(0,0,0)),(.74,(1,1,1))]),.22*grime),col,lin('#3a332b'))
    k.set(Base_Color=col,Roughness=k.math('ADD',.26,k.math('MULTIPLY',g,.38)),Specular_IOR_Level=.4); k.bump(k.noise(v,60,4),.12,.0015); return k.m
def m_stairwall():
    # oil paint below a line that follows the flight, whitewash above, chips where it was knocked
    k=N('swall'); v=k.coord('Object'); p=k.n('ShaderNodeSeparateXYZ'); g=k.n('ShaderNodeNewGeometry'); k.l(g.outputs['Position'],p.inputs[0]); y,z=p.outputs[1],p.outputs[2]
    s=k.math('MULTIPLY',k.math('MINIMUM',k.math('MAXIMUM',k.math('DIVIDE',k.math('SUBTRACT',y,Y0-.15),TR*NS),0),1),ZT); h=k.math('SUBTRACT',z,s); w=k.math('MULTIPLY',k.math('SUBTRACT',k.noise(v,14,2),.5),.006); h=k.math('ADD',h,w)
    low=k.math('LESS_THAN',h,1.40); band=k.math('MULTIPLY',k.math('GREATER_THAN',h,1.40),k.math('LESS_THAN',h,1.425)); n=k.noise(v,1.7,5,.6); n2=k.noise(v,9,6,.7)
    a=k.mix(n,lin('#5f8f88'),lin('#7aa69d')); b=k.mix(n,lin('#cfc8b8'),lin('#e9e4d8')); c=k.mix(low,b,a); c=k.mix(band,c,lin('#8a4a35'))
    chip=k.math('MULTIPLY',k.ramp(n2,[(.665,(0,0,0)),(.675,(1,1,1))]),k.math('LESS_THAN',h,1.0)); c=k.mix(chip,c,lin('#c9c0ae')); gr=k.ramp(k.math('ADD',h,k.math('MULTIPLY',n2,.35)),[(.12,(1,1,1)),(.55,(0,0,0))]); c=k.mix(k.math('MULTIPLY',gr,.45),c,lin('#443d34'))
    k.set(Base_Color=c,Roughness=k.mix(low,(.9,.9,.9),(.30,.30,.30)),Specular_IOR_Level=.45); b1=k.bump(k.math('SUBTRACT',1,chip),.5,.0015); k.bump(k.noise(v,7,5,.6),.55,.012,k.bump(k.noise(v,120,3),.14,.0012,b1)); return k.m
def m_white(r=.22,c='#e9eaea',dmg=False):
    k=N('enamel'); v=k.coord('Object'); k.set(Base_Color=(*lin(c),1),Roughness=k.math('ADD',r,k.math('MULTIPLY',k.noise(v,6,5,.65),.12)),Coat_Weight=.35,Coat_Roughness=.08); k.bump(k.noise(v,420,2),.05,.0004)
    if dmg: # paint knocked off + black scuffs where the shell was struck
        a=k.n('ShaderNodeAttribute',attribute_name='dmg'); f=a.outputs['Fac']; ch=k.ramp(k.math('ADD',k.math('MULTIPLY',f,.75),k.math('MULTIPLY',k.noise(v,34,6,.7),.6)),[(.80,(0,0,0)),(.82,(1,1,1))]); sc=k.ramp(k.math('ADD',k.math('MULTIPLY',f,.55),k.math('MULTIPLY',k.noise(k.coord('Object',(4,4,70)),3,4,.6),.7)),[(.62,(0,0,0)),(.72,(1,1,1))]); k.set(Base_Color=k.mix(ch,k.mix(k.math('MULTIPLY',sc,.6),lin(c),lin('#55534f')),lin('#6a6660')))
    return k.m
def m_steel(c='#c3c6c9',r=.24): return m_simple(c,r,Metallic=1.)
def m_glass(tint=(.75,.80,.80),r=.02):
    k=N('glass'); k.set(Base_Color=(*tint,1),Roughness=r,Transmission_Weight=1.,IOR=1.45); return k.m
def m_drum():
    k=N('drum'); uv=k.coord('Object'); vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=55; vo.inputs['Randomness'].default_value=0.05; k.l(uv,vo.inputs[0]); h=k.math('LESS_THAN',vo.outputs['Distance'],.24); k.set(Base_Color=k.mix(h,lin('#a9adb0'),(.01,.01,.01)),Metallic=.9,Roughness=.28); return k.m
def m_quilt(c='#47566b',n=24.):
    k=N('quilt'); v=k.coord('Object'); p=k.n('ShaderNodeSeparateXYZ'); k.l(v,p.inputs[0]); a=k.math('ADD',p.outputs[0],p.outputs[1]); s=lambda op:k.math('ABSOLUTE',k.math('SINE',k.math('MULTIPLY',k.math(op,a,p.outputs[2]),n))); q=k.math('POWER',k.math('MULTIPLY',s('ADD'),s('SUBTRACT')),.4)
    k.set(Base_Color=k.mix(q,tuple(x*.55 for x in lin(c)),lin(c)),Roughness=.95,Sheen_Weight=.5); k.bump(k.noise(v,300,2),.5,.0015,k.bump(q,.95,.011)); return k.m
def m_web(c='#F04800'):
    k=N('web'); v=k.coord('Object'); a=k.n('ShaderNodeTexWave',bands_direction='DIAGONAL'); a.inputs['Scale'].default_value=130; k.l(v,a.inputs[0]); k.set(Base_Color=(*lin(c),1),Roughness=.6,Sheen_Weight=.3); k.bump(a.outputs[1],.4,.0008); return k.m
# ---- stairwell
def tread(y0,z,m,seed,d=TR,edge=.02):
    """one worn terrazzo tread: displaced nosing"""
    nx=90; sec=[(-edge+.004,-.042),(-edge,-.034),(-edge,-.012),(-edge+.002,-.005),(-edge+.007,-.0012),(-edge+.014,0),(.02,0),(.06,0),(d*.55,0),(d+.004,0)]; v=[];f=[]
    for i in range(nx+1):
        x=-HW+2*HW*i/nx
        for j,(y,h) in enumerate(sec):
            w=max(0,1-abs(j-3.6)/2.6); n=mn.fractal(Vector((x*9,seed*3.1,0)),1.,2.,4); e=w*(max(0,n-.02)*.030+.0025*math.exp(-(x/.33)**2)*1.6); v.append((x,y0+y+e,z+h-e*.75))
    q=len(sec)
    for i in range(nx):
        for j in range(q-1): f.append((i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1))
    return obj('tread',v,f,m,True)
def railing(x,ys,m,wood,ht=.92,zf=None,step=.15,pl=True):
    zf=zf or (lambda y:float(np.clip((y-Y0+TR/2)/TR*RI,0,ZT))); L=[]
    y=ys[0]
    i=0
    while y<ys[1]: z=zf(y); L.append((x,y,z)); y+=step; i+=1
    me=box('bar0',.014,.014,1,m,(0,0,0),.002); me.hide_render=True
    for (a,b,z) in L: o=link(bpy.data.objects.new('bar',me.data)); o.location=(a,b,z+ht/2-.02); o.scale=(1,1,ht); o.modifiers.new('b','BEVEL').width=.002
    n=40; P=[(x,ys[0]-.02+(ys[1]-ys[0]+.02)*i/n) for i in range(n+1)]
    for off,h_,w_,mm in((ht,.008,.03,m),(.12,.008,.03,m)):
        v=[];f=[]
        for (a,b) in P:
            z=zf(b)+off
            for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1)): v.append((a+sx*w_/2,b,z+sz*h_/2))
        for i in range(n):
            for q in range(4): f.append((4*i+q,4*i+(q+1)%4,4*i+4+(q+1)%4,4*i+4+q))
        obj('rl',v,f,mm)
    tube([(a,b,zf(b)+ht+.022) for a,b in P],.026,wood,14,'hand')
def stairwell(window=True):
    ter=m_terrazzo(); wl=m_stairwall(); conc=m_simple('#8f897d',.9); paint=m_simple('#4d6f6b',.38); wood=m_simple('#4a2417',.30,Coat_Weight=.4); white=m_simple('#e6e2d8',.5)
    for i in range(NS):
        y=Y0+i*TR; z=(i+1)*RI
        if i<NS-1: tread(y,z,ter,i)
        else: tread(y,z,ter,i,1.75)
        box('riser',2*HW,.05,RI-.03,ter,(0,y+.027,z-RI/2-.014),0)
        box('sk',.012,TR,.07,ter,(-HW+.006,y+TR/2,z+.034),.002)
    # stringer edge (open side)
    v=[];f=[]
    for i in range(NS):
        y=Y0+i*TR; b=len(v); z=(i+1)*RI-.042; v+=[(HW-.001,y,z),(HW-.001,y+TR,z),(HW-.001,y+TR,i*RI-.12),(HW-.001,y,(i-1)*RI-.12)]; f.append((b,b+3,b+2,b+1))
    obj('str',v,f,conc)
    obj('land',[(-HW,-4.6,0),(2.05,-4.6,0),(2.05,Y0+.03,0),(-HW,Y0+.03,0)],[(0,1,2,3)],ter)
    box('topl',1.45,1.8,.16,ter,(HW+.725,.9,ZT-.08),.004); 
    box('lw',.2,8,8,wl,(-HW-.1,-1.3,1.5),0); box('rw',.2,8,8,wl,(2.15,-1.3,1.5),0); box('bw',3.2,.2,8,wl,(.7,1.85,1.5),0); box('roof',3.4,7,.2,white,(.7,-1.3,4.9),0); box('low',3.4,7,.2,ter,(.7,-1.3,-1.75),0); box('fw',3.4,.2,2.2,wl,(.7,-4.7,-1.0),0); box('ceil',3.2,2.0,.2,white,(.7,.85,ZT+2.75),0)
    # second flight going down behind the railing + the one above
    for i in range(9): box('dn',1.25,TR+.02,.30,ter,(1.40,Y0+.15+i*TR,-RI*(i+1)-.15+.0),.004)
    for a,z0,z1,mm in((0,ZT+2.75,ZT+4.2,white),):
        v=[(HW+.10,.0,ZT+1.42),(2.05,.0,ZT+1.42),(2.05,Y0,ZT+2.86),(HW+.10,Y0,ZT+2.86)]; v+=[(x,y,z+.18) for x,y,z in v]; obj('up',v,[(0,1,2,3),(0,3,7,4),(4,7,6,5),(0,4,5,1)],white)
    railing(HW+.03,(Y0+.05,-.02),paint,wood); railing(HW+.03,(0.0,.05),paint,wood)
    # lift: steel sliding doors in a frame + call button + handwritten notice
    fr=m_simple('#6b7075',.42,Metallic=.6); st=m_steel('#8f959a',.36); dk=m_simple('#101113',.6); lx=-.02
    box('lf',.92,.05,.09,fr,(lx,1.735,ZT+2.06),.004)
    for s in(-1,1): box('lf',.09,.05,2.05,fr,(lx+s*.415,1.735,ZT+1.025),.004); box('ld',.366,.02,2.01,st,(lx+s*.1845,1.742,ZT+1.008),.002)
    box('gap',.006,.02,2.0,dk,(lx,1.744,ZT+1.0),0); box('sill',.86,.10,.012,fr,(lx,1.70,ZT+.006),.002)
    k=N('sign'); i=k.img('sign.png',k.coord('UV'),ext='CLIP'); k.set(Base_Color=i.outputs[0],Roughness=.85); nx,ny=16,20; v=[];f=[]; W_,H_=.36,.50
    for j in range(ny+1):
        for q in range(nx+1): u,t=q/nx,j/ny; v.append(((u-.5)*W_,-.004-.012*max(0,1-t*2.2)**2*(1+.6*math.sin(u*4)) -.002*math.sin(u*9+t*5),(t-.5)*H_))
    for j in range(ny):
        for q in range(nx): f.append((j*(nx+1)+q,j*(nx+1)+q+1,(j+1)*(nx+1)+q+1,(j+1)*(nx+1)+q))
    o=obj('sign',v,f,k.m,True); uv=o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: q=l.vertex_index; uv.data[l.index].uv=((q%(nx+1))/nx,(q//(nx+1))/ny)
    o.location=(lx,1.728,ZT+1.42); o.rotation_euler=(0,.035,0); tp=m_simple('#d9c68e',.35)
    for a,b,r in((-.15,.235,.7),(.15,.235,-.6)): t=box('tp',.09,.0015,.026,tp,(lx+a,1.720,ZT+1.42+b),0,(0,r,0))
    box('cb',.075,.02,.16,fr,(lx+.56,1.74,ZT+1.12),.006); rd=N('red'); rd.set(Emission_Color=(1,.05,.02,1),Emission_Strength=5,Base_Color=(.3,0,0,1)); b=lathe([(.001,.010),(.014,.010),(.016,.007),(.016,0)],rd.m,32); b.location=(lx+.56,1.73,ZT+1.12); b.rotation_euler=(math.pi/2,0,0)
    # apartment door on the right of the top landing
    dw=m_simple('#5a2f1e',.45); box('ad',.90,.05,2.08,dw,(1.45,1.735,ZT+1.04),.006)
    for z in(.55,1.5): box('adp',.62,.03,.72,dw,(1.45,1.715,ZT+z),.02)
    box('mat',.62,.38,.012,m_simple('#3a3430',1),(1.42,1.42,ZT+.006),.004)
    # window wall behind the camera on the mid landing
    y=-4.6; x0,x1,z0,z1=-.35,1.25,.95,2.75
    for a,b,c,d in((-1,x0,-1,5),(x1,2.3,-1,5),(x0,x1,-1,z0),(x0,x1,z1,5)): box('ww',b-a,.2,d-c,wl,((a+b)/2,y-.1,(c+d)/2),0)
    for xx in(x0,(x0+x1)/2,x1): box('mu',.05,.06,z1-z0,white,(xx,y-.08,(z0+z1)/2),.004)
    for zz in(z0,z0+.55,z1): box('mu',x1-x0,.06,.05,white,((x0+x1)/2,y-.08,zz),.004)
def desat(k=.3):
    t=bpy.context.scene.world.node_tree; bg=[n for n in t.nodes if n.type=='BACKGROUND'][0]; e=bg.inputs[0].links[0].from_socket; h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=k; t.links.new(e,h.inputs['Color']); t.links.new(h.outputs[0],bg.inputs[0])
def day(sunp=7,fill=1.):
    world('park',.55,1.2); desat(); sun(math.radians(27),math.radians(112),sunp,(1,.83,.62),.8)
    a=area((.45,-4.52,1.9),(.2,-.5,1.2),1.6,75*fill,(.86,.93,1)); area((1.2,.6,ZT+2.5),(.3,.6,ZT),.9,22*fill,(1,.86,.68))
# ---- washing machine .60 x .56 x .85 (front = -y, base at z=0)
MW,MD,MH=.60,.56,.85; DC=(0,.445); DR_=.175
def shell(m,n=34,r=.014,grow=0.,cut=None,name='shell'):
    sx,sy,sz=MW/2+grow,MD/2+grow,MH/2+grow/2; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=n,use_grid_fill=True)
    s=np.array([sx,sy,sz])
    for v in bm.verts:
        # finer sampling near the edges so the fillet is round
        c=np.array(v.co); c=np.sign(c)*(1-(1-abs(c))**1.35); p=c*s; q=np.clip(p,-(s-r),s-r); d=p-q; L=np.linalg.norm(d); p=q+d/L*r if L>1e-9 and (abs(d)>1e-9).sum()>1 else p; v.co=p+np.array([0,0,MH/2])
    if cut:
        kill=[f for f in bm.faces if cut(f.calc_center_median())]; bmesh.ops.delete(bm,geom=kill,context='FACES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me)); me.materials.append(m); me.shade_smooth(); return o
def flat(f):  # stand a z-lathe up so +z points to -y
    f.rotation_euler=(math.pi/2,0,0); return f
def fine(o,c=14):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.05],cuts=c,use_grid_fill=True); bm.to_mesh(o.data); bm.free(); return o
def machine(inside=True,name='WM'):
    R0=link(bpy.data.objects.new(name,None)); R0.rotation_mode='QUATERNION'; en=m_white(dmg=True); pl=m_white(.34,'#dfe1e1'); cr=m_steel(); dk=m_simple('#0c0d0f',.16,Coat_Weight=.6); gr=m_simple('#26292c',.5)
    F=-MD/2; P=[]
    sh=shell(en,cut=lambda c:c.y<F+.004 and math.hypot(c.x,c.z-DC[1])<DR_+.030); P.append(sh)
    add=lambda o:(P.append(o),o)[1]
    dr=add(flat(lathe([(DR_+.02,.004),(DR_+.012,-.01),(DR_-.004,-.03),(DR_-.004,-.05),(DR_+.05,-.06),(DR_+.05,-.40),(.10,-.42),(.001,-.40)],m_drum()))); dr.location=(0,F,DC[1])
    gk=add(flat(lathe([(DR_+.024,.004),(DR_+.004,.009),(DR_-.008,.002),(DR_-.012,-.02),(DR_-.006,-.045),(DR_+.01,-.06)],gr))); gk.location=(0,F,DC[1])
    fl=add(flat(lathe([(.236,-.001),(.235,.0022),(.198,.0034),(.190,.002)],en))); fl.location=(0,F,DC[1])
    # fascia: seam, drawer, knob, display, buttons
    fine(add(box('seam',MW-.006,.004,.0035,gr,(0,F-.0006,.722),0))); fine(add(box('seam',MW-.006,.004,.0035,gr,(0,F-.0006,.098),0)))
    add(box('dwg',.176,.004,.092,gr,(-.192,F-.0004,.783),.004)); add(box('dw',.170,.010,.086,pl,(-.192,F-.002,.783),.005)); add(box('dwh',.10,.006,.016,gr,(-.192,F-.0065,.757),.004))
    kn=add(flat(lathe([(.040,0),(.040,.004),(.034,.006),(.033,.024),(.030,.028),(.001,.029)],cr))); kn.location=(-.01,F,.783); add(box('kt',.004,.004,.018,gr,(-.01,F-.030,.800),0))
    add(box('disp',.125,.006,.05,dk,(.125,F-.002,.787),.004)); em=N('led'); em.set(Base_Color=(0,0,0,1),Emission_Color=(1,.95,.85,1),Emission_Strength=3)
    if inside=='on':
        for i,ch in enumerate((((0,1),(1,1),(0,-1),(1,-1),(0,0)),)*0): pass
        # 0:42 on the display, seven segment bars
        SEG={'0':'abcdef','4':'bcfg','2':'abged'}; xo=.093
        for ch in'0:42':
            if ch==':':
                for q in(-.006,.006): add(box('s',.003,.002,.003,em.m,(xo-.003,F-.0055,.787+q),0))
                xo+=.008; continue
            for s in SEG[ch]:
                a,b,w,h={'a':(0,.012,.010,.0022),'g':(0,0,.010,.0022),'d':(0,-.012,.010,.0022),'b':(.006,.006,.0022,.010),'c':(.006,-.006,.0022,.010),'f':(-.006,.006,.0022,.010),'e':(-.006,-.006,.0022,.010)}[s]; add(box('s',w,.002,h,em.m,(xo+a,F-.0055,.787+b),0))
            xo+=.021
    for i in range(4): b=add(flat(lathe([(.0085,0),(.0085,.004),(.007,.0055),(.001,.0055)],pl,24))); b.location=(.215+.021*(i%2),F-.0005,.800-.026*(i//2))
    add(box('flt',.115,.006,.062,pl,(.20,F-.001,.050),.006)); add(box('flg',.119,.003,.066,gr,(.20,F-.0002,.050),.006))
    for x in(-.24,.24):
        for y in(-.21,.21): f_=add(lathe([(.001,-.016),(.022,-.016),(.022,-.006),(.012,-.004),(.012,.01)],gr,20)); f_.location=(x,y,0)
    # stamped sides, steel back with service cover, hoses, screws, tray underneath
    zn=m_steel('#a4a8aa',.42); fine(add(box('bk',.50,.004,.70,zn,(0,-F+.0010,.44),0))); fine(add(box('bk2',.36,.012,.42,en,(0,-F+.004,.40),0))); fine(add(box('und',.54,.50,.006,zn,(0,0,-.0022),0)))
    for x in(-.165,0,.165):
        for z in(.21,.59): b=add(lathe([(.001,.004),(.006,.004),(.007,0)],cr,16)); b.location=(x,-F+.009,z); b.rotation_euler=(-math.pi/2,0,0)
    add(tube(smooth([(.20,-F+.012,.80),(.21,-F+.045,.79),(.215,-F+.05,.70),(.19,-F+.03,.50),(.215,-F+.032,.30),(.16,-F+.03,.16),(-.05,-F+.034,.12),(-.18,-F+.03,.20),(-.215,-F+.032,.42),(-.205,-F+.03,.60)]),.011,m_simple('#b9bcbd',.5),12)); add(box('stk',.10,.002,.065,m_simple('#d8d8d2',.6),(-.12,-F+.0036,.725),0))
    # hinged porthole door
    H=link(bpy.data.objects.new(name+'door',None)); H.location=(-DR_-.045,F-.004,DC[1]); H.parent=R0; ox=DR_+.045
    ring=flat(lathe([(.150,.002),(.150,.030),(.156,.038),(.176,.040),(.200,.034),(.212,.020),(.214,.002)],pl,96)); trim=flat(lathe([(.146,.026),(.148,.036),(.153,.042),(.159,.0425),(.163,.038)],cr,96)); gl=flat(lathe([(.150,.026),(.12,.033),(.07,.038),(.001,.040),(.001,.034),(.07,.032),(.115,.026),(.140,.012),(.128,-.05),(.09,-.085),(.001,-.095)],m_glass(),72)); gl.visible_shadow=False
    hd=box('hdl',.020,.018,.085,cr,(.186,-.040,0),.006)
    for o in(ring,trim,gl,hd): o.parent=H; o.location=Vector(o.location)+Vector((ox,0,0))
    for o in P: o.parent=R0
    return R0,H,sh,gl
def cloth(m,c,s,seed,par):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
    for v in bm.verts:
        p=v.co.copy(); a=mn.noise(p*1.6+Vector((seed,0,0)))*.6; b=mn.ridged_multi_fractal(p*1.9+Vector((0,seed,a)),.9,2.1,4,1.,2.); v.co=p*(.72+a*.5+.20*b)
    me=bpy.data.meshes.new('cl'); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new('cl',me)); me.materials.append(m); me.shade_smooth(); o.scale=s; o.location=c; o.parent=par; return o
def ribbon(P,m,w=.05,th=.0022,name='strap'):
    v=[];f=[]
    for i,(p,n) in enumerate(P):
        a=Vector(P[max(0,i-1)][0]); b=Vector(P[min(len(P)-1,i+1)][0]); t=(b-a).normalized(); s=t.cross(Vector(n)).normalized()*w/2; p=Vector(p); v+=[tuple(p-s),tuple(p+s)]
    for i in range(len(P)-1): f.append((2*i,2*i+2,2*i+3,2*i+1))
    o=obj(name,v,f,m,True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=1; return o
def loop_strap(z,m,sx,sy,yb,r=.03,w=.05,sag=0):
    """strap round the machine's plan (rounded rectangle), tight"""
    P=[]; cs=[(sx-r,-sy+r,-90),(sx-r,yb-r,0),(-sx+r,yb-r,90),(-sx+r,-sy+r,180)]
    for (cx,cy,a0) in cs:
        for i in range(9): a=math.radians(a0+90*i/8); P.append(((cx+r*math.cos(a),cy+r*math.sin(a),z+sag*math.sin(a*2)),(math.cos(a),math.sin(a),0)))
    P.append(P[0]); Q=[]
    for i in range(len(P)-1):
        L=(Vector(P[i+1][0])-Vector(P[i][0])).length; k=max(1,int(L/.05))
        for j in range(k): Q.append((tuple(Vector(P[i][0]).lerp(Vector(P[i+1][0]),j/k)),tuple(Vector(P[i][1]).lerp(Vector(P[i+1][1]),j/k).normalized())))
    Q.append(P[0]); return ribbon(Q,m,w)
def ratchet(p,met,blk,rot=0):
    r=link(bpy.data.objects.new('rt',None)); r.location=p; r.rotation_euler[2]=rot
    for o in(box('r',.105,.006,.056,met,(0,-.004,0),.002),box('r',.105,.026,.004,met,(0,-.016,.030),.001),box('r',.105,.026,.004,met,(0,-.016,-.030),.001),box('r',.080,.008,.046,blk,(-.02,-.034,0),.004,(0,0,.10))): o.parent=r
    for x in(-.034,.028): o=tube([(x,-.016,-.036),(x,-.016,.036)],.008,met,12); o.parent=r
    for z in(-.0335,.0335):
        g=[];n=20
        for i in range(2*n): q=.019 if (i%2) else .015; g.append((.028+q*math.cos(i*math.pi/n),-.016+q*math.sin(i*math.pi/n)))
        v=[(a,b,z-.0012) for a,b in g]+[(a,b,z+.0012) for a,b in g]; k=2*n; o=obj('gear',v,[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))],met); o.parent=r
    return r
def packed(par):
    """blanket sleeve (open front), foam corners, two ratchet straps"""
    q=m_quilt(); cut=lambda c:(c.y<-MD/2-.0 and abs(c.x)<.235 and c.z<.90) or c.z<.012
    b=shell(q,46,.03,.018,cut,'blanket'); 
    for v in b.data.vertices:
        p=v.co; n=mn.fractal(Vector((p.x*5,p.y*5,p.z*2.5)),1.,2.,3); k=.010*n; d=Vector((p.x/.32,p.y/.30,max(0,(p.z-.6)/.35)*1.2)); v.co=p+d.normalized()*max(-.004,k)
        if p.y<-MD/2 and abs(p.x)<.27: v.co.x+=.018*mn.noise(Vector((p.z*7,p.x*3,2))); v.co.y-=.004*abs(mn.noise(Vector((p.z*9,1,p.x*9))))
    s=b.modifiers.new('s','SOLIDIFY'); s.thickness=.008; s.offset=1; b.parent=par
    foam=m_simple('#e4e2da',.85); 
    for x in(-1,1):
        o=box('foam',.052,.014,.80,foam,(x*(MW/2-.018),-MD/2-.012,.425),.005); o.parent=par
    web=m_web(); met=m_steel('#a9adb0',.32); blk=m_simple('#17181a',.45)
    for z in(.165,.690): o=loop_strap(z,web,MW/2+.030,MD/2+.030,MD/2+.075); o.parent=par
    for z,x in((.165,-.12),(.690,.13)): r=ratchet((x,-MD/2-.033,z),met,blk); r.parent=par
    return b
def dolly(par):
    """stair-climbing hand truck; returns the two wheel clusters + axle position (machine frame)"""
    st=m_simple('#1b1d20',.38,Coat_Weight=.3); rub=m_simple('#141414',.82); hub=m_simple('#d2d4d5',.35); AXL=(0,MD/2+.165,.045)
    yb=MD/2+.055
    for s in(-1,1): o=tube([(s*.17,yb,-.012),(s*.17,yb,.9),(s*.17,yb+.03,1.15),(s*.17,yb+.13,1.30)],.016,st,14); o.parent=par; o=tube([(s*.17,yb,.42),(s*.17,AXL[1],AXL[2])],.011,st); o.parent=par; o=tube([(s*.17,yb,.03),(s*.17,AXL[1],AXL[2])],.011,st); o.parent=par
    for z in(.10,.38,.66,.94): o=tube([(-.17,yb,z),(.17,yb,z)],.012,st); o.parent=par
    o=box('toe',.44,.50,.007,st,(0,.075,-.021),.002); o.parent=par
    ax=tube([(-.42,AXL[1],AXL[2]),(.42,AXL[1],AXL[2])],.0105,m_steel()); ax.parent=par; C=[]; ARM,RW=.108,.076
    for s in(-1,1):
        c=link(bpy.data.objects.new('clu',None)); c.parent=par; c.location=(s*.375,AXL[1],AXL[2]); c.rotation_mode='XYZ'; W=[]
        for x in(-.030,.030):
            v=[];n=36
            for i in range(n): a=i/n*2*math.pi; r=.030+(ARM+.012-.030)*max(0,math.cos(1.5*(a-0)))**2.2 if 0 else .034+.090*max(0,math.cos(3*a)*.5+.5)**2.6; v.append((x-.003,r*math.cos(a),r*math.sin(a)))
            v+=[(x+.003,b,c_) for _,b,c_ in v]; pl=obj('tri',v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],st); pl.parent=c
        for i in range(3):
            a=i*2*math.pi/3; w=link(bpy.data.objects.new('whl',None)); w.parent=c; w.location=(0,ARM*math.cos(a),ARM*math.sin(a)); W.append(w)
            t=lathe([(.045,-.018),(.066,-.021),(.073,-.017),(RW,-.010),(RW,.010),(.073,.017),(.066,.021),(.045,.018)],rub,48); h=lathe([(.010,-.024),(.018,-.024),(.022,-.014),(.040,-.012),(.046,-.016),(.047,.016),(.040,.012),(.022,.014),(.018,.024),(.001,.024)],hub,40)
            for o in(t,h): o.rotation_euler=(0,math.pi/2,0); o.parent=w
            for j in range(5): o=box('sp',.006,.008,.020,st,(0,.031*math.cos(j*1.2566),.031*math.sin(j*1.2566)),.001); o.parent=w
        C.append((c,W))
    return C,Vector(AXL),ARM,RW
def tiles(x0,x1,z0,z1,y,s=.10,g=.004,seed=1,cols=('#e8e6dd','#dfe0d8','#eeece4','#d9ddd6')):
    """hand-made glazed tiles: instanced, each one slightly tilted"""
    rng=random.Random(seed); ME=[]
    for i,c in enumerate(cols):
        k=N('zel'); v=k.coord('Object'); n=k.noise(v,16+i,3); k.set(Base_Color=k.mix(n,tuple(x*.82 for x in lin(c)),lin(c)),Roughness=.10,Coat_Weight=.5,Coat_Roughness=.03); k.bump(k.noise(v,22+i*5,2),.35,.004)
        o=box('zel',s-g,.012,s-g,k.m,(0,0,0),.0018); o.hide_render=True; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); ME.append(me)
    box('grout',x1-x0,.02,z1-z0,m_simple('#b8b2a6',.95),((x0+x1)/2,y+.013,(z0+z1)/2),0)
    nx,nz=int((x1-x0)/s),int((z1-z0)/s)
    for i in range(nx):
        for j in range(nz): o=link(bpy.data.objects.new('zt',rng.choice(ME))); o.location=(x0+(i+.5)*s,y+rng.gauss(0,.0006),z0+(j+.5)*s); o.rotation_euler=(rng.gauss(0,.010),0,rng.gauss(0,.010))
