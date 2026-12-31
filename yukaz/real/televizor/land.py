# TV-də görünən mənzərə: öz modellənmiş dağ gölü (Cycles), stok şəkil deyil → tex/land.png
from lib import *
s=reset(); W=1920; HH=1080
def h(x,y):
    p=Vector((x*.16,y*.16,3.7)); r=mn.ridged_multi_fractal(p,.95,2.05,9,1.,2.)*1.15; e=max(0,min(1,(y-9)/16)); v=max(0,min(1,(abs(x+1.5)-1.5)/9))
    return -0.6+e*(.9+r*(1.2+2.4*v))*1.25+.25*mn.fractal(Vector((x*.9,y*.9,0)),1.,2.,5)*e
nx,ny=620,420; v=[];f=[]
for j in range(ny):
    y=7+38*(j/(ny-1))**1.35
    for i in range(nx): x=(i/(nx-1)-.5)*(20+y*1.5); v.append((x,y,h(x,y)))
for j in range(ny-1):
    for i in range(nx-1): a=j*nx+i; f.append((a,a+1,a+nx+1,a+nx))
k=N('mt'); g=k.n('ShaderNodeNewGeometry'); sp=k.n('ShaderNodeSeparateXYZ'); k.l(g.outputs['Position'],sp.inputs[0]); nn=k.n('ShaderNodeSeparateXYZ'); k.l(g.outputs['Normal'],nn.inputs[0]); c=k.coord('Object'); n=k.noise(c,1.3,8,.65); n2=k.noise(c,9,8,.7)
rock=k.mix(n2,lin('#3b3a3f'),lin('#8a7f78')); grass=k.mix(n2,lin('#1f3018'),lin('#54652c')); t=k.math('ADD',sp.outputs[2],k.math('MULTIPLY',n,1.4)); col=k.mix(k.ramp(k.math('MULTIPLY',t,.25),[(.36,(0,0,0)),(.50,(1,1,1))]),grass,rock)
snow=k.math('MULTIPLY',k.ramp(k.math('MULTIPLY',t,.14),[(.42,(0,0,0)),(.50,(1,1,1))]),k.ramp(nn.outputs[2],[(.50,(0,0,0)),(.64,(1,1,1))])); col=k.mix(snow,col,(.88,.90,.95)); k.set(Base_Color=col,Roughness=.9); k.bump(n2,.7,.08); obj('mt',v,f,k.m,True)
w=N('water'); c=w.coord('Object',(1,2.6,1)); w.set(Base_Color=(.01,.035,.045,1),Roughness=.03,Specular_IOR_Level=.8); w.bump(w.noise(c,2.2,5,.55),.10,.05); obj('wt',[(-60,-5,0),(60,-5,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],w.m)
# conifers on the near shore (instanced)
bm=bmesh.new(); rg=random.Random(2)
for q in range(9):
    z=.12+q*.10; r=.26*(1-q/9.6); cc=bmesh.ops.create_cone(bm,cap_ends=False,segments=11,radius1=r,radius2=r*.25,depth=.2)
    for a in cc['verts']: a.co.z+=z; a.co.x*=1+rg.uniform(-.22,.22); a.co.y*=1+rg.uniform(-.22,.22)
me=bpy.data.meshes.new('tr'); bm.to_mesh(me); bm.free(); me.materials.append(m_simple('#1c2b17',.95))
for i in range(900):
    x=rg.uniform(-11,11); y=rg.uniform(8.5,15); z=h(x,y)
    if z<.03 or z>2.2 or (abs(x)<2.2 and rg.random()<.8): continue
    o=link(bpy.data.objects.new('t',me)); q=rg.uniform(.35,.85); o.scale=(q,q,q*rg.uniform(1,1.5)); o.location=(x,y,z-.03); o.rotation_euler[2]=rg.random()*6
# sky: procedural dusk gradient + soft clouds
wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; t=wd.node_tree; bg=[a for a in t.nodes if a.type=='BACKGROUND'][0]; L=t.links.new
tc=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sx.inputs[0]); rp=t.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(1.,.50,.22,1); e[1].position=.55; e[1].color=(.07,.17,.42,1)
for p,cl in((.09,(1.,.62,.38,1)),(.2,(.62,.55,.62,1)),(.33,(.22,.36,.62,1))): a=e.new(p); a.color=cl
L(sx.outputs[2],rp.inputs[0]); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,7); L(tc.outputs['Generated'],mp.inputs[0]); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.1; nz.inputs['Detail'].default_value=8; nz.inputs['Roughness'].default_value=.62; L(mp.outputs[0],nz.inputs['Vector'])
r2=t.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.50; r2.color_ramp.elements[1].position=.72; L(nz.outputs[0],r2.inputs[0]); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; I=[q for q in mx.inputs if q.enabled]; L(r2.outputs[0],I[0]); L(rp.outputs[0],I[1]); I[2].default_value=(1.25,.66,.46,1); L([q for q in mx.outputs if q.enabled][0],bg.inputs[0]); bg.inputs[1].default_value=.8
sun(math.radians(11),math.radians(-148),5.5,(1,.62,.34),.8)
c=camera((0,-3.2,1.15),(0,14,2.6),30,16); c.data.dof.use_dof=False; c.data.sensor_fit='HORIZONTAL'
render_cfg(W,HH,int(os.environ.get('SPP','48')),.35); shoot(R+'/tex/land.png')
