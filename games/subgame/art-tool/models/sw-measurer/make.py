import bpy,bmesh,sys,os,subprocess,shutil
sys.dont_write_bytecode=True
sys.path.insert(0,os.getcwd())
from sculpt import *
import publish
from atlas import uvmap
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
PYTHON='/opt/homebrew/bin/python3'
def external(*args):subprocess.run([PYTHON,*args],check=True)
external('atlas.py')
allm=model()
img=bpy.data.images.load(os.path.abspath('tmp/paper.jpg'))
mat=bpy.data.materials.new("Oiled cloth")
mat.use_nodes=True
nodes=mat.node_tree.nodes
tex=nodes.new('ShaderNodeTexImage');tex.image=img
em=nodes.new('ShaderNodeEmission')
mat.node_tree.links.new(tex.outputs['Color'],em.inputs['Color'])
mat.node_tree.links.new(em.outputs['Emission'],nodes['Material Output'].inputs['Surface'])
small=mat.copy()
small.node_tree.nodes[tex.name].image=bpy.data.images.load(os.path.abspath('tmp/rope.jpg'))
def construct(m):
    solo=m.name=='sw-rope'
    me=bpy.data.meshes.new(m.name)
    me.from_pydata((m.P*[1,-1,1]/1000).tolist(),[],m.F)
    uv=me.uv_layers.new()
    for poly,uvs,tag in zip(me.polygons,m.U,m.parts):
        for i,(u,vv) in zip(poly.loop_indices,uvmap(tag,uvs)):
            uv.data[i].uv=((u+.5)/512,1-(vv+.5)/64) if solo else ((u+.5)/1024,1-(vv+.5)/1024)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me);bm.free();me.update()
    m.faces=np.array([p.vertices[:] for p in me.polygons])
    m.uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)*[1,-1]+[0,1]
    np.savez('tmp/geo-'+m.name,p=m.P,f=m.faces,uv=m.uv)
    m.me=me;me.materials.append(small if solo else mat)
    m.weight=np.array([[w.get(n,0.) for n in names] for w in m.W])
    assert np.max((m.weight>0).sum(1))<=4
    m.tag=[max(w,key=w.get) for w in m.W]
    m.tris=[Counter(m.tag[i] for i in f).most_common()[0][0] for f in m.faces]
def moving(m,f):
    T=[]
    for n in names:
        p,r,q=delta(f,n)
        T.append(np.column_stack((r,p-r@q)).flatten())
    mat=(m.weight@np.array(T)).reshape(-1,3,4)
    return np.einsum('ijk,ik->ij',mat,np.column_stack((m.P,np.ones(len(m.P)))))
def check(f,verbose=False):
    ts=[]
    for m in allm[:3]:
        p=moving(m,f)
        tree=BVHTree.FromPolygons(p.tolist(),m.faces.tolist(),all_triangles=True)
        for n,tr in ts:
            hits=tree.overlap(tr)
            if hits:print(m.name,n.name,len(hits),Counter((m.tris[i],n.tris[j]) for i,j in hits).most_common(10))
        ts.append((m,tree))
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(m.faces[i])&set(m.faces[j])]
        if hits:print(m.name,'crossings',len(hits),Counter((m.tris[i],m.tris[j]) for i,j in hits).most_common(18))
        if hits and verbose:
            with open('tmp/'+m.name+'-hits','w') as log:
                for i,j in hits:print(i,j,m.tris[i],m.tris[j],m.faces[i],m.faces[j],p[m.faces[i]].mean(0).round(),file=log)
for m in allm:construct(m)
publish.bind(allm)
moving=publish.deform
exec(open('contact.py').read())
np.savez('tmp/skin',p=allm[0].rest,w=allm[0].weight,n=names,ref=publish.ref)
check(initial,True)
publish.put('out/sw-measurer.glb',allm[:3])
publish.put('out/sw-rope.glb',allm[3:],False)
def setup():
    scene.render.engine='CYCLES';scene.cycles.samples=3;scene.cycles.use_denoising=False
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
    scene.collection.objects.link(cam);scene.camera=cam
    cam.location=(0,-8,0);cam.rotation_euler[0]=pi/2
    cam.data.type='ORTHO'
    scene.render.filter_size=1.
    scene.cycles.max_bounces=0
setup()
def mosaic(path,views,cols,w,h,shade=.51,samples=3):
    rows=(len(views)+cols-1)//cols
    scene.camera.data.ortho_scale=max(cols,rows*h/w)
    scene.render.resolution_x=w*cols;scene.render.resolution_y=h*rows
    scene.cycles.samples=samples
    objects=[]
    for j,item in enumerate(views):
        name,t,a,e,size,c,*s=item
        f=anim(name,t)
        rot=pitch(e)@yaw(-a)
        for m in (allm[:3] if not s else [allm[3]]):
            p=moving(m,f) if t>=0 else m.rest[:,:3]@publish.per*1000
            q=(p-c)@rot.T
            q[:,1]*=-1
            q/=size
            q+=v(j%cols-(cols-1)*.5,0,((rows-1)*.5-j//cols)*h/w)
            me=m.me.copy()
            me.vertices.foreach_set('co',q.astype('f').ravel())
            me.update()
            ob=bpy.data.objects.new('view',me)
            scene.collection.objects.link(ob);objects.append(ob)
    scene.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)
    for ob in objects:bpy.data.objects.remove(ob,do_unlink=True)
    if shade:external('-c',f'from PIL import Image; p="tmp/{path}.png";a=Image.open(p); b=Image.new("RGB",a.size,({int(shade*255)},)*3);b.paste(a,(0,0),a);b.save(p)')
def study():
    mosaic('bind',[('talk',-1,a,0,1910,v(0,0,883)) for a in (0,74)],2,640,658,.5)
    mosaic('study',[('talk',0,a,e,1120,v(0,100,530)) for a,e in [(0,8),(52,11),(90,4),(180,6),(-91,5),(-38,23)]],3,604,660,.52)
    mosaic('head',[('talk',0,a,e,394,v(32,270,925)) for a,e in [(0,19),(60,12),(-87,0)]],3,488,460,.45)
if 'final' not in sys.argv:study()
if 'action' in sys.argv:
    for n,t in [('stay',91),('pull',20),('pull',31),('flinch',7)]:
        print(n,t);check(anim(n,t))
    mosaic('action',[(n,t,a,15,1110,v(0,148,541)) for n,t,a in [('stay',91,0),('pull',9,0),('pull',17,35),('pull',22,0),('pull',32,0),('pull',36,90),('pull',50,-35),('flinch',8,0)]],4,430,472)
if 'action' in sys.argv:
    for m in allm:
        p=m.rest[:,:3]@publish.per*1000
        tree=BVHTree.FromPolygons(p.tolist(),m.faces.tolist(),all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(m.faces[i])&set(m.faces[j])]
        print(m.name,'rest',len(hits),Counter((m.tris[i],m.tris[j]) for i,j in hits).most_common(18))
        if m.name=='body':
            np.save('tmp/rest.npy',p)
        if m.name in ['line','sw-rope','coil']:
            print(m.name,'normals',m.me.polygons[-1].normal,m.faces[-1],m.P[m.faces[-1]].mean(0))
    mosaic('detail',[('talk',0,-3,11,425,v(-85,325,156)),('stay',94,18,14,425,v(-80,428,151)),('pull',31,21,7,536,v(0,432,907))],3,515,483,.50,4)
if 'audit' in sys.argv:exec(open('audit.py').read())
if 'proof' in sys.argv or 'action' not in sys.argv and 'audit' not in sys.argv:exec(open('proof.py').read())
external('verify.py')
if 'reimport' in sys.argv:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-measurer.glb'))
    rig=bpy.data.objects['sw-human']
    print('read back',len(rig.data.bones),[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    print('imported',[(o.name,o.type) for o in bpy.context.scene.objects])
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-rope.glb'))
shutil.copyfile('notes.txt','out/notes.md')
