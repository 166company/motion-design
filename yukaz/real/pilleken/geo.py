# zərbələrin ekrandakı yeri (toz üçün) və kadr vaxtları (səs üçün) → out/geo.json
from shots import *; import json
from bpy_extras.object_utils import world_to_camera_view as W
G={}
for nm,fn,tm,n in(('s1',s1,tm1,54),('s2',s2,tm2,60)):
    reset(); u,_=fn(); s=bpy.context.scene; s.render.resolution_x=1080; s.render.resolution_y=1920; H=[(h[0],h[2],h[1]) for h in SIM['hits']]
    out=[]
    for t,p,a in H:
        f0=next((f for f in range(n) if tm(f)>=t),None)
        if f0 is None or tm(0)>t: continue
        P=[]
        for f in range(n): u(f); bpy.context.view_layer.update(); c=W(s,s.camera,Vector((p[0],p[1],float(prof(p[1])) if p[2]<.05 else p[2]))); P.append([c.x*1080,(1-c.y)*1920,c.z])
        out.append(dict(f=f0,t=t,a=a,P=P))
    G[nm]=out; print(nm,[(o['f'],round(o['t'],2),int(o['a']),[int(q) for q in o['P'][o['f']][:2]]) for o in out])
json.dump(G,open('out/geo.json','w'))
