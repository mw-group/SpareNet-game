import numpy as np
from collections import Counter
from gltf import File
from form import build

def intersections(p,f):
    a,b,c=p[f].transpose(1,0,2)
    mn=np.minimum(np.minimum(a,b),c)
    mx=np.maximum(np.maximum(a,b),c)
    t=1e-6
    pairs = set()
    for i,ids in enumerate(f):
        near=np.where(((mx[i]+t>=mn)&(mn[i]-t<=mx)).all(axis=1)&~(f[:,:,None]==ids[None,None,:]).any(axis=(1,2)))[0]
        if not len(near):continue
        d=a[near];e1=b[near]-d;e2=c[near]-d
        for start,end in ((a[i],b[i]),(b[i],c[i]),(c[i],a[i])):
            v=end-start
            h=np.cross(v,e2)
            det=(e1*h).sum(-1)
            nonzero=np.abs(det)>1e-10
            inv=1/np.where(nonzero,det,1)
            s=start-d
            u=inv*(s*h).sum(-1)
            q=np.cross(s,e1)
            w=inv*(q*v).sum(-1)
            distance=inv*(e2*q).sum(-1)
            for j in near[nonzero & (u>=-t)&(w>=-t)&(u+w<=1+t)&(distance>=-t)&(distance<=1+t)]:
                pairs.add(tuple(sorted((i,int(j)))))
    return pairs
def validate(m):
    a,b,c=m.uv.transpose(1,0,2)
    det=np.linalg.det(np.stack([b-a,c-a],axis=1))
    print('Shell triangle counts, volume mm^3',m.shells)
    print('Atlas usage',round(abs(det).sum()/2*100/512**2,2),'%')
    print('UV and face area lower bounds',abs(det).min()/2,np.linalg.norm(np.cross(*[m.pts[m.tris[:,i]]-m.pts[m.tris[:,0]] for i in (1,2)]),axis=1).min()/2)
    for i,(g,v) in enumerate(zip(m.group,det)):
        if g in ('blade','spine','point'):
            assert (v>0)==(m.uv[i,:,0].mean()%190>100),i
    pairs=intersections(m.pts,m.tris)
    print('Intersections',pairs)
    for a,b in list(pairs)[:5]:print(m.group[a],m.group[b],m.pts[m.tris[[a,b]]].round(2))
    assert not pairs
if __name__=='__main__':
    validate(build())

def check_pose(sword,parts,hand):
    for i,(vertices,faces,tex) in enumerate(parts):
        xyz=((vertices-hand[:3,3])@hand[:3,:3])*1000
        xyz=xyz[:,[2,1,0]]*[-1,1,1]
        f=faces[(xyz[faces].min(axis=1)<[170,1541,35]).all(1)&(xyz[faces].max(axis=1)>[-50,-481,-35]).all(1)]
        if not len(f): continue
        comb=np.concatenate([sword.pts,xyz]);polys=np.concatenate([sword.tris,f+len(sword.pts)])
        pairs=intersections(comb,polys)
        hit=set(sword.group[x] for x,y in pairs if x<len(sword.tris))
        print('Body group',i,'touches',hit)
        assert hit==({'binding'} if i==2 else set())

def verify_export():
    """Read the delivered GLB independently. Validate all seams in image space
       and weld coincident vertices to inspect geometric connected components."""
    model=File('out/sw-hidden.glb')
    j=model.j
    assert j['nodes']==[{'mesh':0,'name':'great'}]
    assert len(j['meshes'])==len(j['images'])==len(j['materials'])==len(j['textures'])==1
    assert not set(['animations','skins','cameras']).intersection(j)
    assert j['extensionsUsed']==['KHR_materials_unlit']
    mat=j['materials'][0]
    assert 'KHR_materials_unlit' in mat['extensions'] and mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert j['images'][0]['mimeType']=='image/jpeg'
    jpeg=bytes(model.texture())
    i=jpeg.index(b'\xff\xc0')
    assert jpeg[i+5:i+9]==b'\x02\0\x02\0'
    prim=j['meshes'][0]['primitives'][0]
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    p,f,t=next(model.meshes())
    n=model.attr(prim['attributes']['NORMAL'])
    assert len(f)<=760 and np.isfinite(p).all() and np.isfinite(t).all()
    a,b,c=p[f].astype(float).transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    assert (np.sum(normals[:,None,:]*n[f],axis=2)>0).all()
    assert np.max(np.abs(np.linalg.norm(n,axis=1)-1))<1.e-5
    pos,idx=np.unique(p,axis=0,return_inverse=True)
    g=idx.ravel()[f]
    edge=Counter((x,y) for tri in g for x,y in zip(tri,np.roll(tri,1)))
    assert all(v==1 and edge[y,x]==1 for (x,y),v in edge.items())
    def islands(faces):
        group={}
        for i,tri in enumerate(faces):
            for v in tri:group.setdefault(v,[]).append(i)
        sets=[]
        todo=set(range(len(faces)))
        while todo:
            queue=[todo.pop()]
            for a in queue:
                for v in faces[a]:
                    for k in group[v]:
                        if k in todo:todo.remove(k);queue.append(k)
            sets.append(queue)
        return sets
    shells=islands(g)
    print('Closed components',list(map(len,shells)))
    assert len(shells)==2
    for ids in shells:
        assert np.sum(a[ids]*np.cross(b[ids],c[ids]))>0
    assert np.isclose(pos[:,1].max(),1.54)
    assert np.isclose(pos[pos[:,1]>-.342,1].min(),-.34)
    assert abs(pos[:,1].min()+.48)<.0001
    assert np.isclose(np.ptp(pos[pos[:,1]==np.float32(.09),2]),.075)
    assert np.isclose(np.ptp(pos[pos[:,1]==np.float32(1.443),2]),.061,atol=.0001)
    sp=[]
    for h in [.09,.815,1.54]:
        proj=pos[pos[:,1]==np.float32(h),2]
        sp.append((proj.min()+proj.max())/2)
    assert np.isclose(sp[1]-(sp[0]+sp[2])*.5,.05)
    uv=t[f].astype(float)*512
    atlas,island_idx=np.unique(t,axis=0,return_inverse=True)
    uv_parts=islands(island_idx.ravel()[f])
    assert 0<=uv.min() and uv.max()<=512
    # All charts have disjoint rectangular bounds. Prove separation between
    # bounds and test every triangle pair within each chart on its six axes.
    gap=512.
    boxes=[]
    for ids in uv_parts:
        part=uv[ids]
        low=part.min((0,1));high=part.max((0,1))
        for l,h in boxes:
            gap=min(gap,float(np.linalg.norm(np.maximum(np.maximum(l-high,low-h),0))))
        boxes.append((low,high))
        for i,tri in enumerate(part[:-1]):
            near=part[i+1:]
            diff=np.concatenate((np.broadcast_to(tri,near.shape)-np.roll(tri,1,axis=0),near-np.roll(near,1,axis=1)),axis=1)
            axis=diff[...,::-1]*[1,-1]
            left=tri@axis.transpose(0,2,1)
            right=near@axis.transpose(0,2,1)
            overlap=np.minimum(left.max(1),right.max(1))-np.maximum(left.min(1),right.min(1))
            assert (overlap<=1e-6).any(1).all()
    print('Atlas',len(boxes),'charts, no overlap. Minimum separation',gap,'px')
    assert gap>=8
    print('Verified GLB,',len(f),'triangles,',len(pos),'geometric vertices,',len(p),'render vertices')
