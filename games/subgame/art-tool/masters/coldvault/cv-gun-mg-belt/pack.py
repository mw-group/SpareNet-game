import pickle
def encode(vm):
 # Preserve the exact reference node transforms and inverse binds. World file only has one node.
 data=bytearray()
 doc={'asset':{'version':'2.0','generator':'Blender 5.1 / Canyon prop pipeline'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'bufferViews':[],'accessors':[],'materials':[{'name':'Burnished oxide','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2}}],'images':[],'textures':[]}
 def write(raw):
  data.extend(b'\0'*(-len(data)%4));views=doc['bufferViews']
  views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(raw)));data.extend(raw)
  return len(views)-1
 def acc(a,dim=None,dt='f',bounds=False):
  a=np.asarray(a,dtype=dt)
  if dim is None:dim={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[1 if a.ndim==1 else a.shape[1]]
  atr=dict(bufferView=write(a.tobytes()),componentType={'I':5125,'f':5126,'B':5121,'H':5123}[dt],count=len(a),type=dim)
  if bounds:atr.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
  doc['accessors'].append(atr);return len(doc['accessors'])-1
 for i,name in enumerate(['color','normal','orm']):
  doc['images'].append(dict(name=name,mimeType='image/jpeg',bufferView=write(open('tmp/'+name+'.jpg','rb').read())))
  doc['textures'].append({'source':i})
 groups=collections.defaultdict(list)
 if vm:
  doc['nodes']=g['nodes'][:49];doc['scenes'][0]['nodes'].append(0)
  doc['skins']=[dict(joints=g['skins'][0]['joints'],skeleton=0,inverseBindMatrices=acc(access(g,b,0),'MAT4'))]
  low,maps=pickle.load(open('tmp/low.pkl','rb'))
  for (_,label,group,w,v,f,n,m),u in zip(low,maps):groups['gun-'+label].append((group,v,f,n,u))
 else:
  from world_handle import fit_handle
  wr=fit_handle(pickle.load(open('tmp/world.pkl','rb')),*pickle.load(open('tmp/low.pkl','rb')))
  for c,v,f,n,u in wr:groups['w-mg-belt'].append(('gun',v,f,n,u))
 count=0
 for label,rows in groups.items():
  verts=[]
  for grp,v,f,n,u in rows:
   mtx=bind if vm else B
   p=v[f]*.001@mtx[:3,:3].T+mtx[:3,3]
   n=n@mtx[:3,:3].T
   n/=np.maximum(1e-10,np.linalg.norm(n,axis=2,keepdims=True))
   sel=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-12
   p,n,u=p[sel],n[sel],u[sel]
   a,bv=(p[:,1]-p[:,0]),(p[:,2]-p[:,0]);du=u[:,1]-u[:,0];dv=u[:,2]-u[:,0]
   T=(a*dv[:,1:2]-bv*du[:,1:2])[:,None,:]
   t=T-(T*n).sum(2,keepdims=True)*n
   tlen=np.linalg.norm(t,axis=2,keepdims=True)
   # fallback for collapsed UV edges on the distant model
   aux=np.cross(n,np.where(abs(n[:,:,0:1])<.7,[1,0,0],[0,0,1]))
   t=np.where(tlen<1e-12,aux,t)
   t/=np.maximum(1e-12,np.linalg.norm(t,axis=2,keepdims=True))
   u=u.copy();u[:,:,1]=1-u[:,:,1]
   verts.append(np.concatenate((p,n,t,np.ones((len(t),3,1)),u,np.full((len(t),3,1),names.index(grp))),2).reshape(-1,13))
  raw=np.vstack(verts).astype('f');raw[:,3:10]=raw[:,3:10].round(5)
  # Average the tangent along smooth shared edges on the same UV chart.
  key=np.ascontiguousarray(raw[:,[0,1,2,3,4,5,10,11,12]])
  _,unique,idx=np.unique(key,axis=0,return_index=True,return_inverse=True)
  idx=idx.reshape(-1);arr=raw[unique];avg=np.zeros((len(arr),3))
  np.add.at(avg,idx,raw[:,6:9])
  lengths=np.linalg.norm(avg,axis=1)
  arr[lengths>1e-7,6:9]=avg[lengths>1e-7]/lengths[lengths>1e-7,None]
  tn=arr[:,6:9];nn=arr[:,3:6]
  tn-=(tn*nn).sum(1,keepdims=True)*nn
  tn/=np.linalg.norm(tn,axis=1,keepdims=True)
  assert np.isfinite(arr).all()
  count+=len(idx)//3
  attrs={'POSITION':acc(arr[:,:3],bounds=True),'NORMAL':acc(arr[:,3:6]),'TANGENT':acc(arr[:,6:10]),'TEXCOORD_0':acc(arr[:,10:12])}
  node={'name':label,'mesh':len(doc['meshes'])}
  if vm:
   node['skin']=0;w=np.zeros((len(arr),4));jts=w.copy();w[:,0]=1;jts[:,0]=arr[:,12]
   attrs['JOINTS_0']=acc(jts,dt='B');attrs['WEIGHTS_0']=acc(w)
  indices=acc(idx.reshape(-1),dt='H' if len(arr)<65535 else 'I')
  doc['meshes'].append({'name':label,'primitives':[{'attributes':attrs,'indices':indices,'material':0}]})
  doc['scenes'][0]['nodes'].append(len(doc['nodes']));doc['nodes'].append(node)
 if vm:
  doc['animations']=[]
  for action,N in actions.items():
   anim=dict(name=action,samplers=[],channels=[])
   time=acc(np.arange(N+1)/30,bounds=True)
   frames=np.array([sample(action,f) for f in range(N+1)])
   for i in range(49):
    tr=frames[:,i] if not i else np.linalg.inv(frames[:,parents[i]])@frames[:,i]
    q=np.array([list(Matrix(a[:3,:3]).to_quaternion().normalized()) for a in tr])[:,[1,2,3,0]]
    for j in range(1,len(q)):
     if q[j]@q[j-1]<0:q[j]*=-1
    for path,vals in [('translation',tr[:,:3,3]),('rotation',q)]:
     anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
     anim['samplers'].append(dict(input=time,output=acc(vals),interpolation='LINEAR'))
   doc['animations'].append(anim)
 data.extend(b'\0'*(-len(data)%4));doc['buffers']=[dict(byteLength=len(data))]
 js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 fn='out/'+('vm' if vm else 'w')+'-mg-belt.glb'
 with open(fn,'wb') as out:
  out.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(data)+28,len(js),b'JSON'));out.write(js)
  out.write(struct.pack('<I4s',len(data),b'BIN\0'));out.write(data)
 print(fn,count,len(data))
encode(True);encode(False)
