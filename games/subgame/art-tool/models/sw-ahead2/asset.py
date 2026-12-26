"""Source-preserving glTF I/O. Model calculations are in glTF metres (Y up, Z towards viewer)."""
import json,struct,copy,math
import numpy as np
from pathlib import Path
def read(path):
 f=Path(path).read_bytes()
 n=struct.unpack_from('<I',f,12)[0]
 return json.loads(f[20:20+n]),f[n+28:]
def raw(g,b,i):
 v=g['bufferViews'][i]
 return b[v.get('byteOffset',0):][:v['byteLength']]
def acc(g,b,i):
 a=g['accessors'][i]
 return np.frombuffer(raw(g,b,a['bufferView']),{5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
src,buf=read('refs/sw-ahead.glb')
joints=src['skins'][0]['joints']
idmap={src['nodes'][i]['name']:i for i in joints}
names=list(idmap)
parents={src['nodes'][c]['name']:name for name,i in idmap.items() for c in src['nodes'][i].get('children',[])}
I=np.eye(3)
def unit(v):return np.array(v)/np.linalg.norm(v)
def mat(q):
 x,y,z,w=unit(q)
 return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def rot(axis,deg):
 a=np.radians(deg*.5)
 return mat([*(unit(axis)*np.sin(a)),np.cos(a)])
X,Y,Z=I
def world(L):
 D={}
 for k in names:
  p,r=L[k];x,a=D.get(parents.get(k),(np.zeros(3),I))
  D[k]=(x+a@p,a@r)
 return D
base={k:(np.array(src['nodes'][i].get('translation',[0.,0.,0.])),mat(src['nodes'][i].get('rotation',[0,0,0,1]))) for k,i in idmap.items()}
rest=world(base)
def clips(g,b):
 return {a['name']:{(g['nodes'][c['target']['node']]['name'],c['target']['path']):acc(g,b,a['samplers'][c['sampler']]['output']) for c in a['channels']} for a in g['animations']}
old=clips(src,buf)
def sample(clip,t):
 D=base.copy()
 for (k,path),v in clip.items():
  a=v[int(t)].astype(float)
  if t%1:a+=(v[int(t)+1]-a)*(t%1)
  D[k]=(D[k][0],mat(a)) if path=='rotation' else (a,D[k][1])
 return D
initial=sample(old['talk'],0)
start=world(initial)
def mesh(g,b,i):
 p=g['meshes'][i]['primitives'][0]
 return tuple(acc(g,b,p['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'))+(acc(g,b,p['indices']).reshape(-1,3).astype(int),)
body,sword=[mesh(src,buf,i) for i in range(2)]
def skin(L,m=body,mask=slice(None)):
 w=world(L)
 palette=np.array([np.column_stack((r,p-r@rest[n][0])) for n,(p,M) in w.items() for r in [M@rest[n][1].T]])
 V,N,U,J,W,F=m
 return np.einsum('ni,nijk,nk->nj',W[mask],palette[J[mask]],np.column_stack((V[mask],np.ones(len(V[mask])))))
if __name__=='__main__':
 np.set_printoptions(precision=3,suppress=True)
 for k in names:
  print(k,'rest',rest[k][0],'talk',start[k][0])
  if k in ('handL','foreL','armL','fingersL','gripR','head'):print(rest[k][1],start[k][1],sep='\n')
 P=skin(initial)
 for k in ('handL','fingersL','legL','footL','shinL'):
  sel=body[3][:,0]==names.index(k)
  print(k,P[sel].min(0),P[sel].max(0))
 ids=np.where((body[2][:,0]*1024>699)&(body[2][:,0]*1024<744)&(body[2][:,1]*1024>979))[0]
 print('tips',ids,P[ids],body[0][ids])
 V,N,U,J,W,F=sword
 print('sword',V.shape,len(np.unique(V,axis=0)))
 pos=(V-rest['gripR'][0])@rest['gripR'][1]
 for i in np.unique(np.round(U[:,1]*1024,2)):
  sel=(np.round(U[:,1]*1024,2)==i)
  print(round(float(i),2),np.round(U[sel,0]*1024).astype(int),np.round(pos[sel]*1e3).astype(int).tolist())

# Only the old sword's three islands are repartitioned for the case.
rects={'lid':(822,516,196,248),'upper':(822,773,196,38),'lower':(822,820,196,38),
       'blade':(822,867,196,39),'rear':(891,972,84,46),'endA':(984,972,34,18),'endB':(984,999,34,19)}
# Millimetres, clockwise in lid space (y down), beginning on top strap.
corners=np.array([[21,0],[481,0],[500,17],[500,316],[478,340],[17,340],[0,324],[0,22]],float)
inset=np.array([[14,14],[486,14],[486,326],[14,326]],float)
# Each pair of edges plus the connecting bevel has a single shared UV chart.
spans=np.array([np.r_[0,np.cumsum(np.linalg.norm((np.roll(corners,-1,0)-corners)[s:s+4],axis=1))] for s in (0,4)])
def lidpos(x,y):return np.array([.30+x*.001,.340-y*.001,.09])
def chart(name,s,t):
 x,y,w,h=rects[name]
 return np.array([x+w*s,y+h*t])/1024

def luggage():
 import bpy,bmesh
 # Cut and ease both rims of one closed shell. No hidden lid, false bottom or separate rope cards.
 verts=[];polys=[];uvs=[]
 for q,z in [(inset,90),(corners,74),(corners,-76),(inset,-90)]:
  for x,y in q:verts.append((.30+x*.001,.34-y*.001,z*.001))
 for i in range(2):
  j=i*4
  def face(verts):
   if not i:verts=verts[::-1]
   polys.append(verts)
   uv=[]
   for k in verts:
    x,y,z=verts3[k]
    a=(x-.3)*2;b=1-y/.34
    uv.append(chart('rear',1-a,b) if i else chart('lid',b,1-a))
   uvs.append(uv)
  verts3=verts
  a,b=(0,4) if not i else (20,12)
  face([a,a+1,a+2]);face([a,a+2,a+3])
  for k in range(4):
   v=a+k;u=a+(k+1)%4
   m=b+2*k;n=m+1;r=b+(2*k+2)%8
   face([v,m,n]);face([v,n,u]);face([u,n,r])
  for k in range(4):
   m=4+j+k;n=4+(j+k+1)%8
   u,v=spans[i,k:k+2]/spans[i,4]
   for ids,xy in [([m,n,n+8],[(u,0),(v,0),(v,1)]),([m,n+8,m+8],[(u,0),(v,1),(u,1)])]:
    polys.append(ids)
    uvs.append([chart(['upper','lower'][i],s,t) for s,t in xy])
 me=bpy.data.meshes.new('case')
 me.from_pydata([(x,-z,y) for x,y,z in verts],[],polys)
 layer=me.uv_layers.new(name='UVMap')
 layer.data.foreach_set('uv',(np.array(uvs)*[1,-1]+[0,1]).astype('f').ravel())
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 assert all(e.is_manifold and e.calc_length()>.012 for e in bm.edges)
 assert bm.calc_volume(signed=True)>.028
 bm.to_mesh(me);bm.free();me.update()
 ob=bpy.data.objects.new('case',me);bpy.context.collection.objects.link(ob)
 ob.vertex_groups.new(name='root').add(list(range(len(verts))),1.,'REPLACE')
 uv=np.array([l.uv[:] for l in me.uv_layers.active.data])*[1,-1]+[0,1]
 keys=np.column_stack(([l.vertex_index for l in me.loops],uv))
 v,inv=np.unique(keys,axis=0,return_inverse=True)
 ids=v[:,0].astype(int)
 n=np.array([[a.normal.x,a.normal.z,-a.normal.y] for a in me.vertices])
 return np.array(verts)[ids],n[ids],v[:,1:],np.zeros((len(v),4)),np.tile([1,0,0,0],(len(v),1)),inv.reshape(-1,3)
def temper():
 # Retain every original pommel, hilt, guard, blade root and point vertex,
 # and the 425 mm section. Collapse only the two sets of redundant nick loops.
 V,N,U,J,W,F=sword
 x,y=(U*1024).T
 rings=sorted(set(y[y<930]))
 loop=[np.where(y==h)[0][np.argsort(x[y==h])] for h in rings]
 remap=np.arange(len(V))
 for k in (8,9,11,12,13):remap[loop[k]]=loop[10]
 F=remap[F]
 F=F[(np.diff(np.sort(F),axis=1)>0).all(1)]
 keep=np.unique(F)
 uv=[]
 for a,b in zip(x[keep],y[keep]):
  if b<930: uv.append(chart('blade',(b-516)/390,(a-822)/196))
  elif a<946:uv.append(chart('endA',(a-891)/49,(b-972)/46))
  else:uv.append(chart('endB',(a-951)/50,(b-972)/46))
 return V[keep],N[keep],np.array(uv),J[keep],W[keep],np.searchsorted(keep,F)

outpath='out/sw-ahead2.glb'
def export(ms,performance):
 g=copy.deepcopy(src);data=bytearray()
 g['accessors']=[];g['bufferViews']=[];g['meshes']=[];g['animations']=[]
 def view(blob):
  data.extend(b'\0'*(-len(data)%4))
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(blob)))
  data.extend(blob)
  return len(g['bufferViews'])-1
 def push(ar,kind,dtype=5126,bounds=False):
  ar=np.asarray(ar,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[dtype])
  a=dict(bufferView=view(ar.tobytes()),type=kind,componentType=dtype,count=len(ar))
  if bounds:a.update(min=ar.reshape(len(ar),-1).min(0).tolist(),max=ar.reshape(len(ar),-1).max(0).tolist())
  g['accessors'].append(a);return len(g['accessors'])-1
 push(acc(src,buf,0),'MAT4')
 for n,(V,N,U,J,W,F) in zip(('body','sword','case'),ms):
  attr=dict(POSITION=push(V,'VEC3',bounds=True),NORMAL=push(N,'VEC3'),TEXCOORD_0=push(U,'VEC2'),JOINTS_0=push(J,'VEC4',5121),WEIGHTS_0=push(W,'VEC4'))
  g['meshes'].append(dict(name=n,primitives=[dict(attributes=attr,indices=push(F.ravel(),'SCALAR',5123),material=0)]))
 g['nodes'][30]['children'].append(len(g['nodes']))
 g['nodes'].append(dict(name='case',mesh=2,skin=0))
 g['images'][0]['bufferView']=view(Path('tmp/ash.jpg').read_bytes())
 for clip,channels in [*old.items(),('count',performance)]:
  times=push(np.arange(len(next(iter(channels.values()))))/30,'SCALAR',bounds=True)
  c=dict(name=clip,channels=[],samplers=[])
  for (k,path),vs in channels.items():
   c['channels'].append(dict(target=dict(node=idmap[k],path=path),sampler=len(c['samplers'])))
   c['samplers'].append(dict(input=times,interpolation='LINEAR',output=push(vs,'VEC4' if path=='rotation' else 'VEC3')))
  g['animations'].append(c)
 data.extend(b'\0'*(-len(data)%4))
 g['buffers']=[dict(byteLength=len(data))]
 header=json.dumps(g,separators=(',',':')).encode()
 header+=b' '*(-len(header)%4)
 Path(outpath).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON')+header+struct.pack('<I4s',len(data),b'BIN\0')+data)
