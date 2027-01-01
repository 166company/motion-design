import shots as S
from kit import *
reset(); u,n=S.s1(); render_cfg(1080,1920,20,.2); s=bpy.context.scene; c=s.cycles; c.max_bounces=4; c.diffuse_bounces=2; c.adaptive_threshold=.03
u(52); p=bpy.data.objects['phone']; p.rotation_quaternion=Quaternion((0,0,1),.10); cam=s.camera
aim(cam,(.10,-1.55,1.17),(.065,-.05,.50),tuple(p.location),.01); cam.data.dof.aperture_fstop=5.
os.makedirs(R+'/out/cv_648',exist_ok=True); shoot(R+'/out/cv_648/0000.png'); print('done')
