from info import *
X=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
names=[n['name'] for n in g['nodes']]
ids=g['skins'][0]['joints']
def trs(t,q,s):
 x,y,z,w=q.T
 m=np.zeros((len(t),4,4))
 m[:,:3,:3]=np.array([1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w,2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w,2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]).T.reshape((-1,3,3))*s[:,None,:]
 m[:,:3,3]=t;m[:,3,3]=1
 return m
def mats(a=None):
 f=1 if a==None else max(len(read(s['input'])) for s in a['samplers'])
 o=np.zeros((f,len(names),4,4))
 for i in ids:
  n=g['nodes'][i]
  l={k:np.tile(n.get(k,b),(f,1)).astype(float) for k,b in zip(('translation','rotation','scale'),([0]*3,[0]*3+[1],[1]*3))}
  if a:
   for c in a['channels']:
    if c['target']['node']==i:
     h=a['samplers'][c['sampler']];v=read(h['output'])
     if len(v)!=f:v=np.stack([np.interp(np.arange(f)/30,read(h['input']).ravel(),j) for j in v.T]).T
     l[c['target']['path']]=v
  p=next((j for j in ids if i in g['nodes'][j].get('children',[])),None)
  o[:,i]=(X if p==None else o[:,p])@trs(*l.values())
 return o
B=mats()[0]
I=np.zeros_like(B);I[ids]=np.linalg.inv(B[ids])
A={a['name']:mats(a)@I for a in g['animations']}
def rel(name,j=9):
 T=A[name];return np.linalg.inv(T[:,j:j+1])@T
if __name__=='__main__':
 for i in ids:print(names[i], (B[i,:3,3]*1000).round(0), B[i,:3,1].round(2))
 for a in A:
  print(a)
  for i,p in [(0,[0,-.3,.82]),(1,[.16,-.264,.993]),(2,[.148,-.28,.946]),(42,[.1,-.303,.84]),(43,[-.1,-.303,.84]),(44,[0,-.29,.818]),(8,[-.16,0,1.6]),(3,[.28,-.14,1.12])]:
   T=rel(a)[:,i];d=((T@[*p,1])[:,:3]-p)*1000
   if abs(d).max()>.5:print(names[i],np.round(d.min(0)).astype(int),np.round(d.max(0)).astype(int))
