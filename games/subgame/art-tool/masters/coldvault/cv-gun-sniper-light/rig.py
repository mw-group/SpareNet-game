# Build GLB buffers directly so even bone order and bind matrices survive a round trip.
import inspectref as ref,pickle,copy
def loadref():
 ref.g,ref.data=ref.read('refs/vm-rifle-carbine.glb')
loadref()
nodes=ref.g['nodes'][:49]
parents={i:j for j,n in enumerate(nodes) for i in n.get('children',[])}
ibm=ref.arr(0).copy()
B=[Matrix(a.reshape(4,4).T).inverted() for a in ibm]
V=Vector
X,Y,Z=[V(v) for v in ((1,0,0),(0,1,0),(0,0,1))]
def T(*v):return Matrix.Translation(V(v)*.001)
def R(ax,deg):return Matrix.Rotation(radians(deg),4,ax)
eye=Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
origin=B[38].translation
direction=B[47].translation-origin
G=Matrix.Translation(origin)@eye@R('Z',degrees(atan2(direction.x,direction.z)))
Gin=G.inverted()
actions={}
def decode(a):
 channels={(s['target']['node'],s['target']['path']):ref.arr(a['samplers'][s['sampler']]['output']) for s in a['channels']}
 seq=[]
 for t in range(len(channels[0,'translation'])):
  A=[]
  for i in range(49):
   q=channels[i,'rotation'][t]
   M=Quaternion((q[3],*q[:3])).normalized().to_matrix().to_4x4()
   M.translation=V(channels[i,'translation'][t])
   A.append(A[parents[i]]@M if i else M)
  seq.append(A)
 return seq
for anim in ref.g['animations']:actions[anim['name']]=decode(anim)
def ease(a,b,t):
 f=min(1,max(0,(t-a)/(b-a)));return f*f*(3-2*f)
def envelope(a,b,c,d,t):return ease(a,b,t)*(1-ease(c,d,t))
def rigged(A):
 return A[38]@B[38].inverted()@G
correction=eye@T(0,234,-139)@rigged(actions['aim-idle'][0]).inverted()
def pose(clip,t):
 empty=clip=='reload-empty'
 if empty:
  # keep left hand supported while right hand cycles after magazine change
  base='reload';f=min(t,72)
 elif clip=='bolt':base='idle';f=0
 else:base=clip;f=t
 S=actions[base][f];A=[k.copy() for k in S]
 gun=rigged(S)
 if clip.startswith('aim'):
  gun=Matrix.Identity(4).lerp(correction,ease(0,6,t) if clip=='aim-in' else 1)@gun
 if 'fire' in clip:
  q=envelope(0,2,2,11,t)
  gun=gun@T(0,-12*q,1.5*q)@R('X',q*1.25)
 if base in ['draw','away']:
  q=(1-ease(0,12,t)) if base=='draw' else ease(5,12,t)
  gun=gun@T(0,0,-106*q)@R('X',-9*q)
 if base=='look':
  gun=gun@R('Y',-19*envelope(25,44,53,77,t))
 phase=t-72 if empty else t
 bolting=(clip=='bolt' or empty) and 0<=phase<=24
 lift=pull=grasp=0
 if bolting:
  lift=envelope(4,8,16,20,phase)
  pull=envelope(8,12,13,16,phase)
  grasp=envelope(0,4,20,24,phase)
  rock=envelope(0,7,16,24,phase)
  gun=gun@T(-65*rock,65*rock-5*pull,21*rock)@R('Y',-42*rock)@R('Z',7*rock)@R('X',-7*rock+2*pull)
 # static parts, action pivots and locators all share the exact source rest pose
 for i in range(38,49):A[i]=gun@Gin@B[i]
 bolt=T(0,-84*pull,90)@R('Y',-58*lift)@T(0,0,-90)
 A[39]=gun@bolt@Gin@B[39]
 if base=='reload':A[40]=gun@rigged(S).inverted()@S[40]
 finger=envelope(0,2,3,10,t) if 'fire' in clip else 0
 A[42]=gun@T(0,36,45)@R('X',-12*finger)@T(0,-36,-45)@Gin@B[42]
 A[47].translation=gun@V((0,.672,.09))
 A[48].translation=gun@V((.014,.088,.092))
 # convert each wrist target to a solved two-link arm, carrying the glove with the wrist
 for start,wrist in [(2,4),(20,22)]:
  old=S[wrist]
  local=rigged(S).inverted()@old
  if wrist==4:
   adjust=envelope(6,13,49,57,f) if base=='reload' else 0
   low=envelope(21,26,34,39,f) if base=='reload' else 0
   local=T(4-7*adjust,-8*adjust,2+29*adjust-68*low)@local
  elif bolting:
   knob=bolt@V((.050,-.042,.06))
   reach=Matrix.Translation(knob)@R('Z',-21)@R('X',-18)@T(1,0,8)@Gin@B[22]
   local=local.lerp(reach,grasp)
   local.translation+=V((.026*sin(pi*grasp),-.007*sin(pi*grasp),0))
  hand=gun@local;delta=hand@old.inverted()
  for i in range(wrist,wrist+16):A[i]=delta@S[i]
  if wrist==4:
   tuck=1-(envelope(3,9,57,63,f) if base=='reload' else 0)
   root=A[17].translation
   bend=Matrix.Translation(root)@gun.to_3x3().to_4x4()@R('Y',11*tuck)@gun.to_3x3().to_4x4().inverted()@Matrix.Translation(-root)
   for j in (17,18,19):A[j]=bend@A[j]
  if wrist==22 and grasp:
   # fold the trigger finger in to meet the bolt knob
   root=A[23].translation
   bend=Matrix.Translation(root)@gun.to_3x3().to_4x4()@R('Z',56*grasp)@R('X',-24*grasp)@gun.to_3x3().to_4x4().inverted()@Matrix.Translation(-root)
   for j in (23,24,25):A[j]=bend@A[j]
  if wrist==22 and finger:
   p=A[23].translation
   shift=Matrix.Translation(p)@gun.to_3x3().to_4x4()@R('Z',8*finger)@gun.to_3x3().to_4x4().inverted()@Matrix.Translation(-p)
   for i in range(23,26):A[i]=shift@A[i]
  shoulder=S[start].translation;elbow=S[start+1].translation
  target=hand.translation-shoulder
  d=max(.01,target.length);axis=target/d
  pole=elbow-shoulder;pole=(pole-axis.dot(pole)*axis).normalized()
  a=(B[start+1].translation-B[start].translation).length
  b=(B[wrist].translation-B[start+1].translation).length
  if d>a+b-.002:
   shoulder=shoulder+axis*(d-a-b+.002);d=a+b-.002
  l=(d*d+a*a-b*b)/(2*d)
  pivot=shoulder+axis*l+pole*sqrt(max(.00001,a*a-l*l))
  for i,P,Q in [(start,shoulder,pivot),(start+1,pivot,hand.translation)]:
   rot=(S[i+1].translation-S[i].translation).rotation_difference(Q-P)
   A[i]=rot.to_matrix().to_4x4()@S[i];A[i].translation=P
 return A
def localframes(clip,n):
 tracks=np.empty((49,n+1,7),'f')
 for f in range(n+1):
  M=pose(clip,f)
  for i,m in enumerate(M):
   L=M[parents[i]].inverted()@m if i else m
   q=L.to_quaternion()
   v=np.array([q.x,q.y,q.z,q.w])
   if f and np.dot(tracks[i,f-1,3:],v)<0:v=-v
   tracks[i,f]=[*L.translation,*v]
 return tracks
tracks={c:localframes(c,96 if c=='reload-empty' else len(seq)-1) for c,seq in actions.items()}
tracks['bolt']=localframes('bolt',24)
for c,tr in tracks.items():
 if c!='draw':tr[:,0]=tracks['aim-idle' if c in ('aim-idle','aim-fire') else 'idle'][:,0]
 if c!='away':tr[:,-1]=tracks['aim-idle' if c.startswith('aim-') else 'idle'][:,0]
 for t in range(1,tr.shape[1]):
  rev=np.sum(tr[:,t-1,3:]*tr[:,t,3:],1)<0
  tr[rev,t,3:]*=-1
def buffer(content):
 while len(binbuf)%4:binbuf.append(0)
 i=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(binbuf),byteLength=len(content)))
 binbuf.extend(content);return i
def acc(arr,typ,bounds=False,dtype='f'):
 arr=np.array(arr,dtype=dtype)
 a=dict(bufferView=buffer(arr.tobytes()),componentType={'f':5126,'H':5123,'B':5121,'I':5125}[dtype],count=len(arr),type=typ)
 if bounds:a.update(min=arr.reshape(len(arr),-1).min(0).tolist(),max=arr.reshape(len(arr),-1).max(0).tolist())
 g['accessors'].append(a)
 return len(g['accessors'])-1
def export(mode):
 global g,binbuf
 vm=mode=='vm'
 binbuf=bytearray()
 g=dict(asset=dict(version='2.0',generator='Blender 5.1 / canyon props'),scene=0,scenes=[dict(nodes=[0] if vm else [])],nodes=copy.deepcopy(nodes) if vm else [],accessors=[],meshes=[],bufferViews=[],images=[],textures=[],materials=[])
 if vm:g['skins']=[dict(inverseBindMatrices=acc(ibm,'MAT4'),skeleton=0,joints=list(range(49)))]
 for key in ('color','normal','orm'):
  g['textures'].append(dict(source=len(g['images'])))
  g['images'].append(dict(name='ranger-'+key,mimeType='image/jpeg',bufferView=buffer(open('tmp/'+key+'.jpg','rb').read())))
 g['materials']=[dict(name='ranger',normalTexture=dict(index=1),occlusionTexture=dict(index=2),pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)))]
 data=pickle.load(open('tmp/'+mode+'.pkl','rb'))
 groups=defaultdict(list);mx=G if vm else eye
 for p in data:groups[('gun-'+p['name'] if p['name']!='lens' else 'lens') if vm else 'w-sniper-light'].append(p)
 for label,parts in groups.items():
  rows=[]
  for p in parts:
   local=p['pos'].reshape(-1,3).copy()
   # Preserve a full 2 mm wall on decorative collars including the knurl valleys.
   # Increase the outer allowance after projection, keeping the bore and UVs fixed.
   if p['mat'] in ('gold','hood'):
    rear=local[0,1]<0
    bore=21.4 if rear else 24.2
    gain=(2.15/(1.7 if rear else 1.8)) if p['mat']=='gold' else 1.22
    radial=local[:,[0,2]]-[0,139]
    length=np.linalg.norm(radial,axis=1)
    local[:,[0,2]]=[0,139]+radial*((bore+gain*(length-bore))/length)[:,None]
   pos=local*.001@np.array(mx.to_3x3()).T+np.array(mx.translation)
   nor=p['nor'].reshape(-1,3)@np.array(mx.to_3x3()).T
   uv=p['uv'].reshape(-1,2)*[1,-1]+[0,1]
   rows.append(np.column_stack([pos,nor,uv,np.full(len(uv),next(i for i,n in enumerate(nodes) if n['name']==p['joint']))]))
  points,index=np.unique(np.float32(np.concatenate(rows)),axis=0,return_inverse=True)
  attr=dict(POSITION=acc(points[:,:3],'VEC3',True),NORMAL=acc(points[:,3:6],'VEC3'),TEXCOORD_0=acc(points[:,6:8],'VEC2'))
  node=dict(name=label,mesh=len(g['meshes']))
  if vm:
   node['skin']=0
   j=np.zeros((len(points),4),'B');j[:,0]=points[:,8]
   w=np.zeros_like(j,'f');w[:,0]=1
   attr.update(JOINTS_0=acc(j,'VEC4',dtype='B'),WEIGHTS_0=acc(w,'VEC4'))
  g['meshes'].append(dict(name=label,primitives=[dict(attributes=attr,indices=acc(index.flatten(),'SCALAR',False,'H' if len(points)<65535 else 'I'),material=0)]))
  g['scenes'][0]['nodes'].append(len(g['nodes']));g['nodes'].append(node)
 if vm:
  g['animations']=[]
  for clip,tr in tracks.items():
   a=dict(name=clip,channels=[],samplers=[])
   times=acc(np.arange(tr.shape[1])/30,'SCALAR',True)
   for i,m in enumerate(tr):
    for path,values,typ in [('rotation',m[:,3:],'VEC4'),('translation',m[:,:3],'VEC3')]:
     a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=i,path=path)))
     a['samplers'].append(dict(input=times,output=acc(values,typ),interpolation='LINEAR'))
   g['animations'].append(a)
 while len(binbuf)%4:binbuf.append(0)
 g['buffers']=[dict(byteLength=len(binbuf))]
 s=json.dumps(g,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
 file='out/'+mode+'-sniper-light.glb'
 with open(file,'wb') as f:
  f.write(struct.pack('<4s4I',b'glTF',2,len(binbuf)+len(s)+28,len(s),0x4e4f534a)+s+struct.pack('<II',len(binbuf),0x004E4942)+binbuf)
 print(file,sum(len(p['pos']) for p in data),len(data),len(binbuf))
export('vm');export('w')
