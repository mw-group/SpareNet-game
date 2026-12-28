import bpy,numpy as np, json, struct, math
from pathlib import Path
from mathutils import Vector, Matrix
names=sorted(i.stem for i in Path('refs').glob('*.glb'))
def glb(path):
    b=Path(path).read_bytes();n=struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:20+n]);data=memoryview(b)[28+n:]
    def access(k):
        a=j['accessors'][k]; v=j['bufferViews'][a['bufferView']]
        shape={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        dtype=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']])
        return np.ndarray((a['count'],shape),dtype,buffer=data,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dtype.itemsize*shape),dtype.itemsize))
    return j,access,data
def scene(w,h,samples=3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new('Fog')
    s.world.use_nodes=True; s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.694,.750,.745,1); s.world.color=(.694,.750,.745)
    cam=bpy.data.cameras.new('Board');cam.type='ORTHO';cam.ortho_scale=max(w,h);cam.clip_end=10000
    s.camera=bpy.data.objects.new('Board',cam);s.camera.location=(w/2,h/2,4500)
    s.collection.objects.link(s.camera)
    return s
def make_emission(image=None):
    mat=bpy.data.materials.new('Flat');mat.use_nodes=True
    n=mat.node_tree.nodes;link=mat.node_tree.links.new;n.clear()
    out=n.new('ShaderNodeOutputMaterial');emit=n.new('ShaderNodeEmission')
    link(emit.outputs[0],out.inputs[0])
    if image:
        src=n.new('ShaderNodeTexImage');src.image=image
    else:
        src=n.new('ShaderNodeVertexColor');src.layer_name='Tint'
    link(src.outputs[0],emit.inputs[0])
    return mat
def place(mesh,x,y,w,h,angle,elev,roll=0,scale=None):
    o=bpy.data.objects.new('part',mesh);bpy.context.scene.collection.objects.link(o)
    R=Matrix.Rotation(math.radians(roll),3,'Z')@Matrix.Rotation(math.radians(elev-90),3,'X')@Matrix.Rotation(math.radians(-angle),3,'Z')
    coords=np.array([R@v.co for v in mesh.vertices])
    size=np.ptp(coords,axis=0)
    mid=(coords.max(axis=0)+coords.min(axis=0))/2
    if not scale:scale=min(w/size[0],h/size[1])
    o.rotation_euler=R.to_euler();o.scale=(scale,)*3;o.location=Vector((x,y,0))-Vector(mid)*scale
    return scale
def render(file):
    s=bpy.context.scene
    s.render.filepath=str(Path(file).resolve());s.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
def references():
    scene(1440,1750);mat=make_emission()
    for i,name in enumerate(names):
        j,a,d=glb('refs/'+name+'.glb')
        m=bpy.data.meshes.new(name)
        v=a(0)[:,[0,2,1]]*[1,-1,1]
        m.from_pydata(v.tolist(),[],a(2).reshape(-1,3).tolist());m.materials.append(mat)
        col=m.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='CORNER')
        colors=a(1)[a(2).ravel()]/65535.
        for c,row in zip(col.data,colors): c.color=(*row,1)
        m.update()
        row=i//2
        for k,angle in enumerate([(38,25),(-133,12)]):
            if 'prop' in name: angle=[(0,0),(138,5)][k]
            if 'wheel' in name: angle=[(66,8),(-110,15)][k]
            place(m,360*(k+2*(i%2)) +180,1625-row*250,335,220,*angle)
    render('tmp/refs.png')
def preview(fast=True):
    import airframes,paint
    scene(1600,2100,5)
    tex=paint.enamel(2 if fast else 3)
    mat=make_emission(tex)
    for i,b in enumerate(airframes.generate()):
        m=b.finish(mat)
        for k,angle in enumerate([(42,22),(-133,15)]):
            if 'prop' in b.name:angle=[(12,3,33),(-146,12,-24)][k]
            if 'wheel' in b.name:angle=[(61,8),(-113,15)][k]
            if 'wing' in b.name:angle=[(28,48),(-152,-41)][k]
            place(m,400*(k+2*(i%2))+200,1950-(i//2)*300,376,269,*angle)
    render('tmp/preview.png')

def turn(family=0):
    import airframes
    scene(1800,1990,10)
    mat=make_emission(bpy.data.images.load(str(Path('tmp/enamel.jpg').resolve())))
    items=airframes.generate()
    for row,i in enumerate([family*3,family*3+1,family*3+2,9,family+10]):
        b=items[i];m=b.finish(mat)
        dirs=[(0,0),(90,0),(180,0),(-90,0)]
        if row==2:dirs=[(0,0),(0,84),(109,-9),(-175,-26)]
        if row==0:dirs[3]=(-34,29)
        if row==1:dirs[3]=(-119,-18)
        if row==4:dirs[3]=(-64,3)
        for k,angles in enumerate(dirs):
            place(m,225+k*450,1775-385*row,422,360,*angles)
        place(m,80+100*row,37,78,62,34,26)
    render('tmp/turn'+str(family)+'.png')
