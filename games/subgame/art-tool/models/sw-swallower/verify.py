"""Reconstruct the runtime skeleton independently from GLB bytes.
Measure planted soles (including subframes), loop continuity and match to IK."""
from moves import *
import json,struct
def verify():
    raw=open('out/sw-swallower.glb','rb').read()
    jsonlen=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+jsonlen])
    def view(i):
        b=g['bufferViews'][i]
        pos=28+jsonlen+b.get('byteOffset',0)
        return raw[pos:pos+b['byteLength']]
    def acc(i):
        d=g['accessors'][i]
        return np.frombuffer(view(d['bufferView']),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[d['componentType']],
                             offset=d.get('byteOffset',0)).reshape(d['count'],-1).astype(float)
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    image=view(g['images'][0]['bufferView'])
    mark=image.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',image,mark+5)==(1024,1024)
    assert len(g['skins'])==1 and len(g['meshes'])==2 and len(g['materials'])==1
    assert len(g['animations'])==3 and 'cameras' not in g
    nodes=g['nodes'];names=[n['name'] for n in nodes]
    skin=g['skins'][0];js=skin['joints']
    assert set(names[i] for i in js)==set(bones)
    assert skin['name']=='sw-glutton'
    ib=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    def matrix(t,r,s):
        x,y,z,w=r/np.linalg.norm(r)
        out=np.eye(4);out[:3,3]=t
        out[:3,:3]=np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],
            [2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],
            [2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])*s
        return out
    def palette(vals):
        ms={}
        def visit(i,m):
            n=nodes[i]
            def get(key,default):return vals.get((i,key),n.get(key,default))
            ms[i]=m@matrix(get('translation',O),get('rotation',[0,0,0,1]),get('scale',[1,1,1]))
            for j in n.get('children',[]):visit(j,ms[i])
        for n in g['scenes'][0]['nodes']:visit(n,np.eye(4))
        return np.array([ms[i] for i in js])@ib
    assert abs(palette({})-np.eye(4)).max()<.00001
    for obj in g['meshes']:
        p=obj['primitives'][0];A=p['attributes']
        assert set(A)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
        P=acc(A['POSITION']);W=acc(A['WEIGHTS_0']);J=acc(A['JOINTS_0']).astype(int);F=acc(p['indices']).astype(int).reshape(-1,3)
        assert W.shape[1]==4 and abs(W.sum(1)-1).max()<1e-5
        assert abs(P[:,1].max()-4.2)<.00001 and abs(P[:,1].min())<.00001
        assert len(F)<=(7000 if obj['name']=='heavy' else 6000)
        # Weld UV splits for shell accounting.
        ps,V=np.unique(P,axis=0,return_inverse=True)
        ids=np.arange(len(ps))
        def root(i):
            while ids[i]!=i:i=ids[i]
            return i
        edges={}
        for a,b,c in V[F]:
            for i,j in ((a,b),(b,c),(c,a)):
                ids[root(i)]=root(j)
                key=tuple(sorted((i,j)))
                edges[key]=edges.get(key,0)+1
        assert set(edges.values())=={2}
        shells=np.unique([root(i) for i in range(len(ids))],return_counts=True)[1]
        print(obj['name'],len(F),'tris',len(shells),'closed shells',shells)
        if obj['name']=='heavy':
            sole={}
            for k,s in sides.items():
                mask=(P[:,1]<.001)&(P[:,0]*s>0)
                sole[k]=np.column_stack((P[mask],np.ones(sum(mask)))),W[mask],J[mask]
    gl=np.eye(4);gl[:3,:3]=[X,Z,-Y]
    for anim in g['animations']:
        name=anim['name']
        values={}
        for c in anim['channels']:
            i=c['target']['node'];path=c['target']['path']
            assert names[i]!='root'
            s=anim['samplers'][c['sampler']]
            ts=acc(s['input']).ravel();vals=acc(s['output'])
            assert abs(ts-np.arange(clips[name]+1)/30).max()<2e-6
            assert abs(vals[0]-vals[-1]).max()<1e-6
            if path=='rotation':
                assert np.all((vals[:-1]*vals[1:]).sum(1)>0)
            values[i,path]=vals
        maxerror=0;slip=0
        for u in np.arange(0,clips[name],.25 if name=='walk' else 1):
            i=int(u)
            M=palette({key:lerp(a[i],a[i+1],u-i) for key,a in values.items()})
            if u==i:
                pose=sample(name,u)
                frames=pose.matrices()
                correct=np.tile(np.eye(4),(len(js),1,1))
                correct[:,:3]=frames[[list(bones).index(names[j]) for j in js]]
                maxerror=max(maxerror,np.max(abs(M-gl@correct@gl.T)))
            if name=='walk':
                for k,s in sides.items():
                    phase=(u+(0 if s>0 else 27))%54
                    if phase>27:continue
                    pp,ww,jj=sole[k]
                    actual=np.einsum('nf,nfij,nj->ni',ww,M[jj],pp)
                    ref=pp.copy();ref[:,2]+=.765-phase*1.7/30
                    slip=max(slip,np.linalg.norm((actual-ref)[:,:3],axis=1).max())
        print(name,'duration',ts[-1],'palette max error',maxerror)
        if name=='walk':print('Maximum planted sole error (mm)',slip*1000)
        assert maxerror<.00002 and slip<.025

if __name__=='__main__':verify()
