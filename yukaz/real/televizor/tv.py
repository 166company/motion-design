# Televizor (43 düym, metrlə), ayaqlar, arxa panel, pult, dəhliz, qapı, köpük künclük
from wash import *
TW,TH_,SW,SH=.966,.566,.952,.5355; ZC=.018+SH/2   # panel, visible picture, picture centre height
def m_screen(mode):
    """off: dark glass | br: broken panel lit | ok: picture. value nodes: k.pow (0..1), k.alt (0..1)"""
    k=N('scr'); uv=k.coord('UV'); 
    k.set(Base_Color=(.006,.0065,.008,1),Roughness=.11,Specular_IOR_Level=.55,Coat_Weight=.0)
    if mode=='off': k.set(Roughness=.13); k.bump(k.noise(k.coord('Object'),2.5,2),.04,.004); return k
    k.pow=k.n('ShaderNodeValue'); k.alt=k.n('ShaderNodeValue'); k.pow.outputs[0].default_value=1; k.alt.outputs[0].default_value=0
    if mode=='ok': c=k.img('tv_ok.png',uv,ext='EXTEND').outputs[0]
    else:
        c=k.mix(k.alt.outputs[0],k.img('tv_br.png',uv,ext='EXTEND').outputs[0],k.img('tv_br2.png',uv,ext='EXTEND').outputs[0]); ln=k.img('crack_l.png',uv,'Non-Color').outputs[0]; nm=k.n('ShaderNodeNormalMap'); k.l(k.img('crack_n.png',uv,'Non-Color').outputs[0],nm.inputs['Color']); nm.inputs['Strength'].default_value=1.
        b=k.bump(ln,.9,.0015,nm.outputs[0]); k.set(Base_Color=k.mix(ln,(.006,.0065,.008),(.55,.6,.63)),Roughness=k.math('ADD',.07,k.math('MULTIPLY',ln,.4)))
    k.set(Emission_Color=c); k.gain=k.math('MULTIPLY',k.pow.outputs[0],1.0); k.set(Emission_Strength=k.gain); return k
def tv(mode='off',feet=True,name='TV',cable=True):
    R0=link(bpy.data.objects.new(name,None)); R0.rotation_mode='QUATERNION'; blk=m_simple('#121315',.38); mat=m_simple('#1b1c1f',.62); P=[]; add=lambda o:(P.append(o),o)[1]
    k=N('plast'); v=k.coord('Object'); k.set(Base_Color=(*lin('#1d1e21'),1),Roughness=.55); k.bump(k.noise(v,700,2),.35,.0004); pl=k.m; met=m_steel('#55585c',.3)
    o=add(box('pan',TW,.012,TH_,blk,(0,0,TH_/2),.0025)); o=add(box('chin',TW,.0135,.014,met,(0,-.0005,.007),.0015))
    sc=m_screen(mode); w,h=SW/2,SH/2; s=add(obj('screen',[(-w,-.00625,ZC-h),(w,-.00625,ZC-h),(w,-.00625,ZC+h),(-w,-.00625,ZC+h)],[(0,1,2,3)],sc.m)); uv=s.data.uv_layers.new(name='UVMap')
    for l,q in zip(uv.data,((0,0),(1,0),(1,1),(0,1))): l.uv=q
    # back: deep lower housing with sloped top, vents, recess, sockets, sticker
    y0=.006; prof_=[(y0,.545),(y0+.012,.535),(y0+.014,.40),(y0+.040,.365),(y0+.046,.34),(y0+.046,.07),(y0+.036,.045),(y0,.035)]; X=.44; vv=[];ff=[]
    for sx in(-1,1):
        for (y,z) in prof_: vv.append((sx*(X+(.02 if y<y0+.02 else 0)),y,z))
    n=len(prof_)
    for i in range(n-1): ff.append((i,i+1,n+i+1,n+i))
    ff+=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]; o=add(obj('hous',vv,ff,pl)); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); bevel(o,.004,3)
    dk=m_simple('#050506',.9); yb=y0+.0463
    for r_ in range(3):
        for i in range(34): add(box('vent',.0045,.0012,.026,dk,(-.29+i*.0175,yb,.325-r_*.034),0))
    for x in(-.10,.10):
        for z in(.10,.21): q=add(lathe([(.001,.0008),(.0045,.0008),(.0045,.0003),(.009,.0003),(.0095,-.0005)],met,20)); q.location=(x,yb+.0004,z); q.rotation_euler=(-math.pi/2,0,0)
    add(box('port',.030,.0015,.115,dk,(.385,yb,.16),.002)); 
    for i in range(4): add(box('pin',.015,.002,.006,met,(.385,yb+.0004,.118+i*.025),.0006))
    st=N('lab'); v=st.coord('Object'); wv=st.n('ShaderNodeTexWave',bands_direction='X'); wv.inputs['Scale'].default_value=60; wv.inputs['Distortion'].default_value=9; st.l(v,wv.inputs[0]); st.set(Base_Color=st.mix(st.math('GREATER_THAN',wv.outputs[1],.62),(.80,.80,.78),(.04,.04,.04)),Roughness=.5); add(box('lab',.10,.0008,.03,m_simple('#d9d9d6',.5),(-.30,yb+.0002,.15),0)); add(box('lab2',.082,.0008,.012,st.m,(-.30,yb+.0008,.146),0))
    if cable: add(tube(smooth([(-.385,yb-.004,.12),(-.385,yb+.020,.117),(-.375,yb+.028,.07),(-.33,yb+.015,.02),(-.27,yb+.010,.0),(-.20,yb+.03,-.004),(-.13,yb+.06,.0)],50),.0033,m_simple('#0c0c0d',.45),10))
    if feet:
        for sx in(-1,1):
            for sy in(-1,1): add(tube([(sx*.36,.004,.012),(sx*.372,sy*.035,-.018),(sx*.39,sy*.105,-.048),(sx*.392,sy*.115,-.050)],.0062,met,14))
    for o in P: o.parent=R0
    return R0,sc
def remote(loc,rz=0,rx=0):
    r=link(bpy.data.objects.new('remote',None)); r.location=loc; r.rotation_mode='QUATERNION'; r.rotation_quaternion=Quaternion((0,0,1),rz); b=box('rb',.044,.165,.017,m_simple('#17181a',.42),(0,0,.0085),.005); b.modifiers['b'].segments=4; b.parent=r; g=m_simple('#8f9296',.5); rd=m_simple('#c62a1c',.45); dk=m_simple('#2b2d31',.55)
    q=lathe([(.001,.0012),(.0042,.0012),(.0048,0)],rd,20); q.location=(-.012,.068,.0172); q.parent=r
    for j in range(5):
        for i in range(3): o=box('k',.0085,.0055,.0016,g if j else dk,(-.012+i*.012,.048-j*.0105,.0175),.0009); o.parent=r
    q=lathe([(.006,.0006),(.0065,.0016),(.0145,.0016),(.015,0)],dk,32); q.location=(0,-.028,.0172); q.parent=r
    for i in range(2): o=box('k',.0085,.018,.0016,dk,(-.011+i*.022,-.060,.0175),.0012); o.parent=r
    return r
def m_tilefloor(base=('#b9b0a2','#d3ccc0'),s=.60,grout='#8b8378',rough=.16):
    """polished 60x60 porcelain stoneware: veins, slightly different tiles, grout, smudges"""
    k=N('gres'); g=k.n('ShaderNodeTexCoord').outputs['Object']; br=k.n('ShaderNodeTexBrick'); br.offset=0; br.squash=1
    for a,b in(('Scale',1),('Mortar Size',.0016),('Mortar Smooth',.25),('Bias',0),('Brick Width',s),('Row Height',s)): br.inputs[a].default_value=b
    br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(1,1,1,1); k.l(g,br.inputs['Vector']); rnd=br.outputs['Color']; gap=br.outputs['Fac']
    off=k.n('ShaderNodeVectorMath',operation='SCALE'); k.l(rnd,off.inputs[0]); off.inputs['Scale'].default_value=9; ad=k.n('ShaderNodeVectorMath',operation='ADD'); k.l(g,ad.inputs[0]); k.l(off.outputs[0],ad.inputs[1]); p=ad.outputs[0]
    n=k.noise(p,2.6,8,.62,1.4); v=k.noise(p,1.7,9,.6,2.6); vein=k.ramp(k.math('ABSOLUTE',k.math('SUBTRACT',v,.5)),[(.0,(1,1,1)),(.018,(0,0,0))]); fine=k.noise(p,90,3)
    c=k.mix(n,lin(base[0]),lin(base[1])); c=k.mix(k.math('MULTIPLY',vein,.30),c,lin('#8d8172')); c=k.mix(.12,c,k.ramp(fine,[(.35,(.2,.2,.2)),(.65,(1,1,1))]),'SOFT_LIGHT'); c=k.mix(.10,c,rnd,'SOFT_LIGHT'); c=k.mix(gap,c,lin(grout))
    sm=k.noise(g,2.3,6,.7); r=k.math('ADD',k.math('MULTIPLY',sm,.22),rough-.05); r=k.math('ADD',r,k.math('MULTIPLY',gap,.6)); b=k.bump(k.math('SUBTRACT',1,gap),.7,.0014); k.bump(k.noise(g,5,3),.10,.004,b); k.set(Base_Color=c,Roughness=r,Specular_IOR_Level=.45); return k.m
def m_paint(c,r=.85,st=.35):
    k=N('paint'); v=k.coord('Object'); n=k.noise(v,1.1,5,.6); c=lin(c); g=k.noise(v,3.1,6,.7); col=k.mix(n,tuple(x*.88 for x in c),tuple(x*1.05 for x in c)); col=k.mix(k.math('MULTIPLY',k.ramp(g,[(.60,(0,0,0)),(.78,(1,1,1))]),.12),col,tuple(x*.45 for x in c)); k.set(Base_Color=col,Roughness=r); k.bump(k.noise(v,190,3),st,.0009,k.bump(k.noise(v,6,3),.25,.006)); return k.m
DX,DW=-.47,.90   # hinge x, door width
def door(m,brass,W=DW,H=2.02):
    """panelled interior door, pivot at its hinge edge; front face at y=0 when shut"""
    d=link(bpy.data.objects.new('door',None)); d.location=(DX,0,.008); L=[box('leaf',W,.036,H,m,(W/2,.018+.006,H/2),.003)]
    st=.105
    for (a,b,c,e) in((0,W,0,.20),(0,W,H-.12,H),(0,W,.86,1.0),(0,st,.20,.86),(W-st,W,.20,.86),(0,st,1.0,H-.12),(W-st,W,1.0,H-.12)): L.append(box('stile',b-a,.010,e-c,m,((a+b)/2,.005,(c+e)/2),.0035))
    for z0,z1 in((.20,.86),(1.0,H-.12)): L.append(box('field',W-2*st-.10,.007,z1-z0-.10,m,(W/2,.0065,(z0+z1)/2),.005))
    x=W-.052; ro=flat(lathe([(.001,.008),(.022,.008),(.025,.005),(.026,0)],brass,40)); ro.location=(x,0,.985); L.append(ro); L.append(tube([(x,-.004,.985),(x,-.046,.985)],.0085,brass,16)); L.append(tube(smooth([(x+.004,-.046,.985),(x-.03,-.050,.987),(x-.075,-.049,.986),(x-.118,-.046,.981)],20),.0082,brass,16)); ky=flat(lathe([(.001,.005),(.017,.005),(.019,0)],brass,32)); ky.location=(x,0,.90); L.append(ky)
    for o in L: o.parent=d
    return d
def foam_corner(m,sx,sz,t=.030,L=.13,D=.105):
    """expanded-foam corner cap, origin = TV corner; sx,sz = outward directions; open slot for the panel"""
    r=link(bpy.data.objects.new('foam',None))
    # three slabs: outside (x), top/bottom (z), and front+back cheeks
    for o in(box('fm',t,D,L+t,m,(sx*t/2,.017,-sz*(L-t)/2+0*sz),.006),box('fm',L,D,t,m,(-sx*L/2,.017,sz*t/2),.006),box('fm',L,.026,L,m,(-sx*L/2,-.0215,-sz*L/2),.006),box('fm',L,.034,L,m,(-sx*L/2,.0525,-sz*L/2),.006)):
        o.modifiers['b'].segments=3; o.parent=r
    return r
def m_foam(c='#eef0f0'):
    k=N('epe'); v=k.coord('Object'); vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=190; k.l(v,vo.inputs[0]); k.set(Base_Color=(*lin(c),1),Roughness=.7,Subsurface_Weight=.12,Subsurface_Radius=(.01,.01,.01)); k.bump(vo.outputs['Distance'],.5,.0012); return k.m
