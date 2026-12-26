"""Run node blender.mjs make.py -- all. Optional passes: atlas, near, far, inspect, plate, scene, sheet, audit.
Use a short name like 'scale' to rebuild a pair, or 'crates-near' for just the phone mesh.
"""
import bpy,sys,os,subprocess,pathlib,json,struct,math
from mathutils import Vector, Matrix, Euler
root=pathlib.Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import form as f,scale,freight,timber
import numpy as np
from math import pi,cos,sin,radians
args=[s for s in sys.argv[sys.argv.index('--')+1:] if s!='--'] if '--' in sys.argv else []
if not args:args=['all']
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
def outside(*s):subprocess.run(['python3',*s],check=True)
if ('atlas' in args or 'all' in args or not os.path.isfile('tmp/set.jpg')):outside('atlas.py')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
img=bpy.data.images.load(str(root/'tmp/set.jpg'))
mat=bpy.data.materials.new('set');mat.use_nodes=True
nodes=mat.node_tree.nodes;links=mat.node_tree.links
nodes.clear()
tex=nodes.new('ShaderNodeTexImage');tex.image=img
emit=nodes.new('ShaderNodeEmission')
out=nodes.new('ShaderNodeOutputMaterial')
links.new(tex.outputs['Color'],emit.inputs[0]);links.new(emit.outputs[0],out.inputs[0])
names=['gallery','hoist','scale','scale-small','crates']
near=[timber.gallery,timber.hoist,scale.great,scale.little,freight.crates]
budgets=[[420,400,640,260,160],[44,60,70,24,30]]
assets={}
def glb(mesh,filename):
    # Write directly from Blender loops to keep all ten byte-identical copies of the compressed sheet.
    binary=bytearray();views=[];acc=[]
    def view(data,usage=None):
        while len(binary)%4:binary.extend(b'\0')
        row=dict(buffer=0,byteOffset=len(binary),byteLength=len(data))
        if usage:row['target']=usage
        views.append(row);binary.extend(data)
        return len(views)-1
    def stream(values,index=False):
        a=np.array(values,dtype='<u2' if index else '<f4')
        q=dict(bufferView=view(a.tobytes(),34963 if index else 34962),count=len(a),componentType=5123 if index else 5126,type='SCALAR' if index else 'VEC'+str(a.shape[1]))
        if not acc:q.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(q);return len(acc)-1
    YUp=lambda p:(p[0],p[2],-p[1])
    corners={};indices=[];uv=mesh.uv_layers.active.data
    for face in mesh.polygons:
        normal=YUp(face.normal)
        for i in face.loop_indices:
            key=(YUp(mesh.vertices[mesh.loops[i].vertex_index].co),normal,(uv[i].uv[0],1-uv[i].uv[1]))
            indices.append(corners.setdefault(key,len(corners)))
    attr={s:stream([v[i] for v in corners]) for i,s in enumerate(['POSITION','NORMAL','TEXCOORD_0'])}
    obj=dict(asset=dict(version='2.0',generator='Blender 5.1 / Weighing Gate'),scene=0,scenes=[{'nodes':[0]}],
        nodes=[dict(mesh=0,name='hard')],meshes=[dict(name='hard',primitives=[dict(attributes=attr,material=0,indices=stream(indices,True))])],
        materials=[dict(name='set',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})],
        extensionsUsed=['KHR_materials_unlit'],textures=[dict(source=0)],images=[dict(name='set',mimeType='image/jpeg',bufferView=view(open('tmp/set.jpg','rb').read()))],
        bufferViews=views,accessors=acc,buffers=[dict(byteLength=len(binary))])
    js=json.dumps(obj,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4);binary+=b'\0'*(-len(binary)%4)
    with open(filename,'wb') as file:
        file.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(binary)+28,len(js),b'JSON'))
        file.write(js);file.write(struct.pack('<I4s',len(binary),b'BIN\0'));file.write(binary)
def build(i,lod=False,write=False):
    if (i,lod) in assets:return assets[i,lod]
    if lod:import distant
    name='sw-'+names[i]+('-far' if lod else '')
    f.begin(name,lod)
    (distant.builders if lod else near)[i]()
    if lod:distant.fit(distant.builders[i]);distant.closed()
    result=f.counts()
    limit=budgets[int(lod)][i]
    print(name,result,'limit',limit,flush=True)
    assert result['triangles']<=limit and result['nonmanifold']==0
    if lod:assert result['open']==0 and result['shells']==1
    mesh=bpy.data.meshes.new('hard');mesh.from_pydata(f.vertices,[],f.tris);mesh.update()
    assert not mesh.validate(verbose=True)
    layer=mesh.uv_layers.new(name='UVMap')
    uvs=np.array(f.uvs,dtype='f').reshape(-1,2);uvs[:,1]=1-uvs[:,1]
    layer.data.foreach_set('uv',uvs.ravel())
    mesh.materials.append(mat);mesh.update()
    if write:
        glb(mesh,'out/'+name+'.glb')
        json.dump(dict(result,limit=limit),open('tmp/'+name+'.json','w'))
    assets[i,lod]=mesh
    return mesh
def place(m,M):
    o=bpy.data.objects.new('hard',m)
    scene.collection.objects.link(o);o.matrix_world=M
    return o
def clear():
    for o in list(scene.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
camera=bpy.data.cameras.new('view')
cam=bpy.data.objects.new('view',camera);scene.collection.objects.link(cam)
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.device='CPU';scene.cycles.samples=3;scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
scene.view_settings.view_transform='Standard';scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
def render(file,w,h):
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=str(root/('tmp/'+file+'.png'))
    bpy.ops.render.render(write_still=True)
R=lambda a,ax:Matrix.Rotation(radians(a),4,ax)
T=lambda v:Matrix.Translation(Vector(v))
S=lambda s:Matrix.Scale(s,4)
def tile(i,far,x,y,w,h,az,el,floor_cut=False):
    m=build(i,far)
    if i in (2,3) and floor_cut and not far:
        import bmesh
        m=m.copy();b=bmesh.new();b.from_mesh(m)
        bmesh.ops.bisect_plane(b,geom=list(b.verts)+list(b.edges)+list(b.faces),dist=.00001,plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
        b.to_mesh(m);b.free()
    rot=R(el-90,'X') @ R(-az,'Z')
    pts=np.array([tuple(rot @ v.co) for v in m.vertices])
    low=pts.min(0);high=pts.max(0);c=(high+low)*.5
    scale=min(w/(high[0]-low[0]),h/(high[1]-low[1]))
    place(m,T((x,-y,0)) @ S(scale) @ T(-c) @ rot)
def flat(w,h,fn,ss=1):
    camera.type='ORTHO';camera.ortho_scale=max(w,h)
    camera.clip_start=.01;camera.clip_end=5000
    cam.matrix_world=T((w*.5,-h*.5,1850))
    render(fn,w*ss,h*ss)
    clear()
def inspect(lod):
    # Blender Z-up rotates to the top of an image in each of these camera views
    for r,i in enumerate([2,3,4,0,1]):
        for col,(az,el) in enumerate([(0,2),(32,16),(90,3),(157,10),(-90,-12),(-39,-15)]):
            tile(i,lod,165+col*330,156+312*r,309,294,az,el)
    fn='inspect'+str(int(lod))
    flat(1980,1560,fn)
    outside('proof.py',fn)
for j in (0,1):
    for i,n in enumerate(names):
        if 'all' in args or ('near','far')[j] in args or n in args or (j==0 and n+'-near' in args):
            build(i,bool(j),True)
if 'inspect' in args:inspect(False)
if 'compare' in args:inspect(True)
if 'detail' in args:
    for j,objs in enumerate([[(2,23,9,710,580,1380,1130)],[(0,18,-8,368,570,701,1110),(1,-56,-7,1070,570,667,1115)],[(4,-22,15,500,337,960,632),(3,19,10,1166,584,481,1090),(4,26,6,464,911,897,448)]]):
        for i,a,b,x,y,w,h in objs:tile(i,False,x,y,w,h,a,b)
        fn='detail'+str(j)
        flat(1420,1160,fn)
        outside('proof.py',fn)
exec(compile(open('stage.py').read(),'stage.py','exec'))
if 'all' in args or 'audit' in args:outside('audit.py')
if 'inspect' in args and 'compare' in args:outside('distance.py')
if 'crates-proof' in args:
    import crates_proof
    crates_proof.compare(scene,cam,mat,place,render,clear)
    outside('crates_proof.py')
