"""Write deterministic GLB assets. Copy only the joint hierarchy and inverse bind matrices from the shared skeleton."""
import numpy as np,json,struct,os
from math import *
from rig import *
I=np.eye(4)
# rig math in shooter coordinates in metres
R0=conv@rest
origin=R0[38,:3,3]
def T(p):
 m=I.copy();m[:3,3]=p;return m
def rot(a,r):
 c=cos(r);s=sin(r);m=I.copy();i=(a+1)%3;j=(a+2)%3
 m[i,i]=m[j,j]=c;m[i,j]=-s;m[j,i]=s;return m
def norm(v):return v/max(1e-10,np.linalg.norm(v))
def align(a,b):
 u=norm(a);v=norm(b)
 x,y,z=np.cross(u,v)
 k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 m=I.copy();m[:3,:3]+=k+k@k/max(1e-8,1+u@v);return m
def quats(m):
 # Stable extraction even at the root half-turn
 d=np.diagonal(m[:,:3,:3],axis1=1,axis2=2)
 q=np.empty((len(d),4))
 for j,t in enumerate(m):
  if sum(d[j])>0:
   q[j]=[t[2,1]-t[1,2],t[0,2]-t[2,0],t[1,0]-t[0,1],1+sum(d[j])]
  else:
   i=np.argmax(d[j]);a=(i+1)%3;b=(i+2)%3
   q[j,[i,a,b,3]]=[1+t[i,i]-t[a,a]-t[b,b],t[i,a]+t[a,i],t[i,b]+t[b,i],t[b,a]-t[a,b]]
  q[j]=norm(q[j])
  if j and q[j]@q[j-1]<0:q[j]*=-1
 return q
def ease(v):v=max(0.,min(1.,v));return v*v*(3-2*v)
def pose(tool,act,t):
 cut=tool=='cutter';t=float(t)
 if t==1. and act in ['idle','run','work']:t=0
 a=2*pi*t;lift=push=squeeze=spin=catch=0
 p=np.array([.181,.326,-.16]) if cut else np.array([.179,.319,-.179])
 angles=np.array([10.,1.,29.]) if cut else np.array([6.,-10.,15.])
 if act=='idle':
  p+=[.002*sin(a),.002*(1-cos(a)),.0035*sin(a)]
  angles+=[.35*sin(a),.42*(1-cos(a)),.38*sin(a)]
 if act=='run':
  p+=[-.045*sin(a),.017*sin(2*a),-.044*sin(a)**2]
  angles+=[-6*sin(a)**2,-7*sin(a),10*sin(a)]
 if act in ['draw','away']:
  u=t if act=='draw' else 1-t
  lift=1-ease(u*1.20)**.85
  settle=sin(pi*min(1,max(0,(u-.56)/.44)))**2
  p+=[.04*lift,.014*settle-.064*lift,-.276*lift+.013*settle]
  angles+=[-36*lift+3*settle,19*lift,-16*lift]
 if act=='work':
  push=ease(t/.27)*ease((1-t)/.22)
  squeeze=ease((t-.28)/.18)*ease((.8-t)/.18)
  catch=ease((t-.15)/.15)*ease((.89-t)/.19)
  spin=2*pi*5*ease((t-.23)/.55)
  p+=(np.array([.17,.366,-.138]) if cut else np.array([.078,.372,-.127]))*push-p*push
  angles+=(np.array([8.,-3.,31.] if cut else [2.,0.,5.])*push-angles*push)
  if cut:
   p[1]+=.009*squeeze;angles[1]-=4*squeeze
  else:
   p[1]-=.006*catch;angles[1]+=1.2*sin(2*pi*ease((t-.24)/.52))*squeeze
 if act=='done':
  k=sin(pi*t)**2
  p+=[-.052*k,-.032*k,-.025*k+.02*k*sin(a)]
  angles+=([6*k,4*k,10*k] if cut else [13*k,-23*k,17*k])
 # two bone analytic IK. Transport the fingers from the common rest grasp.
 angles=np.radians(angles)
 move=T(p)@rot(2,angles[2])@rot(0,angles[0])@rot(1,angles[1])
 out=R0.copy()
 out[38:]=move@T(-origin)@R0[38:]
 def drive(name,pivot,delta):
  i=names.index(name);out[i]=move@T(pivot)@delta@T(-np.array(pivot))@T(-origin)@R0[i]
 if cut:
  for sign,n in [(-1,'part2'),(1,'part1')]:drive(n,(0,.285,.047+sign*.038),rot(0,-sign*.077*squeeze))
 else:
  drive('slide',(0,0,.014),T([0,.006*catch,0])@rot(1,spin))
  drive('lever',(0,.49,-.064),T([0,.006*catch,0]))
 drive('trigger',(0,.021,.021 if cut else .055),T([0,-.0045*squeeze,0]))
 for side,i,wrist in [('L',2,4),('R',20,22)]:
  if side=='L':
   cen=[-.083,.132,.068] if cut else [-.115,.287,.053]
   mx=move@T(cen)@rot(1,.28 if cut else .58)@rot(2,.12)@T([-.056,-.54,.133])
  else:mx=move@T([.002,.001,-.010 if cut else -.003])@T(-origin)
  out[wrist:wrist+16]=mx@R0[wrist:wrist+16]
  def bend(idx,axis,delta,count):
   pivot=R0[idx,:3,3]
   out[idx:idx+count]=mx@T(pivot)@rot(axis,delta)@T(-pivot)@np.linalg.inv(mx)@out[idx:idx+count]
  if side=='L':
   for fi,kn in enumerate([5,8,11,14]):
    bend(kn+2,1,-.62,1)
    bend(kn+1,1,-.24-fi*.07,2)
    bend(kn,1,-.02-fi*.052,3)
   bend(18,1,.38,2);bend(17,1,.13,3)
  else:
   bend(35,2,-.31 if cut else -.39,3)
   bend(23,0,-.20 if cut else .055,3)
   bend(24,2,.22+.15*squeeze,2)
  shoulder,elbow,hand=R0[i:wrist+1,:3,3]
  dest=out[wrist,:3,3]
  u=norm(dest-shoulder);dist=np.linalg.norm(dest-shoulder)
  r=np.linalg.norm(elbow-shoulder);b=np.linalg.norm(hand-elbow)
  reach=min(dist,r+b-.005)
  start=dest-u*reach
  pole=np.array([-.33,.04,-.65]) if side=='L' else np.array([.42,.013,-.5])
  v=norm(pole-start-u*(u@(pole-start)))
  q=(r*r-b*b+reach*reach)/2/reach
  e=start+u*q+v*sqrt(max(0,r*r-q*q))
  for j,old,new,base in [(i,elbow-shoulder,e-start,start),(i+1,hand-elbow,dest-e,e)]:
   out[j]=T(base)@align(old,new)@T(-R0[j,:3,3])@R0[j]
 return conv@out
actions={'idle':3,'run':.6,'draw':.7,'work':2,'done':.8,'away':.4}
def localize(M):
 out=M.copy()
 for i in range(1,len(nodes)):out[:,i]=np.linalg.inv(M[:,par[i]])@M[:,i]
 return out
def serialize(k,l):
 vm=l=='view';name=('vm-' if vm else 'w-')+k
 d=np.load('tmp/'+k+l+'.npz');v=d['x']/1000
 if vm:v=v+origin
 else:v=v-np.array([0,(v[:,1].min()+v[:,1].max())/2,v[:,2].min()])
 pos=v@conv[:3,:3];nor=d['n']@conv[:3,:3]
 uv=d['uv']*[1,-1]+[0,1]
 tangent=np.column_stack([d['t'][:,:3]@conv[:3,:3],d['t'][:,3]])
 verts=np.column_stack([pos,nor,uv,tangent]).astype('f')
 _,first,rev=np.unique(verts,axis=0,return_index=True,return_inverse=True)
 exposed=np.load('tmp/'+k+l+'.keep.npy')
 tris=rev.ravel()[d['f'][exposed]]
 referenced,renumber=np.unique(tris.ravel(),return_inverse=True)
 first=first[referenced];tris=renumber.reshape(-1,3)
 tri_pos=pos[d['f'][exposed]]
 area=np.linalg.norm(np.cross(tri_pos[:,1]-tri_pos[:,0],tri_pos[:,2]-tri_pos[:,0]),axis=1)
 keep=area>2e-12
 print(name,len(tris),sum(~keep),'degenerate',np.ptp(pos,axis=0),len(first))
 assert len(tris)<=({'drill':17500,'cutter':9000}[k] if vm else 7000)
 data=bytearray();views=[];attrs=[]
 def blob(block):
  views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(block)))
  data.extend(block);data.extend(b'\0'*(-len(data)%4));return len(views)-1
 def put(a,ty,fmt=5126,mm=False):
  a=np.asarray(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[fmt]).reshape(-1,dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[ty])
  el=dict(bufferView=blob(a.tobytes()),componentType=fmt,count=len(a),type=ty)
  if mm:el.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  attrs.append(el);return len(attrs)-1
 scene=dict(name=name,nodes=([0,49] if vm else [0]))
 images=[dict(name=f,mimeType='image/jpeg',bufferView=blob(open('tmp/'+f+'.jpg','rb').read())) for f in ['color','normal','orm']]
 matl=dict(name='Foundry',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2))
 node=dict(name=name,mesh=0)
 js=dict(asset=dict(version='2.0',generator='Foundry / Blender 5.1'),scene=0,scenes=[scene],bufferViews=views,accessors=attrs,images=images,textures=[dict(source=i) for i in range(3)],materials=[matl],nodes=(nodes+[node] if vm else [node]))
 if vm:
  node['skin']=0;js['skins']=[dict(skeleton=0,joints=list(range(49)),inverseBindMatrices=put(acc(0),'MAT4'))]
 elif k=='drill':
  # Additional glTF scene references the very same single mesh, with magnetic sole flush to the wall at Z=0.
  js['nodes'].append(dict(name='drill-on',mesh=0,translation=[0.,-float((pos[:,1].max()+pos[:,1].min())*.5),-float(pos[:,2].max())]))
  js['scenes'].append(dict(name='drill-on',nodes=[1]))
 atr=dict(POSITION=put(pos[first],'VEC3',mm=True),NORMAL=put(nor[first],'VEC3'),TANGENT=put(tangent[first],'VEC4'),TEXCOORD_0=put(uv[first],'VEC2'))
 if vm:
  j=np.zeros((len(first),4));j[:,0]=[names.index(n) for n in d['j'][first]]
  atr.update(JOINTS_0=put(j,'VEC4',5121),WEIGHTS_0=put(np.broadcast_to([1.,0.,0.,0.],j.shape),'VEC4'))
 prim=dict(attributes=atr,material=0,indices=put(tris[keep],'SCALAR',5123))
 js['meshes']=[dict(name=name,primitives=[prim])]
 if vm:
  js['animations']=[]
  for a,dur in actions.items():
   t=np.linspace(0,1,int(60*dur)+1)
   sample=localize(np.array([pose(k,a,x) for x in t]))
   times=put(t*dur,'SCALAR',mm=True)
   channels=[];samplers=[]
   for i,n in enumerate(names):
    for path,values,ty in [('translation',sample[:,i,:3,3],'VEC3'),('rotation',quats(sample[:,i]),'VEC4')]:
     channels.append(dict(sampler=len(samplers),target=dict(node=i,path=path)))
     samplers.append(dict(input=times,output=put(values,ty),interpolation='LINEAR'))
   js['animations'].append(dict(name=a,channels=channels,samplers=samplers))
 js['buffers']=[dict(byteLength=len(data))]
 head=json.dumps(js,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
 with open('out/'+name+'.glb','wb') as out:
  out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(data),len(head),b'JSON'));out.write(head)
  out.write(struct.pack('<I4s',len(data),b'BIN\0'));out.write(data)
def write():
 for k in ['drill','cutter']:
  for l in ['view','world']:serialize(k,l)
if __name__=='__main__':write()
