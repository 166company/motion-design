# Bullet: soaked lower carton gives way → upper carton tips, contents spill. Records matrices (240 Hz)
from shots import *
s=reset(); s.render.fps=240; s.frame_start=0; s.frame_end=330; bpy.ops.rigidbody.world_add(); w=s.rigidbody_world; w.substeps_per_frame=8; w.solver_iterations=40; w.point_cache.frame_end=330
col=bpy.data.collections.new('rb'); w.collection=col
def rb(o,kind='ACTIVE',shape='BOX',mass=1,fr=.5,re=.08,kin=False):
    bpy.context.view_layer.objects.active=o; col.objects.link(o); r=o.rigid_body; r.type=kind; r.collision_shape=shape; r.mass=mass; r.friction=fr; r.restitution=re; r.kinematic=kin; r.use_margin=True; r.collision_margin=.0008; r.linear_damping=.05; r.angular_damping=.15; return o
rb(box('g',8,8,.2,None,(0,0,-.1),0),'PASSIVE',fr=.7)
rb(box('e',.60,.44,.34,None,(-.07,.33,.17),0),'PASSIVE',fr=.6)
sl=rb(box('sl',AX+.02,AY+.02,.04,None,(0,0,0),0),'PASSIVE',fr=.95,kin=True); sl.rotation_mode='XYZ'
for f in range(331):
    c=.16+.84*crush(f/240); l,r=top_plane(c); a=math.atan2(l-r,AX); m=Vector((-.05,.32,Z0+(l+r)/2+.010)); M=Matrix.Translation(m)@Matrix.Rotation(.10,4,'Z')@Matrix.Rotation(a,4,'Y')@Matrix.Translation((0,0,-.02)); sl.location=M.translation; sl.rotation_euler=M.to_euler(); sl.keyframe_insert('location',frame=f); sl.keyframe_insert('rotation_euler',frame=f)
G=float(os.environ.get("G","5.5")); G2=int(os.environ.get('G2','120')); G3=float(os.environ.get('G3','3')); c=.16; T0=B0(c)
for f,g in((0,0),(45,0),(80,G),(G2,G),(G2+25,0),(215,0),(235,-G3),(330,-G3)): s.gravity=(g,-.35*g,-9.81); s.keyframe_insert('gravity',frame=f)
# carton: compound of 5 walls
bm=bmesh.new(); 
B=obj('B',[(-.01,-.01,0),(.01,-.01,0),(0,.01,0),(0,0,.01)],[(0,1,2),(0,1,3),(1,2,3),(2,0,3)]); t=.010; kids=[box('k',BX,BY,t,None,(0,0,t/2),0),box('k',BX,t,BZ,None,(0,-BY/2+t/2,BZ/2),0),box('k',BX,t,BZ,None,(0,BY/2-t/2,BZ/2),0),box('k',t,BY,BZ,None,(-BX/2+t/2,0,BZ/2),0),box('k',t,BY,BZ,None,(BX/2-t/2,0,BZ/2),0)]
for o in kids: o.parent=B; rb(o,'ACTIVE','BOX',.1,.35)
B.matrix_world=T0; rb(B,'ACTIVE','COMPOUND',.8,.9)
L,P=place(); O={'B':B}
v=[(q*math.cos(a/16*6.283),q*math.sin(a/16*6.283),z) for q,z in((.062,0),(.092,.075),(.030,.18),(.128,.236),(.100,.432)) for a in range(16)]
lm=obj('lamp',v,[(k*16+a,k*16+(a+1)%16,(k+1)*16+(a+1)%16,(k+1)*16+a) for k in range(4) for a in range(16)]+[tuple(range(15,-1,-1)),tuple(range(64,80))]); lm.matrix_world=T0@L@Matrix.Rotation(.10,4,'X'); rb(lm,'ACTIVE','CONVEX_HULL',.7,.4); O['lamp']=lm
for i,(b,p) in enumerate(zip(BOOKS,P)): o=box('bk%d'%i,b[0],b[1],b[2],None,(0,0,0),0); o.matrix_world=T0@p; rb(o,'ACTIVE','BOX',.45,.4); O['bk%d'%i]=o
D={k:[] for k in O}; T=[]; zm={k:[] for k in O}
for f in range(331):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); T.append(f/240)
    for k,o in O.items():
        M=o.evaluated_get(dg).matrix_world.copy(); D[k].append((tuple(M.translation),tuple(M.to_quaternion())))
        c=[M@Vector(q) for q in ([(x,y,z) for x in(-BX/2,BX/2) for y in(-BY/2,BY/2) for z in(0,BZ)] if k=='B' else [v.co for v in o.data.vertices])]; m=min(c,key=lambda q:q.z); zm[k].append((m.z,m.x,m.y))
hit=[]
for k in O:
    for f in range(1,331):
        if zm[k][f][0]<.022 and zm[k][f-1][0]>=.022:
            z,x,y=zm[k][f]; vz=(zm[k][f][0]-zm[k][max(0,f-6)][0])*40; print(k,'hit',round(f/240,3),round(x,2),round(y,2),round(vz,2)); 
            if vz<-.25: hit.append((x,y,f/240,1500 if k=='B' else 700 if k=='lamp' else 320,min(1.9,1.0+.28*abs(vz)),0.02,.30 if k=='B' else .10))
            break
tl=min([h[2] for h in hit] or [.6]); print('first',tl)
for k in O: print(k,[(*[round(q,2) for q in D[k][i][0]],int(math.degrees((Quaternion(D[k][i][1])@Vector((0,0,1))).angle(Vector((0,0,1)))))) for i in(0,60,120,180,240,285,330)])
pickle.dump(dict(D=D,T=T,hit=hit,tl=tl),open(R+'/out/sim_yagis.pkl','wb'))
