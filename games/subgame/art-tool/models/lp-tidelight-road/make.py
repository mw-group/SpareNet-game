import bpy,sys,os,math
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
for folder in ['out','tmp']: (ROOT/folder).mkdir(exist_ok=True)
names=['road0','road1','road2','roadHole','post','light']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[-1] if args else 'all'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def renders(name,source,views):
    reset()
    bpy.ops.import_scene.gltf(filepath=str(ROOT/source/(name+'.glb')))
    unlit()
    s,camera=studio(source)
    cam=camera
    cam.data.type='ORTHO'
    for suffix,az,alt,w,h,scale,z in views:
        a,t=map(math.radians,(az,alt))
        d=Vector((math.sin(a)*math.cos(t),-math.cos(a)*math.cos(t),math.sin(t)))
        cam.location=Vector((0,0,z))+20*d
        cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=scale
        s.render.resolution_x,s.render.resolution_y=w,h
        s.render.filepath=str(ROOT/'tmp'/(source+'_'+name+'_'+suffix+'.png'))
        bpy.ops.render.render(write_still=True)
def unlit():
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        mat=ob.data.materials[0]
        nt=mat.node_tree
        tex=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
        if tex is None:
            tex=nt.nodes.new('ShaderNodeVertexColor')
            tex.layer_name=ob.data.color_attributes[0].name
        out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        em=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(tex.outputs[0],em.inputs[0])
        nt.links.new(em.outputs[0],out.inputs[0])
def studio(source):
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=3 if source=='refs' else 5
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.render.film_transparent=True
    s.view_settings.view_transform='Standard'
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    s.camera=cam
    return s,cam
def preview(src='refs'):
    for n in names:
        road=n.startswith('road')
        size,z=(11,-.32) if road else (2,.92) if n=='post' else (.85,.03)
        renders(n,src,[(str(i),a,e,580 if road else 350,510 if road else 420,size if i==0 or not road else 9.6,z) for i,(a,e) in enumerate([(24,39),(0,85)] if road else [(0,6),(120,25)])])
if mode=='refs':preview()
def build(subset):
    import shapes,audit
    for n in subset:
        reset()
        print('Building',n)
        if n=='light':obj=shapes.light()
        elif n=='post':obj=shapes.beacon()
        else:
            import paving
            obj=paving.road(n)
        obj.emit(n)
        audit.one_sampler(n)
def props():
    for n in names[-2:]:
        size,z=(1.98,.92) if n=='post' else (.86,.03)
        renders(n,'out',[(str(i),a,e,630,820,size,z) for i,(a,e) in enumerate([(0,3),(148,24),(90,9),(45,45)])])
if mode=='props':
    build(names[-2:])
    props()
if mode=='roads':
    build(names[:4])
    preview('out')
def testgeo(subset):
    import bmesh
    from mathutils.bvhtree import BVHTree
    from inspect_ref import read
    for n in subset:
        verts=[]; inds=[]; vd={}; small=[];areas=[]
        for o,m,a,fs in read('out/'+n+'.glb'):
            for t in fs:
                tri=[]
                for v in t:
                    p=tuple(a['POSITION'][v].tolist())
                    if p not in vd:
                        vd[p]=len(verts)
                        verts.append(Vector((p[0],-p[2],p[1])))
                    tri.append(vd[p])
                inds.append(tri)
                u,v,w=[Vector(a['TEXCOORD_0'][i])*1024 for i in t]
                areas.append(abs((v-u).cross(w-u))/2)
                minedge=min((verts[i]-verts[j]).length for i,j in zip(tri,tri[1:]+tri[:1]))
                if minedge<.009999:small.append((minedge,[list(verts[p]) for p in tri]))
        tree=BVHTree.FromPolygons(verts,inds,all_triangles=True)
        cross=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(inds[i])&set(inds[j])]
        print(n,'intersect',len(cross),'short edges',len(small),'min uv area',min(areas),'zero',sum(x<.000001 for x in areas))
        for i,j in cross[:6]:
            print('CROSS',i,j,' '.join('%.3f %.3f %.3f'%tuple(verts[p]) for p in inds[i]+inds[j]))
        for item in small[:2]:print(item)
        from clearance import near
        contacts=near(verts,inds)
        print('close',len(contacts))
        for x in contacts[:2]:print(x)
        assert not (cross or small or contacts) and min(areas)>0
if mode=='cross':
    testgeo(names)
if mode=='review':
    for n in ['road0','roadHole']:
        renders(n,'out',[(str(i),a,e,1320,900,h,-.49) for i,(a,e,h) in enumerate([(18,28,10.6),(0,10,8.8),(90,13,9),(195,58,12.6)],start=2)])
def runview():
    reset()
    def add(n,x,y,z):
        bpy.ops.import_scene.gltf(filepath=str(ROOT/'out'/(n+'.glb')))
        for ob in bpy.context.selected_objects:ob.location=(x,y,z)
    for i,n in enumerate(['road0','road1','roadHole','road2','road0']):
        add(n,0,8*i,0)
        for x in [-3.52,3.52]:add('post',x,-3.28+8*i,.265)
        if i in [0,1,3]:
            for j in range(2):add('light',2*(1-i%3),8*i+3*j-1,.86)
    unlit()
    s,cam=studio('out')
    cam.data.lens=32
    s.render.resolution_x=1180;s.render.resolution_y=1080
    cam.location=(.10,-6.2,4.3)
    cam.rotation_euler=(Vector((0,3,0))-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(ROOT/'tmp'/'dusk.png')
    bpy.ops.render.render(write_still=True)
if mode=='game':runview()
def large():
    for n in names:
        if n.startswith('road'):
            vs=[('A',26,34,920,880,11,-.58),('B',-168,58,920,940,9.95,-.54)]
        elif n=='post':
            vs=[('A',-6,5,780,1120,1.966,.915),('B',151,23,780,1120,1.966,.915)]
        else:
            vs=[('A',-8,6,800,920,.883,.03),('B',147,34,800,920,.883,.03)]
        renders(n,'out',vs)
if mode=='sheet':large()
def ortho():
    for n in names:
        zoom=9.32 if n.startswith('road') else 2.08 if n=='post' else .9
        z=-.619 if n.startswith('road') else .912 if n=='post' else .03
        renders(n,'out', [('test'+str(i),a,0 if n!='light' else 4,410,410,zoom,z) for i,a in enumerate([0,90,180,270])])
if mode=='ortho':ortho()

def local_python(script):
    # Same installed Pillow and NumPy used for atlas assembly and sheet lettering.
    import subprocess,shutil
    py=shutil.which('python3')
    if not py or 'Blender' in py:py='/opt/homebrew/bin/python3'
    env=os.environ.copy()
    for k in ['PYTHONPATH','PYTHONHOME']:env.pop(k,None)
    subprocess.run([py,script],env=env,cwd=ROOT,check=True)
if mode=='testatlas':
    local_python('atlas.py')
if mode=='all':
    local_python('atlas.py')
    build(names)
    testgeo(names)
    large()
    local_python('sheet.py')
    local_python('audit.py')
    print('All assets verified')
