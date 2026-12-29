"""Transfer the sculpt by common surface coordinates. Blender supplies the Mikk frame."""
import bpy,numpy as np,subprocess,os
from pathlib import Path
def field(items,attr,n,dtype='f'):
 a=np.empty(len(items)*n,dtype)
 items.foreach_get(attr,a)
 return a.reshape((-1,n))
def data(ob):
 m=ob.data
 m.calc_tangents()
 xyz=field(m.vertices,'co',3)*1000
 indices=field(m.loops,'vertex_index',1,'i').ravel()
 uv=field(m.uv_layers.active.data,'uv',2)
 normals=field(m.corner_normals,'vector',3)
 tangent=field(m.loops,'tangent',3)
 sign=field(m.loops,'bitangent_sign',1)
 return np.column_stack((uv[:,0]*4096,(1-uv[:,1])*4096,xyz[indices],normals,tangent,sign)).astype('f')
def run(source,game):
 for obs,n in [(source,'high'),(game,'game')]:
  with open('tmp/'+n+'.dat','wb') as f:
   for ob in obs:data(ob).tofile(f)
 env=dict(os.environ,TMPDIR=os.path.abspath('tmp'),xcrun_nocache='1')
 subprocess.run(['clang++','-std=c++17','-O3','-ffast-math','-fmodules-cache-path='+os.path.abspath('tmp/cc'),'transfer.cpp','-o','tmp/transfer'],env=env,check=True)
 subprocess.run(['tmp/transfer'],check=True)
