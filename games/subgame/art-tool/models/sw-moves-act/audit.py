"""Inspect the actual exported interpolants, not the control targets."""
from drape import *
from checkmesh import *
from slip import contacts
from mathutils import Vector
from collections import defaultdict
import json
def shellcount(o):
    parent={}
    def find(q):
        p=parent.setdefault(q,q)
        if p!=q:parent[q]=find(p)
        return parent[q]
    vertices=[tuple(p) for p in o['P']]
    for tri in o['F']:
        a,b,c=(vertices[i] for i in tri)
        parent[find(a)]=parent[find(b)]=find(c)
    return len(set(find(a) for a in parent))
def audit():
    add_cloth()
    gl=Asset('out/sw-moves-act.glb')
    assert list(gl.clips)==list(duration) and gl.jpeg==reference.jpeg
    assert [shellcount(o) for o in gl.meshes]==[1,1]
    assert gl.g['meshes']==reference.g['meshes'] and gl.g['materials']==reference.g['materials']
    assert set(bones)==set(gl.names)
    assert len(gl.g['skins'])==1 and 'cameras' not in gl.g and 'extensionsRequired' not in gl.g
    for i in range(14):
        def bytes_in(asset):
            view=asset.g['bufferViews'][i]
            return asset.bin[view['byteOffset']:view['byteOffset']+view['byteLength']]
        assert bytes_in(gl)[:len(bytes_in(reference))]==bytes_in(reference)
    for k in cloth:
        M=np.linalg.inv(gl.bind[gl.ids[k]])
        a=C@M[:3,3];b=a+C@M[:3,1]*gl.nodes[gl.ids[k]]['extras']['length']
        assert norm(a-bones[k][1])<1e-6 and norm(b-bones[k][2])<1e-6
    for i in range(13):
        assert np.array_equal(gl.arr(i)[:len(reference.arr(i))],reference.arr(i))
    ref=reference.pose('ready',0)
    guard=gl.pose('guard-hit',0);bed=gl.pose('down',33);base=gl.pose('roll',0)
    def diff(f,h):
        return max(max(norm(f.pos(k)-h.pos(k)),abs(f.rot(k)-h.rot(k)).max()) for k in h.d)
    print('rest',diff(base,ref))
    b,steel=gl.meshes
    c=Intersections(gl)
    stats=[];peakerr=0
    np.set_printoptions(legacy='1.25')
    for n,(ts,data) in gl.clips.items():
        assert len(ts)==len(times(n)) and abs(ts[-1]-lengths[n])<.0001
        assert all((gl.ids[k],'rotation') in data for k in bones)
        fps=np.unique(np.r_[np.arange(0,ts[-1]),ts[-1]])
        mid=(ts[1:]+ts[:-1])/2
        timeline=np.unique(np.r_[ts,mid,fps])
        fs=[gl.pose(n,t) for t in timeline]
        f0=guard if n.startswith('guard') else bed if n=='rise' else base
        f1=guard if n=='guard-hit' else fs[-1] if n in ('down','die') else base
        mismatch=max(diff(fs[0],f0),diff(fs[-1],f1))
        peakerr=max(peakerr,mismatch)
        assert mismatch<1.e-5,(n,mismatch)
        integer=[fs[i] for i in timeline.searchsorted(fps)]
        keys=[fs[i] for i in timeline.searchsorted(ts)]
        turns=[(*maxturn(f,h),float(t)) for f,h,t in zip(integer,integer[1:],fps[1:])]
        floor=[];cross=defaultdict(list);bends=[[],[]];clothhits=defaultdict(list)
        for f,t in zip(fs,timeline):
            assert norm(f.pos('root'))<1.e-6 and np.max(abs(f.rot('root')-I))<1.e-6
            for i,(u,l) in enumerate([('leg','shin'),('arm','fore')]):
                for k in sides:bends[i].append(bend(f,u+k,l+k))
            pts=points(b,f);sword=points(steel,f)
            assert np.isfinite(pts).all() and np.isfinite(sword).all()
            floor.append((min(pts[:,2].min(),sword[:,2].min()),t))
            for hit in c.check(f,n=='roll' and 6<=t<=16):
                if hit.startswith(('blade','hilt','hips_leg')):cross[hit].append(t)
            tree=BVHTree.FromPolygons(pts.tolist(),c.a,all_triangles=True)
            for g in cloth:
                axis=f.rot(g)@(bones[g][2]-bones[g][1])
                p,d,i,l=tree.ray_cast(Vector(f.pos(g)),Vector(unit(axis)),norm(axis))
                if p is not None and c.tags[i] not in ('armL','armR','foreL','foreR','handL','handR','fingersR','fingersL'):
                    clothhits[g+'_'+c.tags[i]].append((float(t),round(l*1000,2)))
        pairs=max(contacts(n,fps,integer,b)+contacts(n,ts,keys,b),default=(0,0,0,''))
        # Total excursion over each authored contact, independent of the step length.
        intervals={'R':[],'L':[]}
        for k in sides:
            refpos=None;drift=0
            for t,f in zip(timeline,fs):
                if not pose(n,t).plant.get(k,False):refpos=None;continue
                p=f.pos('foot'+k)+travel(n,t)*Y
                # Toe-off rocks on the distal sole. Track that same contact material point throughout.
                if n=='die':p=p+f.rot('foot'+k)@v(0,.188,-.08)
                if refpos is None:refpos=p
                drift=max(drift,norm(p-refpos))
            intervals[k]=drift*1000
        print(n,'turn',max(turns),'floor',min(floor),'slip',pairs,'drift',intervals,'cross',{k:(min(ts),max(ts),len(ts)) for k,ts in cross.items()},'cloth',{k:(min(x),max(x),max(d for t,d in x),len(x)) for k,x in clothhits.items()})
        stats.append([n,round(float(ts[-1])/30,3),len(ts),max(intervals.values()),pairs[0],max(0,-min(floor)[0]*1000),min(bends[0]),max(bends[0]),min(bends[1]),max(bends[1]),max(turns)[0],sum(len(x) for k,x in cross.items() if k.startswith('blade')),sum(len(x) for k,x in clothhits.items())])
    print('pose difference',peakerr)
    open('tmp/results.json','w').write(json.dumps(stats))
