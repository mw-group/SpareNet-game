from meshwork import *
from mathutils.bvhtree import BVHTree
from collections import defaultdict
def verify(ms,gm,anim):
    from test_geo import tight
    tight(ms)
    tight(ms,False)
    uv_checks(ms,gm)
    g,b=readfile('out/sw-scribe.glb')
    assert [x['name'] for x in g['meshes']]==['body','desk','brush']
    assert len(g['skins'])==len(g['images'])==len(g['textures'])==len(g['materials'])==1
    assert list(dur)==[x['name'] for x in g['animations']]
    assert len(g['skins'][0]['joints'])==len(names)
    for i,j in enumerate(skin['joints']):
        n1=ghero['nodes'][j];n2=g['nodes'][i]
        for k in ['name','translation','rotation','scale']:
            assert n1.get(k)==n2.get(k)
        assert [ghero['nodes'][c]['name'] for c in n1.get('children',[])]==[g['nodes'][c]['name'] for c in n2.get('children',[])]
    for a in g['animations']:
        assert set(c['target']['node'] for c in a['channels'])==set(range(32))
        assert all(s['interpolation']=='LINEAR' for s in a['samplers'])
    count=0
    for m,x in zip(ms,gm):
        assert len(m.T)==len(x.T)
        count+=len(x.T)
        assert (x.W>=0).all() and np.allclose(x.W.sum(1),1)
        assert (x.UV>0).all() and (x.UV<1024).all()
        u=x.UV
        area=np.linalg.det(u[:,1:]-u[:,:1])
        assert (abs(area)>1e-6).all()
        t=x.V[x.T,:3]
        a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
        print(m.name,'min area mm2',a.min(),'UV area',abs(area).sum()*.5/1024**2)
        assert a.min()>1.e-7
    print('Final triangle count',count)
    assert 3300<=count<=3500
    body,desk,brush=gm
    foot=np.isin(body.J,[names.index(n+k) for n in ['foot','toe'] for k in 'LR'])&(body.W>0)
    foot=foot.any(1)
    talk=anim('talk',0)
    pv=body.posed(talk)
    seat=(pv[:,2]<341)&(pv[:,2]>338)&(np.abs(pv[:,1])<160)
    assert seat.any()
    mask=seat|foot
    page=np.array(ms[0].tag)=='page'
    hands=np.array([str(s).startswith(('palm','digit','thumb','wrist')) for s in ms[0].tag])
    for n,end in dur.items():
        initial=anim(n,0)
        assert np.max(abs(initial-anim(n,end)))<1e-3
        if n in ('stay','talk'):
            for t in [1,end-1]:assert np.max(abs(initial-anim(n,t)))<1e-3
        else:assert np.max(abs(talk-initial))<1e-3
        contacts=defaultdict(set);drift=0
        for t in np.arange(0,end+.1,.5):
            pal=anim(n,t)
            assert np.max(abs(pal[0]-talk[0]))<1.e-4
            pts=[m.posed(pal) for m in gm]
            delta=np.linalg.norm(pts[0][mask]-pv[mask],axis=1)
            drift=max(drift,delta.max())
            def tree(p,T):return BVHTree.FromPolygons(p.tolist(),T.tolist(),all_triangles=True)
            s=[tree(p,x.T) for p,x in zip(pts,gm)]
            for a in range(2):
                for z in range(a+1,3):
                    for i,j in s[a].overlap(s[z]):contacts[str(ms[a].tag[i])+' '+str(ms[z].tag[j])].add(float(t))
            if tree(pts[0],body.T[page]).overlap(tree(pts[0],body.T[hands])):contacts['hand page'].add(float(t))
        print(n,'plant drift mm',drift,'mesh contacts',[(k,len(times),min(times),max(times)) for k,times in contacts.items()])
        assert drift<5

def uv_checks(ms,gm):
    # Bound the gap between atlas islands after the float32 round trip.
    rects=[]
    for m,g in zip(ms,gm):
        tags=np.asarray(m.tag)
        for key in np.unique(tags):
            tiles=g.UV[tags==key].astype(float)
            rects.append([tiles.min((0,1)),tiles.max((0,1))])
            lo=tiles.min(1)
            hi=tiles.max(1)
            a,b=np.where(np.triu(((hi[:,None]-lo[None,:]>1e-5)&
                                   (hi[None,:]-lo[:,None]>1e-5)).all(2),1))
            if not len(a):continue
            e=np.roll(tiles,-1,1)-tiles
            axes=np.concatenate((e[a],e[b]),axis=1)[:,:,[1,0]]*[-1,1]
            axes/=np.linalg.norm(axes,axis=-1)[:,:,None]
            pa=tiles[a]@axes.transpose(0,2,1)
            pb=tiles[b]@axes.transpose(0,2,1)
            overlap=np.minimum(pa.max(1),pb.max(1))-np.maximum(pa.min(1),pb.min(1))
            assert not (overlap.min(1)>1.e-5).any(),key
    lo,hi=np.array(rects).transpose(1,0,2)
    gap=np.maximum(0,np.maximum(lo[:,None]-hi[None,:],lo[None,:]-hi[:,None]))
    distance=np.linalg.norm(gap,axis=-1)
    np.fill_diagonal(distance,np.inf)
    print('UV charts',len(rects),'gap at least',round(distance.min(),3),'px, no overlap')
    assert distance.min()>=8.
