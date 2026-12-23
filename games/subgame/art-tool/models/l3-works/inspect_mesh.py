from survey import *
import shapes as sh
from collections import Counter
book=json.load(open('tmp/map.json'))
def inspect(name,fn):
 sh.start();fn();v=np.array(sh.verts);f=np.array([a for a,b in sh.tris])
 p=parts(v,f)
 rname=name.split('_')[0];r=read('refs/m3-'+rname+'.glb')[0]
 print('%-10s %4dt %2d shells'%(name,len(f),len(p)),fmt(v.min(0)),fmt(v.max(0)),'errors %',np.round((np.ptp(v,0)/np.ptp(r,0)-1)*100,1))
 E=Counter((a,b) for t in f for a,b in zip(t,np.roll(t,-1)))
 rev=[(a,b) for (a,b),n in E.items() if n>1]
 if rev:print('reversed',len(rev),[(v[a].round(2),v[b].round(2)) for a,b in rev[:2]])
 edges=[(a,b) for a,b in E if (b,a) not in E]
 print('open',len(edges),Counter(round(v[a][1],2).item() for a,b in edges).most_common(7))
 density={}
 for i,(t,m) in enumerate(sh.tris):
  q=np.array([np.array(book[k][2:])*[u,w] for k,u,w in m]);a,b,c=v[t];A,B,C=q
  d=np.linalg.norm(np.cross(b-a,c-a));U=abs(np.linalg.det([B-A,C-A]))
  if d<1e-8:print('flat',i)
  if U<.01:print('UV flat',i,m[0][0])
  P=(U/max(d,1e-10))**.5
  if P<70:density[m[0][0]]=min(density.get(m[0][0],(999,0)),(round(P,1),i))
 if density:print('low',density)
if __name__=='__main__':
 for name in sys.argv[1:] or 'rowboat oar stake buoy roll trap tidepost net jetty wreck jetty_far wreck_far'.split():
  fn=getattr(sh,'boat' if name=='rowboat' else name,None)
  if fn:inspect(name,fn)
