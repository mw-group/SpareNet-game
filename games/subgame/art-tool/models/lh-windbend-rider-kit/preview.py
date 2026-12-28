import bpy,numpy as np,math,os
from mathutils import Vector,Matrix
from glb import GLB
scene=bpy.context.scene
def analyze(rig,f):
    print('actions',[(a.name,a.frame_range[:],list(a.slots.keys()) if hasattr(a.slots,'keys') else len(a.slots)) for a in bpy.data.actions])
    print(rig.animation_data.action,[(t.name,t.mute,[s.name for s in t.strips]) for t in rig.animation_data.nla_tracks])
    g=GLB(f)
    for a in g.j['animations']:
        times=g.arr(max(a['samplers'],key=lambda s:len(g.arr(s['input'])))['input']).ravel()
        print(a['name'],np.round(times*24,2))
def emission():
    for o in list(scene.objects):o.hide_render=True
    im=next(n.image for n in bpy.data.materials['solid'].node_tree.nodes if n.type=='TEX_IMAGE')
    for m in [bpy.data.materials[k] for k in ('solid','lit_shine')]:
        nt=m.node_tree
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im
        e=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(tex.outputs[0],e.inputs[0])
        nt.links.new(e.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def pose(rig,name,t):
    rig.data.pose_position='REST' if not name else 'POSE'
    rig.animation_data.action=None
    for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
    if name:
        rig.animation_data.action=bpy.data.actions[name]
        v=t*scene.render.fps/24
        scene.frame_set(math.floor(v),subframe=v%1)
    bpy.context.view_layer.update()
def tile(rig,name,t,az,el,cx,cy,maxw,maxh,limit=1000):
    pose(rig,name,t)
    dep=bpy.context.evaluated_depsgraph_get()
    osrc=[bpy.data.objects[k] for k in ('frame','frame-light')]
    rot=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(-math.radians(az),4,'Z')
    pieces=[];pts=[]
    for o in osrc:
        data=bpy.data.meshes.new_from_object(o.evaluated_get(dep))
        ob=bpy.data.objects.new('pose',data)
        scene.collection.objects.link(ob)
        mat=rot@o.matrix_world
        pieces.append((ob,mat))
        pts.extend(mat@v.co for v in data.vertices)
    P=np.array(pts)[:,[0,2]]
    mn=P.min(axis=0);mx=P.max(axis=0)
    sc=min(limit,maxw/(mx[0]-mn[0]),maxh/(mx[1]-mn[1]))
    x,z=(mn+mx)/2
    for ob,mat in pieces:
        ob.matrix_world=Matrix.Translation(((cx-W/2)/300,0,(H/2-cy)/300))@Matrix.Scale(sc/300,4)@Matrix.Translation((-x,0,-z))@mat
    return sc
def finish(dest,samples=6,super=1):
    bpy.ops.object.camera_add(location=(0,-22,0),rotation=(math.pi/2,0,0))
    c=scene.camera=bpy.context.object
    c.data.type='ORTHO';c.data.ortho_scale=max(W,H)/300
    scene.render.engine='CYCLES';scene.cycles.samples=samples;scene.cycles.max_bounces=0
    scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=False;scene.render.filter_size=1.15
    scene.world=bpy.data.worlds.new('paper')
    if not scene.world.node_tree:scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.89,.915,.97,1)
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=W*super;scene.render.resolution_y=H*super
    scene.render.filepath=os.path.abspath(dest)
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    bpy.ops.render.render(write_still=True)
def actions(rig):
    global W,H
    W=1800;H=1440
    emission()
    for j,(name,times,az,el) in enumerate([
        ('wait',[2,19,37,67],-36,9),
        ('air',[3,4,6,7],80,4),
        ('lean',[1,11,21,31],145,12),
        ('stunt',[1,9,15,23],78,14),
        ('fall',[7,13,23,41],102,26),
        ('cheer',[3,9,17,23],26,5)]):
        for i,t in enumerate(times):
            tile(rig,name,t,az if name!='air' else [80,-35,125,180][i],el,225+i*450,120+j*240,425,224)
    finish('tmp/actions.png',4)
inks={}
def swatch(h):
    if h in inks:return inks[h]
    mat=bpy.data.materials.new(name='paper '+h)
    if not mat.node_tree:mat.use_nodes=True
    nt=mat.node_tree
    e=nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
    nt.links.new(e.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    inks[h]=mat
    return mat
def rule(x,y,w,h,tint,angle=0,depth=7):
    m=bpy.data.meshes.new('graphic')
    m.from_pydata([((xx-W*.5)/300,depth,(H*.5-yy)/300) for xx,yy in [(x+angle,y),(x+w+angle,y),(x+w,y+h),(x,y+h)]],[],[(0,1,2,3)])
    m.materials.append(swatch(tint));m.update()
    ob=bpy.data.objects.new('graphic',m);scene.collection.objects.link(ob)
def label(text,x,y,size,color,tracking=1.2,slant=0,align='CENTER'):
    d=bpy.data.curves.new('label','FONT')
    d.align_x=align;d.align_y='CENTER'
    d.body=text;d.size=size/300;d.space_character=tracking;d.shear=slant;d.resolution_u=12
    ob=bpy.data.objects.new('label',d);scene.collection.objects.link(ob)
    ob.rotation_euler[0]=math.pi/2
    ob.location=((x-W/2)/300,6,(H/2-y)/300)
    d.materials.append(swatch(color))
def sheet(rig):
    global W,H
    W=1600;H=1216
    emission()
    rule(-2,-2,W+4,H+4,'F4F6F9',depth=10)
    # subtle cool gradient on the turnaround row
    for i in range(48):
        rgb=np.round(np.array([255,255,255])*(1-i/47)+np.array([230,236,244])*i/47).astype(int)
        rule(-1,i*11.5,W+2,11.65,'%02x%02x%02x'%tuple(rgb),depth=9-i*.004)
    navy='182442';umber='B94D11';grey='445A76';line='BDCDDE'
    for i,color in enumerate(['FFAB15','FF730A',navy]):rule(38+i*18,26,13,32,color,10)
    label('WINDBEND',108,43,47,navy,1.17,.19,'LEFT')
    label('RIDER KIT',433,43,47,'DF5909',1.17,.19,'LEFT')
    label('CHARACTER    /    MOTO',1557,47,19,grey,1.29,0,'RIGHT')
    rule(40,78,1520,1.6,line)
    for x,y,w,h in [(0,545,1600,1.7),(40,881,1520,1.2),(531,574,1,606),(1068,574,1,606)]:rule(x,y,w,h,line)
    for title,az,el,x,mw in [
        ('FRONT',0,0,153,255),('PROFILE',90,0,563,559),('REAR',180,0,991,255),('THREE QUARTERS',-39,12,1351,468)]:
        tile(rig,None,0,az,el,x,290,mw,373)
        label(title,x,511,18,grey,1.24)
    for i,(clip,t,az,el) in enumerate([
        ('wait',35,53,5),('lean',7,230,18),('air',3,-68,7),
        ('stunt',13,69,9),('fall',26,154,36),('cheer',17,-20,6)]):
        x=[269,800,1331][i%3]
        y=(703 if i<3 else 1025)
        tile(rig,clip,t,az,el,x,y,465,266,173)
        label(clip.upper(),x,y+151,19,umber,1.24)
    finish('out/sheet.png',40)
def chase(rig):
    # Perspective check at actual metre distances, with no wheels or fill light.
    emission()
    for k in ('frame','frame-light'):bpy.data.objects[k].hide_render=False
    bpy.ops.object.camera_add()
    c=scene.camera=bpy.context.object
    c.data.lens=31
    scene.render.engine='CYCLES'
    scene.cycles.samples=10
    scene.cycles.max_bounces=0
    scene.cycles.use_denoising=False
    scene.world=bpy.data.worlds.new('paper')
    if not scene.world.node_tree:scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.76,.83,1)
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=720
    scene.render.resolution_y=540
    for d,name,t in [(3,None,0),(4,'lean',6),(5,'lean',29)]:
        pose(rig,name,t)
        target=Vector((0,0,1.02))
        c.location=target+Vector((0,math.cos(.35),math.sin(.35)))*d
        c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.abspath('tmp/race%dm.png'%d)
        bpy.ops.render.render(write_still=True)
def angles(rig):
    global W,H
    W=1480;H=960
    emission()
    for j,(name,t) in enumerate([('fall',20),('fall',23),('fall',26),('lean',7)]):
        for i,az in enumerate([20,82,154,230]):
            tile(rig,name,t,az,[65,75,36,18][j],185+370*i,120+240*j,348,220)
    finish('tmp/angles.png',4)
