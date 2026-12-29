"""Sample bind-space points with the original action channels. Check gear against the torso triangle surface."""
import numpy as np, json
from verify import grab, read
from mathutils.bvhtree import BVHTree
def matrices(g,b,a):
    nodes=g['nodes'][:-1]
    n=g['accessors'][a['samplers'][0]['input']]['count']
    Q=np.tile(np.array([p.get('rotation',[0,0,0,1]) for p in nodes]),(n,1,1))
    L=np.tile(np.array([p.get('translation',[0.,0.,0.]) for p in nodes]),(n,1,1))
    for ch in a['channels']:
        t=ch['target'];k=t['node']
        out=grab(g,b,a['samplers'][ch['sampler']]['output'])
        if t['path']=='rotation':Q[:,k]=out
        elif t['path']=='translation':L[:,k]=out
        else:assert np.allclose(out,1)
    x,y,z,w=Q.transpose(2,0,1)
    M=np.zeros((n,len(nodes),4,4),'f')
    M[:,:,:3,:3]=np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-y*w),2*(y*z+w*x),1-2*(x*x+y*y)],-1).reshape(n,len(nodes),3,3)
    M[:,:,:3,3]=L;M[:,:,3,3]=1
    for i,nd in enumerate(nodes):
        for child in nd.get('children',[]):M[:,child]=M[:,i]@M[:,child]
    return (M@grab(g,b,0).reshape(-1,4,4).transpose(0,2,1))[:,:,:3,:]
def examine():
    g,b=read('out/cv-cop-4.glb')
    pat=json.load(open('tmp/pages.json'))
    geo=g['meshes'][0]['primitives'][0]
    att={k:grab(g,b,v) for k,v in geo['attributes'].items()}
    P=att['POSITION'];J=att['JOINTS_0'];W=att['WEIGHTS_0'];T=grab(g,b,geo['indices']).reshape(-1,3)
    x,y=(att['TEXCOORD_0']*[4096,-4096]+[0,4096]).T
    tags=np.full(len(x),'','U20')
    for i,(tag,_,__,mat) in enumerate(pat['charts']):
        if mat:continue
        a,c,w,h=pat['box'][str(i)]
        tags[(x>=a-.1)&(x<=a+w+.1)&(y>=c-.1)&(y<=c+h+.1)]=tag
    pieces=['strap','web','sideweb','band','tie','knot','blued']
    torso=T[np.isin(tags[T[:,0]],['vest','tuck','yoke','belt','shirt'])]
    ids,ind=np.unique(torso.ravel(),return_inverse=True)
    checks=np.nonzero(np.isin(tags,pieces))[0]
    sub=np.r_[ids,checks];pts=np.c_[P[sub],np.ones(len(sub),'f')];weights=W[sub];bones=J[sub]
    tri=ind.reshape(-1,3).tolist()
    count=0;report={}
    for a in g['animations']:
        transformed=matrices(g,b,a)
        v=np.zeros((len(transformed),len(sub),3),'f')
        for i in range(3):
            v+=np.einsum('naij,aj,a->nai',transformed[:,bones[:,i]],pts,weights[:,i])
        assert np.isfinite(v).all()
        worst=np.zeros(len(checks),'f')
        for frame in v*1000:
            count+=1
            tree=BVHTree.FromPolygons(frame[:len(ids)].tolist(),tri,all_triangles=True)
            for k,pt in enumerate(frame[len(ids):].tolist()):
                hit,no,idx,d=tree.find_nearest(pt)
                if d>worst[k] and no.dot(hit)-no.x*pt[0]-no.y*pt[1]-no.z*pt[2]>0.55*d:worst[k]=d
        report[a['name']]={p:round(float(worst[tags[checks]==p].max()),3) for p in pieces}
    print('torso check',count,{p:max((r[p],k) for k,r in report.items()) for p in pieces})
    json.dump(dict(frames=count,report=report),open('tmp/poses.json','w'),indent=2)
