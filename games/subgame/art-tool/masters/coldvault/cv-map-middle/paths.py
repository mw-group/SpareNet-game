"""Independent routing sanity check on the exported positions. python3 paths.py"""
from pathlib import Path
import json,struct
import numpy as np
b=Path('out/cv-map-middle.glb').read_bytes()
n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);plan=json.loads(Path('refs/plan.json').read_text())
def read(i):
 a=g["accessors"][i];v=g['bufferViews'][a['bufferView']]
 t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
 k={'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2}[a['type']]
 return np.frombuffer(b,dtype=t,offset=28+n+v['byteOffset'],count=a['count']*k).reshape(-1,k)
tri=[];cols=[]
for mesh in g['meshes']:
 for part in mesh['primitives']:
  attrs=part['attributes']
  ix=read(part['indices']).reshape(-1,3)
  tri.append(read(attrs['POSITION'])[ix]);cols.append(read(attrs['COLOR_0']))
faces=np.concatenate(tri);p=plan['player']
print('Triangles',len(faces),'colour min and max',np.min(np.vstack(cols)[:,:3]),np.max(np.vstack(cols)[:,:3]))
print('Meshes',[q['name'] for q in g['nodes']])
print('Images',len(g['images']),'Materials',[q['name'] for q in g['materials']])
print('Bounds',faces.min(axis=(0,1)),faces.max(axis=(0,1)))
# Use horizontal swept disks at floor+0.10 through head height on level runs.
# Check all vertices and sample thirds on all three edges and the face centroids.
data=[faces[:,k] for k in range(3)]+[faces.mean(axis=1)]
for frac in (1/3,2/3):
 for k in range(3):data.append(faces[:,k]*frac+faces[:,k-1]*(1-frac))
probes=np.vstack(data)
tested=set();offenders=[]
for path in plan['ways']:
 for u,v in zip(path['points'],path['points'][1:]):
  key=tuple(sorted((tuple(u),tuple(v))))
  if key in tested or u[1]!=v[1] or min(u[2],v[2])>10.4 or max(u[2],v[2])<-10.4:continue
  if min(u[0],v[0])>21.4:continue
  tested.add(key)
  lo=np.minimum(u,v)-[.35,-.10,.35];hi=np.maximum(u,v)+[.35,p['height'],.35]
  x,y,z=probes.T
  mask=(x>=lo[0])&(y>=lo[1])&(z>=lo[2])&(x<=hi[0])&(y<=hi[1])&(z<=hi[2])
  # The planned cross paths terminate exactly on a rising ramp. The
  # forward portion of the foot disk is on the surveyed walking slope.
  if path['name'].startswith('cross-') and v[0]==-4.5 and abs(v[2])==6.2:
   mask&=~((x>=-4.5)&(x<=1.5)&(abs(z)>=6.2-1e-6)&(abs(z)<=9.)&(y<=(x+4.5)*.5+.025))
  q=probes[mask][:,[0,2]]
  if len(q)==0:continue
  a,d=np.array(u)[[0,2]],np.array(v)[[0,2]]-np.array(u)[[0,2]]
  t=np.clip(((q-a)@d)/np.dot(d,d),0.,1.)
  w=np.linalg.norm(q-a-t[:,None]*d,axis=1)
  if w.min()<p['radius']-1.e-4:offenders.append((path['name'],u,v,round(float(w.min()),4),probes[mask][w.argmin()].round(2)))
print(len(tested),'distinct level route segments;',len(offenders),'clearance warnings')
for item in offenders[:12]:print(item)
