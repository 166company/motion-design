from lib import *
s=reset(); fl=obj('f',[(-1.6,-2.1,0),(2.0,-2.1,0),(2.0,2.1,0),(-1.6,2.1,0)],[(0,1,2,3)],m_wood()); t=fl.data.materials[0].node_tree
b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; e=t.nodes.new('ShaderNodeEmission'); t.links.new(e.outputs[0],o.inputs[0])
bumps=[n for n in t.nodes if n.type=='BUMP']; gap=[n for n in bumps if abs(n.inputs['Distance'].default_value-.0012)<1e-6][0].inputs['Height'].links[0].from_socket
pore=[n for n in bumps if n.inputs['Distance'].default_value<.0005][0].inputs['Height'].links[0].from_socket
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=4.2; co=link(bpy.data.objects.new('c',c)); co.location=(.2,0,2); s.camera=co
render_cfg(4800,5600,2); s.cycles.use_denoising=False; s.view_settings.look='None'
s.view_settings.view_transform='Standard'; t.links.new(b.inputs['Base Color'].links[0].from_socket,e.inputs[0]); shoot(R+'/tex/floor_c.png')
s.view_settings.view_transform='Raw'
cb=t.nodes.new('ShaderNodeCombineColor'); t.links.new(b.inputs['Roughness'].links[0].from_socket,cb.inputs[0]); t.links.new(gap,cb.inputs[1]); t.links.new(pore,cb.inputs[2]); t.links.new(cb.outputs[0],e.inputs[0]); shoot(R+'/tex/floor_d.png')
