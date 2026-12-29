"""Build the Canyon Station shotgun pair, illustrated sheet and event notes.
Run with node blender.mjs make.py from this directory. No add-ons are required.
Additional proof modes include proof, hands, grip, sight, geometry, sweep and test.
"""
import os,sys,math,bpy,struct,json,numpy as np
from mathutils import Matrix as M, Vector as V, Quaternion as Q
from math import *
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def readglb(path):
    b=open(path,'rb').read()
    l=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+l]),b[28+l:]
def arr(g,b,i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]
    return np.frombuffer(b,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
g,b=readglb('refs/vm-rifle-carbine.glb')
a,d=readglb('refs/arms-police.glb')
def trs(t,r):
    return M.Translation(t) @ Q([r[3],*r[:3]]).to_matrix().to_4x4()
T=M.Rotation(pi/2,4,'X')
def bones(g,b,act=None,f=0):
    n=g['nodes'][:49]
    local=[dict(x) for x in n]
    if act:
        anim=next(x for x in g['animations'] if x['name']==act)
        for c in anim['channels']:
            s=anim['samplers'][c['sampler']]
            local[c['target']['node']][c['target']['path']]=arr(g,b,s['output'])[f]
    world=[trs(x.get('translation',(0,0,0)),x.get('rotation',(0,0,0,1))) for x in local]
    world[0]=T@world[0]
    for i,x in enumerate(n):
        for j in x.get('children',[]):world[j]=world[i]@world[j]
    return world
def vec(v): return np.array(v).round(4)
base=bones(a,d)
B=M.Rotation(pi,4,'Z')
ref=M.Translation(base[38].translation)@B@M.Rotation(.207,4,'Z')@M.Rotation(.027,4,'X')
assert np.allclose(np.array(base),np.array(bones(g,b)),atol=1e-6)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
def include(filename):exec(compile(open(filename+'.py').read(),filename+'.py','exec'),globals())
include('shapes')
bpy.ops.wm.read_factory_settings(use_empty=True)
if 'quick' not in argv: high=build(2)
vm=build(1)
wm=build(0)
if 'checkgeo' in argv:
    include('motion')
    include('examine')
    sys.exit(0)
if 'quick' not in argv:
    include('bakehd')
    transfer()
if 'bakeonly' in argv:sys.exit(0)
include('finish')
if 'quick' not in argv or 'paint' in argv:texture()
include('stage')
include('motion')
include('gloves')
if 'geometry' in argv or not argv:include('examine')
if 'sweep' in argv:include('sweep')
if not argv or 'sheet' in argv or 'studio' in argv:include('surf')
include('package')
if 'pack' in argv or not argv:
    pack()
    include('notes')
if 'sheet' in argv or not argv:
    include('board')
    sheet()
if 'test' in argv:
    for name,s in bake().items():
        q=s[:,:38,3:]
        steps=2*np.degrees(np.arccos(np.clip(np.sum(q[1:]*q[:-1],axis=-1),-1,1)))
        fi,bi=np.unravel_index(steps.argmax(),steps.shape)
        print(name,'fastest',round(float(steps.max()),2),fi,a['nodes'][bi]['name'])
if 'readback' in argv:
    # Smoke test with Blender's own glTF importer, independently from the packer.
    im=bpy.data.images.load(os.path.abspath('out/sheet.png'))
    assert im.size[0]==1600
    im.scale(1040,round(1040*im.size[1]/im.size[0]))
    im.filepath_raw=os.path.abspath('tmp/view.png')
    im.save()
    for prefix in ('vm','w'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        path=os.path.abspath('out/'+prefix+'-shotgun-pump.glb')
        bpy.ops.import_scene.gltf(filepath=path,disable_bone_shape=True)
        meshes=[x for x in bpy.context.scene.objects if x.type=='MESH']
        rigs=[x for x in bpy.context.scene.objects if x.type=='ARMATURE']
        print(prefix,len(meshes),'objects',sum(len(m.data.polygons) for m in meshes),'triangles',len(rigs),'armatures',len(bpy.data.actions),'actions')
        if prefix=='vm':
            assert len(rigs)==1 and len(rigs[0].data.bones)==49
            assert len(bpy.data.actions)==12 and all(m.name.startswith('gun-') for m in meshes)
        else:
            assert len(rigs)==0 and len(meshes)==1
            print('world dimensions',vec(meshes[0].dimensions))
