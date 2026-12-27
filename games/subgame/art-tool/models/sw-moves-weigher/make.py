"""Rebuild from refs/ in this directory.
  node blender.mjs make.py render
  python3 audit.py && python3 notes.py && python3 sheet.py
Optional three-camera contact prints:
  python3 proof.py review pass3 final
Bakes the controls on the joint transforms of the original Blender GLB.
Use 'check' for a collision pass only, 'render' to reimport and proof.
"""
import bpy,sys,os
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
sys.path.insert(0,os.getcwd())
from stage import *
from asset import read,write
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
path='out/sw-moves-weigher.glb'
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0
def bake():
    g,buf=read('refs/sw-weigher.glb')
    g['animations']=[]
    del g['accessors'][13:];del buf[g['bufferViews'][14]['byteOffset']:];del g['bufferViews'][14:]
    assert len(buf)==635920
    ids=dict(zip(src.names,src.ids))
    def accessor(values,kind):
        a=np.asarray(values,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    # Map world-space IK to local translations and quaternions in exact glTF bind axes.
    bind={}
    for n,r in zip(src.names,src.rest):
        u,d,w=np.linalg.svd(C@r[:3,:3]);bind[n]=u@w
    for name,d in lengths.items():
        extras=dict(dip=(22,28),tail=(22,28),round=(22,42),kick=(15,22)).get(name)
        fast=[] if not extras else np.arange(*extras,.125)
        ts=np.unique(np.r_[0,.125,np.arange(.5,d,.5),fast,d-.125,d,[t for t in [22.8,15.6] if t<d]])
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        source=accessor(ts/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[pose(name,t) for t in ts]
        for n,(parent,x,_) in bones.items():
            node=g['nodes'][ids[n]]
            if n=='root':
                channel(n,'rotation',[node['rotation']]*len(poses))
                channel(n,'translation',[(0,0,0)]*len(poses));continue
            rot=[];pos=[];prev=None
            for p in poses:
                R=bind[parent].T@p.r(parent).T
                q=Matrix(R@p.r(n)@bind[n]).to_quaternion()
                if prev and q.dot(prev)<0:q.negate()
                prev=q;rot.append((q.x,q.y,q.z,q.w))
                pos.append(R@(p.a(n)-p.a(parent)))
            channel(n,'rotation',rot)
            if np.max(abs(np.array(pos)-node.get('translation',[0,0,0])))>1e-5:channel(n,'translation',pos)
        print(name,len(ts),'linear keys,',len(anim['samplers']),'tracks')
    write(path,g,buf)

# Weld UV seams only in the audit. Distinguish the inside of the garment
# from the breast, so sleeve checks do not count their own shoulder seam.
_,inverse=np.unique(src.P.round(6),axis=0,return_inverse=True)
faces=src.f.tolist()
sets=list(map(set,inverse[src.f].tolist()))
groups=[src.names[i] for i in src.W[src.f].mean(1).argmax(1)]
def overlaps(p):
    tree=BVHTree.FromPolygons(p.tolist(),faces,all_triangles=True)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and sets[i].isdisjoint(sets[j])]
def report(a=None,step=1):
    import json
    hist={}
    for name,d in lengths.items():
        if len(args)>1 and name not in args:continue
        table=defaultdict(list)
        for t in np.arange(0,d+.01,step):
            p=a.sample(name,t) if a else skin(pose(name,t))
            for pair in set(' '.join(sorted((groups[i],groups[j]))) for i,j in overlaps(p)):
                table[pair].append(float(t))
        hist[name]=dict(table)
        print(name,' '.join('%s:%g..%g/%s'%(k,ts[0],ts[-1],len(ts)) for k,ts in sorted(table.items())))
    json.dump(hist,open('tmp/contacts.json','w'))
if 'check' in args:report()
else:
    bake()
    a=Asset(path)
    for n,(ts,data) in a.clips.items():
        err=max(np.max(abs(a.sample(n,t)-skin(pose(n,t)))) for t in np.linspace(0,lengths[n],13) if np.min(abs(ts-t))<.001)
        print(n,'max skin difference in mm',err*1000)
        assert err<.0001


def studio():
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    print('reimported',rig.name,[a.name for a in bpy.data.actions])
    assert set(a.name for a in bpy.data.actions)==set(lengths)

    assert set(b.name for b in rig.data.bones)==set(bones)
    assert len(bpy.data.actions)==13
    scene.view_settings.view_transform='Standard'
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_cavity=False
    scene.display.shading.show_shadows=False
    scene.display.shading.show_object_outline=False
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1900;scene.render.resolution_y=1360
    scene.world=bpy.data.worlds.new('Ground')
    scene.world.color=(.78,.78,.78)
    cam=bpy.data.cameras.new('Inspection');camera=bpy.data.objects.new('Inspection',cam)
    scene.collection.objects.link(camera)
    cam.type='ORTHO';cam.ortho_scale=16.5
    camera.location=(0,-23,0);camera.rotation_euler.x=pi/2;scene.camera=camera
    dg=bpy.context.evaluated_depsgraph_get()
    orig=[o for o in scene.objects if o.type=='MESH' and o.name in ('body','beam')]
    rig.animation_data.use_nla=False
    for mat in bpy.data.materials:
        if mat.node_tree:
            for n in mat.node_tree.nodes:
                if n.type=='TEX_IMAGE':mat.node_tree.nodes.active=n
    for j,(name,t,az) in enumerate([('notice',0,0),('notice',0,90),('notice',0,180),('notice',0,45),('dip',20,32),('tail',20,66),('round',21,-18),('kick',14,51),('dip',27,65),('tail',27,72),('kick',20,67),('die',86,53)]):
        act=next(a for a in bpy.data.actions if a.name.split('_')[0]==name or a.name==name)
        rig.animation_data.action=act
        rig.animation_data.action_slot=act.slots[0]
        scene.frame_set(t);bpy.context.view_layer.update()
        mesh=[bpy.data.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg) for ob in orig]
        R=Matrix.Rotation(radians(4),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
        pts=np.array([tuple(R@v.co)for m in mesh for v in m.vertices])
        c=(pts.min(0)+pts.max(0))/2
        for m in mesh:
            ob=bpy.data.objects.new('Study',m);scene.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation(Vector((4.09*(j%4-1.5),0,3.86*(1-j//4)))-Vector(c))@R
    for ob in orig:ob.hide_render=True
    scene.render.filepath=os.path.abspath('tmp/studio.png')
    bpy.ops.render.render(write_still=True)
if 'render' in args:studio()

def test_skin(a):
    import json
    result={}
    for name,(ts,data) in a.clips.items():
        rows=[]
        for t in ts:
            p=a.sample(name,t).tolist()
            def region(start,end):
                return BVHTree.FromPolygons(p,faces[start:end],all_triangles=True)
            trunk=region(412,772)
            limbs=region(932,2106)
            count=sum(1 for i,j in trunk.overlap(limbs) if sets[i+412].isdisjoint(sets[j+932]))
            if count:rows.append((t,count))
        result[name]=rows
        print('trunk vs limbs',name,len(ts),'samples',len(rows),'contacts',rows[:6],flush=True)
    json.dump(result,open('tmp/bvh.json','w'))
if 'fast' not in args and 'check' not in args:test_skin(a)
