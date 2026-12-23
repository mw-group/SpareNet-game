"""Run with node blender.mjs make.py. Optional arguments: 'review' or 'quick' and model names without the m5-."""
import bpy,os,sys,time,subprocess,json,struct,math
from mathutils import Matrix,Vector
from pathlib import Path
import numpy as np
from math import *
os.chdir(Path(__file__).parent)
sys.path.insert(0,os.getcwd())
import forms as f
T0=time.time()
args=sys.argv[sys.argv.index('--')+1:]
args=[a for a in args if a!='--']
only=[a for a in args if a in f.limits]
def run(*a):
    subprocess.run(['/opt/homebrew/bin/python3',*a],check=True)
def build():
    f.shelve();f.distantShelf();f.shelve(True)
    for name in ('desk','chute','trolley','lamp','heaps','loose','lastLetter'):
        if hasattr(f,name):getattr(f,name)()
Path('tmp').mkdir(exist_ok=True);Path('out').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
build()
run('pack.py','near')
regions=json.load(open('tmp/regions.json'))
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1;sc.cycles.use_denoising=False
sc.cycles.seed=4;sc.cycles.max_bounces=0;sc.cycles.pixel_filter_type='BOX'
sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
cam.location=(0,0,5000);cam.data.clip_end=15000;cam.data.type='ORTHO';sc.collection.objects.link(cam);sc.camera=cam
mat=bpy.data.materials.new('set');mat.use_nodes=True
tree=mat.node_tree;tree.nodes.clear()
out=tree.nodes.new('ShaderNodeOutputMaterial');em=tree.nodes.new('ShaderNodeEmission');tex=tree.nodes.new('ShaderNodeTexImage')
tree.links.new(tex.outputs[0],em.inputs[0]);tree.links.new(em.outputs[0],out.inputs[0])
tex.image=bpy.data.images.load(os.path.abspath('tmp/half.png'))
objs={};stats={}
def mesh(name):
    points,faces,paint=f.models[name]
    m=bpy.data.meshes.new('hard')
    m.from_pydata(points,[],faces);m.update()
    assert not m.validate(verbose=True),name
    m.materials.append(mat)
    uv=m.uv_layers.new()
    for poly,(piece,st) in zip(m.polygons,paint):
        x,y,w,h=regions[piece]
        for idx,(s,t) in zip(poly.loop_indices,st):
            assert -.001<=s<=1.001 and -.001<=t<=1.001,(name,piece,s,t)
            uv.data[idx].uv=((x+.6+s*(w-1.2))/1024,1-(y+.6+(1-t)*(h-1.2))/1024)
    m.shade_smooth();m.set_sharp_from_angle(angle=radians(58));m.update();m.calc_loop_triangles()
    tris=len(m.loop_triangles)
    assert tris<=f.limits[name],(name,tris)
    import bmesh
    bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
    bad=sum(not e.is_contiguous and e.is_manifold for e in bm.edges)
    non=sum(len(e.link_faces)>2 for e in bm.edges)
    opens=sum(e.is_boundary for e in bm.edges)
    shells=0
    for v in bm.verts:
        if v.tag:continue
        todo=[v];v.tag=True;shells+=1
        while todo:
            p=todo.pop()
            for e in p.link_edges:
                r=e.other_vert(p)
                if not r.tag:todo.append(r);r.tag=True
    from mathutils.bvhtree import BVHTree
    tri=[tuple(t.vertices) for t in m.loop_triangles]
    bvh=BVHTree.FromPolygons(points,tri,all_triangles=True)
    overlap=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not (set(tri[i]) & set(tri[j]))]
    if overlap:
        print('intersect',name,len(overlap))
        for i,j in overlap:
            print('  ',i,j, np.mean([points[p] for p in tri[i]],axis=0).round(3),np.mean([points[p] for p in tri[j]],axis=0).round(3))
    assert not (overlap or bad or non),name
    bm.free()
    arr=np.array(points)
    print(name,'tri',tris,'shells',shells,'open',opens,'bad',bad,'non',non,'box',arr.min(0),arr.max(0),flush=True)
    stats[name]=[tris,shells,opens,bad,non]
    objs[name]=m
for name in f.models:mesh(name)
def glb(name):
    # Serialize Blender's evaluated loop triangles, preserving split normals and exact JPEG bytes.
    m=objs[name];m.calc_loop_triangles()
    binary=bytearray();views=[];acc=[]
    def append(data,target=0):
        binary.extend(bytes(-len(binary)%4))
        v={'buffer':0,'byteOffset':len(binary),'byteLength':len(data)}
        if target:v['target']=target
        views.append(v);binary.extend(data);return len(views)-1
    def attribute(arr,fmt='VEC3'):
        a=np.array(arr,dtype='<u2' if fmt=='SCALAR' else '<f4')
        v=append(a.tobytes(),34963 if fmt=='SCALAR' else 34962)
        acc.append(dict(bufferView=v,componentType=5123 if fmt=='SCALAR' else 5126,count=len(a),type=fmt))
        if not v:acc[0].update(min=a.min(0).tolist(),max=a.max(0).tolist())
        return len(acc)-1
    tbl={};idx=[]
    for tri in m.loop_triangles:
        for li in tri.loops:
            x,y,z=m.vertices[m.loops[li].vertex_index].co
            i,j,k=m.corner_normals[li].vector
            u,v=m.uv_layers.active.data[li].uv
            key=(x,z,-y,i,k,-j,u,1-v)
            if key not in tbl:tbl[key]=len(tbl)
            idx.append(tbl[key])
    data=np.array(list(tbl))
    att=dict(POSITION=attribute(data[:,:3]),NORMAL=attribute(data[:,3:6]),TEXCOORD_0=attribute(data[:,6:],'VEC2'))
    prim=dict(attributes=att,indices=attribute(idx,'SCALAR'),material=0)
    jpeg=append(Path('tmp/set.jpg').read_bytes())
    doc=dict(asset=dict(version='2.0',generator='Head Office / Blender '+bpy.app.version_string),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],meshes=[dict(name='hard',primitives=[prim])],materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))],textures=[dict(source=0)],images=[dict(bufferView=jpeg,mimeType='image/jpeg')],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    b=json.dumps(doc,separators=(',',':')).encode();b+=b' '*(-len(b)%4);binary+=bytes(-len(binary)%4)
    Path('out/m5-'+name+'.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(b)+len(binary),len(b),0x4E4F534A)+b+struct.pack('<II',len(binary),0x004E4942)+binary)
def draw(path,w,h,views):
    items=[];footprints=[]
    for name,x,y,a,e,sz,*opts in views:
        ob=bpy.data.objects.new(name,objs[name]);sc.collection.objects.link(ob);items.append(ob)
        r=Matrix.Rotation(radians(e-90),4,'X')@Matrix.Rotation(radians(-a),4,'Z')
        pts=np.array([v.co[:] for v in objs[name].vertices])@np.array(r)[:3,:3].T
        mid=(pts.max(0)+pts.min(0))/2
        sca=sz if type(sz)!=tuple else min(sz[0]/np.ptp(pts[:,0]),sz[1]/np.ptp(pts[:,1]))
        sca=float(sca);ob.matrix_world=Matrix.Translation(Vector((x-w/2,h/2-y,0))-sca*Vector(mid))@Matrix.Scale(sca,4)@r
        if path=='catalogue' and name not in ('letter','lamp'):
            parts=[]
            points=np.array([v.co[:] for v in objs[name].vertices])
            ground=points.copy();ground[:,2]=0
            ground=(ground@np.array(r)[:3,:3].T-mid)[:,:2]*[sca/2,-sca/2]+[x/2,y/2]
            for tri in objs[name].loop_triangles:
                ids=list(tri.vertices)
                if points[ids,2].min()<.04 or points[ids,2].mean()<.96:
                    parts.append((float(points[ids,2].min()),float(points[ids,2].mean()),ground[ids].tolist()))
            footprints.append(parts)
    if footprints:json.dump(footprints,open('tmp/grounds.json','w'))
    sc.render.resolution_x=w;sc.render.resolution_y=h;cam.data.ortho_scale=max(w,h)
    sc.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)
    for o in items:bpy.data.objects.remove(o,do_unlink=True)
def bake():
    draws=[('shelf',210,215,0,0,99),('shelf',630,215,180,0,99),('shelf',892,215,90,0,99),('shelf',210,482,0,90,100)]
    if 'heap-b' in objs:draws.append(('heap-b',698,686,0,90,97))
    draw('far',960,944,draws)
    run('finish.py','bake')
    run('pack.py');tex.image.reload()
def review():
    names=only or list(objs)
    for first in range(0,len(names),5):
        v=[]
        for j,name in enumerate(names[first:first+5]):
            high=name in ('loose','heap-a','heap-b','heap-b-far','desk','trolley')
            for i,(a,e) in enumerate([(0,16 if high else 0),(90,15 if high else 0),(180,20 if high else 0),(-90,0),(32,38 if high else 16),(-145,58 if high else 28)]):
                v.append((name,180+i*360,180+j*360,a,e,(338,335)))
        draw('turn'+str(first),2160,360*min(5,len(names)-first),v)
    run('finish.py','turn')
if 'quick' not in args:bake()
if 'quick' not in args:
    for name in objs:glb(name)
json.dump(stats,open('tmp/stats.json','w'))
if 'review' in args or 'quick' in args:review()
if 'quick' not in args:
    # The game floor clips the buried geometry. Work only on a display copy after export.
    import bmesh,layout
    for name,m in objs.items():
        if name in ('letter','lamp','loose'):continue
        if not any(v.co.z<0 for v in m.vertices):continue
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
        bm.to_mesh(m);m.update();bm.free()
    # 1920 pixel-wide field, 65 degree horizontal FOV. Fourfold supersampling.
    distviews=[]
    for i,name in enumerate(['shelf','shelf-far','heap-b','heap-b-far']):
        for j,a in enumerate([12,57,137]):
            distviews.append((name,(i+.5)*158*4,(j+.5)*144*4,a,6,4*1920/(2*tan(radians(32.5))*60)))
    draw('switch',158*16,144*12,distviews)
    # 2x linear sampling for the presentation print
    views=[(name,x*2,y*2,a,e,(w*2,h*2)) for name,x,y,a,e,(w,h) in layout.frames()]
    draw('catalogue',layout.WIDTH*2,layout.HEIGHT*2,views)
    run('finish.py','sheet')
    run('verify.py')
print('done in',round(time.time()-T0,3))
