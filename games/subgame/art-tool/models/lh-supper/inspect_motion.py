import numpy as np
import glb
def rig(g,b,act,time):
    nodes=g['nodes']
    a=next(v for v in g['animations'] if v['name']==act)
    frame=[dict(n) for n in nodes]
    for ch in a['channels']:
        sm=a['samplers'][ch['sampler']]
        t=ch['target']
        frame[t['node']][t['path']]=glb.array(g,b,sm['output'])[time-1]
    mw={}
    def visit(i,mat):
        n=frame[i]
        x,y,z,w=n.get('rotation',[0,0,0,1])
        m=np.eye(4)
        m[:3,:3]=np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])*n.get('scale',[1,1,1])
        m[:3,3]=n.get('translation',[0,0,0])
        mw[i]=mat@m
        for child in n.get('children',[]):visit(child,mw[i])
    visit(11,np.eye(4))
    skin=g['skins'][0]
    matrices={}
    M=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
    for i,t in zip(skin['joints'],glb.array(g,b,skin['inverseBindMatrices'])):
        p=M@mw[i]@t.reshape(4,4).T@M.T
        p[:3,3]*=1000
        matrices[nodes[i]['name']]=p
    return matrices
def check():
    from mathutils.bvhtree import BVHTree

    g,b=glb.read(glb.target)
    prim=g['meshes'][0]['primitives'][0]
    at={k:glb.array(g,b,i) for k,i in prim['attributes'].items()}
    xyz=at['POSITION'][:,[0,2,1]]*[1000,-1000,1000]
    unique,idx,remap=np.unique(xyz,return_index=True,return_inverse=True,axis=0)
    faces=remap.flatten()[glb.array(g,b,prim['indices']).ravel()].reshape(-1,3)
    sets=[set(f) for f in faces]
    joints=at['JOINTS_0'][idx]
    weights=at['WEIGHTS_0'][idx]
    skin=g['skins'][0]
    names=[g['nodes'][i]['name'] for i in skin['joints']]
    p=np.c_[unique,np.ones(len(unique))]
    tri=unique[faces]
    centers=tri.mean(axis=1)
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    n/=np.linalg.norm(n,axis=1,keepdims=True)
    bvh=BVHTree.FromPolygons(unique,faces,all_triangles=True)
    print('actual glb',len(unique),len(faces),weights.min(),weights.max())
    close=[]
    for i,c in enumerate(centers):
        for _,normal,j,d in bvh.find_nearest_range(c,4.03):
            if i<j and not sets[i]&sets[j] and n[i]@n[j]>0.2:close.append((i,j,round(d,2)))
    print('near faces',len(close),close[:10])
    edges=np.unique(np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1),axis=0)
    def lens(p):return np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)
    l0=lens(unique)
    print('min edge',l0.min())
    assert not close and l0.min()>=8
    assert not any(i<j and not sets[i]&sets[j] for i,j in bvh.overlap(bvh))
    for a in g['animations']:
        name=a['name']
        count=len(glb.array(g,b,a['samplers'][0]['input']))
        hitmax=0;wmin=1;wmax=1
        for k in range(1,count+1):
            m=rig(g,b,name,k)
            t=np.array([m[n] for n in names])
            pos=(np.einsum('ijkm,ik->ijm',t[joints].transpose(0,2,1,3),weights)@p[:,:,None])[:,:3,0]
            ratio=lens(pos)/l0
            wmin=min(wmin,ratio.min());wmax=max(wmax,ratio.max())
            tree=BVHTree.FromPolygons(pos,faces,all_triangles=True)
            overlaps=[(i,j) for i,j in tree.overlap(tree) if i<j and not sets[i]&sets[j]]
            if len(overlaps)>hitmax:hitmax=len(overlaps);worst=(k,overlaps[:10])
        print('glb',name,count,hitmax,round(wmin,2),round(wmax,2),worst if hitmax else '')
        assert hitmax==0
