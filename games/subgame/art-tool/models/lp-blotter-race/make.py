import bpy, os,sys,math, numpy as np
from mathutils import Matrix,Vector
from pathlib import Path
D=Path(__file__).resolve().parent
os.chdir(D)
(D/"tmp").mkdir(exist_ok=True)
(D/"out").mkdir(exist_ok=True)
sys.path.insert(0,str(D))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
from glb import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def emission(tex=None):
    mat=bpy.data.materials.new('proof')
    if mat.node_tree is None:mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    g=nt.nodes.new('ShaderNodeEmission')
    if tex:
        src=nt.nodes.new('ShaderNodeTexImage')
        src.image=tex
    else:
        src=nt.nodes.new('ShaderNodeVertexColor')
        src.layer_name='col'
    nt.links.new(src.outputs[0],g.inputs[0])
    nt.links.new(g.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return mat
def meshob(v,f,name):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f)
    m.update()
    ob=bpy.data.objects.new(name,m)
    sc.collection.objects.link(ob)
    return ob
def display(obs,views,x,y,w,h):
    for i,(az,el) in enumerate(views):
        M=Matrix.Rotation(math.radians(el-90),4,'X')@Matrix.Rotation(math.radians(-az),4,'Z')
        v=np.array([M@p.co for o in obs for p in o.data.vertices])
        mid=(v.max(axis=0)+v.min(axis=0))/2
        scale=min(w/np.ptp(v[:,0]),h/np.ptp(v[:,1]))
        T=Matrix.Translation((x+i*w,y,0))@Matrix.Scale(scale,4)@Matrix.Translation(-Vector(mid))@M
        for o in obs:
            a=o.copy()
            sc.collection.objects.link(a)
            a.matrix_world=T
            a.hide_render=False
            o.hide_render=True
def render(path,w,h,samples=3):
    cam=bpy.data.cameras.new('proof')
    c=bpy.data.objects.new('proof',cam)
    sc.collection.objects.link(c)
    sc.camera=c
    cam.type='ORTHO'
    cam.ortho_scale=max(w,h)
    cam.clip_end=20000
    c.location=(w/2,h/2,10000)
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(D/path)
    bpy.ops.render.render(write_still=True)
if 'verify' in args:
    # Smoke test with the independent Blender glTF importer.
    for n in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        assert bpy.ops.import_scene.gltf(filepath=str(D/'out'/(n+'.glb')))=={'FINISHED'}
        ref=read('refs/'+n+'.glb')
        assert set(ref)==set(bpy.context.scene.objects.keys())
        count=0
        for obj in bpy.context.scene.objects:
            assert obj.type=='MESH' and len(obj.data.uv_layers)==1
            assert obj.data.materials[0].name==('lit_shine' if obj.name=='hard-light' else 'solid')
            v=np.array([obj.matrix_world @ p.co for p in obj.data.vertices])
            want=to_bl(ref[obj.name][0])
            for fn in (np.min,np.max):
                assert np.allclose(fn(want,axis=0),fn(v,axis=0),atol=.0001)
            count+=len(obj.data.polygons)
        assert count<=limits[n]
        print('imported',n,count,'OK')
elif 'ref' in args:
    mat=emission()
    for i,n in enumerate(names):
        obs=[]
        for name,(v,f,co) in read('refs/'+n+'.glb').items():
            o=meshob(to_bl(v),f.tolist(),name)
            o.data.materials.append(mat)
            col=o.data.color_attributes.new(name="col",type='FLOAT_COLOR',domain='POINT')
            col.data.foreach_set('color',np.c_[co,np.ones(len(v))].astype('f').ravel())
            obs.append(o)
        display(obs,[(0,11),(34,49),(180,29)],210,1700-i%8*225,400,206) if i<8 else display(obs,[(0,12),(34,40),(180,22)],1410,1700-i%8*225,400,206)
    render('tmp/ref.png',2420,1820)
else:
    import build as artists,subprocess,shutil
    from mathutils.bvhtree import BVHTree
    py='/opt/homebrew/bin/python3' if Path('/opt/homebrew/bin/python3').exists() else shutil.which('python3')
    if 'fast' not in args:
        subprocess.run([py,'paint.py'],check=True)
    allmodels={}
    tex=bpy.data.images.load(str(D/'tmp/atlas.jpg'))
    mat=emission(tex)
    for n in names:
        if 'test' in args and n not in args:continue
        ref=read('refs/'+n+'.glb')
        objs={};mesh={}
        for obj,(sample,_,_) in ref.items():
            m=artists.Body()
            fn=n.split('-')[0].rstrip('23')
            getattr(artists,fn)(m,*([n] if fn in ('pan','arrow') else [obj] if fn=='lens' else []))
            mesh[obj]=m.done(n,obj,sample)
            o=bpy.data.objects.new(obj,mesh[obj]);sc.collection.objects.link(o)
            o.data.materials.append(mat)
            objs[obj]=o
        total=sum(len(m.polygons) for m in mesh.values())
        pts=[];faces=[]
        for m in mesh.values():
            j=len(pts)
            faces.extend([tuple(i+j for i in p.vertices) for p in m.polygons])
            pts.extend([p.co[:] for p in m.vertices])
        bvh=BVHTree.FromPolygons(pts,faces,all_triangles=True)
        pairs=[(a,b) for a,b in bvh.overlap(bvh) if a<b and not set(faces[a])&set(faces[b])]
        l=min(math.dist(pts[a],pts[b]) for a,b,c in faces for a,b in [(a,b),(a,c),(b,c)])
        print(n,total,'/',limits[n], 'edge',round(l,5),'overlaps',len(pairs))
        if pairs:
            for a,b in pairs[:3]:print(np.asarray([np.array(pts)[list(faces[j])] for j in [a,b]]).round(3))
        assert total<=limits[n] and l>.01 and not pairs, n
        export(n,mesh)
        allmodels[n]=list(objs.values())
    if 'test' in args:
        for i,(n,obs) in enumerate(allmodels.items()):
            display(obs,[(14,9),(128,42),(-47,24)],420,len(allmodels)*510-i*510-255,795,482)
        render('tmp/test.png',2430,len(allmodels)*510,7)
    if 'test' not in args:
        from gallery import views,WIDTH,HEIGHT
        for o in sc.objects:o.hide_render=True
        # Read back the actual exported vertex buffers for both contact sheets
        proof={}
        for n in names:
            g,b=data('out/'+n+'.glb')
            ii=g['bufferViews'][g['images'][0]['bufferView']]
            assert b[ii['byteOffset']:ii['byteOffset']+ii['byteLength']]==Path('tmp/atlas.jpg').read_bytes()
            proof[n]=[]
            for key,(v,f,uv) in read('out/'+n+'.glb').items():
                o=meshob(to_bl(v),f.tolist(),key)
                layer=o.data.uv_layers.new()
                tc=uv[f].reshape(-1,2).copy();tc[:,1]=1-tc[:,1]
                layer.data.foreach_set('uv',tc.ravel())
                o.data.materials.append(mat)
                proof[n].append(o)
        if 'proof' in args:
            for i,(n,obs) in enumerate(proof.items()):
                for j,view in enumerate([(0,1),(90,4),(180,0),(-90,9),(26,43),(177,65),(147,-28)]):
                    display(obs,[view],148+282*j,3050-i*190,265,177)
                size=np.ptp(np.array([p.co for o in obs for p in o.data.vertices]),axis=0).max()
                # equivalent angular size at 720p, 60 degrees vertical field
                for j,dist in enumerate([5,80]):
                    px=min(167,max(1,624*size/dist))
                    display(obs,[(177,21)],2087+180*j,3050-i*190,px,px)
            render('tmp/proof.png',2370,3150,5)
        else:
            scale=2
            for n,pair in views.items():
                for (x,y,w,h),view in pair:
                    display(proof[n],[view],x*scale,(HEIGHT-y)*scale,w*scale,h*scale)
            render('tmp/sheet.png',WIDTH*scale,HEIGHT*scale,6)
            subprocess.run([py,'finish.py'],check=True)
