from test import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import time
def bvh(p,f):
 return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def gap(a,b):
 p,f=a;q,g=b;t=bvh(p,f);u=bvh(q,g)
 if t.overlap(u):print("intersections",[(i,j,q[g[j]].mean(0).round().tolist()) for i,j in t.overlap(u)[:8]])
 return len(t.overlap(u)),round(min(min(t.find_nearest(x)[3] for x in q),min(u.find_nearest(x)[3] for x in p)),2)
def fit(models):
 old=[(p,f) for p,w,f,u in map(source,range(4))]
 new=[(m.p,m.f) for m in models]
 for i in [0,2,3]:
    for a,b,key in [(old,new,'old body'),(new,new,'coat'),(new,old,'old part')]:
        print('rest',i,key,gap(a[1],b[i]))
 for p,f in flask():print('bottle',gap(new[1],(p,f)))
 for piece in [models[0],models[2],models[3]]:
    tree=bvh(piece.p,piece.f)
    pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(piece.f[i])&set(piece.f[j])]
    print('Self',piece.name,Counter(tuple(sorted((piece.tags[i],piece.tags[j]))) for i,j in pairs),[(piece.f[i].tolist(),piece.f[j].tolist()) for i,j in pairs[:8]])
 m=models[1];tree=bvh(m.p,m.f)
 hits=Counter(tuple(sorted((m.tags[i],m.tags[j]))) for i,j in tree.overlap(tree) if i<j and not set(m.f[i])&set(m.f[j]))
 print('self',hits)
 for tag in ['linen0','linen1','linen2','linen3']:
    f=m.f[m.tags==tag];P=m.p[np.unique(f)]
    T=bvh(m.p,m.f[np.char.startswith(m.tags,'skirt')])
    print(tag,min(T.find_nearest(p)[3] for p in P))

def contact(a,b,cache,log=None):
 # Penetration at intersecting triangles, measured along nearest-surface
 # normals at vertices and centroids of triangles on the first object.
 p,f=a;q,g=b
 def tree(p,f):
    if id(f) not in cache:cache[id(f)]=bvh(p,f)
    return cache[id(f)]
 ta=tree(p,f);tb=tree(q,g);hits=ta.overlap(tb)
 if not hits:return 0
 depth=0
 # Select the penetrating material against the target volume.
 tri=f[np.unique([pair[0] for pair in hits])]
 vertices=np.unique(tri)
 for j,point in enumerate(np.concatenate([p[vertices],p[tri].mean(1)])):
    v=Vector(point);co,no,idx,d=tb.find_nearest(v)
    amount=(co-v).dot(no)
    if log is not None and amount>25:log.append((amount,[vertices[j]] if j<len(vertices) else tri[j-len(vertices)],g[idx]))
    depth=max(depth,amount)
 return max(depth,.01)
def audit(models,keys,M):
 start=time.time()
 H,B,A,L=models
 head,body,arm,leg=[deform(m,M) for m in models]
 stretch=np.array([edges(m,p,keys) for m,p in zip(models,[head,body,arm,leg])])
 brim=H.f[np.isin(H.tags,['felt','crown'])]
 shoulder=B.f[(B.p[B.f,1].mean(1)>1300)]
 trunk=B.f[B.tags=='trunk']
 skirt=B.f[np.isin(B.tags,['skirtR','skirtL','liningR','liningL'])]
 sleeve=B.f[np.char.startswith(B.tags,'upper')&(np.abs(B.p[B.f,0]).mean(1)>217)]
 thigh=L.f[(L.p[L.f,1].mean(1)>160)]
 flaskp,flaskf=next(flask())
 bottle=flaskp@M[:,31,:3,:3].transpose(0,2,1)+M[:,31,None,:3,3]
 fp,ff=list(flask())[1];cord=fp@M[:,31,:3,:3].transpose(0,2,1)+M[:,31,None,:3,3]
 rear=B.f[(B.p[B.f,2].mean(1)<20)&(B.p[B.f,1].mean(1)<1180)]
 lower=B.f[(B.p[B.f,1].mean(1)<1180)]
 hatlow=head[:,np.unique(brim),1].min(1)
 values=[];detail=[]
 for t,key in enumerate(keys):
    a,b,c,d=head[t],body[t],arm[t],leg[t]
    cache={}
    pairs=[((b,skirt),(d,thigh)),((b,sleeve),(b,trunk)),((c,A.f),(b,trunk)),((a,H.f),(b,shoulder)),((a,brim),(b,sleeve)),((a,brim),(c,A.f)),((b,lower),(bottle[t],flaskf)),((b,rear),(cord[t],ff))]
    each=[]
    for label,(x,y) in enumerate(pairs):
        log=[]
        each.append(round(contact(x,y,cache,log),3))
        for dep,P,Q in log:
            detail.append([label,key,round(dep,3),':'.join(map(str,P)),':'.join(map(str,Q))])
    values.append(each)
    if t%200==0:print(t,round(time.time()-start,2),flush=True)
 with open('tmp/deep.csv','w') as f:
    for row in sorted(detail,key=lambda x:-x[2]):print(*row,sep=',',file=f)
 vals=np.column_stack([values,hatlow,stretch.T])
 titles='leg_skirt upper_trunk fore_trunk head_shoulder upper_brim fore_brim flask cord brim_floor head_ratio body_ratio arms_ratio legs_ratio'.split()
 with open('tmp/samples.csv','w') as f:
    print('clip,sample,'+','.join(titles),file=f)
    for name,row in zip(keys,vals):print(name.replace(' ',',')+','+','.join(f'{x:.4f}' for x in row),file=f)
 for title,r in zip(titles,vals.T):
    if title=='brim_floor':r=-r
    print(title,'>0',sum(r>0),'>5',sum(r>5),'>20',sum(r>20),[(keys[i],round(float(r[i]),2)) for i in r.argsort()[::-1][:5]])
