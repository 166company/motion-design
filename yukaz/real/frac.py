# Voronoi fracture with curved cracks (cut in a noise-warped space, then unwarped) + impulse rigid bodies on the floor
from lib import *
def warp(p,a=.012):
    q=Vector(p)*22; return Vector(p)+Vector((mn.noise(q),mn.noise(q+Vector((31,0,0))),mn.noise(q+Vector((0,57,0)))))*a
def unwarp(y):
    x=Vector(y)
    for _ in range(12): x=x+(Vector(y)-warp(x))
    return x
def fracture(v,contact,n=46,seed=5):
    rng=np.random.default_rng(seed); co=np.array([tuple(x.co) for x in v.data.vertices])
    w=np.exp(-np.linalg.norm(co-np.array(contact),axis=1)/.07)+.12; S=co[rng.choice(len(co),n,replace=False,p=w/w.sum())]+rng.normal(0,.004,(n,3))
    S=np.array([warp(p) for p in S])
    for x in v.data.vertices: x.co=warp(x.co)
    out=[]
    for i in range(len(S)):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
        for j in np.argsort(np.linalg.norm(S-S[i],axis=1))[1:]:
            d=S[j]-S[i]
            r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(S[i]+S[j])/2,plane_no=d/np.linalg.norm(d),clear_outer=True)
            ed=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
            if ed: bmesh.ops.edgenet_fill(bm,edges=ed)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bmesh.ops.triangulate(bm,faces=bm.faces[:])
        me=bpy.data.meshes.new('cell'); bm.to_mesh(me); bm.free(); me.materials.append(v.data.materials[1])
        c=link(bpy.data.objects.new('cell',me)); s=link(bpy.data.objects.new('sh%02d'%i,v.data.copy()))
        m=s.modifiers.new('b','BOOLEAN'); m.object=c; m.operation='INTERSECT'; m.solver='MANIFOLD'; m.material_mode='TRANSFER'
        dg=bpy.context.evaluated_depsgraph_get(); nm=bpy.data.meshes.new_from_object(s.evaluated_get(dg)); s.modifiers.clear(); s.data=nm; bpy.data.objects.remove(c)
        if len(nm.vertices)<4: bpy.data.objects.remove(s); continue
        for x in nm.vertices: x.co=unwarp(x.co)
        nm.update(); out.append(s)
    for x in v.data.vertices: x.co=unwarp(x.co)
    v.data.update(); return out
def sharp(o):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me)
    for f in bm.faces: f.smooth=True
    for e in bm.edges:
        if len(e.link_faces)==2: e.smooth=not(e.link_faces[0].material_index!=e.link_faces[1].material_index or e.calc_face_angle(0)>.7)
    bm.to_mesh(me); bm.free()
class Sim:
    """bodies: list of local vertex arrays (centred). Floor z=0."""
    def __init__(s,pts,pos,quat,vel,om,rest=.32,mu=.42):
        s.n=len(pts); s.P=[];s.x=np.array(pos,float);s.q=np.array(quat,float);s.v=np.array(vel,float);s.w=np.array(om,float);s.rest=rest;s.mu=mu;s.I=[]
        D=np.random.default_rng(1).normal(size=(26,3))
        for p in pts:
            idx=np.unique((p@D.T).argmax(0)); s.P.append(p[idx]); J=((p**2).sum(1)[:,None,None]*np.eye(3)-p[:,:,None]*p[:,None,:]).mean(0); s.I.append(np.linalg.inv(J+1e-7*np.eye(3)))
        s.t=0; s.h=[(0,s.x.copy(),s.q.copy())]
    def run(s,T,dt=1/1200):
        for k in range(int(T/dt)):
            s.v[:,2]-=9.81*dt; s.v*=1-.25*dt; s.w*=1-.6*dt; s.x+=s.v*dt
            for i in range(s.n):
                w=Vector(s.w[i]); a=w.length; q=Quaternion(s.q[i])
                if a>1e-6: q=Quaternion(w/a,a*dt)@q; q.normalize(); s.q[i]=q
                R3=np.array(q.to_matrix()); r=s.P[i]@R3.T; z=s.x[i,2]+r[:,2]; m=z.min()
                if m<0:
                    s.x[i,2]-=m; Ii=R3@s.I[i]@R3.T
                    for c in np.where(z<m+.0006)[0][:4]:
                        rc=r[c]; u=s.v[i]+np.cross(s.w[i],rc)
                        if u[2]<0:
                            e=s.rest if u[2]<-.25 else 0; nrm=np.array([0,0,1.]); K=1+nrm@np.cross(Ii@np.cross(rc,nrm),rc); j=-(1+e)*u[2]/K
                            ut=u.copy();ut[2]=0;L=np.linalg.norm(ut); J=nrm*j
                            if L>1e-5:
                                td=ut/L; Kt=1+td@np.cross(Ii@np.cross(rc,td),rc); J=J-td*min(s.mu*j,L/Kt)
                            s.v[i]+=J; s.w[i]+=Ii@np.cross(rc,J)
            s.t+=dt
            if k%3==2: s.h.append((s.t,s.x.copy(),s.q.copy()))
        s.T=[a[0] for a in s.h]
    def at(s,t):
        T=s.T; i=max(0,min(len(T)-2,int(np.searchsorted(T,t))-1)); f=min(1,max(0,(t-T[i])/(T[i+1]-T[i]))); a,b=s.h[i],s.h[i+1]
        return a[1]*(1-f)+b[1]*f,[Quaternion(a[2][k]).slerp(Quaternion(b[2][k]),f) for k in range(s.n)]
