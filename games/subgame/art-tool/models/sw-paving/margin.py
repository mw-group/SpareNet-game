from check import *
gl=Read()
edges={}
uv=np.vstack([m.uv for m in gl.meshes.values()])
N=len(uv)
group=list(range(N))
def root(i):
    while i!=group[i]:i=group[i]
    return i
for i,t in enumerate(uv):
    for j,x in enumerate(t):
        y=t[j-1]
        key=tuple(sorted((tuple(np.round(x,3)),tuple(np.round(y,3)))))
        if key in edges:
            group[root(i)]=root(edges[key])
        else:edges[key]=i
islands={}
for i,t in enumerate(uv):islands.setdefault(root(i),[]).append(i)
print(len(islands),len(uv),np.sum(abs(np.linalg.det(uv[:,1:]-uv[:,:1])))*.5/1024**2)
borders=[]
for i,ids in islands.items():
    lines={}
    for t in uv[ids]:
        for j,x in enumerate(t):
            y=t[j-1]
            edge=tuple(sorted([tuple(x),tuple(y)]))
            if edge in lines:del lines[edge]
            else:lines[edge]=1
    borders.append(np.array(list(lines),float))
def mind(A,B):
    x=np.unique(A.reshape(-1,2),axis=0)
    u,v=B[:,0],B[:,1]
    d=x[:,None,:]-u
    e=v-u
    t=np.clip((d*e).sum(2)/(e*e).sum(1),0,1)
    return np.min(np.linalg.norm(d-t[:,:,None]*e,axis=2))
print('margin',min((min(mind(A,B),mind(B,A)),i,j) for i,A in enumerate(borders) for j,B in enumerate(borders[:i])))
for m in gl.meshes.values():
    pos,idx=np.unique(m.v.round(3),axis=0,return_inverse=True)
    F=idx.ravel()[m.f]
    E=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1)
    e,n=np.unique(E,axis=0,return_counts=True)
    print('V/E/F',len(pos),len(e),len(F),'edge incidence',n.min(),n.max(),'shortest',np.linalg.norm(pos[e[:,0]]-pos[e[:,1]],axis=1).min())
