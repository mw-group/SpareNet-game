"""Rebuild with node blender.mjs make.py. Input art is in concept.png and study.png."""
import os,sys,bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
for folder in ('tmp','out'):
    os.makedirs(folder,exist_ok=True)
import sculpture as m
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
def build():
    me=bpy.data.meshes.new('body')
    me.from_pydata(m.V,[],m.F)
    obj=bpy.data.objects.new('body',me)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    for i,w in enumerate(m.W):
        for n,r in w.items():
            if n not in obj.vertex_groups:obj.vertex_groups.new(name=n)
            obj.vertex_groups[n].add([i],r,'REPLACE')
    bm=bmesh.new();bm.from_mesh(me)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    fid=bm.faces.layers.int.new('section')
    for f,k in zip(bm.faces,m.tags):f[fid]=f.index
    for e in bm.edges:
        if not e.is_manifold:print('edge!', [v.index for v in e.verts])
        e.seam=len({m.tags[f[fid]] for f in e.link_faces})>1
        a,b=[v.index for v in e.verts]
        if (a,b) in m.cuts or (b,a) in m.cuts:e.seam=True
    m.orig=np.array([v.index for v in bm.verts if v.link_faces])
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me);bm.free();me.update()
    return obj
def quality(me):
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    t=BVHTree.FromBMesh(bm)
    print('TRIS',len(bm.faces),'VERTS',len(bm.verts),'manifold',all(v.is_manifold for v in bm.verts),'volume',bm.calc_volume(signed=True))
    def describe(f):
        return (m.tags[f[bm.faces.layers.int.get('section')]],*[v.index for v in f.verts])
    hits=[(describe(bm.faces[i]),describe(bm.faces[j])) for i,j in t.overlap(t) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    print('intersect',len(hits),*hits[:60],sep='\n')
    near=[]
    for v in bm.verts:
        for co,n,i,d in t.find_nearest_range(v.co,.006):
            f=bm.faces[i]
            if v in f.verts or n.dot(v.normal)<.65 or any(e.other_vert(v) in f.verts for e in v.link_edges):continue
            near.append((v.index,describe(f),round(d,5)))
    print('close',len(near),near[:10])
    print('min edge',min((e.calc_length(),[v.index for v in e.verts]) for e in bm.edges))
    bm.free()
def unwrap(me):
    me.uv_layers.new()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.003)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=me.uv_layers[0].data
    for p in me.polygons:
        tag=m.tags[me.attributes['section'].data[p.index].value]
        scale=2.65 if tag=='face' else 1.65 if tag.startswith(('temple','palm','thumb')) else 1.19 if tag.startswith('digit') else .6 if tag.startswith(('inside','sole','lining')) else 1
        for l in p.loop_indices:uv[l].uv*=scale
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.00475,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    ps=[(*l.uv,0) for l in me.uv_layers[0].data]
    t=BVHTree.FromPolygons(ps,[(3*i,3*i+1,3*i+2) for i in range(len(me.polygons))],all_triangles=True)
    hits=[(i,j) for i,j in t.overlap(t) if i<j and not set(me.polygons[i].vertices)&set(me.polygons[j].vertices)]
    def ds(i):return m.tags[me.attributes['section'].data[i].value],list(me.polygons[i].vertices)
    print('uv overlap',len(hits),[(ds(i),ds(j)) for i,j in hits[:10]])
    np.savez('tmp/cage.npz',D=m.orig,P=[v.co[:] for v in me.vertices],N=[v.normal[:] for v in me.vertices],F=[p.vertices[:] for p in me.polygons],U=np.array(ps).reshape(-1,3,3)[:,:,:2],K=[a.value for a in me.attributes['section'].data])
obj=build()
if 'fast' not in args:unwrap(obj.data)
import tresses
# The painting was done before the hair was combed down. Keep the original
# flattened pattern, vertex order, normals used for painting and triangulation.
tresses.comb(obj.data)
quality(obj.data)
def texture(obj):
    import pigment
    def load(path):
        im=bpy.data.images.load(os.path.abspath(path))
        buf=np.empty(im.size[0]*im.size[1]*4,dtype=np.float32)
        im.pixels.foreach_get(buf)
        return buf.reshape(im.size[1],im.size[0],4)[::-1,:,:3]@np.array([.299,.587,.114])*255
    c=pigment.bake(load,obj.data)
    image=bpy.data.images.new('Bleached linen',width=1024,height=1024,alpha=False)
    image.pixels.foreach_set(np.dstack((c/255,np.ones((1024,1024)))).astype('f').ravel())
    image.filepath_raw=os.path.abspath('tmp/wash.jpg');image.file_format='JPEG';image.save(quality=98)
    mat=bpy.data.materials.new('Dropfields')
    mat.use_nodes=True
    ns=mat.node_tree.nodes
    tex=ns.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('tmp/wash.jpg'))
    mat.node_tree.links.new(tex.outputs['Color'],ns.get('Principled BSDF').inputs['Base Color'])
    ns.active=tex
    obj.data.materials.append(mat)
    for p in obj.data.polygons:p.use_smooth=True
def studio():
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.display.render_aa='16'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
    camera=bpy.data.cameras.new('Lens')
    sc.camera=bpy.data.objects.new('Lens',camera)
    bpy.context.collection.objects.link(sc.camera)
    return sc
def render(sc,name,target,eye,w,h,width,perspective=False):
    cam=sc.camera
    cam.location=Vector(eye)
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=width*max(w,h)/w
    if perspective:
        cam.data.type='PERSP'
        cam.data.lens=cam.data.sensor_width*(Vector(eye)-Vector(target)).length/cam.data.ortho_scale
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
import proofs
if 'check' not in args and 'fast' not in args:
    texture(obj)
    sc=studio()
    render(sc,'front',(0,0,1),(0,-5,1),750,1000,1.57)
    render(sc,'side',(0,0,1),(5,0,1),540,1000,1.13)
    render(sc,'back',(0,0,1),(0,5,1),750,1000,1.57)
    render(sc,'three',(0,0,1),(-3.5,-5,2.5),750,1000,1.57)
    if not args or 'review' in args:
        proofs.orbit(sc,render)
    render(sc,'sky',(0,0,1.78),(0,-.001,7.78),650,650,.58)
proofs.inspect(obj.data)
if 'poses' in args or not args:proofs.gallery(obj.data,sc,render)
if not args or 'export' in args:
    import publish
    publish.bake(obj)
if not args:
    import subprocess,shutil
    python=shutil.which('python3') or '/opt/homebrew/bin/python3'
    print('Proof tools',python)
    for task in ('verify.py','sheet.py'):
        subprocess.run([python,task],check=True)
if not args or 'reimport' in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-catcher.glb'))
    arm=bpy.data.objects['sw-catcher']
    mesh=bpy.data.objects['body']
    print('round trip',arm.type,len(arm.data.bones),mesh.type,len(mesh.data.polygons))
    print('clips',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(arm.data.bones)==32 and len(mesh.data.polygons)==2990
    assert len(bpy.data.actions)==2
if not args:
    with open('out/notes.md','w',encoding='utf-8') as notes:
        notes.write('''# The Catcher

- 2,990 triangles in one continuous closed shell. No loose parts.
- One embedded 1024 × 1024 JPEG for Base Color. The apron and hair share the body surface.
- 32 bones, at most four weights per vertex. At 30 fps, idle lasts 120 frames and walk lasts 30. Peak planted-foot drift measured 2.21 mm at 2 m/s.

The side repaint changes the thin rim visible from the front. The hair still bends stiffly when the neck turns the full 100°. From directly overhead at rest, the forearms hide part of each palm.
''')
