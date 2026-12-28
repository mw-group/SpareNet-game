import numpy as np,sys,os,hashlib,json,struct,math
from pathlib import Path
from collections import defaultdict,Counter
limits=dict(hut=2770,oto=2160,shed=1230,stall=2390,glass=1340,bath=1520,shrine=510,frame=490,site=440)
def load(file):
 b=Path(file).read_bytes()
 length=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+length])
 def buf(i):
  v=g['bufferViews'][i];k=v.get('byteOffset',0)+28+length
  return b[k:k+v['byteLength']]
 def get(i):
  a=g['accessors'][i]
  return np.frombuffer(buf(a['bufferView']),dtype={5126:'<f',5123:'<H',5125:'<I'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 meshes={};attrs=[]
 for n in g['nodes']:
  assert list(sorted(n))==['mesh','name']
  mesh=g['meshes'][n['mesh']]
  assert len(mesh['primitives'])==1
  p=mesh['primitives'][0];a=p['attributes']
  key=n['name'],mesh['name'],g['materials'][p['material']]['name']
  meshes[key]=get(a['POSITION'])[get(p['indices']).ravel()].reshape(-1,3,3)
  attrs.append([a,get(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else None])
 tri=np.concatenate(list(meshes.values())).astype(float)
 box=np.stack([tri.min((0,1)),tri.max((0,1))])
 return g,buf,attrs,tri,box,list(meshes)
def geometry(tri,report=0):
 tri=np.asarray(tri,dtype=np.float64)
 v,f=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
 f=f.reshape(-1,3)
 edges=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
 e,num=np.unique(np.sort(edges,1),axis=0,return_counts=True)
 A=tri[:,1]-tri[:,0];B=tri[:,2]-tri[:,0];N=np.cross(A,B);size=np.linalg.norm(N,axis=1)
 norms=N/(size[:,None]+1e-10)
 nbr=[set() for _ in v]
 for i,j in e:nbr[i].add(j);nbr[j].add(i)
 def shells(l):
  seen=set();count=[]
  for i,S in enumerate(l):
   if i in seen or not S:continue
   seen.add(i);p=[i];part=[]
   while p:
    q=p.pop();part.append(q)
    p.extend(l[q]-seen);seen.update(l[q])
   count.append(part)
  return count
 shells=shells(nbr)
 if report:
  print('tri',len(tri),'shells',len(shells),'boundaries',sum(num==1),'nonmanifold',sum(num>2),'degen',sum(size<1e-7),'UV')
  for i in np.where(size<1e-7)[0][:3]:print('degenerate',tri[i].round(3))
  if report==2:
   for i,j in e[num==1][:45]:print('boundary',v[i].round(3),v[j].round(3))
 # Triangle edge piercing tests excluding exact shared edges.
 lo,hi=tri.min(1)+.00001,tri.max(1)-.00001
 x,y=v[e[:,0]],v[e[:,1]]
 C,D=np.minimum(x,y),np.maximum(x,y)
 i,j=np.where((C[:,0,None]<hi[:,0])&(D[:,0,None]>lo[:,0])&(C[:,1,None]<hi[:,1])&(D[:,1,None]>lo[:,1])&(C[:,2,None]<hi[:,2])&(D[:,2,None]>lo[:,2]))
 def dp(a,b):return (a*b).sum(-1)
 d=y[i]-x[i];o=x[i]-tri[j,0]
 p=np.cross(d,B[j]);q=np.cross(o,A[j]);det=dp(p,A[j])
 a=dp(o,p)/(det+1e-15);b=dp(q,d)/(det+1e-15);t=dp(q,B[j])/(det+1e-15)
 hit=(abs(det)>1e-9)&(a>1e-4)&(b>1e-4)&(a+b<.9999)&(t>1e-4)&(t<.9999)
 if not report:
  assert not hit.any() and not (num>2).any()
 else:
  print(sum(hit),'piercings')
  for k in np.where(hit)[0][:14]:
   print((x[i[k]]+t[k]*d[k]).round(3),'vs',tri[j[k]].mean(0).round(3))
 return len(shells),sum(size<1e-7)
def compare(name,report=0):
 g,buf,attrs,tri,box,keys=load('out/'+name+'.glb')
 other=load('refs/'+name+'.glb')
 assert keys==other[-1],keys
 assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
 assert buf(g['images'][0]['bufferView'])==Path('tmp/palette.jpg').read_bytes()
 for a,uv in attrs:
  assert sorted(a)==['NORMAL','POSITION','TEXCOORD_0']
  assert uv.min()>=0 and uv.max()<=1
 assert not set(g)&{'animations','cameras','skins'}
 if report:print(name,box.round(4))
 n,d=geometry(tri,report)
 if not report:assert d==0 and len(tri)<=limits[name] and np.allclose(box,other[-2],atol=1e-5)
 return n,len(tri),keys,box,abs(box-other[-2]).max()
if __name__=='__main__':
 for name in sys.argv[1:] or limits:
  if Path('out/'+name+'.glb').is_file():compare(name,2 if 'edges' in sys.argv else 1)

def clearance(tri):
 # Screen for nearly parallel triangles less than 5 mm apart
 # with overlapping interiors when projected along their shared normal.
 a,b,c=tri.transpose(1,0,2)
 norm=np.cross(b-a,c-a)
 norm/=np.linalg.norm(norm,axis=1)[:,None]
 lo=tri.min(1);hi=tri.max(1)
 d=.004999
 I,J=np.where(np.triu((lo[:,0,None]<hi[:,0]+d)&(hi[:,0,None]>lo[:,0]-d)&(lo[:,1,None]<hi[:,1]+d)&(hi[:,1,None]>lo[:,1]-d)&(lo[:,2,None]<hi[:,2]+d)&(hi[:,2,None]>lo[:,2]-d),1))
 dot=(norm[I]*norm[J]).sum(1)
 keep=abs(dot)>.998
 I,J=I[keep],J[keep]
 n=(norm[I]+norm[J]*np.sign(dot[keep])[:,None])*.5
 keep=np.max(abs(np.einsum('ijk,ik->ij',tri[I]-tri[J],n)),axis=1)<d
 I,J,n=I[keep],J[keep],n[keep]
 u=tri[I];v=tri[J]
 axes=np.cross(np.concatenate([u-np.roll(u,1,axis=1),v-np.roll(v,1,axis=1)],axis=1),n[:,None,:])
 axes/=np.linalg.norm(axes,axis=2)[:,:,None]
 x=np.einsum('ijk,ilk->ijl',u,axes);y=np.einsum('ijk,ilk->ijl',v,axes)
 overlap=(np.minimum(x.max(1),y.max(1))-np.maximum(x.min(1),y.min(1))).min(1)
 return np.column_stack([I[overlap>1e-5],J[overlap>1e-5]])
