import numpy as np
from collections import defaultdict,Counter
import sculpt as sc
from inspectpose import motion,g,d
def testskin():
 from mathutils.bvhtree import BVHTree
 weights=np.zeros((len(sc.V),8))
 b=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
 for i,w in enumerate(sc.W):
    for name,value in w.items():weights[i,b.index(name)]=value
 q=[t[1] for t in sc.tri]
 for a in g['animations']:
    c=Counter();maxv=0; example={}
    for f in range(1,int(g['accessors'][a['samplers'][0]['input']]['max'][0]*24)+1,2):
        M=motion(g,d,a,f)
        X=np.einsum('nk,kij,nj->ni',weights,M,np.column_stack((sc.P,np.ones(len(sc.P)))))[:,:3]
        tree=BVHTree.FromPolygons(X,q,all_triangles=True)
        clashes=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(q[i])&set(q[j])]
        maxv=max(maxv,len(clashes))
        for i,j in clashes:
            k=(sc.tri[i][2],sc.tri[j][2])
            c[k]+=1
            if k not in example:example[k]=[f,q[i],q[j]]
    print(a['name'],maxv,c.most_common(12))
    if a['name'] in ('bump','look','cheer','wave'):print(example)
def uvcheck():
 for name in sc.charts:
    es=defaultdict(list)
    p={}; borders=defaultdict(list); polys=[]
    def root(i):
        while i!=p[i]:i=p[i]
        return i
    for i,(_,q,ch,u,_) in enumerate(sc.tri):
        if ch!=name:continue
        p[i]=i
        v=sc.uvs(ch,u)
        for j in range(3):
            e=tuple(sorted(tuple(round(z,5) for z in pt) for pt in [v[j],v[j-1]]))
            es[e].append(i)
            p[root(i)]=root(es[e][0])
        polys.append(v)
    for e,L in es.items():
        if len(L)==1:borders[root(L[0])].append(e)
    def dist(b1,b2):
        x=np.asarray(b1).reshape(-1,2)[:,None,:]
        y=np.asarray(b2);v=y[:,1]-y[:,0];w=x-y[:,0]
        return np.linalg.norm(w-v*np.clip((v*w).sum(2)/(v*v).sum(1),0,1)[:,:,None],axis=2).min()
    margins=[dist(borders[a],borders[b]) for a in borders for b in borders if a!=b]
    A,B,C=np.array(polys).transpose(1,0,2);det=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
    sign=np.sign(det(A-C,B-C))
    print('uv',name,len(borders),round(min(margins,default=99),2),Counter(sign))
    for b1 in borders:
        for b2 in borders:
            if b1>=b2:continue
            size=min(dist(borders[b1],borders[b2]),dist(borders[b2],borders[b1]))
            if size<8: print('gap',name,b1,b2,round(size,3),borders[b1][0],borders[b2][0])
if __name__=='__main__':uvcheck()
