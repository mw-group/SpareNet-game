"""Run in the project folder with node blender.mjs make.py
Pass 'proof' for the extra angle and distance comparisons in tmp/.
"""
import sys,os,time,struct,json
from pathlib import Path
start=time.perf_counter()
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import bpy
from mathutils import Matrix,Vector
import atelier as at
from distance import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
Path('out').mkdir(exist_ok=True);Path('tmp').mkdir(exist_ok=True)
def load(name):
    img=bpy.data.images.load(str(root/name))
    img.colorspace_settings.name='Non-Color'
    w,h=img.size
    buf=np.empty(w*h*4,np.float32)
    img.pixels.foreach_get(buf)
    bpy.data.images.remove(img)
    return np.array(buf.reshape(h,w,4)[:,:,:3]*255)
def jpeg():
    im=bpy.data.images.new('Shared pigment',1024,1024,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.dstack((sat(at.atlas/255),np.ones((1024,1024),'f'))).astype('f').ravel())
    im.update()
    im.filepath_raw=str(root/'tmp'/'set.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
    bpy.data.images.remove(im)
def emission():
    mat=bpy.data.materials.new('set');mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    img=tree.nodes.new('ShaderNodeTexImage');img.image=bpy.data.images.load(str(root/'tmp'/'set.jpg'))
    em=tree.nodes.new('ShaderNodeEmission');out=tree.nodes.new('ShaderNodeOutputMaterial')
    tree.links.new(img.outputs[0],em.inputs[0]);tree.links.new(em.outputs[0],out.inputs[0])
    return mat
def build(m):
    faces,u=zip(*m.tri())
    b=bpy.data.meshes.new(m.name)
    b.from_pydata([tuple(p) for p in m.v],[],faces,shade_flat=False)
    b.uv_layers.new().data.foreach_set('uv',V(u,'f').ravel())
    b.update();b.materials.append(paint)
    assert not b.validate(verbose=True)
    return b

def export(b,name):
    # Pack the evaluated Blender loops directly, preserving the exact JPEG stream
    # and the normals of the continuous surface across UV cuts.
    data=bytearray();views=[];access=[];points={};index=[]
    def add(segment):
        k=len(views);views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(segment)))
        data.extend(segment);data.extend(bytes(-len(data)%4));return k
    def put(a,t,code):
        k=len(access);access.append(dict(bufferView=add(a.tobytes()),componentType=code,count=len(a),type=t))
        return k
    for i,loop in enumerate(b.loops):
        v=b.vertices[loop.vertex_index];x,y,z=v.co;a,c,d=v.normal
        u,w=b.uv_layers.active.data[i].uv
        point=(x,z,-y,a,d,-c,u,1-w)
        index.append(points.setdefault(point,len(points)))
    verts=V(list(points),'f')
    att=dict(POSITION=put(verts[:,:3],'VEC3',5126),NORMAL=put(verts[:,3:6],'VEC3',5126),TEXCOORD_0=put(verts[:,6:],'VEC2',5126))
    access[0].update(min=verts[:,:3].min(0).tolist(),max=verts[:,:3].max(0).tolist())
    primitive=dict(attributes=att,indices=put(V(index,'H'),'SCALAR',5123),material=0)
    image=add(Path('tmp/set.jpg').read_bytes())
    mat=dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.,roughnessFactor=1.))
    if name=='grass':mat['doubleSided']=True
    g=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' / Brambles'),scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[primitive])],materials=[mat],
        textures=[dict(source=0)],images=[dict(name='set',bufferView=image,mimeType='image/jpeg')],
        buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=access)
    header=json.dumps(g,separators=(',',':')).encode();header+=b' '*(-len(header)%4)
    Path('out/m5-'+name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON')+header+struct.pack('<I4s',len(data),b'BIN\0')+data)

def link(dat):
    o=bpy.data.objects.new('proof',dat);sc.collection.objects.link(o);return o
def camera():
    cam=link(bpy.data.cameras.new('Orthographic'))
    cam.data.type='ORTHO';cam.data.clip_end=4000;cam.location.z=1500
    sc.camera=cam
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=4;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new("Cream paper")
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.988,.914,.79,1)
    sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.film_transparent=False
    sc.render.dither_intensity=.4
def show(name,x,y,w,h,az,el,ground=False):
    # Work in pixel coordinates, looking straight down on a virtual mounting board
    obj=link(meshes[name])
    az,el=np.radians([az,el])
    right=V([cos(az),sin(az),0]);back=V([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
    R=V([right,np.cross(back,right),back])
    q=V([v.co[:] for v in obj.data.vertices])
    if ground:q[:,2]=np.maximum(q[:,2],0)
    p=q@R.T
    scale=min(w/np.ptp(p[:,0]),h/np.ptp(p[:,1]))
    a=np.eye(4);a[:3,:3]=R*scale
    a[:3,3]=V([x,-y,0])-(p.max(0)+p.min(0))*.5*scale
    obj.matrix_world=Matrix(a)
    return scale
def draw(path,w,h):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.camera.location=(w/2,-h/2,1500);sc.camera.data.ortho_scale=max(w,h)
    sc.render.filepath=str(root/path);bpy.ops.render.render(write_still=True)
    for obj in list(sc.objects):
        if obj.type!='CAMERA':bpy.data.objects.remove(obj,do_unlink=True)
    print(path,round(time.perf_counter()-start,1),'seconds',flush=True)
def review(names,filename,width=1800,height=332):
    for i,name in enumerate(names):
        for j,ang in enumerate([(0,6),(90,8),(180,9),(-90,0),(36,31)]):
            show(name,(j+.5)*width/5,(i+.5)*height,width/5-12,height-18,*ang)
    draw('tmp/'+filename+'.png',width,len(names)*height)

gate,gatepaint,runpaint=arch()
hooked,hookpaint=hook()
models=[gate,hooked,rose(),sapling(),grass(),tree(),wall(),oldest()]
paintspec=dict(gate=gatepaint,spiral=hookpaint,runner=runpaint,heart=core,cup=cup,leaf=leaves,straw=straw,cloud=crown,thorn=thorn,trunk=treetrunk,stem=stem,wall=lambda x,y:painted_wall(x,y,1),wallback=lambda x,y:painted_wall(x,y,-1))
agate,pa=distant_arch(gate)
bhook,pb=distant_hook(hooked)
cwall,pc,pd=distant_wall(models[-2])
ftree,pt=distant_tree(models[-3])
models.extend([agate,bhook,cwall,ftree])
paintspec.update(farA=pa,farB=pb,farC=pc,farD=pd,farT=pt)
from mathutils.bvhtree import BVHTree
def audit(m):
    m.check()
    T=[f for f,u in m.tri()]
    B=BVHTree.FromPolygons(m.v,T,all_triangles=True)
    hits=[(i,j) for i,j in B.overlap(B) if i<j and not set(T[i])&set(T[j])]
    print(m.name,len(hits),'crossings',hits[:10],flush=True)
    assert not hits, m.name
    Path('tmp/'+m.name+'.log').write_text('\n'.join(str((i,j))+' '+str(V(m.v)[list(T[i])].mean(0).round(2))+' '+str(V(m.v)[list(T[j])].mean(0).round(2)) for i,j in hits))
for m in models:audit(m)
paints(load)
for name,fn in paintspec.items():tile(name,fn)
jpeg()
paint=emission()
meshes={m.name:build(m) for m in models}
for name,b in meshes.items():export(b,name)
print("packaged",time.perf_counter()-start,flush=True)
camera()
if 'proof' in args:
    review(['root-a','root-b','rose','sapling','grass'],'proof1')
    review(['tree','root-c','oldest'],'proof2',1900,411)
    show('root-a',720,508,1390,954,4,6)
    draw('tmp/gate.png',1440,1016)
    
    for i,name in enumerate(['root-a','root-b','root-c','tree']):
        for j,(angle,elev) in enumerate([(0,3),(40,12),(92,10),(187,6)]):
            for t in [0,1]:show(name+('-far' if t else ''),110+220*(2*j+t),142+i*284,213,266,angle,elev)
    draw('tmp/distant.png',1760,1136)
from display import board
board(sc,meshes,link,draw,'proof' in args)

def notes():
    lines=[
        '# Heart of the Brambles',
        '',
        'Each file embeds the same 1024 × 1024 sRGB JPEG. The unlit sheet shows the models at ground level. Buried skirts are open on near models. Each far model is one closed shell.',
        '',
        'Shell counts include the main body. They ignore UV cuts and count each double-sided grass blade once.',
        '',
        '| Model | Triangles | Shells |',
        '|---|---:|---:|',
    ]
    for name in ('tree','tree-far','sapling','grass','root-a','root-a-far','root-b','root-b-far','root-c','root-c-far','oldest','rose'):
        b=meshes[name]
        groups=np.arange(len(b.vertices))
        for e in b.edges:
            i,j=e.vertices
            groups[groups==groups[j]]=groups[i]
        lines.append(f'| m5-{name} | {len(b.polygons)} | {len(set(groups))} |')
    lines.extend([
        '',
        'The tree’s wrapping vine and the crossings in the wall use painted relief. The arch has a separate winding vine. The oldest bramble has three intertwined stems, with a rose in the position of the old clock.',
        '',
        'The hook and side crowns of the tree still change silhouette at the distance switch. The rose rim and a few thorn shoulders show facets up close. I checked the transition in Blender and could not verify it in the game.',
    ])
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
notes()
