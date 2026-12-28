from sculpt import *
from collections import defaultdict,Counter
verts=np.array(V)
faces=np.array(F)
uv=np.array(UV)
edges=defaultdict(list)
for i,p in enumerate(F):
    for a,b in zip(p,[*p[1:],p[0]]):
        edges[min(a,b),max(a,b)].append((i,1 if a<b else -1))
assert all(len(i)==2 for i in edges.values())
adj=defaultdict(list)
for (a,b),(c,d) in edges.values():
    adj[a].append((c,-d*b))
    adj[c].append((a,-d*b))
winding={0:1}
stack=[0]
while stack:
    i=stack.pop()
    for f,t in adj[i]:
        if f not in winding:
            winding[f]=winding[i]*t
            stack.append(f)
        assert winding[f]==winding[i]*t
a,b,c=verts[faces].transpose(1,0,2)
flip=np.array([winding[i] for i in range(len(F))])
if (np.einsum('ij,ij->i',np.cross(b-a,c-a),a)*flip).sum()<0:flip=-flip
faces[flip<0]=faces[flip<0,::-1]
uv[flip<0]=uv[flip<0,::-1]
def unit(a):return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
fn=unit(np.cross(b-a,c-a))*flip[:,None]
normals=np.zeros_like(verts)
for i in range(3):
    p=verts[faces[:,i]];a=unit(verts[faces[:,i-1]]-p);b=unit(verts[faces[:,(i+1)%3]]-p)
    angle=np.arccos(np.clip((a*b).sum(1),-1,1))
    np.add.at(normals,faces[:,i],fn*angle[:,None])
normals=unit(normals)
# Connected, orientable surface once the two light disks meet the face.
assert len(set(faces.ravel()))-len(edges)+len(faces)==2
