# Bullet: paltaryuyan pilləkəndən aşır. 240 Hz matrislər
from wash import *; import pickle,sys
s=reset(); n=1100; s.render.fps=240; s.frame_start=0; s.frame_end=n; bpy.ops.rigidbody.world_add(); w=s.rigidbody_world; w.substeps_per_frame=10; w.solver_iterations=50; w.point_cache.frame_end=n
col=bpy.data.collections.new('rb'); w.collection=col
def rb(o,kind,shape,mass=1,fr=.5,re=.1):
    bpy.context.view_layer.objects.active=o; col.objects.link(o); r=o.rigid_body; r.type=kind; r.collision_shape=shape; r.mass=mass; r.friction=fr; r.restitution=re; r.use_margin=True; r.collision_margin=.001; r.linear_damping=.02; r.angular_damping=.04
E=lambda k,d:float(os.environ.get(k,d))
FR=E('FR',1.0)
for i in range(NS):
    y=Y0+i*TR; z=(i+1)*RI; d=TR if i<NS-1 else 2.2; rb(box('t',2*HW+3,d+.02,z+.5,None,(1.2,y+d/2-.01,z/2-.25),0),'PASSIVE','BOX',fr=FR)
rb(box('g',6,4,.2,None,(1,Y0-2,-.1),0),'PASSIVE','BOX',fr=.55); rb(box('l',.2,8,6,None,(-HW-.1,-1,2),0),'PASSIVE','BOX',fr=.3); rb(box('r',.06,2.5,3,None,(HW+.04,-1.2,1.5),0),'PASSIVE','BOX',fr=.3); rb(box('w',6,.2,6,None,(1,-4.7,2),0),'PASSIVE','BOX',fr=.4)
# hull = chamfered box, centre of mass a little below the middle
cx=.03; V=[(sx*(MW/2-a),sy*(MD/2-b)+(-.0),sz*(MH/2-c)) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1) for a,b,c in((0,.012,.012),(.012,0,.012),(.012,.012,0))]
CM=Vector((0,.02,-.05)); V=[tuple(Vector(v)-CM) for v in V]
import scipy.spatial as sp; h=sp.ConvexHull(np.array(V)); o=obj('m',V,[tuple(int(q) for q in t) for t in h.simplices]); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
C2=CM+Vector((0,0,MH/2))
M=Matrix.Translation((E('X',.02),E('Y',-.06),ZT+.018))@Matrix.Rotation(math.radians(E('YAW',40)),4,'Z')@Matrix.Rotation(math.radians(E('TILT',4)),4,'X')@Matrix.Translation(C2); o.matrix_world=M; rb(o,'ACTIVE','CONVEX_HULL',62,FR,.12)
G=E('G',.8)
for f,g in((0,G),(150,G),(200,0)): s.gravity=(0,-g,-9.81); s.keyframe_insert('gravity',frame=f)
D=[];T=[]; vs=[Vector(v) for v in V]; prev=None; 
for f in range(n+1):
    s.frame_set(f); M=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy(); B=M@Matrix.Translation(-C2); D.append((tuple(B.translation),tuple(B.to_quaternion()))); T.append(f/240)
P=np.array([d[0] for d in D]); com=np.array([tuple(Matrix.Translation(Vector(a))@Quaternion(b).to_matrix().to_4x4()@C2) for a,b in D]); v=np.gradient(com,1/240,axis=0); a=np.linalg.norm(np.gradient(v,1/240,axis=0)-[0,0,-9.81],axis=1)
hits=[]; i=30
while i<n:
    if a[i]>70 and a[i]==a[max(0,i-14):i+15].max():
        B=Matrix.Translation(Vector(D[i][0]))@Quaternion(D[i][1]).to_matrix().to_4x4(); c=min([(((B@Matrix.Translation(C2))@q).z-float(prof((B@Matrix.Translation(C2)@q).y)),tuple(B@Matrix.Translation(C2)@q),tuple(q+C2)) for q in vs]); hits.append((T[i],float(a[i]),c[1],c[2])); i+=14
    i+=1
for h_ in hits: print('hit t%.2f a%d'%(h_[0],h_[1]),[round(x,2) for x in h_[2]],[round(x,2) for x in h_[3]])
if os.environ.get("BR"): i=n; q=Quaternion(D[i][1]); print("END",com[i].round(2),"up",[round(x,1) for x in q@Vector((0,0,1))],"front",[round(x,1) for x in q@Vector((0,-1,0))],"hits",[(round(h[0],2),int(h[1])) for h in hits]); sys.exit()
for t in np.arange(0,n/240,.1): i=int(t*240); q=Quaternion(D[i][1]); u=q@Vector((0,0,1)); fr=q@Vector((0,-1,0)); print('%.2f'%t,com[i].round(2),'up',[round(x,1) for x in u],'front',[round(x,1) for x in fr])
pickle.dump(dict(D=D,T=T,hits=hits),open('out/sim.pkl','wb'))
