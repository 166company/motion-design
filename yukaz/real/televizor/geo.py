from shots import *; import json
from bpy_extras.object_utils import world_to_camera_view as W
reset(); u,n=s1(); s=bpy.context.scene; s.render.resolution_x=1080; s.render.resolution_y=1920; out=[]
for h,(t,a) in enumerate(SIM['hits']):
    f0=next(f for f in range(n) if tm1(f)>=t); p,q=samp('D',t+.02); pts=[p+q@Vector((x,0,TH_)) for x in(-.40,0,.40)]; 
    for pt in pts:
        P=[]
        for f in range(n): u(f); bpy.context.view_layer.update(); c=W(s,s.camera,Vector((pt.x,pt.y,0))); P.append([c.x*1080,(1-c.y)*1920,c.z])
        out.append(dict(f=f0,t=t+pt.x,a=a,P=P))
    print(f0,a)
json.dump({'s1':out},open('out/geo.json','w'))
