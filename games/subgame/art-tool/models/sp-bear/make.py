"""Rebuild in the game workspace with node blender.mjs make.py.
Optional arguments: all for the motion contact sheets, proof for extra views,
clay for the unpainted cage. Cached passes are never needed for a full build.
"""
import bpy, sys,os, math,json,struct
import numpy as np
from mathutils import Matrix,Vector,Quaternion
from math import pi,cos,sin,exp,sqrt
os.chdir(os.path.dirname(os.path.realpath(__file__)))
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def glb(path):
 b=open(path,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[28+n:]
g,bin0=glb('refs/sp-moves.glb')
def acc(i,G=g,B=bin0):
 a=G['accessors'][i];v=G['bufferViews'][a['bufferView']]
 return np.frombuffer(B,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
names=[n['name'] for n in g['nodes']]
skin=g['skins'][0]
bones=[names[i] for i in skin['joints']]
C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
inv=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
rest=C@np.linalg.inv(inv)
def reset():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/sp-moves.glb'))
 for ob in list(bpy.context.scene.objects):
  if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
 return next(ob for ob in bpy.context.scene.objects if ob.type=='ARMATURE')

def stage(name):
 # The build stages share one scene, rest cage and animation table.
 path=name+'.py'
 with open(path,encoding='utf8') as source:
  exec(compile(source.read(),path,'exec'),globals())

stage('pose')
stage('sculpt')
stage('cage')
stage('view')
stage('paint')
stage('penetration')
stage('deliver')
stage('sheet')
stage('reload')
if 'proof' in args:
 grid(views,4,440,546,'tmp/proof.png',True)
if 'all' in args:
 for i in range(3):
  grid(samples[42*i:42*(i+1)],6,272,281,'tmp/all%d.png'%i,True)
