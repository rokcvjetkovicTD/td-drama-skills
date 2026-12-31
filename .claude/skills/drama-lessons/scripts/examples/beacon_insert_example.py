"""A red warning beacon in the dark, one turn of its reflector in N stills (Cycles): blender -b -P beacon.py -- <out dir> <N> <samples> [only i]"""
import bpy, math, sys
a=sys.argv[sys.argv.index('--')+1:]; out,N,smp=a[0],int(a[1]),int(a[2]); only=int(a[3]) if len(a)>3 else None
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; C=bpy.ops.mesh
def mat(n,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    for q,v in k.items(): b.inputs[q].default_value=v
    return m
def smooth(o): 
    for p in o.data.polygons: p.use_smooth=True
black=mat('b',**{'Base Color':(.012,.012,.013,1),'Roughness':.42}); steel=mat('s',**{'Base Color':(.75,.75,.78,1),'Metallic':1,'Roughness':.16}); wall=mat('w',**{'Base Color':(.30,.28,.27,1),'Roughness':.8})
glass=bpy.data.materials.new('g'); glass.use_nodes=True; _t=glass.node_tree; _t.nodes.clear(); _n=_t.nodes.new; _l=_t.links.new   # tinted clear plastic: light goes straight through (no caustics), a part of it scatters so the dome glows
tr=_n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.16,.10,1); tl=_n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(1,.05,.03,1); m1=_n('ShaderNodeMixShader'); m1.inputs[0].default_value=.20; _l(tr.outputs[0],m1.inputs[1]); _l(tl.outputs[0],m1.inputs[2])
gl=_n('ShaderNodeBsdfGlossy'); gl.inputs[0].default_value=(1,.9,.9,1); gl.inputs[1].default_value=.08; fr=_n('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.22; m2=_n('ShaderNodeMixShader'); _l(fr.outputs[1],m2.inputs[0]); _l(m1.outputs[0],m2.inputs[1]); _l(gl.outputs[0],m2.inputs[2]); _l(m2.outputs[0],_n('ShaderNodeOutputMaterial').inputs[0])
def cyl(r,h,z,m,v=96,bev=0):
    C.primitive_cylinder_add(radius=r,depth=h,location=(0,0,z),vertices=v); o=bpy.context.object; o.data.materials.append(m)
    if bev: x=o.modifiers.new('v','BEVEL'); x.width=bev; x.segments=5
    smooth(o); return o
cyl(1.22,.34,.17,black,bev=.07); cyl(1.08,.22,.42,black,bev=.05); cyl(1.05,.05,.545,steel,bev=.02)
# ribbed dome: a profile turned round, the ribs in the radius
import bmesh
prof=[(.98,.56)]+[(.98,.56+1.25*i/10) for i in range(1,11)]+[(.98*math.cos(t),1.81+.55*math.sin(t)) for t in [math.pi/2*i/14 for i in range(1,15)]]; V=240
def shell(k,flip,name,rib):
    vs=[];fs=[]
    for r,z in prof:
        for j in range(V): q=2*math.pi*j/V; R=max(r*k,.002)*(1+rib*math.cos(30*q)*(1 if r>.3 else r/.3)); vs.append((R*math.cos(q),R*math.sin(q),.56+(z-.56)*k if flip else z))
    for i in range(len(prof)-1):
        for j in range(V): f=[i*V+j,i*V+(j+1)%V,(i+1)*V+(j+1)%V,(i+1)*V+j]; fs.append(f[::-1] if flip else f)
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); o=bpy.data.objects.new(name,me); s.collection.objects.link(o); me.materials.append(glass); smooth(o); return o
shell(1,False,'outer',.012); shell(.94,True,'inner',0)
em=bpy.data.materials.new('e'); em.use_nodes=True; nt=em.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.32,.16,1); e.inputs[1].default_value=55; nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
C.primitive_uv_sphere_add(radius=.13,location=(0,0,1.3)); bpy.context.object.data.materials.append(em); smooth(bpy.context.object); cyl(.07,.62,.88,steel)
piv=bpy.data.objects.new('piv',None); s.collection.objects.link(piv)
vs=[];fs=[];n=28;h=14                                       # a parabolic mirror behind the bulb, open to +x
for i in range(h+1):
    z=.86+.9*i/h
    for j in range(n+1): q=math.radians(-100+200*j/n); vs.append((-.42*math.cos(q)-.02,.46*math.sin(q),z))
for i in range(h):
    for j in range(n): fs.append((i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j))
me=bpy.data.meshes.new('mir'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('mir',me); s.collection.objects.link(o); me.materials.append(steel); smooth(o); o.parent=piv
L=bpy.data.lights.new('sp','SPOT'); L.energy=5200; L.color=(1,.03,.02); L.spot_size=math.radians(74); L.spot_blend=.8; L.shadow_soft_size=.2; l=bpy.data.objects.new('sp',L); s.collection.objects.link(l); l.parent=piv; l.location=(1.15,0,1.35); l.rotation_euler=(0,-math.pi/2,0)
B=bpy.data.lights.new('bulb','POINT'); B.energy=230; B.color=(1,.10,.05); B.shadow_soft_size=.14; q=bpy.data.objects.new('bulb',B); s.collection.objects.link(q); q.parent=piv; q.location=(.2,0,1.32)
C.primitive_plane_add(size=40,location=(0,0,0)); bpy.context.object.data.materials.append(black); C.primitive_plane_add(size=40,location=(0,3.2,0),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(wall)
def area(loc,rot,e,c,sz): A=bpy.data.lights.new('a','AREA'); A.energy=e; A.color=c; A.size=sz; q=bpy.data.objects.new('a',A); s.collection.objects.link(q); q.location=loc; q.rotation_euler=rot
area((-4,-2.5,5),(math.radians(40),0,math.radians(-55)),150,(.75,.85,1),2.2)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.004,.005,.007,1)
cam=bpy.data.cameras.new('c'); cam.lens=62; c=bpy.data.objects.new('c',cam); s.collection.objects.link(c); c.location=(0,-9.2,2.15); c.rotation_euler=(math.radians(85.2),0,0); s.camera=c; cam.dof.use_dof=True; cam.dof.focus_distance=8.3; cam.dof.aperture_fstop=.35
s.render.engine='CYCLES'; s.cycles.samples=smp; s.cycles.use_denoising=False; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=12; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.cycles.sample_clamp_indirect=6; s.render.resolution_x=540; s.render.resolution_y=960; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Punchy'; s.view_settings.exposure=-1.5; s.cycles.sample_clamp_direct=8; s.cycles.sample_clamp_indirect=2
for i in range(N):
    if only is not None and i!=only: continue
    piv.rotation_euler[2]=-math.pi/2+2*math.pi*i/N; s.render.filepath=f'{out}/b_{i:03d}.png'; bpy.ops.render.render(write_still=True)
