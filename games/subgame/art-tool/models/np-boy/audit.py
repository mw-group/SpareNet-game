"""Read the delivered bytes as a runtime would. Requires numpy only."""
import numpy as np,struct,json
from collections import Counter
def audit(path='out/np-boy.glb',check=None):
    buf=open(path,'rb').read()
    magic,ver,L,js,ctype=struct.unpack('<4sIII4s',buf[:20])
    assert magic==b'glTF' and ver==2 and L==len(buf)
    doc=json.loads(buf[20:20+js])
    data=memoryview(buf)[28+js:]
    def bv(i):
        v=doc['bufferViews'][i]
        return data[v['byteOffset']:v['byteOffset']+v['byteLength']]
    def acc(i):
        a=doc['accessors'][i]
        x=np.frombuffer(bv(a['bufferView']),dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
        return x.astype(float) if x.dtype==np.float32 else x
    assert len(doc['images'])==1 and bytes(bv(doc['images'][0]['bufferView'])[:2])==b'\xff\xd8'
    m=doc['meshes'][0];assert m['name']=='body' and len(doc['meshes'])==1
    pr=m['primitives'][0]
    p,n,uv,j,w=(acc(pr['attributes'][a]) for a in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'))
    tri=acc(pr['indices']).reshape(-1,3)
    assert len(tri)<=3500 and abs(p[:,1].max()-1.32)<1e-5
    assert np.max(abs(w.sum(1)-1))<1e-5 and abs(np.linalg.norm(n,axis=1)-1).max()<1e-5
    assert uv.min()>=0 and uv.max()<=1 and w.min()>=0
    def linked(size,t):
        par=list(range(size))
        def root(i):
            while par[i]!=i:
                par[i]=par[par[i]]
                i=par[i]
            return i
        for a,b,c in t:
            par[root(a)]=root(b)
            par[root(c)]=root(b)
        return np.array([root(i) for i in range(size)])
    up,map0,weld=np.unique(p,axis=0,return_index=True,return_inverse=True)
    weld=weld.ravel()
    t=weld[tri]
    edges=Counter((i,k) for f in t for i,k in zip(f,np.roll(f,-1)))
    assert all(v==1 and edges.get((k,i))==1 for (i,k),v in edges.items())
    comp=np.unique(linked(len(up),t))
    assert len(comp)==1 and len(up)-len(edges)//2+len(tri)==2
    print('Geometry',len(tri),'triangles',len(up),'vertices',len(comp),'shell. Height',p[:,1].max(), 'min',p[:,1].min())
    e,f=(uv[tri[:,1:]]-uv[tri[:,0,None]]).transpose(1,0,2)
    ar=abs(e[:,0]*f[:,1]-e[:,1]*f[:,0])/2
    print('Minimum UV area',ar.min()*1024**2,'total coverage',ar.sum())
    assert ar.min()>1e-9
    chart=linked(len(p),tri)
    rectangles=[]
    for c in np.unique(chart):
        pts=uv[chart==c]*1024
        rectangles.append((pts.min(axis=0),pts.max(axis=0)))
    sep=min(np.linalg.norm(np.maximum(0,np.maximum(lo-hi2,lo2-hi))) for i,(lo,hi) in enumerate(rectangles) for lo2,hi2 in rectangles[i+1:])
    print('Charts',len(rectangles),'minimum box separation',sep,'px')
    assert sep>=8
    nodes=doc['nodes']
    sk=doc['skins'][0]
    bones=sk['joints']
    print(len(bones),'bones',np.count_nonzero(w,axis=1).max(),'influences')
    inv=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    parent={cid:i for i,nd in enumerate(nodes) for cid in nd.get('children',[])}
    def pose(local):
        world={}
        for i in bones:
            x,y,z,a=local.get((i,'rotation'),nodes[i]['rotation'])
            rot=np.eye(4)
            rot[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*a),2*(x*z+y*a)],
                        [2*(x*y+z*a),1-2*(x*x+z*z),2*(y*z-x*a)],
                        [2*(x*z-y*a),2*(y*z+x*a),1-2*(x*x+y*y)]]
            rot[:3,3]=local.get((i,'translation'),nodes[i]['translation'])
            world[i]=world[parent[i]]@rot if i in parent else rot
        trans=np.stack([world[i] for i in bones])@inv
        pos=np.einsum('nklm,nk,nm->nl',trans[j],w,np.column_stack([p,np.ones(len(p))]))[:,:3]
        return pos,trans
    orig,_=pose({})
    assert np.max(abs(orig-p))<1e-5
    poses={}
    for ac in doc['animations']:
        clip=ac['name']
        keys={}
        for c in ac['channels']:
            v=c['target'];sampler=ac['samplers'][c['sampler']]
            times=acc(sampler['input']).ravel()
            assert np.max(abs(np.diff(times)-1/30))<1e-6
            keys[(v['node'],v['path'])]=acc(sampler['output'])
        walk=[];cross=0
        for fr in range(len(times)):
            skin,trans=pose({k:v[fr] for k,v in keys.items()})
            walk.append(skin)
            if check:cross+=check(skin[map0],t,clip,fr)
        if check:assert not cross,(clip,cross)
        walk=np.array(walk)
        poses[clip]=walk
        if clip!='turn':assert abs(walk[0]-walk[-1]).max()<1e-5
        else:
            head=trans[[nodes[i]['name'] for i in bones].index('head')]
            yaw=np.rad2deg(np.arctan2(head[0,2],head[2,2]))
            print('Head yaw',yaw)
            assert abs(yaw+70)<.01
        print(clip,len(times),times[-1],'sec. Ground range',np.round([walk[:,:,1].min()*1000,walk[:,:,1].min(axis=1).max()*1000],4),'mm.',cross,'crossings' if check else '')
    for side,start in ((1,0),(-1,18)):
        foot=(p[:,0]*side>0)&(p[:,1]<.035)
        contact=poses['walk'][(np.arange(21)+start)%36][:,foot,:].copy()
        contact[:,:,2]+=np.arange(21)[:,None]*.8/30
        planted=contact[4:15]
        print('Foot',side,'flat drift mm',round(1000*np.linalg.norm(planted-planted[0],axis=2).max(),5),
              'planted height error mm',round(1000*abs(contact[:,:,1].min(axis=1)).max(),4))
        assert np.linalg.norm(planted-planted[0],axis=2).max()<.0001
    return len(tri),len(comp),len(bones)
if __name__=='__main__':audit()
