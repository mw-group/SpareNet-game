from sculpture import *
from raster import fragments
def inspect(objs,detail=False):
 from collections import defaultdict
 uv=np.concatenate([m.uv for m in objs.values()])
 tags=np.concatenate([m.tags for m in objs.values()])
 S=2;mask=np.full((512*S,512*S),-1,int)
 n=0
 for y,x,i,b in fragments(uv*S,512*S,512*S,100):
    k=b.min(1)>.0001
    y,x,i=y[k],x[k],i[k]
    np.maximum.at(mask,(y,x),i)
    if (mask[y,x]!=i).any():n+=(mask[y,x]!=i).sum()
 print('overlap samples',n);assert n==0
 # edge connectivity
 e=defaultdict(list);adj=defaultdict(list)
 for i,f in enumerate(uv):
    for a,b in zip(f,f[[1,2,0]]):e[tuple(sorted([tuple(a),tuple(b)]))].append(i)
 for u in e.values():
    if len(u)==2:
        a,b=u;adj[a].append(b);adj[b].append(a)
 ids=np.full(len(uv),-1,int);n=0
 for i in range(len(ids)):
    if ids[i]>=0:continue
    ids[i]=n;todo=[i]
    for j in todo:
        for h in adj[j]:
            if ids[h]==-1:ids[h]=n;todo.append(h)
    n+=1
 print(n,'islands')
 for i in range(n):
    f=uv[ids==i];print(i,tags[ids==i][0],len(f),f.min((0,1)),f.max((0,1)))
 # exact point-segment distance across islands
 e=[(a,b,ids[q[0]]) for (a,b),q in e.items() if len(q)==1]
 a,b,u=map(np.array,zip(*e));p=np.unique(uv.reshape(-1,2),axis=0)
 d=b-a;r=((a[:,None,:]-a)*d).sum(2)/np.maximum((d*d).sum(1),1e-10)
 D=norm(a[:,None,:]-a-sat(r)[:,:,None]*d)
 t=(D<7.99999)&(u[:,None]!=u)
 print("minimum gutter",round(D[u[:,None]!=u].min(),4))
 seen=set()
 for i,j in zip(*np.where(t)):
    if tuple(sorted([u[i],u[j]])) not in seen:
        print('CLOSE',u[i],u[j],round(D[i,j],3),a[i],a[j],b[j])
        seen.add(tuple(sorted([u[i],u[j]])))
 assert not seen
if __name__=='__main__':inspect(objects())
