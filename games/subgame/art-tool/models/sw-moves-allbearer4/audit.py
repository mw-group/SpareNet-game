"""Independent glTF playback of the sealed file, no Blender launch."""
from binary import *
from controls import clips,rests,files,timing,pole
from PIL import Image
from pathlib import Path
import io
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/norm(x)[...,None]
def transpose(M):return np.swapaxes(M,-1,-2)
def angle(m):return np.degrees(np.arccos(np.clip((np.trace(m,axis1=-1,axis2=-2)-1)/2,-1,1)))
def shells(m):
    xyz,ix=np.unique(m.V,axis=0,return_inverse=True)
    tag=np.arange(len(xyz))
    for face in ix.ravel()[m.F]:
        a,b,c=tag[face]
        if a!=b:tag[tag==b]=a
        if a!=c:tag[tag==c]=a
    return len(np.unique(tag))
def compare(g):
    orig=files[0]
    for k in orig.g:
        if k not in ('animations','accessors','bufferViews','buffers'):assert orig.g[k]==g.g[k],k
    nviews=orig.g['accessors'][19]['bufferView']
    offset=orig.g['bufferViews'][nviews]['byteOffset']
    assert g.buf[:offset]==orig.buf[:offset]
    assert orig.g['accessors'][:19]==g.g['accessors'][:19]
    assert orig.g['bufferViews'][:nviews]==g.g['bufferViews'][:nviews]
    assert len(g.buf)==g.g['buffers'][0]['byteLength']
    img=Image.open(io.BytesIO(g.view(g.g['images'][0]['bufferView'])))
    assert img.size==(1024,1024) and img.format=='JPEG'
    print('Static data IDENTICAL',offset,'bytes. Texture',img.size,img.format)
    assert tuple(g.anim)==clips and len(g.g['animations'])==3
    assert len(g.names)==33
    for name in clips:
        seen=set()
        for i,k,t,v in g.tracks(name):
            assert np.isfinite(v).all() and (i,k) not in seen
            seen.add((i,k))
            assert t[0]==0 and t[-1]==30 and (np.diff(t)>0).all()
            assert abs(np.arange(31)[:,None]-t).min(1).max()<.0001
            assert np.array_equal(v[0],v[-1])
            if k=='rotation':
                assert abs(norm(v)-1).max()<1e-5
                assert (v[1:]*v[:-1]).sum(1).min()>.998
            if g.nodes[i]['name']=='root':
                assert (v==v[0]).all()
                if k=='translation':assert np.all(v==0)
        assert set(i for i,k in seen if k=='rotation')==set(g.ids)
        assert len(seen)==36
    return offset

def measure(g,i,folder,ms):
    name=clips[i];m,h,_=ms
    check=json.loads((folder/(name+'.json')).read_text())
    assert min(check['contacts'])>0 and np.max(check['cross'])==0 and max(check['err'])<.00001
    ts=np.arange(0,30.001,.125);ps=g.poses(name,ts)
    anchor=files[int(i==2)].poses(rests[i],[0])[0]
    at=lambda k:np.stack([p.at(k) for p in ps])
    rot=lambda k:np.stack([p.R(k) for p in ps])
    assert np.max(abs(at('root')))<1e-9
    assert np.max(abs(rot('root')-np.eye(3)))<1e-6
    V=np.stack([p.skin(m) for p in ps]);H=np.stack([p.skin(h) for p in ps])
    seam=max(norm(V[0]-V[-1]).max(),norm(H[0]-H[-1]).max())*1000
    ref=max(norm(V[0]-anchor.skin(m)).max(),norm(H[0]-anchor.skin(h)).max())*1000
    # One-sided derivatives of the engine's rotation-interpolated skin at the splice.
    step=3e-5
    p0,p1,p2,p3=g.poses(name,[0,step,30-step,30])
    dvel=max(norm((p1.skin(o)-p0.skin(o))-(p3.skin(o)-p2.skin(o))).max()*30000/step for o in ms)
    assert seam<1e-5 and ref<.0001 and dvel<1
    flex=[];cos=[]
    for triple in [('leg','shin','foot'),('arm','fore','hand')]:
        bends=[]
        for s in 'LR':
            keys=[k+s for k in triple];a,b,c=[at(k) for k in keys]
            u,v=unit(b-a),unit(c-b)
            bends.extend(np.degrees(np.arccos(np.clip((u*v).sum(1),-1,1))))
            # Positive dot means the pole remains on the reference side.
            direction=np.array([pole(p,*keys) for p in ps])
            cos.append(np.min(direction@direction[0]))
        flex.append([min(bends),max(bends)])
    assert min(cos)>0 and np.min(flex)>5 and np.max(flex)<157
    stats={}
    for n,(a,b) in timing[i].items():
        k=n[-1]
        group=([n]+(['shin'+k] if i==2 else [])) if n.startswith('foot') else [z+k for z in ('hand','fingers','fingers2','thumb')]
        W=m.W[:,[g.names.index(k) for k in group]].sum(1)
        fixed=(ts<=a)|(ts>=b)
        # Unwrap a seam-spanning plant. The outgoing footprint is one full
        # turn-step ahead of its incoming one in world space.
        theta=np.where(ts>=b,2*(ts-30),2*ts)
        world=np.einsum('tij,tnj->tni',np.stack([rz(q) for q in theta[fixed]]),V[fixed])
        rigid=W>.9999
        patch=(W>0)&(world[:,:,2].min(0)<.020)
        # Measure in both directions and across the entire stance.
        # Order-independent maximum across every pair of samples. Walking
        # the same plant in reverse therefore gives the same bound.
        ids=np.flatnonzero(rigid|patch)
        points=world[:,ids]
        spans=np.zeros(len(ids))
        for j,x in enumerate(points[:-1]):
            delta=points[j+1:]-x
            spans=np.maximum(spans,np.einsum('tvi,tvi->tv',delta,delta).max(0))
        D=np.sqrt(spans[rigid[ids]].max())*1000
        slip=np.sqrt(spans[patch[ids]].max())*1000
        low=V[:,rigid,2].min(1)*1000
        if n.startswith('foot'):assert low.max()<80
        assert (low[fixed]<4).all() and max(slip,D)<20
        stats[n]=dict(min=low.min(),peak=low.max(),patch=slip,locked=D)
    floor=min(V[:,:,2].min(),H[:,:,2].min(),0)*1000
    assert floor>-15
    assert np.logical_or(*[(ts<=a)|(ts>=b) for k,(a,b) in timing[i].items() if k.startswith('foot')]).all()
    # Absolute motion from the splice, independently for chest and hill.
    # Orthogonalize away float precision residuals in original inverse binds.
    def rel(k):
        u,_,vt=np.linalg.svd(rot(k))
        R=u@vt
        return R@R[0].T
    C=rel('chest');R=rel('hill')
    gap=angle(transpose(C)@R).max()
    amplitude=angle(R).max()
    seat=at('hill')-at('chest')
    pin=norm(seat-C@seat[0]).max()*1000
    carried=np.einsum('tji,tnj->tni',rot('hill'),H-at('hill')[:,None,:])
    shift=norm(carried-carried[:1]).max()*1000
    assert max(gap,amplitude)<6 and shift<30 and max(check["upper"])==0
    result=dict(seam=seam,reference=ref,dvel=dvel,floor=floor,bends=flex,pole=min(cos),ground=stats,
                hillLagAngle=gap,hillRange=amplitude,seat=pin,course=shift,
                contacts=[min(check['contacts']),max(check['contacts'])],crossings=int(np.max(check['cross'])))
    print(name, json.dumps(result,indent=1))
    return result
def audit(folder):
    g=GLB(dest);compare(g)
    ms=[g.mesh(i) for i in range(3)]
    counts=[(len(m.F),shells(m)) for m in ms]
    print('Tri / shell',counts)
    stats=[measure(g,i,folder,ms) for i in range(3)]
    (folder/'measurements.json').write_text(json.dumps(stats,indent=2))
    return counts,stats
if __name__=='__main__':
    audit(Path('tmp')/(sys.argv[1] if len(sys.argv)>1 else 'final'))
