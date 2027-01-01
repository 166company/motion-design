# telefon, şarj cihazı, etiket, sadə qutular, qab-qacaq, dəsmal, ördək, açar, fincan
from tv import *
import wet
def m_scr(f,st=1.4):
    k=N('pscr'); i=k.img(f,k.coord('UV'),ext='EXTEND'); k.set(Base_Color=(.004,.004,.006,1),Roughness=.07,Specular_IOR_Level=.5,Emission_Color=i.outputs[0]); k.pw=k.n('ShaderNodeValue'); k.pw.outputs[0].default_value=st; k.l(k.pw.outputs[0],k.b.inputs['Emission Strength']); return k
def rrect(w,h,r,n=8):
    P=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): a=math.radians(a0+90*i/n); P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return P
def slab(w,h,t,r,m,name='slab',bw=.0018):
    P=rrect(w,h,r); n=len(P); o=obj(name,[(x,y,0) for x,y in P]+[(x,y,t) for x,y in P],[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m); bevel(o,bw,4); return o
PW,PH,PT=.0735,.1552,.0082
def phone(f,st=1.4,name='phone'):
    """origin: centre of the back, screen +z, top +y"""
    r=link(bpy.data.objects.new(name,None)); r.rotation_mode='QUATERNION'; L=[]
    L.append(slab(PW,PH,PT,.0112,m_steel('#3a3d42',.28),'pbody')); g=slab(PW-.0024,PH-.0024,.0006,.0102,m_simple('#050506',.06),'pglass',.0003); g.location.z=PT-.0002; L.append(g)
    P=rrect(PW-.0052,PH-.0052,.0086); k=m_scr(f,st); w,h=PW-.0052,PH-.0052; o=obj('pscreen',[(x,y,PT+.0006) for x,y in P],[tuple(range(len(P)))],k.m); uv=o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: c=o.data.vertices[l.vertex_index].co; uv.data[l.index].uv=(c.x/w+.5,c.y/h+.5)
    L.append(o)
    for y,l in((.030,.020),(.008,.011)): b=box('pb',.0012,l,.0026,m_steel('#3a3d42',.3),(PW/2+.0002,y,PT/2),.0005); L.append(b)
    for o in L: o.parent=r
    return r,k
def plain(sx,sy,sz,loc,rz,seed,K,ED,tp,pr=None,sag=.009,tilt=0):
    a,_=carton(sx,sy,sz,K,ED,(2,1,0,0),print_=pr,name='bx%d'%seed,seed=seed,sag=sag,res=(14,10)); a.location=loc; a.rotation_euler=(0,tilt,rz); tape_strip(a,sx,sy,sz,tp); return a
def m_label(n):
    k=N('lab'); i=k.img('lb_%s.png'%n,k.coord('UV'),ext='EXTEND'); k.set(Base_Color=i.outputs[0],Roughness=.5,Specular_IOR_Level=.35); k.bump(k.noise(k.coord('Object'),55,3),.14,.0012); return k.m
def sticker(n,w,par,loc,sag=.003,BW=.44,BH=.34,rot=0):
    """paper label pressed on left→right. lay(q,fly): q 0..1 contact line; uncontacted part curls away from the board"""
    h=w*840/1560; nx,ny=40,8; v=[(0,0,0)]*((nx+1)*(ny+1)); f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    o=obj('label',v,f,m_label(n),True); uv=o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: a=l.vertex_index; uv.data[l.index].uv=((a%(nx+1))/nx,(a//(nx+1))/ny)
    o.parent=par; o.location=loc; o.rotation_euler=(0,rot,0); R=.055
    def lay(q,fly=0.):
        q=q*w
        for j in range(ny+1):
            for i in range(nx+1):
                s=i/nx*w; z=(j/ny-.5)*h
                if s<=q: x,y=s,0
                else:
                    th=min((s-q)/R,1.15); ex=(s-q)-th*R; x=q+R*math.sin(th)+ex*math.cos(th); y=-(R*(1-math.cos(th))+ex*math.sin(th))
                X=x-w/2; u=(loc[0]+X)/BW+.5; t=(loc[2]+z)/BH; b=sag*math.sin(math.pi*max(0,min(1,u)))*math.sin(math.pi*max(0,min(1,t))); o.data.vertices[j*(nx+1)+i].co=(X,y-b-.0030-fly,z)
        o.data.update()
    lay(1); return o,lay
def coil(c,r,turns,m,par=None,rw=.0019,seed=1,ends=True):
    rng=random.Random(seed); P=[]; n=turns*26
    for i in range(n+1):
        a=i/26*2*math.pi; q=r*(1+.10*math.sin(a*.37+seed)+.06*math.sin(a*2+i*.01)); P.append((c[0]+q*math.cos(a)*1.25,c[1]+q*math.sin(a)*.8,c[2]+.003+.0075*(.5+.5*math.sin(a*.31+seed))+.0018*(i/26)))
    if ends: x,y,z=P[-1]; P+=smooth([(x,y,z),(x-.012,y+.035,z+.004),(x-.045,y+.050,z+.002),(x-.075,y+.035,z-.002)],14)[1:]
    o=tube(P,rw,m,8,'cable'); o.parent=par; return o
def charger(name='chg',cable=True):
    """USB wall plug (round pins) + coiled cable tied with an orange band. origin base"""
    r=link(bpy.data.objects.new(name,None)); wh=m_simple('#eceae4',.28,Coat_Weight=.3); met=m_steel('#c9ccce',.2); L=[]
    b=box('cb',.040,.044,.030,wh,(0,0,.016),.007); b.modifiers['b'].segments=5; L.append(b); L.append(box('cs',.0102,.0012,.0040,m_simple('#0d0e10',.5),(0,-.0222,.016),.001)); d=flat(lathe([(.001,.004),(.0165,.004),(.018,.0)],wh,32)); d.location=(0,.022,.016); d.rotation_euler=(-math.pi/2,0,0); L.append(d)
    for x in(-.0095,.0095): L.append(tube([(x,.024,.016),(x,.040,.016)],.0020,wh,14)); L.append(tube([(x,.040,.016),(x,.0445,.016)],.0024,met,14))
    if cable:
        L.append(coil((.085,-.012,.0),.036,5,wh,seed=2)); t=tube([(.085+.045*1.0-.0,-.012,-.001),(.085+.045,-.012,.022)],.001,wh,6); L.append(t)
        for k in(-1,1): L.append(box('bd',.030,.0016,.020,m_simple('#FF4C00',.6),(.085+.045,-.012+k*.006,.010),.0006))
        L.append(box('cn',.022,.0085,.0055,wh,(.0,.016+.008,.006),.002))
    for o in L: o.parent=r
    return r
def mug(c='#d9643a',s=1.):
    m=m_simple(c,.25,Coat_Weight=.5); g=link(bpy.data.objects.new('mug',None)); a=lathe([(.001,0),(.036,0),(.040,.006),(.041,.09),(.0385,.092),(.036,.088),(.036,.010),(.001,.008)],m); h=tube(smooth([(-.039,0,.072),(-.066,0,.066),(-.066,0,.032),(-.038,0,.022)],20),.0055,m,10)
    for o in(a,h): o.parent=g
    g.scale=(s,)*3; return g
def pot(c='#c9ccce',R_=.10,H_=.105):
    m=m_steel(c,.22); dk=m_simple('#16171a',.4); g=link(bpy.data.objects.new('pot',None)); L=[lathe([(.001,0),(R_-.008,0),(R_,.008),(R_,H_),(R_+.006,H_+.003),(R_+.005,H_+.005),(R_-.002,H_+.002),(R_-.003,.010),(.001,.004)],m,96)]
    for s in(-1,1): L.append(tube(smooth([(s*R_,-.030,H_*.78),(s*(R_+.030),-.026,H_*.82),(s*(R_+.036),0,H_*.84),(s*(R_+.030),.026,H_*.82),(s*R_,.030,H_*.78)],24),.0048,dk,12))
    for o in L: o.parent=g
    return g
def lid(R_=.10):
    gl=m_glass((.86,.90,.90),.02); m=m_steel('#c9ccce',.2); dk=m_simple('#16171a',.35); g=link(bpy.data.objects.new('lid',None))
    for o in(lathe([(R_-.004,0),(R_*.8,.014),(R_*.4,.024),(.001,.027),(.001,.0235),(R_*.4,.0205),(R_*.8,.0105),(R_-.004,-.0035)],gl,72),lathe([(R_-.006,-.004),(R_+.003,-.004),(R_+.004,.002),(R_-.006,.003)],m,72),lathe([(.001,.058),(.017,.055),(.019,.048),(.009,.038),(.009,.024)],dk,32)): o.parent=g
    return g
def pan():
    dk=m_simple('#1a1b1d',.34); inn=m_simple('#26272a',.5); g=link(bpy.data.objects.new('pan',None))
    for o in(lathe([(.001,0),(.095,0),(.128,.042),(.131,.044),(.129,.046),(.125,.043),(.092,.005),(.001,.005)],dk,96),lathe([(.001,.0056),(.091,.0056)],inn,64),tube(smooth([(.126,0,.040),(.15,0,.046),(.185,0,.056),(.222,0,.060)],20),.0095,dk,14)): o.parent=g
    return g
def spoon(L=.28):
    k=N('beech'); g=k.noise(k.coord('Object',(3,30,30)),9,4); k.set(Base_Color=k.ramp(g,[(.3,lin('#b98550')),(.7,lin('#dbb07a'))]),Roughness=.6); g=link(bpy.data.objects.new('spoon',None)); a=tube([(0,0,0),(L*.5,0,.004),(L*.78,0,.0)],.0058,k.m,12); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
    for v in bm.verts: z=v.co.z; v.co=Vector((v.co.x*.040+L*.86,v.co.y*.026,(z*.007-(.006*(1-v.co.x**2-v.co.y**2) if z>0 else 0))))
    me=bpy.data.meshes.new('sp'); bm.to_mesh(me); bm.free(); b=link(bpy.data.objects.new('sp',me)); me.materials.append(k.m); me.shade_smooth()
    for o in(a,b): o.parent=g
    return g
def m_terry(c):
    k=N('terry'); v=k.coord('Object'); n=k.noise(v,240,3,.7); c=lin(c); k.set(Base_Color=k.mix(n,tuple(x*.62 for x in c),tuple(min(1,x*1.12) for x in c)),Roughness=1.,Sheen_Weight=.5); k.bump(n,.9,.004,k.bump(k.noise(v,16,3),.5,.01)); return k.m
def towel(c,L=.30,r=.052,seed=1):
    v=[];f=[];n=190;nl=10; T=4.2
    for i in range(n):
        a=i/n*2*math.pi*T; q=.010+(r-.010)*i/n
        for j in range(nl+1): z=j/nl-.5; w=1+.045*mn.noise(Vector((a*.7,z*3,seed))); e=.0022*mn.noise(Vector((a*2,seed,z*2))); v.append((z*(L+.006*math.sin(a*.9+seed)),(q*w+e)*math.cos(a),(q*w+e)*math.sin(a)))
    for i in range(n-1):
        for j in range(nl): f.append((i*(nl+1)+j,i*(nl+1)+j+1,(i+1)*(nl+1)+j+1,(i+1)*(nl+1)+j))
    o=obj('towel',v,f,m_terry(c),True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0062; return o
def folded(c,sx,sy,sz,layers=4,seed=1):
    g=link(bpy.data.objects.new('fold',None)); m=m_terry(c); h=sz/layers
    for i in range(layers):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=26,use_grid_fill=True); dx,dy=.003*mn.noise(Vector((i*3.3,seed,0))),.004*mn.noise(Vector((seed,i*2.7,0)))
        for v in bm.verts:
            x,y,z=v.co; q=lambda a,b:(1-abs(a)**b); e=max(0,q(x,14)*q(y,9))**.5; v.co=Vector((x*sx/2+dx,y*sy/2+dy,(i+.5)*h+z*h*.52*e+.0028*mn.noise(Vector((x*3+seed,y*3,i*.4)))))
        me=bpy.data.meshes.new('fd'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.shade_smooth(); o=link(bpy.data.objects.new('fd',me)); o.parent=g
    return g
def duck(s=1.):
    """bath duck: metaballs → mesh"""
    mb=bpy.data.metaballs.new('dk'); mb.resolution=.055; mb.threshold=.55; ob=link(bpy.data.objects.new('dkm',mb))
    for (x,y,z),(a,b,c),r in(((0,0,.0),(1.25,.95,.75),1.),((-.30,0,.10),(1.,.80,.6),.9),((-.86,0,.40),(.85,.55,.42),.78),((.52,0,1.18),(1,.95,.95),.86),((-.25,.60,.22),(.95,.42,.55),.78),((-.25,-.60,.22),(.95,.42,.55),.78)):
        e=mb.elements.new(); e.type='ELLIPSOID'; e.co=(x,y,z); e.radius=r*1.35; e.size_x,e.size_y,e.size_z=a*.72,b*.72,c*.72
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob); k=N('rubber'); k.set(Base_Color=(*lin('#ffc60a'),1),Roughness=.30,Coat_Weight=.35,Coat_Roughness=.12,Subsurface_Weight=.12,Subsurface_Radius=(.02,.012,.004)); k.bump(k.noise(k.coord('Object'),3,2),.05,.02)
    me.materials.clear(); me.materials.append(k.m); me.shade_smooth(); g=link(bpy.data.objects.new('duck',None)); b=link(bpy.data.objects.new('dbody',me)); b.parent=g
    zs=[v.co.z for v in me.vertices]; hx=max(v.co.x for v in me.vertices if v.co.z>1.0); hc=(.52,0,1.18); hy=max(abs(v.co.y) for v in me.vertices if v.co.z>1.0)
    org=m_simple('#f26a12',.3,Coat_Weight=.3); blk=m_simple('#0b0b0c',.08); wh=m_simple('#f7f5ef',.2)
    def ell(m,loc,sc,rot=(0,0,0)):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=1); q=bpy.data.meshes.new('e'); bm.to_mesh(q); bm.free(); q.materials.append(m); q.shade_smooth(); o=link(bpy.data.objects.new('e',q)); o.location=loc; o.scale=sc; o.rotation_euler=rot; o.parent=g; return o
    ell(org,(hx+.08,0,1.13),(.30,.30,.075),(0,-.14,0)); ell(org,(hx+.03,0,1.03),(.24,.24,.06),(0,.12,0))
    from mathutils.bvhtree import BVHTree
    bv=BVHTree.FromObject(b,bpy.context.evaluated_depsgraph_get())
    for s_ in(-1,1):
        d=Vector((.80,s_*.52,.30)).normalized(); h,nr,_,_=bv.ray_cast(Vector(hc)+d*4,-d)
        if h: q=nr.to_track_quat('Z','Y').to_euler(); ell(wh,h,(.155,.155,.045),q); ell(blk,h+nr*.022,(.095,.095,.042),q); ell(wh,h+nr*.058+Vector((0,0,.035)),(.022,.022,.012),q)
    g['base']=min(zs); g.scale=(.045*s,)*3; return g
def crumple(c,s,seed,m,par=None):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1); q=Vector((seed*3.1,seed*1.7,0))
    for v in bm.verts:
        p=v.co.copy(); d=mn.voronoi(p*1.5+q)[0]; e=mn.voronoi(p*3.4+q)[0]; v.co=p*(.80+.34*min(.5,d[1]-d[0])+.13*min(.4,e[1]-e[0])+.35*mn.noise(p*1.2+q))+Vector((.05*mn.noise(p*3+q),.05*mn.noise(p*3-q),0))
    me=bpy.data.meshes.new('cr'); bm.to_mesh(me); bm.free(); me.materials.append(m); o=link(bpy.data.objects.new('cr',me)); o.location=c; o.scale=s if hasattr(s,'__len__') else (s,)*3; o.rotation_euler=(seed,seed*2,seed*3); o.parent=par; return o
def m_paper(c='#e6dfd0'):
    k=N('paper'); v=k.coord('Object'); tr=k.n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(*lin(c),1); mx=k.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.15; k.set(Base_Color=(*lin(c),1),Roughness=.9); k.l(k.b.outputs[0],mx.inputs[1]); k.l(tr.outputs[0],mx.inputs[2]); k.l(mx.outputs[0],k.o.inputs[0]); vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=3.1; k.l(v,vo.inputs[0]); vo2=k.n('ShaderNodeTexVoronoi'); vo2.inputs['Scale'].default_value=7.; k.l(v,vo2.inputs[0]); k.bump(vo2.outputs['Distance'],.5,.004,k.bump(vo.outputs['Distance'],.7,.011)); return k.m
def keys():
    g=link(bpy.data.objects.new('keys',None)); br=m_steel('#c6a15a',.28); st=m_steel('#c3c6c9',.25); R_=.014; rg=tube([(R_*math.cos(a/30*6.2832),R_*math.sin(a/30*6.2832),.003) for a in range(31)],.0011,st,8); rg.parent=g
    for i,(m,a) in enumerate(((br,.3),(st,-.25))):
        h=link(bpy.data.objects.new('k',None)); h.parent=g; h.rotation_euler[2]=a; h.location=(0,0,.001+.0026*i); hd=slab(.024,.022,.0022,.008,m,'kh',.0005); hd.location=(R_+.010,0,0); sh=box('ks',.030,.0075,.0020,m,(R_+.036,0,.0011),.0004)
        for o in[hd,sh]+[box('kt',.0032,.003,.0020,m,(R_+.028+j*.0055,-.0045-.0008*(j%2),.0011),.0003) for j in range(4)]: o.parent=h
    return g
