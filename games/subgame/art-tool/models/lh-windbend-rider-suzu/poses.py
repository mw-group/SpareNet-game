from gltfdata import Glb,np
def rot(q):
 x,y,z,w=q
 return np.array([[1-2*y*y-2*z*z,2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*x*x-2*z*z,2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*x*x-2*y*y]])
def pose(g,name='',t=0):
 j=g.j
 tr={}
 for a in j['animations']:
  if a['name']!=name:continue
  for c in a['channels']:
   s=a['samplers'][c['sampler']];ts=g.acc(s['input']).ravel();v=g.acc(s['output'])
   tr[c['target']['node'],c['target']['path']]=v[np.argmin(abs(ts-t))]
 world={}
 def recurse(idx,m):
  n=j['nodes'][idx]
  def read(k,d): return tr.get((idx,k),n.get(k,d))
  local=np.eye(4);local[:3,3]=read('translation',[0,0,0]);local[:3,:3]=rot(read('rotation',[0,0,0,1]))*read('scale',[1]*3)
  world[idx]=m@local
  for i in n.get('children',[]):recurse(i,world[idx])
 recurse(17,np.eye(4))
 T=np.eye(4)[[0,2,1,3]];T[1]*=-1
 return {j['nodes'][i]['name']:T@world[i]@ibm.reshape(4,4).T@T.T for i,ibm in zip(j['skins'][0]['joints'],g.acc(10))}
if __name__=='__main__':
 g=Glb('refs/rider-suzu.glb')
 for a,t in [('',0),('lean',0),('lean',.67),('lean',1.29),('stunt',.6),('wait',1.3),('cheer',.3),('fall',.9),('air',0)]:
  p=pose(g,a,t)
  print(a,t)
  for b,pt in [('hips',[0,380,980]),('spine',[0,260,1100]),('head',[0,-100,1400]),('head',[0,-214,1580]),('head',[0,-394,1540]),('armR',[200,-20,1310]),('foreR',[370,-170,1090]),('foreR',[330,-410,985]),('fork',[330,-410,985]),('thighR',[110,360,950]),('shinR',[250,-70,860]),('shinR',[210,200,480])]:
   print(b,(p[b]@[*pt,1000])[:3].round().astype(int),end=' ')
  print()
