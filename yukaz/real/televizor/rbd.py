# Bullet: qapı televizoru itələyir, o üzü üstə pultun üstünə düşür. 240 Hz
from tv import *; import pickle,sys
E=lambda k,d:float(os.environ.get(k,d))
RX,RY=.155,-.455
def alpha(t): # door angle in degrees
    ks=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
    return E('A1',12)*ks((t-.35)/.62)-1.6*ks((t-1.05)/.5)
if __name__=='__main__':
    s=reset(); n=640; s.render.fps=240; s.frame_start=0; s.frame_end=n; bpy.ops.rigidbody.world_add(); w=s.rigidbody_world; w.substeps_per_frame=12; w.solver_iterations=60; w.point_cache.frame_end=n; col=bpy.data.collections.new('rb'); w.collection=col
    def rb(o,kind,shape,mass=1,fr=.5,re=.1,kin=False):
        bpy.context.view_layer.objects.active=o; col.objects.link(o); r=o.rigid_body; r.type=kind; r.kinematic=kin; r.collision_shape=shape; r.mass=mass; r.friction=fr; r.restitution=re; r.use_margin=True; r.collision_margin=.0008; r.linear_damping=.02; r.angular_damping=.05
    rb(box('g',6,6,.4,None,(0,0,-.2),0),'PASSIVE','BOX',fr=E('FR',.75),re=.25); rb(box('w',3,.2,3,None,(DX+DW+.09+1.5,.1,1.5),0),'PASSIVE','BOX',fr=.3)
    dl=box('dl',DW,.04,2,None,(DW/2,.02,1.01),0); me=dl.data; me.transform(Matrix.Translation((DW/2,.02,1.01))); dl.location=(DX,0,0); rb(dl,'ACTIVE','CONVEX_HULL',fr=.3,kin=True)
    for f in range(0,n+1,2): dl.rotation_euler=(0,0,-math.radians(alpha(f/240))); dl.keyframe_insert('rotation_euler',frame=f)
    rm=box('rm',.044,.165,.0175,None,(RX,RY,.00875),0,(0,0,.5)); rb(rm,'ACTIVE','BOX',.12,.6,.1)
    C=Vector((0,.022,.24)); V=[]
    for x in(-TW/2,TW/2):
        for y,z in((-.007,0),(-.007,TH_),(.006,TH_),(.006,.0),(.02,.54),(.052,.34),(.052,.07),(.02,.036)): V.append(tuple(Vector((x*(1 if y<.01 else .92),y,z))-C))
    import scipy.spatial as sp; h=sp.ConvexHull(np.array(V)); o=obj('m',V,[tuple(int(q) for q in t) for t in h.simplices]); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    ln=math.radians(E('LN',11)); TX_=.04; y=-max((b+C.y)*math.cos(ln)+(c+C.z)*math.sin(ln) for a,b,c in V)-.005
    M=Matrix.Translation((TX_,y,.002))@Matrix.Rotation(-ln,4,'X')@Matrix.Translation(C); o.matrix_world=M; rb(o,'ACTIVE','CONVEX_HULL',9.5,E('FR',.75),.18)
    D=[];Q=[];T=[]
    for f in range(n+1):
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); B=o.evaluated_get(dg).matrix_world@Matrix.Translation(-C); D.append((tuple(B.translation),tuple(B.to_quaternion()))); q=rm.evaluated_get(dg).matrix_world; Q.append((tuple(q.translation),tuple(q.to_quaternion()))); T.append(f/240)
    com=np.array([tuple(Vector(a)+Quaternion(b)@C) for a,b in D]); v=np.gradient(com,1/240,axis=0); a=np.linalg.norm(np.gradient(v,1/240,axis=0)-[0,0,-9.81],axis=1); hits=[];i=60
    while i<n:
        if a[i]>40 and a[i]==a[max(0,i-10):i+11].max(): hits.append((T[i],float(a[i]))); i+=10
        i+=1
    print('hits',[(round(x,3),int(y)) for x,y in hits])
    for i in range(0,n+1,24):
        q=Quaternion(D[i][1]); u=q@Vector((0,0,1)); r=q@Vector((1,0,0)); print('%.2f'%T[i],np.round(D[i][0],3),'up',[round(x,2) for x in u],'rt',[round(x,2) for x in r],'remote',np.round(Q[i][0],3))
    pickle.dump(dict(D=D,Q=Q,T=T,hits=hits),open('out/sim.pkl','wb'))
