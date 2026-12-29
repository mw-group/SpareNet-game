import struct,json,os,math
import bpy,numpy as np
from mathutils import Matrix,Vector,Quaternion
from math import pi,cos,sin,sqrt,radians
def read(file):
 with open(file,'rb') as f:
  f.seek(12);l,=struct.unpack('<I',f.read(4));f.read(4);d=json.loads(f.read(l));f.read(8);buf=f.read()
 def view(i):
  v=d['bufferViews'][i];a=v.get('byteOffset',0);return buf[a:a+v['byteLength']]
 def acc(i):
  a=d['accessors'][i];t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  return np.frombuffer(view(a['bufferView']),t,count=a['count']*dict(SCALAR=1,VEC3=3,VEC2=2,VEC4=4,MAT4=16)[a['type']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 return d,view,acc
ref,rv,ra=read('refs/vm-rifle-carbine.glb')
arms,av,aa=read('refs/arms-police.glb')
nodes=ref['nodes'][:49]
parents={k:i for i,n in enumerate(nodes) for k in n.get('children',[])}
def mat(n):
 x,y,z,w=n.get('rotation',[0,0,0,1])
 return Matrix.LocRotScale(Vector(n.get('translation',[0,0,0])),Quaternion((w,x,y,z)),None)
local=[mat(n) for n in nodes]
def hierarchy(m):
 w=[m[0]]
 for i in range(1,49):w.append(w[parents[i]]@m[i])
 return w
rest=hierarchy(local)
V=rest[0]
def inspect():
 print('same',arms['nodes'][:49]==nodes)
 for i,t in enumerate(rest[:38]):
  a=V.inverted()@t
  if i in range(5,20):a=rest[4].inverted()@t
  if i>=23:a=rest[22].inverted()@t
  print(nodes[i]['name'], 'P',np.round(a.translation[:],3),'Y',np.round(a.col[1][:3],2),'Z',np.round(a.col[2][:3],2))
 for i,mesh in enumerate(arms['meshes']):
  attrs=mesh['primitives'][0]['attributes']
  v=aa(attrs['POSITION']);j=aa(attrs['JOINTS_0']);w=aa(attrs['WEIGHTS_0'])
  q=np.array(rest[[4,22][i]].inverted())
  v=v@q[:3,:3].T+q[:3,3]
  for joint in range([4,22][i],[20,38][i]):
   h=v[j[np.arange(len(j)),np.argmax(w,1)]==joint]
   if len(h):print(joint,len(h),'lo,hi,avg',*[np.round(x,3) for x in (h.min(0),h.max(0),h.mean(0))])
def tr(x,y,z):return Matrix.Translation((x,y,z))
def rot(k,deg):return Matrix.Rotation(radians(deg),4,k)
def grip(folder):
 # handle axis runs from the little finger to the index knuckle
 return tr(-.0275 if folder else -.030,.074,-.010)@rot('X',-13)@Matrix(((0,-1,0,0),(0,0,-1,0),(1,0,0,0),(0,0,0,1)))@tr(.058 if folder else .065,0,0)@rot('X',32)
def pose6(row):
 x,y,z,yaw,pitch,roll=row
 return tr(x*.001,y*.001,z*.001)@rot('Z',yaw)@rot('X',pitch)@rot('Y',roll)
def aim_arm(m,i,hand):
 # solve two-link arm, with the same lengths and bind axes as the sleeves
 top=V.inverted()@rest[i];lower=V.inverted()@rest[i+1]
 S=top.translation
 T=hand.translation
 U=(T-S).normalized()
 a=local[i+1].translation.length;b=local[i+2].translation.length
 c=min(a+b-.0007,(T-S).length)
 t=(a*a+c*c-b*b)/(2*c)
 pole=Vector((.72 if i==20 else -.83,-.35,-1.13))
 E=S+U*t+(pole-U*pole.dot(U)).normalized()*math.sqrt(max(0,a*a-t*t))
 def align(M,D,P):
  q=M.to_quaternion();s=(q@Vector((0,1,0))).rotation_difference(D.normalized())
  return Matrix.LocRotScale(P,s@q,None)
 u=align(top,E-S,S);f=align(lower,T-E,E)
 # Distribute wrist pronation over the forearm.
 rel=(f.inverted()@hand).to_quaternion()
 tw=rel.to_swing_twist('Y')[1]
 f=f@Matrix.Rotation(tw*.63,4,'Y')
 m[i]=local[1].inverted()@u;m[i+1]=u.inverted()@f;m[i+2]=f.inverted()@hand
def fingers(m,opening,folder,spread):
 for k,i in enumerate((23,26,29,32)):
  angles=([(54,84,132),(52,85,120),(52,86,117),(49,82,119)] if folder else [(46,67,116),(47,58,146),(46,62,146),(42,63,149)])[k]
  prev=Matrix.Identity(4)
  for j,a in enumerate(angles):
   target=rot('Z',a-(54+24*j)*opening)@rot('X',[-5,-8,-8,-6][k]+(1 if j==0 else 0))
   m[i+j]=Matrix.Translation(local[i+j].translation)@prev.inverted()@target
   prev=target
 # opposition around the back of the ferrule
 prev=Matrix.Identity(4)
 for i,dz,dx in [(35,51,10),(36,40,3),(37,5 if folder else -23,-16)]:
  target=rot('Z',dz)@rot('X',dx)
  m[i]=Matrix.Translation(local[i].translation)@prev.inverted()@target
  prev=target
 for k,i in enumerate([5,8,11,14]):
  m[i]=local[i]@rot('Z',[-4,0,3,7][k]*spread)@rot('X',(-19+k*3)*spread)
  m[i+1]=local[i+1]@rot('X',(-19+3*k)*spread)
  m[i+2]=local[i+2]@rot('X',9+9*k-10*spread)
 m[17]=local[17]@rot('Z',8*spread)
 m[19]=local[19]@rot('X',15)

duration={'idle':3,'run':.6,'draw':.6,'away':.3,'cut-left':.45,'cut-right':.45,'stab':.9,'look':2.5}
R=np.array([199,324,-132,36,-13,-48.])
L=np.array([-218,384,-180,-17,12,117.])
H=np.array([248,166,-508,17,18,-72.])
J=np.array([-240,223,-445,-8,-18,110.])
def curve(t,points):
 times,p=zip(*points);p=np.array(p,dtype=float);j=max(0,min(len(p)-2,np.searchsorted(times,t)-1))
 length=times[j+1]-times[j]
 x=np.clip((t-times[j])/length,0,1)
 def slope(i):
  if i==0 or i==len(p)-1:return 0
  return (p[i+1]-p[i-1])/(times[i+1]-times[i-1])*length
 return (1-x*x*(3-2*x))*p[j]+x*x*(3-2*x)*p[j+1]+x*(1-x)**2*slope(j)+x*x*(x-1)*slope(j+1)
def ease(t):
 x=min(1,max(0,t));return x*x*(3-2*x)
def pose(action,t,folder=False):
 m=local.copy()
 a=t*2*pi
 r=R.copy();l=L.copy();spread=.78;opening=0;hinge=0
 if action=='idle':
  r+=np.array([2*sin(a),1.8*(1-cos(a)),2.25*(1-cos(a)),.55*sin(a),.35*sin(a),-.5*(1-cos(a))])
  l+=np.array([-2*sin(a),-1.4*(1-cos(a)),1.7*(1-cos(a)),.5*sin(a),.65*sin(a),0])
  spread+=.07*sin(a)
 if action=='run':
  r+=np.array([14*sin(a),59*sin(a),-10*(1-cos(2*a))+8*sin(a),-8*sin(a),6*sin(a),-9*(1-cos(a))])
  l+=np.array([-16*sin(a),-60*sin(a),-11*(1-cos(2*a))-9*sin(a),-6*sin(a),-9*sin(a),8*sin(a)])
  spread-=.5*(1-cos(a))
 if action=='draw':
  r=curve(t,[(0,H),(.28,[246,263,-283,15,12,-30]),(.49,[204,316,-159,20,-6,-29]),(.71,[171,355,-129,31,-31,-61]),(.88,[191,326,-158,32,-16,-51]),(1,R)])
  l=curve(t,[(0,J),(.47,[-165,369,-234,-14,14,121]),(.8,[-194,392,-179,-18,15,116]),(1,L)])
  if folder:
   hinge=175.2*(1-ease((t-.31)/.39))
   opening=.96*(1-ease((t-.56)/.20))
 if action=='away':
  r=curve(t,[(0,R),(.25,[201,315,-148,30,-13,-45]),(1,H)])
  l=curve(t,[(0,L),(.27,[-196,365,-203,-16,10,116]),(1,J)])
 if action.startswith('cut'):
  if action=='cut-left':
   r=curve(t,[(0,R),(.205,[296,279,-97,13,1,-42]),(.395,[246,400,-85,26,-34,-64]),(.555,[28,446,-87,53,-43,-69]),(.7,[-58,382,-84,65,-18,-79]),(.87,[128,327,-147,50,-15,-74]),(1,R)])
  else:
   r=curve(t,[(0,R),(.28,[27,340,-76,54,-11,-74]),(.44,[46,408,-85,50,-46,-60]),(.61,[261,436,-92,5,-53,-3]),(.735,[323,345,-127,-18,-36,27]),(.89,[228,312,-183,16,-18,-23]),(1,R)])
  l=curve(t,[(0,L),(.3,[-241,276,-278,-22,-9,92]),(.65,[-244,265,-309,-28,-10,63]),(1,L)])
  spread-=.85*sin(t*pi)**2
 if action=='stab':
  r=curve(t,[(0,R),(.28,[240,253,-123,38,-28,-42]),(.4,[226,241,-109,31,-37,-25]),(.56,[89,479,-62,12,-53,-7]),(.63,[93,491,-58,13,-54,-8]),(.82,[171,350,-171,25,-39,-26]),(1,R)])
  l=curve(t,[(0,L),(.35,[-136,421,-152,-15,13,111]),(.59,[-265,271,-247,-26,-1,85]),(.8,[-226,306,-210,-22,2,97]),(1,L)])
  spread+=.2*sin(2*pi*t)
 if action=='look':
  r=curve(t,[(0,R),(.2,[166,306,-72,50,-4,-67]),(.35,[143,299,-47,66,4,-74]),(.54,[149,294,-89,12,-8,-81]),(.73,[172,329,-76,-38,-14,-62]),(.85,[161,330,-119,-13,-19,-64]),(1,R)])
  l=curve(t,[(0,L),(.28,[-203,347,-213,-14,12,112]),(.6,[-216,318,-232,-5,14,107]),(1,L)])
 right=pose6(r);left=pose6(l)
 aim_arm(m,20,right);aim_arm(m,2,left)
 fingers(m,opening,folder,spread)
 # gun transformation tracks the hand; part1 swings about the actual hinge
 bind=V.inverted()@rest[22]@grip(folder)
 fixed=right@grip(folder)
 m[38]=fixed@bind.inverted()@local[38]
 if hinge:m[45]=m[38].inverted()@fixed@rot('Y',hinge)@bind.inverted()@local[38]@local[45]
 return m
def bind_transform(folder):
 return rest[22]@grip(folder)

def arms_data():
 for i,im in enumerate(arms['images']):
  open('tmp/arm'+['Color','Normal','ORM'][i]+'.jpg','wb').write(av(im['bufferView']))
 for mesh in arms['meshes']:
  pr=mesh['primitives'][0];at=pr['attributes']
  yield {**{k:aa(i) for k,i in at.items()},'f':aa(pr['indices']).reshape(-1,3)}
def skin(v,n,w,j,T):
 a=np.zeros((len(v),3,4),np.float32)
 for k in range(w.shape[1]):a+=T[j[:,k],:3]*w[:,k,None,None]
 mul=lambda x:np.einsum('ijk,ik->ij',a[:,:,:3],x)
 return mul(v)+a[:,:,3],mul(n)
def matrixes(m):
 return np.array([V.inverted()@t for t in hierarchy(m)],np.float32)@ra(0).reshape(-1,4,4).transpose(0,2,1)
