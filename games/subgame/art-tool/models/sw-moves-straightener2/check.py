"""Re-open and skin the delivered binary, independent of Blender and its export settings."""
from motions import *
from collections import defaultdict
import struct,json
def rotation(q):
 x,y,z,w=unit(q)
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class GLB:
 def __init__(self,path):
  with open(path,'rb') as fp:
   magic,version,size,l,tag=struct.unpack('<4sIII4s',fp.read(20));assert magic==b'glTF' and version==2
   self.g=g=json.loads(fp.read(l));fp.read(8);self.buf=fp.read()
   assert size==len(self.buf)+l+28
  self.ns=g['nodes'];self.skin=g['skins'][0];self.ids={self.ns[i]['name']:i for i in self.skin['joints']}
  self.parent={j:i for i,n in enumerate(self.ns) for j in n.get('children',[])}
  self.inv=self.a(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  self.takes={};self.times={}
  for clip in g['animations']:
   n=clip['name'];ch={}
   for c in clip['channels']:
    s=clip['samplers'][c['sampler']];assert s['interpolation']=='LINEAR'
    t=self.a(s['input']).ravel();k=self.a(s['output']);assert len(k)==len(t)
    times=np.round(t.astype(float)*120)/4
    assert np.max(abs(t*30-times))<.0001 and (np.diff(times)>0).all()
    if n in self.times:assert np.array_equal(times,self.times[n])
    self.times[n]=times
    ch[c['target']['node'],c['target']['path']]=k
   self.takes[n]=ch
 def a(self,i):
  a=self.g['accessors'][i];tp={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
  n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
  bv=self.g['bufferViews'][a['bufferView']]
  return np.frombuffer(self.buf,dtype=tp,offset=bv.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*n).reshape(-1,n)
 def meshes(self):
  self.names=list(self.ids)
  self.pts=[];self.tris=0;self.shells=0
  for mesh in self.g['meshes']:
   pr=mesh['primitives'][0];att=pr['attributes']
   p,j,w=[self.a(att[k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
   f=self.a(pr['indices']).reshape(-1,3)
   _,ix=np.unique(p,axis=0,return_inverse=True)
   adj=defaultdict(set)
   for i,b,c in ix.ravel()[f]:
    adj[i].update((b,c));adj[b].update((i,c));adj[c].update((i,b))
   seen=set()
   for i in adj:
    if i in seen:continue
    self.shells+=1;seen.add(i);queue=[i]
    for key in queue:
     for b in adj[key]-seen:queue.append(b);seen.add(b)
   self.tris+=len(f)
   W=np.zeros((len(p),len(self.names)))
   np.add.at(W,(np.arange(len(p))[:,None],j),w)
   self.pts.append((np.c_[p,np.ones(len(p))],W,np.array(self.names)[W.argmax(1)]))
 def skinframe(self,ch,t):
  cache={}
  def joint(i):
   if i in cache:return cache[i]
   n=self.ns[i]
   def get(k,df):
    if (i,k) not in ch:return np.asarray(n.get(k,df),float)
    return np.asarray(ch[i,k][t],float)
   A=np.eye(4);A[:3,:3]=rotation(get('rotation',[0,0,0,1]))*get('scale',[1,1,1]);A[:3,3]=get('translation',[0,0,0])
   if i in self.parent:A=joint(self.parent[i])@A
   cache[i]=A;return A
  tr=np.stack([joint(i) for i in self.skin['joints']])@self.inv
  p={self.ns[i]['name']:Rx(90)@cache[i][:3,3] for i in self.skin['joints']}
  R={n:Rx(90)@a[:3,:3]@Rx(-90) for n,a in zip(self.names,tr)}
  points=[]
  for pts,w,labels in self.pts:
   M=(w@tr[:,:3,:].reshape(len(self.names),12)).reshape(-1,3,4)
   points.append(np.einsum('ijk,ik->ij',M,pts)@Rx(90).T)
  return p,R,points
def ang(a,b):return float(np.degrees(np.arccos(np.clip(unit(a)@unit(b),-1.,1.))))
def run():
 f=GLB('out/sw-moves-straightener2.glb');src=GLB('refs/sw-straightener.glb')
 assert list(f.takes)==list(lengths)
 for key in src.g.keys()-{'animations','accessors','buffers','bufferViews'}:assert f.g[key]==src.g[key]
 assert f.g['accessors'][:13]==src.g['accessors'][:13] and f.g['bufferViews'][:14]==src.g['bufferViews'][:14]
 assert f.buf[:669092]==src.buf[:669092]
 f.meshes();idx=f.pts[0][-1]
 print('static bytes identical',f.tris,f.shells,'shells',len(f.ids),'bones')
 def end(n,i=0):return {k:v[i] for k,v in f.takes[n].items()}
 idle={k:v[0] for k,v in src.takes['idle'].items()};upright={k:v[0] for k,v in src.takes['idle2'].items()}
 down=end('open',-1)
 stats={};hits={};leans={};elbows=[];knees=[];wrists=[];allgaps=[];roots=[];total=0;cut=[];seams=[]
 for n,N in lengths.items():
  ts=f.times[n];assert np.array_equal(ts,times_for(n))
  whole=np.flatnonzero(ts%1==0)
  ch={key:v[whole] for key,v in f.takes[n].items()};total+=N+1
  assert set(ch)==set(idle)
  for (j,path),v in ch.items():
   assert len(v)==N+1
   if path=='rotation':
    assert np.max(abs(np.linalg.norm(v,axis=1)-1))<1e-5
    assert (v[:-1]*v[1:]).sum(1).min()>=0
   assert np.array_equal(v[0],v[1]) and np.array_equal(v[-1],v[-2])
  first=down if n.endswith('rise') or n=='killed' else upright if n.startswith('up-') else idle
  last=down if n in ('killed','open') else upright if n=='stand' or n.startswith('up-') else idle
  for at,ref in [(0,first),(-1,last)]:
   if n=='die' and at<0:continue
   for key,v in ch.items():cut.append(np.max(abs(v[at]-ref[key])))
  if first is last and n!='die':
   for key,v in ch.items():
    seams.append(max(abs(v[0]-v[-1]).max(),abs(v[-1]-v[-2]-v[1]+v[0]).max()))
  soles={j:[] for j in sides};stamps={j:[] for j in sides}
  grip=[];gaps=[];path=[];bodymin=[];barmin=[];pred=[];bob=[];edge=[];toe=[]
  previous={};snap={}
  for t in range(N+1):
   p,R,(m,r)=f.skinframe(ch,t)
   g=pose(n,t if t not in (1,N-1) else 0 if t==1 else N)
   pred.append(max(np.linalg.norm(p[j]-g.p[j]) for j in Bones))
   roots.append(np.linalg.norm(p['root']))
   bodymin.append(m[:,2].min());barmin.append(r[:,2].min())
   if 'brace' in n and t in (14,23,31,32):
    leans[n,t]=float(np.degrees(np.arctan2(R['chest'][0,2],R['chest'][2,2])))
   path.append(p['foreR' if n.startswith('up-') else 'foreL'])
   bob.append(ang(p['bob2']-p['bob1'],-Z))
   if t==N and n=='open':
    breast=p['chest']+R['chest']@V(0,-.18,.21);knee=m[idx=='shinR',2].min();palm=m[np.isin(idx,['fingersL','thumbL','handL']),2].min()
   if t==N and n=='die':
    landed=(r[:,2].min(),r[:,2].max(),ang(R['ruler'][:,2],-Y))
   for j,s in sides.items():
    a,b,c=(p[k+j] for k in ('arm','fore','hand'))
    elbows.append(ang(b-a,c-b));wrists.append(ang(c-b,R['hand'+j]@(B('hand'+j)-B('fore'+j))))
    a,b,c=(p[k+j] for k in ('leg','shin','foot'))
    knees.append(ang(b-a,c-b))
    assert np.dot(np.cross(b-a,c-b),R['leg'+j]@X)>0
    # Sample every vertex of the rigid boot sole at each planned lock.
    rest=f.pts[0][0][:,1];pts=m[(idx=='foot'+j)&(rest<.012)]
    soles[j].append(pts)
    stamps[j].append(np.r_[g.p['foot'+j],g.r['foot'+j].ravel()])
    if n=='die' and 77<=t<=99:
     foot=m[idx=='foot'+j]
     if j in previous:
      q=previous[j];sel=(q[:,2]<.003)&(foot[:,2]<.003)
      if sel.any():toe.append(np.linalg.norm((q-foot)[sel,:2],axis=1).max())
     previous[j]=foot
    if j in g.holds or (j=='R' and getattr(g,'edge',False)):
     if j in g.holds:
      target=p['ruler']+R['ruler']@V(s*.163,.156,g.holds[j])
      grip.append(np.linalg.norm(target-p['hand'+j]))
     pts=m[np.isin(idx,['fingers'+j,'thumb'+j,'hand'+j])]
     xy=((pts-p['ruler'])@R['ruler'])[:,:2]
     # Distance to the actual octagonal cross section, including both edge chamfers.
     poly=np.array([[-.100,-.030],[.106,-.030],[.120,-.016],[.120,.016],[.106,.030],[-.100,.030],[-.120,.016],[-.120,-.016]])
     d=np.roll(poly,-1,axis=0)-poly;v=xy[:,None,:]-poly
     a=np.clip((d*v).sum(2)/(d*d).sum(1),0,1)
     gap=np.linalg.norm(v-a[:,:,None]*d,axis=2).min();gaps.append((float(gap),t,j))
  slip=0
  for j in sides:
   xyz=np.asarray(soles[j]);st=np.stack(stamps[j])
   breaks=np.r_[0,np.flatnonzero(np.linalg.norm(np.diff(st,axis=0),axis=1)>1e-7)+1,N+1]
   for a,b in zip(breaks,breaks[1:]):
    if b-a>=2:
     slip=max(slip,np.linalg.norm(np.ptp(xyz[a:b],axis=0),axis=1).max())
  if 'brace' in n:
   v=np.linalg.norm(np.diff(path,axis=0),axis=1)*30;i=v.argmax()
   path=np.stack([f.skinframe(f.takes[n],j)[0]['foreR' if n.startswith('up-') else 'foreL'] for j in range(len(ts))])
   v=np.linalg.norm(np.diff(path,axis=0),axis=1)*30/np.diff(ts);i=v.argmax()
   hits[n]=((float(ts[i]),float(ts[i+1])),v[i],(ts[i]+ts[i+1])/60)
  if n=='die':toeslip=max(toe,default=0)
  stats[n]=np.array([min(bodymin),min(barmin),slip,max(grip,default=0),max(gaps)[0],max(pred)])*1000
  allgaps.extend(gaps)
  print(n,stats[n].round(4),'gap',max(gaps)[1:],'bob',round(max(bob),2))
 inter=between(f)
 print('between',inter)
 print('checks',total,'seams',max(seams),'cut',max(cut),'root',max(roots),'elbows',min(elbows),max(elbows),'knees',min(knees),max(knees),'wrist',max(wrists),'toe step',toeslip,'landed',landed,'open',breast,knee,palm,'peak',hits)
 return locals()

def between(f):
 # At the midpoint the normalized quaternion sum is exactly shortest-path slerp.
 worst=[0.]*4;count=0
 for n,N in lengths.items():
  ts=f.times[n];source=f.takes[n]
  mid={k:(v[:-1].astype(float)+v[1:])*.5 for k,v in source.items()}
  def ctrl(t):return pose(n,0 if t==1 else N if t==N-1 else t)
  a=ctrl(0)
  for i,t in enumerate(ts[1:]):
   b=ctrl(t)
   for table,key,left,right in [(mid,i,a,b)]+([(source,i+1,b,b)] if t%1 else []):
    p,R,(body,rule)=f.skinframe(table,key);count+=1
    worst[0]=min(worst[0],body[:,2].min());worst[1]=min(worst[1],rule[:,2].min())
    for j,s in sides.items():
     foot='foot'+j
     if np.linalg.norm(left.p[foot]-right.p[foot])<1.e-6 and np.linalg.norm(left.r[foot]-right.r[foot])<1.e-6:
      sel=(f.pts[0][2]==foot)&(f.pts[0][0][:,1]<.012)
      rest=f.pts[0][0][sel,:3]@Rx(90).T
      target=(rest-B(foot))@left.r[foot].T+left.p[foot]
      worst[2]=max(worst[2],np.linalg.norm(body[sel]-target,axis=1).max())
     if j in left.holds and j in right.holds:
      rel=R['ruler'].T@(p['hand'+j]-p['ruler'])
      worst[3]=max(worst[3],np.linalg.norm(rel[:2]-[s*.163,.156]))
   a=b
 return [count]+[float(x)*1000 for x in worst]
def report(d):
 stats=d['stats'];hits=d['hits'];leans=d['leans']
 with open('tmp/hits.json') as fp:collisions=json.load(fp)
 trunk=[]
 for n,res in collisions.items():
  for k,ts in res['tags'].items():
   if k.startswith('coat-') and k.split('-')[-1][:-1] in ('legs','sleeve','hands'):trunk.append((n,k,len(ts)))
 worst=np.array(list(stats.values()))
 print('limb vs trunk',trunk,'lean',leans)
 assert max(d['seams'])<1e-6 and max(d['cut'])<1e-6 and max(d['roots'])<1e-6
 assert all(.90<=hit[2]<=1.05 for hit in hits.values())
 assert worst[:,0].min()>-15 and worst[:,1].min()>-10 and worst[:,2].max()<20
 assert worst[:,3:5].max()<10 and worst[:,5].max()<.1
 with open('out/notes.md','w',encoding='utf8') as out:
  def line(s=''):print(s,file=out)
  line('# The Straightener · Body')
  line()
  line(f"{d['f'].tris:,} triangles · one embedded 1024 × 1024 Base Color JPEG · {d['f'].shells} connected shells after welding UV seams (figure, staff, plumb line and ruler).")
  line()
  line('The accepted mesh, skin, materials, atlas, hierarchy and rest transforms are unchanged. The first 669,092 bytes of the BIN chunk match the source exactly. Only the 16 requested animations are present.')
  line()
  line('## Playback checks')
  line()
  line(f"Reskinned all {d['total']:,} samples including endpoints. Linear keys at 30 fps on all 36 bones. Maximum root displacement {max(d['roots'])*1000:.3f} mm. Pose joins, loop closure and one-frame velocity mismatch are all zero. Maximum baked joint error against IK is {worst[:,5].max():.4f} mm.")
  line()
  line('No game travel interval is specified. The retreat in both long looks uses two local steps each way. Slip is the largest range of a sole vertex per continuous plant. During the final roll onto the toes, the maximum movement between adjacent grounded samples is %.3f mm.'%(d['toeslip']*1000))
  line()
  line('| Take | Seconds | Sole slip mm | Lowest body mm | Lowest rule mm | Grip gap mm |')
  line('|---|---:|---:|---:|---:|---:|')
  for n,N in lengths.items():
   a,b,s,h,g,_=stats[n]
   line(f'| {n} | {N/30:.2f} | {s:.3f} | {min(0.,a):.2f} | {min(0.,b):.2f} | {g:.2f} |')
  line()
  ct,lo,rule,plant,grip=d['inter']
  line(f"Also sampled {ct:,} extra poses at subframe keys and halfway between every pair of keys. Worst values were {plant:.2f} mm sole displacement, {grip:.2f} mm lateral grip error, {abs(lo):.2f} mm body penetration below ground and {abs(rule):.2f} mm ruler penetration.")
  line()
  line('Grip gap measures the nearest hand vertex to the bevelled ruler during each hold, including the light fingertip contact in the kneel. The maximum wrist target error for a full grip is %.4f mm. The ruler is rigid throughout.'%worst[:,3].max())
  line()
  for n,(i,v,time) in hits.items():
   line(f"- `{n}` holds {abs(leans[n,14]):.1f}° to {abs(leans[n,23]):.1f}° away, then leans {abs(leans[n,32]):.1f}° into the hit. Peak elbow speed {v:.2f} m/s between frames {i[0]:g} and {i[1]:g}, centred at {time:.3f} s.")
  line()
  line('Knee flexion %.1f–%.1f°, elbow flexion %.1f–%.1f°, wrist deflection up to %.1f°. Both IK chains use a fixed bend side. The knee hinge sign stays positive. '%(min(d['knees']),max(d['knees']),min(d['elbows']),max(d['elbows']),max(d['wrists']))+('Across all frames the triangle checks found zero limb crossings through the trunk.' if not trunk else 'Limb and trunk surface contacts by frame count '+str(trunk)))
  line()
  line('In `open`, the breast is %.3f m high and %.3f m forward. Knee and supporting hand clear the floor by %.1f and %.1f mm. In `die`, the fallen ruler ends %.1f° from parallel to the forward axis.'%(d['breast'][2],-d['breast'][1],1000*d['knee'],1000*d['palm'],d['landed'][2]))
  line()
  line('## Limitations')
  line()
  line('The painted lips have no independent rig control. The spoken beats use small chin movements. The coat lining intersects the legs in deep folds, and there is local pinching at the cuffs and collar. The needle is an off-screen sightline high on his right.')
if __name__=='__main__':report(run())
