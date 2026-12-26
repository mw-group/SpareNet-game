import bpy,os,sys,subprocess
sys.path.insert(0,os.getcwd())
for folder in ['out','tmp']:os.makedirs(folder,exist_ok=True)
from bake import *
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Vector,Quaternion
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def external(*args):
    subprocess.run(['/opt/homebrew/bin/python3',*args],check=True,env={k:v for k,v in os.environ.items() if not k.startswith('PYTHON')})
def interference(n,t,f,hp,wp,results):
    tri=hm[2]
    b=BVHTree.FromPolygons(hp.tolist(),tri.tolist(),all_triangles=True)
    for j,(q,m) in enumerate(zip(wp,wm)):
        a=BVHTree.FromPolygons(q.tolist(),m[2].tolist(),all_triangles=True)
        hits=b.overlap(a)
        for tag in set(tags[i] for i,_ in hits):
            if tag in ['handR','fingersR'] and j==0:continue
            results.setdefault(('bob' if j else 'cord',tag),[]).append(round(t,4))
    return b
def check():
    for n,(dur,*_) in clips.items():
        hits={}
        for t in np.linspace(0,dur,round(dur*100)+1):
            f=pose(n,t);p,d,s=flight(n,t,f)
            if s<.005:continue
            w,_=lineworld(p,d,s)
            hp=human.skin(humans(f),hm)
            wp=[weapon.skin(w,m) for m in wm]
            interference(n,t,f,hp,wp,hits)
        print(n,hits)
hm=human.mesh(0);wm=[weapon.mesh(i) for i in (1,2)]
tags=np.array([human.nodes[i]['name'] for i in human.j])[hm[3][hm[2]].mean(1).argmax(1)]
if 'check' in args:
    check()
    external('atlas.py')
def source_check():
    import model
    from mathutils.kdtree import KDTree
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=model.mesh(model.build(),'body')
    tree=KDTree(len(obj.data.vertices))
    for vert in obj.data.vertices:tree.insert(vert.co,vert.index)
    tree.balance()
    gap=max(tree.find((x,-z,y))[2] for x,y,z in hm[0])
    print('Reference control cage to skinned mesh',gap)
    assert gap<.00001

def produce():
    source_check()
    external('atlas.py')
    image=open('tmp/atlas.jpg','rb').read()
    hero=Package(human,image);cord=Package(weapon,image)
    for n in clips:
        ts=times(n)
        fs=[pose(n,t) for t in ts]
        cloth_motion(n,ts,fs)
        hd,ld=encode(n,ts,fs)
        hero.clip(n,ts,hd);cord.clip(n,ts,ld)
        print(n,len(ts))
    hero.write('out/sw-moves-plumb');cord.write('out/sw-line-moves')
def roundtrip():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=48
    for fn in ['sw-moves-plumb','sw-line-moves']:
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+fn+'.glb'),bone_heuristic='BLENDER')
    for arm in [o for o in scene.objects if o.type=='ARMATURE']:
        print(arm.name,len(arm.data.bones),[x.name for x in arm.animation_data.nla_tracks])
        arm.animation_data.action=None
        for tr in arm.animation_data.nla_tracks:
            tr.mute='light1' not in tr.name
    print('Imported action count',len(bpy.data.actions))
    assert len(bpy.data.actions)==18
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.light='FLAT';space.shading.color_type='TEXTURE'
                space.overlay.show_overlays=False
                space.region_3d.view_distance=4.2
                space.region_3d.view_location=Vector((0,-.45,.91))
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    scene.frame_set(0);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/plumb.blend'))
if 'check' not in args:
    if 'audit' not in args:produce()
    if 'quick' not in args:roundtrip()
if 'check' not in args and 'quick' not in args:
    import checkfile
    checkfile.inspect(interference)
    if 'spot' not in args:
        external('report.py')
        # Software unlit z-buffer for the strips. Use the same skinning,
        # interpolation, UVs and JPEG payload as the runtime GLBs.
        env=os.environ.copy();env['TMPDIR']=os.path.abspath('tmp')
        subprocess.run(['/usr/bin/clang','-O3','-shared','raster.c','-o','tmp/render.dylib'],env=env,check=True)
        external('sheet.py')
        external('exported.py','final')
