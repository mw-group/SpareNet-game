from gdata import *
g,d=read('refs/man.glb')
bones=g['skins'][0]['joints']
def transform(t,q,s):
 x,y,z,w=q
 m=np.eye(4)
 m[:3,:3]=np.array([[1-2*y*y-2*z*z,2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*x*x-2*z*z,2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*x*x-2*y*y]])*s
 m[:3,3]=t
 return m
def motion(g,d,a,frame):
 vals=[n.copy() for n in g['nodes']]
 for c in a['channels']:
  t=c['target'];n=t['node'];sam=a['samplers'][c['sampler']];v=get(g,d,sam['output']);times=get(g,d,sam['input'])[:,0]
  vals[n][t['path']]=v[max(np.searchsorted(times,frame/24+1e-5,'right')-1,0)]
 M=get(g,d,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 mats={};r=[]
 for n,b in zip(g['skins'][0]['joints'],M):
  v=vals[n];m=transform(v['translation'],v['rotation'],v['scale']);m=mats[n]=mats.get(n,np.eye(4))@m
  for child in v.get('children',[]):mats[child]=m
  R=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
  r.append(R@m@b@R.T)
 return np.array(r)
if __name__=='__main__':
 for a in g['animations']:
  k=int(g['accessors'][a['samplers'][0]['input']]['max'][0]*24)
  print(a['name'])
  for f in range(1,k+1,4 if k<45 else 10):
   m=motion(g,d,a,f)
   print(f,*(np.round((m[i]@v)[:3],3) for i,v in [(5,[.55,-.02,.6,1]),(5,[.44,0,.81,1]),(3,[.1,.395,.48,1])]))
