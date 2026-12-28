import numpy as np
from collections import defaultdict,Counter
def charts(uv,tri,tags,verbose=False):
    parents=list(range(len(uv)))
    def root(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]];i=parents[i]
        return i
    joins={}
    for i,(u,t) in enumerate(zip(uv,tri)):
        for j in range(3):
            a,b=(int(t[j]),*u[j]),(int(t[j-1]),*u[j-1])
            if (b,a) in joins:
                k=joins.pop((b,a));parents[root(k)]=root(i)
            else:joins[(a,b)]=i
    border=defaultdict(list)
    for (a,b),i in joins.items():border[root(i)].append([a[1:],b[1:]])
    def dist(p,edges):
        a,b=edges.transpose(1,0,2)
        d=b-a
        delta=p[:,None,:]-a[None,:,:]
        f=(d*delta).sum(-1)/(d*d).sum(1)
        return np.linalg.norm(delta-(np.clip(f,0,1)[...,None]*d),axis=2).min()
    best=999
    for i,edge in border.items():
        a=np.array(edge)
        for j,other in border.items():
            if i==j:continue
            b=np.array(other)
            if np.any(a.min((0,1))>b.max((0,1))+best) or np.any(b.min((0,1))>a.max((0,1))+best):continue
            v=dist(a[:,0],b)
            if v<best or (verbose and v<8):
                print(v.round(3),tags[i],a.mean((0,1)).round(0),tags[j],b.mean((0,1)).round())
            best=min(best,v)
    print('charts',len(border),'gutter',best)
    return best
def near(pts,tri,tags):
    p=pts[tri];a,b,c=p[:,0],p[:,1],p[:,2]
    e=b-a;f=c-a
    n=np.cross(e,f)
    n/=np.linalg.norm(n,axis=1,keepdims=True)
    results=[]
    for k,x in enumerate(pts):
        m=(tri==k).any(1)
        possible=((p.min(1)-x<.00401).all(1)&(p.max(1)-x>-.00401).all(1)&~m)
        ii=np.where(possible)[0]
        if not len(ii):continue
        d=x-a[ii];j=n[ii]
        h=(d*j).sum(1)
        s=np.cross(e[ii],d);t=np.cross(d,f[ii])
        ok=(abs(h)<.004)&((s*j).sum(1)>0)&((t*j).sum(1)>0)&((np.cross(c[ii]-b[ii],x-b[ii])*j).sum(1)>0)&((j@n[m].T).max(1)>.7)
        for l in ii[ok]:
            results.append((k,tags[m][0],l,tags[l],x))
    print('close',len(results))
    for r in results[:6]:print(r)
    return results
if __name__=='__main__':
 d=np.load('tmp/cage.npz')
 charts(d['uv'],d['tri'],d['tags'],True)
 near(d['pts'],d['tri'],d['tags'])
def check_edges(vt,tr,tags):
    edges,idx=np.unique(np.sort(np.concatenate([tr[:,(i,(i+1)%3)] for i in range(3)]),axis=1),axis=0,return_index=True)
    tag=tags[idx%len(tr)]
    A,B=vt[edges].transpose(1,0,2)
    lo=np.minimum(A,B);hi=np.maximum(A,B)
    pairs=[]
    for i in range(len(A)):
        test=(((lo[i]-.004<hi)&(hi[i]+.004>lo)).all(1))
        ii=np.where(test)[0];ii=ii[ii>i]
        for k in ii:
            if len(set(edges[i])&set(edges[k])):continue
            a=A[i];b=B[i];c=A[k];d1=B[k]
            x=b-a;y=d1-c;v=c-a
            m=x@x;l=y@y;q=x@y
            t=np.clip((v@x*l-v@y*q)/max(1.e-13,m*l-q*q),0.,1.)
            u=np.clip(((a+t*x-c)@y)/l,0.,1.)
            t=np.clip(((v+u*y)@x)/m,0.,1.)
            dist=np.linalg.norm(a+t*x-c-u*y)
            if dist<.004:pairs.append((i,k,dist,tag[i],tag[k]))
    print(len(pairs),'disjoint edge pairs closer than 4 mm',pairs[:10])
    return pairs
if __name__=='__main__':check_edges(d['pts'],d['tri'],d['tags'])
