import bpy, numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from form import *
from collections import Counter,defaultdict
def fix():
    global coords
    C=np.array(V)
    E=defaultdict(list)
    adj=defaultdict(list)
    for i,(_,ids,_) in enumerate(F):
        for a,b in zip(ids,ids[1:]+ids[:1]):
            E[tuple(sorted([a,b]))].append((i,a<b))
    print('edges',Counter(map(len,E.values())),'short',sum(np.linalg.norm(C[a]-C[b])<8 for a,b in E))
    for key,p in E.items():
        if len(p)==2:
            (i,a),(j,b)=p
            adj[i].append((j,a==b));adj[j].append((i,a==b))
    flip={};parts=[]
    for i in range(len(F)):
        if i in flip:continue
        q=[i];flip[i]=False
        for j in q:
            for k,t in adj[j]:
                if k not in flip:q.append(k);flip[k]=flip[j]^t
                else:assert flip[k]==(flip[j]^t), (j,k)
        idx=np.array([F[j][1] for j in q]);A,B,D=C[idx].transpose(1,0,2)
        vol=np.sum(np.sum(np.cross(B-A,D-A)*A,axis=1)*np.array([-1 if flip[j] else 1 for j in q]))
        for j in q:
            if flip[j]^(vol<0):F[j][1].reverse();F[j][2].reverse()
        parts.append((F[i][0][0],len(q)))
    print(len(F),'tris',len(parts),'shells',parts)
    coords=C
    tr=BVHTree.FromPolygons(C,[f[1] for f in F],all_triangles=True)
    X=Counter()
    for i,j in tr.overlap(tr):
        if i>=j or set(F[i][1])&set(F[j][1]):continue
        
        X[(F[i][0][0],F[j][0][0])]+=1
    print('crossings',X)
    return tr
def layout():
    def pack(scale):
        free=[(0,0,1024,1024)];box={}
        for k,(w,h) in sorted(S.items(),key=lambda item:-max(item[1])-.27*min(item[1])):
            w=math.ceil(w*scale)+10;h=math.ceil(h*scale)+10
            options=[(min(X-a,Y-b),max(X-a,Y-b),x,y,a,b,t) for x,y,X,Y in free for a,b,t in [(w,h,False),(h,w,True)] if a<=X and b<=Y]
            if not options:return
            _,_,x,y,a,b,t=min(options)
            box[k]=(x+5,y+5,a-10,b-10,t)
            new=[]
            for u,v,m,n in free:
                if x+a<=u or y+b<=v or x>=u+m or y>=v+n:new.append((u,v,m,n));continue
                if u<x:new.append((u,v,x-u,n))
                if v<y:new.append((u,v,m,y-v))
                if x+a<u+m:new.append((x+a,v,u+m-x-a,n))
                if y+b<v+n:new.append((u,y+b,m,v+n-y-b))
            free=[p for p in set(new) if not any(p!=r and p[0]>=r[0] and p[1]>=r[1] and p[0]+p[2]<=r[0]+r[2] and p[1]+p[3]<=r[1]+r[3] for r in new)]
        return box
    scale=(1024**2/sum((w+10)*(h+10) for w,h in S.values()))**.5
    for t in range(50):
        box=pack(scale)
        if box:break
        scale*=.985
    print('UV',scale,sum(w*h for x,y,w,h,t in box.values())/1024**2)
    return box
def uv(box,k,uv):
    x,y,w,h,t=box[k]
    u,v=uv
    return (x+w*(v if t else u),y+h*(u if t else v))
def lit(f):
    (name,_),ids,us=f
    if name=="nose":return min(v for u,v in us)==0 and abs(min(min(u,1-u) for u,v in us)-2/11)<.001
    if name=="hull":return min(v for u,v in us)>=.98
    if name=="rubber" and coords[ids,1].mean()>930:return True
    return False
def meshes(sc,rig,box):
    for ob in list(sc.objects):
        if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
    obs=[]
    for name,material,light in [('frame','solid',False),('frame-light','lit_shine',True)]:
        fs=[f for f in F if lit(f)==light]
        if not fs:continue
        mi=sorted(set(i for _,f,_ in fs for i in f))
        mp={i:j for j,i in enumerate(mi)}
        m=bpy.data.meshes.new(name)
        m.from_pydata(coords[mi]/1000,[],[[mp[i] for i in f] for k,f,u in fs])
        m.update()
        o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
        o.parent=rig
        mod=o.modifiers.new('rider','ARMATURE');mod.object=rig
        for b in rig.data.bones:o.vertex_groups.new(name=b.name)
        for j,i in enumerate(mi):
            for b,w in W[i].items():o.vertex_groups[b].add([j],w,'REPLACE')
        uvs=m.uv_layers.new(name='UVMap')
        for j,(k,f,us) in enumerate(fs):
            for a,p in enumerate(us):
                uvs.data[j*3+a].uv=np.array(uv(box,k,p))/1024
            m.polygons[j].use_smooth=True
        mat=bpy.data.materials.get(material) or bpy.data.materials.new(material)
        m.materials.append(mat)
        obs.append(o)
    return obs
