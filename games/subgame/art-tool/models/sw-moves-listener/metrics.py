import numpy as np
from motion import *
from asset import Asset,path
from collections import defaultdict
def point(m,palette,bone,p):
 mat=palette[m.bones.index(bone)]
 return mat[:3]@np.r_[p[[0,2,1]],1000.]
def aligned(m,palette,bone,p):
 return point(m,palette,bone,p)[[0,2,1]]
def geometry(m):
 # Merge only copies at UV seams for topological and intersection tests.
 _,keep,ids=np.unique(m.P,axis=0,return_index=True,return_inverse=True)
 faces=ids[m.F]
 adj=defaultdict(set);orient=set()
 for a,b,c in faces:
  for u,vv in [(a,b),(b,c),(c,a)]:
   assert (u,vv) not in orient
   orient.add((u,vv));adj[u].add(vv)
 assert all((vv,u) in orient for u,vv in orient)
 seen={0};queue=[0]
 for j in queue:
  for l in adj[j]-seen:queue.append(l);seen.add(l)
 assert len(seen)==len(keep)
 return keep,faces
def timesfor(n):
 return sorted(set(np.arange(0,clips[n],.25))|set(samples(n))| (set(np.arange(39.6,42,.05).round(3)) if n=='knock' else set()))
def report(m,source):
 from flex import overlap
 keep,faces=geometry(m)
 foot=(m.P[:,2]==0)&(m.P[:,1]>500)
 wall=(m.mix[:,0]==1)
 def bindings(model):
  return {n:q for n,q in model.g.items() if n not in ['buffers','accessors','bufferViews','animations']}
 static_end=source.g['bufferViews'][8]['byteOffset']
 assert bindings(m)==bindings(source) and m.buf[:static_end]==source.buf[:static_end]
 assert source.g['accessors'][:7]==m.g['accessors'][:7] and source.g['bufferViews'][:8]==m.g['bufferViews'][:8]
 assert list(m.times)==list(clips)
 home=source.frame('listens',0)
 out={}
 for n,length in clips.items():
  assert np.allclose(m.times[n],samples(n),atol=.00002)
  d=m.data[n]
  for b in m.j:
   r=d[b,'rotation']
   assert np.all(np.abs(np.linalg.norm(r,axis=1)-1)<1e-5) and np.all(np.sum(r[1:]*r[:-1],axis=1)>0)
   assert np.isfinite(d[b,'translation']).all()
  assert (d[m.idx['root'],'translation']==0).all()
  assert (d[m.idx['root'],'rotation']==[0,0,0,1]).all()
  times=timesfor(n)
  log=defaultdict(list);bad=[]
  last=None
  for t in times:
   pal=m.palette(n,t)
   p=m.deform(pal)
   def at0(b,z=None):return aligned(m,pal,b,z if z is not None else roles[b][1])
   log['floor'].append(min(p[:,2]))
   log['slip'].append(norm(p[foot]-home[foot],axis=1).max())
   log['wall'].append(norm(p[wall]-home[wall],axis=1).max())
   log['ear'].append(norm(p[m.mix[:,m.bones.index('ear')]>.99]-home[m.mix[:,m.bones.index('ear')]>.99],axis=1).max())
   log['knob'].append(at0('handR',knob))
   a,e,w,h=at0('armR'),at0('foreR'),at0('handR'),at0('handR',knob)
   l,k,f=at0('legR'),at0('shinR'),at0('footR')
   log['elbow'].append(angle(e-a,w-e))
   log['knee'].append(angle(k-l,f-k))
   log['wrist'].append(angle(w-e,h-w))
   log['fingers'].append(angle(h-w,at0('fingersR',tip)-at0('fingersR')))
   poles=[unit(np.cross(e-a,w-e)),unit(np.cross(k-l,f-k))]
   if last is not None:log['pole'].append(max(angle(r,s) for r,s in zip(poles,last)))
   last=poles
   pairs=overlap(p[keep],faces)
   if pairs:
    bad.append((t,len(pairs),sorted({tuple(m.bones[j] for j in np.argmax(m.mix[keep][faces[a]],axis=1)) for pair in pairs for a in pair})[:3]))
  for k,vv in log.items():log[k]=np.array(vv)
  print(n,len(times),'minZ',round(log['floor'].min(),5),'max slip',round(log['slip'].max(),5),'wall',round(log['wall'].max(),5),'ear',round(log['ear'].max(),4))
  print('ranges',[(k,np.round([log[k].min(),log[k].max()],2)) for k in ['elbow','knee','wrist','fingers','pole']])
  print(len(bad),bad[:7],flush=True)
  log['bad']=bad;log['times']=np.array(times)
  out[n]=log
 return out
if __name__=='__main__':report(Asset(path),Asset())
