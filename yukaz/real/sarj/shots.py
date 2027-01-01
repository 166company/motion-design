# "Şarj cihazı hansı qutuda?": s1 telefon 3%, adsız qutu divarı → s2 fənərlə axtarış → s3 İLK GÜN qutusu, lent, etiket → s4 yeni evdə telefon şarj olunur
import sys,time; from kit import *
FPS=24
ease=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def krafts(): return [m_kraft(c,i) for i,c in enumerate(('#B48F66','#A9825A','#BD9A72','#9F7B55'))]
def path(K,f):
    """smoothstep keyframes [(frame,(x,y,z))]"""
    if f<=K[0][0]: return Vector(K[0][1])
    for (a,p),(b,q) in zip(K,K[1:]):
        if f<=b: return Vector(lerp(p,q,ease((f-a)/(b-a))))
    return Vector(K[-1][1])
def spot(e,col,ang,blend,soft):
    l=bpy.data.lights.new('sp','SPOT'); l.energy=e; l.color=col; l.spot_size=math.radians(ang); l.spot_blend=blend; l.shadow_soft_size=soft; o=link(bpy.data.objects.new('torch',l)); o.rotation_mode='QUATERNION'; return o,l
BUZ=lambda f:(f<11)*min(1,(11-f)/2)+(15<=f<27)*min(1,(f-14)/2,(27-f)/2)
def s1():
    obj('floor',[(-3,-4,0),(4,-4,0),(4,3,0),(-3,3,0)],[(0,1,2,3)],m_floor()); wl=m_paint('#a8a59c'); wh=m_simple('#e9e6de',.45); window_wall(wl,wh,-1.75,-.45,1.5,1.6,1.9); box('wb',8,.1,3.4,wl,(1.4,1.95,1.7),0); box('sk',8,.016,.10,wh,(1.4,1.892,.05),.004); box('wr',.1,8,3.4,wl,(2.6,0,1.7),0)
    K=krafts(); ED=m_edge(); tps=[m_tape('#a8743c'),m_tape('#b5854f'),m_tape('#9b7a52')]; rng=random.Random(11); sd=20
    for row,(y,cols) in enumerate(((.55,(-1.02,-.50,.02,.53,1.05,1.56)),(1.15,(-1.25,-.72,-.20,.34,.86,1.40)))):
        for c,x in enumerate(cols):
            z=0; top=(1.15,1.05,.62,.98,1.30,1.2)[c] if row==0 else (1.75,2.0,1.72,2.15,1.8,1.9)[c]
            while z<top:
                sx=rng.uniform(.40,.49); sy=rng.uniform(.34,.42); sz=rng.choice((.24,.30,.34,.40)); tq=rng.random()<.62; plain(*((sy,sx) if tq else (sx,sy)),sz,(x+rng.uniform(-.022,.022),y+rng.uniform(-.02,.03),z),rng.uniform(-.07,.07)+(math.pi/2 if tq else 0),sd,rng.choice(K),ED,rng.choice(tps),tilt=rng.uniform(-.006,.006)); sd+=1; z+=sz+.013
    hb,_=carton(.52,.40,.40,K[2],ED,(1,0,0,0),name='hero',seed=3,sag=.006,fsag=.0008); hb.location=(.04,-.62,0); hb.rotation_euler[2]=-.08; tape_strip(hb,.52,.40,.40,tps[0])
    plain(.44,.36,.30,(-.70,-.10,0),.35,90,K[1],ED,tps[1]); plain(.46,.38,.34,(.82,-.20,0),-.3,91,K[0],ED,tps[2])
    ph,k=phone('ph_low.png',2.6); up=dust(50,(0,-.2,1.0),(1.6,1.2,1.2),2)
    world('dawn',.10,2.2); desat(.25); sun(math.radians(27),math.radians(33),3.4,(.42,.60,1),1.2); area((-1.5,-.5,1.6),(.2,.9,.8),1.0,16,(.50,.66,1)); area((2.3,-1.7,2.1),(.2,.5,.9),.5,15,(1,.66,.36)); cam=camera((0,-1,1),(0,0,1),32,2.6)
    def u(f):
        x=f/FPS; b=BUZ(f); z=.4128; d=ease(f/30)*.016
        ph.location=(.045+d+.0016*b*math.sin(f*2.63),-.665+.0012*b*math.sin(f*3.9),z+.0006*b*abs(math.sin(f*2.1))); ph.rotation_quaternion=Quaternion((0,0,1),.13-.06*ease(f/30)+.010*b*math.sin(f*2.9)); k.pw.outputs[0].default_value=2.0+.3*b*math.sin(f*1.9)-(1.1 if f in(44,45,48) else 0)
        q=ease((f-5)/38); aim(cam,Vector(lerp((.10,-.985,.86),(.16,-2.08,1.30),q))+shake(x,.012),lerp((.05,-.655,.44),(.06,.1,.86),q),tuple(Vector((.05,-.66,.42)).lerp(Vector((.05,.35,.8)),ease((f-16)/22))),.03*(1-q)+.010*math.sin(x*1.5)); up(x)
    return u,54
def s2():
    obj('floor',[(-3,-4,0),(4,-4,0),(4,3,0),(-3,3,0)],[(0,1,2,3)],m_floor()); K=krafts(); ED=m_edge(); tps=[m_tape('#a8743c'),m_tape('#b5854f')]; rng=random.Random(4); pp=m_paper(); SX,SY,SZ=.52,.42,.34; B=[]
    for i,x in enumerate((-.86,0,.86)):
        b,F=carton(SX,SY,SZ,K[i],ED,((118,142,126,112),(135,120,110,128),(122,138,130,118))[i],name='op%d'%i,seed=30+i,sag=.007); b.location=(x,(.0,.03,-.01)[i],0); b.rotation_euler[2]=(.06,-.05,.07)[i]; B.append(b)
    for i,(x,y) in enumerate(((-1.15,.66),(-.62,.70),(-.10,.68),(.42,.70),(.95,.66),(1.45,.7))): plain(.48,.38,rng.choice((.34,.40)),(x,y,0),rng.uniform(-.08,.08),60+i,K[i%4],ED,tps[i%2])
    def crm(x,y,z,s,i,par=None): return crumple((x,y,z),s,i,pp,par)
    # kitchen
    a=B[0]; p=pot(); p.parent=a; p.location=(-.115,.045,.115); ld=lid(); ld.parent=a; ld.location=(-.045,-.055,.262); ld.rotation_euler=(.95,-.35,.2); n=pan(); n.parent=a; n.location=(.105,-.01,.165); n.rotation_euler=(.20,-.22,2.25)
    for c,l,r in(('#d9643a',(.155,-.115,.175),(1.2,.3,.8)),('#3f6f7a',(.05,-.13,.170),(.25,.1,-.9))): m=mug(c); m.parent=a; m.location=l; m.rotation_euler=r
    for j in range(3): s=spoon(.27+.02*j); s.parent=a; s.location=(-.19+.03*j,.10-.02*j,.235+.012*j); s.rotation_euler=(.1*j,-.18,-.35-.22*j)
    for j,(x,y,z) in enumerate(((-.185,-.12,.15),(.20,.14,.15),(.0,.16,.14),(-.07,-.125,.15),(.20,-.02,.10))): crm(x,y,z,.055,j+1,a)
    # books, spines up
    a=B[1]; cols=('#8c3b2a','#2c4658','#d2c1a0','#4b6353','#a87b43','#5a3350','#c9693a','#22303a','#8a9a86','#b9a07a','#6d2f2a','#31586b'); 
    for r_ in range(2):
        x=-.235; j=0
        while x<.215:
            h=rng.uniform(.020,.042); w=rng.uniform(.185,.235); d=rng.uniform(.145,.165); bk=wet.book(w,d,h,rng.choice(cols)); bk.parent=a; bk.rotation_mode='XYZ'; bk.rotation_euler=(0,math.pi/2+(.10 if j==4 else 0),0); bk.location=(x+h/2,-.095+.185*r_,.03+w/2+(.03 if j==4 else 0)); x+=h+(.018 if j==4 else .0025); j+=1
    bk=wet.book(.21,.15,.030,'#d2a13c'); bk.parent=a; bk.location=(.07,-.03,.285); bk.rotation_euler=(.06,-.05,.55)
    # towels + the duck
    a=B[2]
    for c,l,rz in(('#e7ded0',(-.11,-.125,.16),.05),('#6f97a3',(-.10,-.010,.165),-.05),('#d98a5c',(-.11,.115,.16),.03),('#8fa88f',(.14,-.055,.16),1.50),('#e7ded0',(.20,.06,.155),1.62),('#c9b08c',(.09,.07,.150),1.55)): t=towel(c,.25,.054,seed=int(l[0]*100)+7); t.parent=a; t.location=l; t.rotation_euler=(rng.uniform(0,6),0,rz)
    dk=duck(1.75); dk.parent=a; dk.location=(.055,-.045,.216+.045*1.75*.62); dk.rotation_euler=(.10,-.08,-1.15)
    for j,(x,y,z,s) in enumerate(((-.45,-.36,.05,.075),(.40,-.40,.045,.07),(.52,-.12,.05,.08),(1.30,-.30,.05,.08),(-.40,.30,.05,.07),(1.28,.28,.05,.07),(-1.28,-.30,.05,.08))): crm(x,y,z,s,j+11)
    world('dawn',.05,2.2); desat(.3); area((-2.2,-1.5,1.9),(0,0,.3),1.0,9,(.45,.62,1)); T,L=spot(30,(1,.95,.86),38,.45,.006); up=dust(60,(0,-.3,.8),(2.2,.6,.9),9); cam=camera((0,-1,1),(0,0,1),35,3.2)
    TG=[(-3,(-1.10,.25,.25)),(8,(-.90,.0,.24)),(18,(-.82,-.03,.24)),(25,(.02,.0,.26)),(39,(.06,.02,.26)),(46,(.86,.02,.25)),(54,(.91,-.03,.27)),(70,(.91,-.04,.28))]
    def u(f):
        x=f/FPS; t=path(TG,f); t2=path(TG,f+2.2); tl=path(TG,f-1.5); z=ease((f-46)/16)
        aim(cam,Vector((tl.x*.96+.02,-.60+.13*z,1.17-.20*z))+shake(x*1.6,.030),t+shake(x*2+4,.02),tuple(t),.05*math.sin(x*2.3)); s=cam.location+Vector((.10,.02,-.07)); T.location=s; T.rotation_quaternion=((t2+shake(x*2.4+9,.035))-s).to_track_quat('-Z','Y'); L.energy=30*FL2.get(f,1. if f<63 else 0.); up(x)
    return u,66
FL2={56:.35,57:.9,60:.5,61:.15,62:.8,63:.25,64:.06}
def s3():
    obj('floor',[(-3,-4,0),(4,-4,0),(4,3,0),(-3,3,0)],[(0,1,2,3)],m_floor()); wl=m_paint('#dcd3c2'); wh=m_simple('#f0ede6',.45); window_wall(wl,wh,-1.7,-.85,1.5,1.7,1.8); box('wb',8,.1,3.2,wl,(1.4,1.35,1.6),0); box('sk',8,.016,.10,wh,(1.4,1.292,.05),.004)
    KR,ED=m_kraft(),m_edge(); tp=m_tape(); SX,SY,SZ=.46,.38,.34; b,F=carton(SX,SY,SZ,KR,ED,(126,146,136,126),print_='logo2',name='y',seed=3,sag=.003); b.rotation_euler[2]=-.05
    box('fill',SX-.03,SY-.03,.02,m_simple('#a98455',1),(0,0,.165),0).parent=b; paper_nest_(b,SX,SY)
    t=folded('#6f97a3',.235,.20,.085); t.parent=b; t.location=(.035,.045,.196); t.rotation_euler[2]=.03
    t=towel('#e7ded0',.20,.046,seed=5); t.parent=b; t.location=(-.155,.075,.235); t.rotation_euler=(1.,0,1.53)
    m=mug('#d9643a'); m.parent=b; m.location=(-.150,-.085,.212); m.rotation_euler=(.10,.06,3.9); ky=keys(); ky.parent=b; ky.location=(.115,-.118,.246); ky.rotation_euler=(.10,-.05,2.9); ch=charger(); ch.parent=b
    T=tape_strip(b,SX,SY,SZ,tp,.052,.075); vs=[x.co.copy() for x in T.data.vertices]; N2=len(vs)//2; Ln=[0]
    for i in range(1,N2): Ln.append(Ln[-1]+(vs[2*i]-vs[2*i-2]).length)
    st,lay=sticker('ilk',.255,b,(0,-SY/2-.0005,.108),.003,SX,SZ)
    for (sx,sy,sz,loc,rz,sdv,nm) in((.50,.40,.36,(-.265,.62,0),.02,5,'kitab'),(.50,.40,.36,(.262,.60,0),-.02,8,'usaq'),(.48,.38,.33,(-.27,.62,.372),-.025,6,'metbex'),(.48,.38,.33,(.255,.60,.372),.03,9,'yataq')):
        a=plain(sx,sy,sz,loc,rz,sdv,KR,ED,tp,'logo2',.003); sticker(nm,.275,a,(0,-sy/2-.0005,.110),.003,sx,sz)
    world('apartment',.62); sun(math.radians(34),math.radians(28),7.5); area((1.5,-2.4,2.1),(0,0,.5),1.5,20,(1,.95,.88)); up=dust(60,(.1,-.2,.7),(1.3,1.1,1.0),5); cam=camera((0,-1,1),(0,0,1),40,2.8)
    def u(f):
        x=f/FPS; t=(f+1)/FPS; tf=.27; h=.36*max(0,1-(t/tf)**2) if t<tf else .030*max(0,1-((t-tf-.075)/.075)**2)*(t<tf+.15); ch.location=(-.020,.030,.2835+h); ch.rotation_euler=(.10*(h/.36),.25*(h/.36)+.03,.15+.5*(h/.36))
        for i,(t0,a) in enumerate(((1.10,126),(1.20,146),(.78,136),(.86,126))):
            k=max(0,min(1,(x-t0)/.36)); k2=k*k*(2.2-1.2*k); s_=1.5*math.sin(max(0,x-t0-.36)*38)*math.exp(-max(0,x-t0-.36)*11)*(x>t0+.36); flap(F[i],a*(1-k2)+(1 if i<2 else 0)+abs(s_))
        q=ease((x-1.58)/.36)*Ln[-1]; T.hide_render=q<=.002
        for i in range(N2):
            for s in(0,1):
                if Ln[i]<=q: p=vs[2*i+s]
                else: j=max([m_ for m_ in range(N2) if Ln[m_]<=q]); g=min(1,(q-Ln[j])/max(1e-6,Ln[min(N2-1,j+1)]-Ln[j])); p=vs[2*j+s].lerp(vs[2*min(N2-1,j+1)+s],g)
                T.data.vertices[2*i+s].co=p
        T.data.update(); st.hide_render=f<43; fl=1-ease((f-43)/6); lay(ease((f-47)/9),.16*fl)
        k=ease((x-.50)/2.1); aim(cam,Vector(lerp((.03,-.66,1.08),(.10,-2.28,.78),k))+shake(x,.006),lerp((.005,.005,.27),(.0,.1,.53),k),lerp((0,-.06,.27),(0,-.15,.25),ease((x-.5)/1.)),0); up(x)
    return u,72
def paper_nest_(b,SX,SY):
    import shots_vaza as V; V.paper_nest(0,0,.165,.215,SX/2-.055,SY/2-.055,.0,1500,1,b)
def m_cloth(c,sc=420.,st=.35):
    k=N('cloth'); v=k.coord('Object'); a=k.n('ShaderNodeTexWave',bands_direction='X'); a.inputs['Scale'].default_value=sc/4; k.l(v,a.inputs[0]); a2=k.n('ShaderNodeTexWave',bands_direction='Y'); a2.inputs['Scale'].default_value=sc/4; k.l(v,a2.inputs[0]); w=k.math('MULTIPLY',a.outputs[1],a2.outputs[1]); c=lin(c); k.set(Base_Color=k.mix(k.noise(v,5,4),tuple(x*.85 for x in c),c),Roughness=.95,Sheen_Weight=.35); k.bump(w,st,.0008,k.bump(k.noise(v,9,4),.3,.012)); return k.m
def pillow(loc,rot,m,s=(.34,.23,.085),seed=1):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=40,use_grid_fill=True)
    for v in bm.verts:
        x,y,z=v.co; e=(max(0,1-abs(x)**3.2)*max(0,1-abs(y)**3.2))**.48; pin=1-.10*(abs(x)*abs(y))**2; w=mn.noise(Vector((x*2+seed,y*2,0)))*.16+mn.noise(Vector((x*6,y*3+seed,1)))*.05*(1.2-e); v.co=Vector((x*(1-.07*(1-y*y))*pin*s[0],y*(1-.07*(1-x*x))*s[1],z*(e+.02)*s[2]*(1+w)))
    me=bpy.data.meshes.new('pl'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.shade_smooth(); o=link(bpy.data.objects.new('pl',me)); o.location=loc; o.rotation_euler=rot; return o
def over(P,n,_): return [(x,y,max(z,Z_+.0021) if x<.384 else z) for x,y,z in smooth(P,n)]
Z_=.56
def s4():
    wl=m_paint('#56695f'); wh=m_simple('#e4dfd4',.45); box('wb',8,.1,3.4,wl,(0,1.75,1.7),0); box('sk',8,.016,.11,wh,(0,1.692,.055),.004); obj('floor',[(-3,-4,0),(4,-4,0),(4,3,0),(-3,3,0)],[(0,1,2,3)],m_floor())
    w=N('walnut'); c=w.coord('Object',(1.3,12,12)); g=w.noise(c,4,7,.62,.8); w.set(Base_Color=w.ramp(g,[(.3,lin('#4a2d1a')),(.7,lin('#8f6340'))]),Roughness=.34,Coat_Weight=.2,Coat_Roughness=.2); w.bump(g,.12,.001); W=w.m; Z=.56
    # night table in front
    box('top',.66,.42,.026,W,(.06,0,Z-.013),.004); box('apr',.60,.38,.15,W,(.06,.005,Z-.10),.004); box('drw',.56,.014,.118,W,(.06,-.190,Z-.10),.003); kn=flat(lathe([(.001,.020),(.010,.020),(.012,.016),(.006,.008),(.006,0)],m_steel('#b08d57',.28),24)); kn.location=(.06,-.198,Z-.10)
    for x in(-.23,.35):
        for y in(-.16,.17): tube([(x,y,Z-.17),(x,y,0)],.014,W,14)
    L,bl,sh=wet.lamp(True,'#b8562e'); L.location=(.245,.095,Z); L.scale=(.92,)*3
    # oak stand, phone leans on it, cable from the plug behind
    oak=m_simple('#b98a58',.5); th=math.radians(70); px,py=-.035,-.065; s_=box('st',.082,.058,.016,oak,(px,py+.014,Z+.008),.003); s2_=box('st',.060,.012,.088,oak,(px,py+.040,Z+.055),.003,(-(math.pi/2-th),0,0)); ph,k=phone('ph_chg.png',1.5)
    q=Quaternion((1,0,0),th); ph.rotation_quaternion=q; C=Vector((px,py,Z+.016))+q@Vector((0,PH/2,0)); ph.location=C+Vector((0,.006,0))
    wht=m_simple('#eceae4',.3); e=ph.location+q@Vector((0,-PH/2,PT/2)); dn=q@Vector((0,-1,0))
    # bottom connector passes a slot in the stand and runs over the table top to the right, past the lamp
    tube([e,e+dn*.012],.0036,wht,12); tube(over([tuple(e+dn*.010),(e.x+.012,e.y-.020,Z+.006),(e.x+.055,e.y-.040,Z+.0022),(e.x+.13,e.y-.020,Z+.0022),(e.x+.20,e.y-.050,Z+.0022),(.33,-.05,Z+.0022),(.385,.03,Z+.0035),(.397,.06,Z-.03),(.40,.08,Z-.25)],90,True),.0019,wht,10)
    m=mug('#e9e2d4'); m.location=(-.195,.03,Z); m.rotation_euler[2]=.5; bk=wet.book(.20,.145,.028,'#8c3b2a'); bk.location=(.215,-.105+.02,Z+.0) ; bpy.data.objects.remove(bk) if 0 else None
    for o in list(bk.children)+[bk]: bpy.data.objects.remove(o)
    # bed behind
    bd=m_cloth('#e9e2d6'); du=m_cloth('#b9c4c2',380); box('mat',2.1,1.05,.26,bd,(-.40,1.03,.40),.05); box('frm',2.16,1.10,.20,W,(-.40,1.04,.20),.01); n=110; v=[];ff=[]
    for j in range(n+1):
        for i in range(n+1):
            a,bb=i/n,j/n; x=-1.5+1.75*a; y=.40+1.16*bb; ed=max(0,1-bb/.09); z=.565+.050*mn.fractal(Vector((x*2.2,y*2.6,3)),1.,2.,4)+.022*mn.ridged_multi_fractal(Vector((x*1.7+y*.6,y*1.6,1)),.9,2.,3,1.,2.)-.30*ed**1.3; v.append((x,y+.03*mn.noise(Vector((x*4,0,0)))*ed,z))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; ff.append((a,a+1,a+n+2,a+n+1))
    o=obj('duv',v,ff,du,True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.035
    pillow((.44,1.12,.66),(.55,.05,.1),bd,seed=2); pillow((.36,1.32,.74),(.95,.0,-.05),m_cloth('#c7803f'),(.25,.25,.08),5)
    KR,ED=m_kraft(),m_edge(); b,F=carton(.44,.34,.32,KR,ED,(124,148,132,122),print_='logo2',name='y',seed=3,sag=.003); b.location=(-.26,.83,.606); b.rotation_euler[2]=.10; sticker('yataq',.27,b,(0,-.34/2-.0005,.105),.003,.44,.32)
    for c,l,rz in(('#e7ded0',(-.08,-.05,.285),.05),('#d98a5c',(.10,.04,.29),.1)): t=towel(c,.24,.055,seed=4); t.parent=b; t.location=l; t.rotation_euler=(.5,0,rz)
    fr=m_simple('#2a211b',.35); import shots_vaza as V; V.frame_art((.34,1.675,1.16),(0,0,0),.50,.64)
    world('dawn',.10,1.2); area((-2.2,-1.5,2.0),(0,.5,.7),1.2,20,(.55,.70,1)); area((1.6,.7,2.2),(0,1.0,.6),1.0,16,(1,.74,.48)); area((.9,-1.6,1.7),(-.05,0,.65),.9,5,(1,.84,.66)); up=dust(40,(0,.1,.9),(.9,.8,.7),5); cam=camera((0,-1,1),(0,0,1),42,2.4)
    def u(f):
        x=f/FPS; on=ease((f-5)/5); bl.energy=8.5*on; sh.outputs[0].default_value=.95*on; k.pw.outputs[0].default_value=1.0+.7*ease((f-1)/4); q_=ease((f-6)/46)
        aim(cam,Vector(lerp((-.02,-.47,Z+.20),(.00,-1.30,Z+.42),q_))+shake(x,.006),lerp((-.02,0,Z+.10),(.045,.22,Z+.16),q_),tuple(C+Vector((0,-.01,0))),.02*(1-q_)); up(x)
    return u,58
if __name__=='__main__':
    sh=sys.argv[1]; fr=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 360; spp=int(sys.argv[4]) if len(sys.argv)>4 else 10
    reset(); u,n=globals()[sh](); render_cfg(w,w*16//9,spp,float(os.environ.get('EV',{'s1':.2,'s2':.2,'s3':.1,'s4':.2}[sh]))); s=bpy.context.scene; c=s.cycles; c.max_bounces=4; c.diffuse_bounces=int(os.environ.get('DB','2')); c.glossy_bounces=2; c.transmission_bounces=4; c.adaptive_threshold=float(os.environ.get('AT','.05'))
    fs=range(n) if fr=='all' else [int(x) for x in fr.split(',')]; d=f'{R}/out/{sh}_{w}'; os.makedirs(d,exist_ok=True); s.view_layers[0].update(); prev={}
    mv=[o for o in bpy.data.objects if o.name in('cam','phone','torch','chg') or o.name.startswith('yh')]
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
