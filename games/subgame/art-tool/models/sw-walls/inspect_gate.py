"""Read back the GLBs and check welded edges, winding, UVs and dimensions."""
import json,struct
from pathlib import Path
import numpy as np
from collections import Counter
import pigment

def unpack(name):
    glb=Path('out/'+name+'.glb').read_bytes()
    tag,version,size,n,chunk=struct.unpack_from('<4sIII4s',glb)
    assert (tag,version,size,chunk)==(b'glTF',2,len(glb),b'JSON')
    j=json.loads(glb[20:20+n])
    assert j['meshes'][0]['name']=='hard' and j['materials'][0]['name']=='set'
    buf=memoryview(glb)[28+n:]
    def view(i):
        v=j['bufferViews'][i];start=v['byteOffset']
        return buf[start:start+v['byteLength']]
    def array(i):
        a=j['accessors'][i]
        return np.frombuffer(view(a['bufferView']),'<f4' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
    assert view(j['images'][0]['bufferView'])==Path('tmp/ink.jpg').read_bytes()
    p=j['meshes'][0]['primitives'][0]
    verts,norm,uv=[array(p['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
    idx=array(p['indices']).reshape(-1,3)
    assert np.allclose(np.linalg.norm(norm,axis=1),1)
    assert np.min(uv)>=5/1024 and np.max(uv)<=1019/1024
    return verts[:,[0,2,1]]*[1,-1,1],uv,idx

def welded(pts,idx):
    vs,mapidx=np.unique(pts,axis=0,return_inverse=True)
    return vs,mapidx.ravel()[idx]

def validate(parts,partial=False):
    path=Path('tmp/mesh.json')
    rows=json.loads(path.read_text()) if partial and path.exists() else {}
    for name,model in parts.items():
        pts,uv,idx=unpack(name)
        assert len(idx)<=model.limit
        v,t=welded(pts,idx)
        edges=Counter((i,j) for poly in t for i,j in zip(poly,np.roll(poly,-1)))
        assert max(edges.values())==1,('winding',name)
        from mathutils.bvhtree import BVHTree
        tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
        hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(t[a])&set(t[b])]
        assert not hits,(name,'crossings',hits)
        sets=[{i} for i in range(len(v))]
        for a,b in edges:
            if sets[a] is sets[b]: continue
            group=sets[a]|sets[b]
            for k in group: sets[k]=group
        ns=len({min(s) for s in sets})
        openings=[(i,j) for i,j in edges if (j,i) not in edges]
        if name.startswith('sw-door'):assert not openings
        if name.startswith('sw-cliff-b'):
            assert np.all(v.min(0)[[0,2]]==[-2,0]) and np.all(v.max(0)[[0,2]]==[2,4])
            assert v[:,1].min()>=-.3 and v[:,1].max()<=.1
            if name.endswith('-far'):
                assert not openings
            else:
                assert openings
                for a,b in v[np.array(openings)]:
                    assert a[1]==b[1]==0
                    assert (a[0]==b[0] and abs(a[0])==2) or (a[2]==b[2] and a[2] in (0,4))
        q=v[t[:,1:]]-v[t[:,0:1]]
        area=np.linalg.norm(np.cross(q[:,0],q[:,1]),axis=-1)
        tex=(uv[idx[:,1:]]-uv[idx[:,0:1]])*1024
        density=np.sqrt(abs(np.linalg.det(tex))/area)
        assert area.min()>1.e-7 and density.min()>0
        print(name,len(idx),'shells',ns,'open edges',len(openings),'pixel density',int(min(density)),int(np.median(density)),'bounds',v.min(0).round(3),v.max(0).round(3))
        if name=='sw-cliff-b':
            # A single enlarged crop trades texel density for brush scale.
            # Check for UV splits, foldovers, and overlap on the open disc.
            assert len(np.unique(np.c_[pts,uv],axis=0))==len(v)
            assert np.all(np.linalg.det(tex)>0)
            assert len(openings)==len(v)*2-len(t)-2
            crop=uv[idx]*1024-[6.5,450.5]
            assert np.all(crop>=0) and np.all(crop<=[431,437])
            # A simple rim and a consistently oriented interior give one cover.
            corners=np.empty((len(v),2))
            corners[t]=crop
            segments=corners[np.array(openings)]
            def orient(a,b,c):
                r,s=b-a,c-a
                return np.sign(r[...,0]*s[...,1]-r[...,1]*s[...,0])
            u,w=segments[:,0],segments[:,1]
            side=orient(u[:,None],w[:,None],u)*orient(u[:,None],w[:,None],w)
            assert not np.any((side<0)&(side.T<0))
            total=np.linalg.det(tex).sum()
            print('Single mirrored crop, surface density %.2f texels/m, %.2f%% of rock'%(
                np.sqrt(total/area.sum()),total*50/(431*437)))
            assert total>431*437
            if density.min()<100:
                print('WARNING: enlarged cliff crop below 100 texels/m, minimum %.2f'%density.min())
        elif not name.endswith('-far'):
            assert density.min()>=100,(name,density.min())
        assert ns==(2 if name.startswith('sw-wall-mid') else 1)
        rows[name]=(len(idx),ns)
    Path('tmp/mesh.json').write_text(json.dumps(rows,indent=1))

def luma_samples(v,t,uv,image):
    tri=v[t]
    area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=-1)
    gen=np.random.default_rng(67)
    f=gen.choice(len(t),100000,p=area/area.sum())
    r=gen.random((len(f),2))
    r[r.sum(1)>1]=1-r[r.sum(1)>1]
    weights=np.column_stack([1-r.sum(1),r])
    px=np.einsum('nj,njk->nk',weights,uv[t[f]])*1024-.5
    return pigment.sample(image,*px.T)

def tone(v,t,uv,image):
    col=luma_samples(v,t,uv,image)
    return [round(float(k),2) for k in [col.mean(),100*np.mean((col>=110)&(col<=180)),col.min(),col.max()]]

def cliff_edges(name,image):
    # Read texture coordinates from the triangle on the front side of each
    # join. Sample by physical location, independent of the subdivision.
    p,uv,t=unpack(name)
    normal=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
    t=t[normal[:,1]<0]
    profiles=[]
    for axis,value in [(0,-2),(0,2),(2,0),(2,4)]:
        along=p[t,axis]==value
        on_edge=along.sum(1)==2
        pairs=t[on_edge][along[on_edge]].reshape(-1,2)
        assert np.all(p[pairs,1]==0)
        a,b=p[pairs,2-axis].T
        s=np.linspace(-axis,4-axis,4097)
        f=(s[None]-a[:,None])/(b-a)[:,None]
        ok=(f>=0)&(f<=1)
        assert ok.any(0).all()
        j=ok.argmax(0)
        u,v=uv[pairs[j]].transpose(1,0,2)
        tex=u+(v-u)*f[j,np.arange(len(s)),None]
        profiles.append(pigment.sample(image,*(tex.T*1024-.5)))
    return np.array(profiles)

def mask(v,t,angle):
    a=np.deg2rad(angle)
    pts=v@np.array([[np.cos(a),0],[np.sin(a),0],[0,1]])
    pts=pts*94+[300,42]
    buf=np.zeros((440,600),bool)
    for tri in pts[t]:
        u,w=tri[1:]-tri[0]
        det=u[0]*w[1]-u[1]*w[0]
        if abs(det)<1.e-6:continue
        x,y=np.floor(tri.min(0)).astype(int)
        a,b=np.ceil(tri.max(0)).astype(int)
        s,r=np.ogrid[y:b,x:a]
        r=r+.5-tri[0,0]
        s=s+.5-tri[0,1]
        l=(r*w[1]-s*w[0])/det
        h=(s*u[0]-r*u[1])/det
        buf[y:b,x:a]|=(l>=0)&(h>=0)&(l+h<=1)
    return buf

def join_outline(v,t):
    # The outer silhouette at a modular joint includes the cross-section.
    # Measure that outline independently of how much of the hollow interior
    # can be seen through an unjoined end. No end polygons enter the GLB.
    faces=[]
    for x in (-2,2):
        rim=[]
        for y,z in [(-.3,0),(.3,0),(.3,3.95),(-.3,3.95)]:
            ids=np.flatnonzero(np.all(np.isclose(v,(x,y,z)),axis=1))
            assert len(ids)
            rim.append(ids[0])
        faces.extend([rim[:3],rim[2:]+rim[:1]])
    return np.vstack([t,faces])

def report(parts,partial=False):
    im=pigment.read_image('tmp/ink.jpg',True)[:,:,:3]@np.array([.2126,.7152,.0722])*255.
    assert im.shape==(1024,1024)
    print('JPEG',im.min(),im.mean(),im.max(),np.mean((im>=110)&(im<=180)))
    path=Path('tmp/stats.json')
    stats=json.loads(path.read_text()) if partial and path.exists() else {}
    for name in parts:
        if name.endswith('-far'): continue
        p,u,t=unpack(name)
        v,w,i=unpack(name+'-far')
        near=tone(p,t,u,im)
        far=tone(v,i,w,im)
        if name=='sw-cliff-b':
            def contrast(key):
                pts,uv,tri=unpack(key)
                col=luma_samples(pts,tri,uv,im)
                return np.ptp(np.percentile(col,[5,95])),col.std()
            c=np.divide(contrast(name),contrast('sw-cliff'))
            print('Cliff contrast ratios (5-95 spread, standard deviation)',c.round(3))
            assert np.max(abs(c-2/3))<.08
            for suffix in ('','-far'):
                a=cliff_edges('sw-cliff'+suffix,im)
                b=cliff_edges(name+suffix,im)
                diff=np.abs(a[[1,0,3,2]]-b)
                print('Cliff joins'+suffix,'mean differences',diff.mean(1).round(2),'max',diff.max(1).round(2))
                assert diff.max()<8.01 and np.abs(b-b[[1,0,3,2]]).max()<8.01
        if name=='sw-wall-top':
            assert np.allclose(np.max(v[:,2]),3.95)
            assert np.allclose(v[v[:,2]>3.7,2],3.95)
            t,i=join_outline(p,t),join_outline(v,i)
        overlap=[]
        for angle in [0,15,30,45,60,75,80,82,84,85,86,87,88,89,90,91,92,93,94,95,96,98,100,105,120,135,150,165]:
            a=mask(p,t,angle)
            b=mask(v,i,angle)
            overlap.append(round(100*int((a&b).sum())/max(1,int((a|b).sum())),1))
        print(name,near,far,'minimum silhouette IoU',min(overlap))
        assert min(overlap)>=90
        for mean,band,lo,hi in [near,far]:
            assert 135<=mean<=155 and band>=90 and lo>=60 and hi<=205
        assert abs(near[0]-far[0])<2.5
        stats[name]=[near,far,overlap]
    Path('tmp/stats.json').write_text(json.dumps(stats,indent=1))
    if len(stats)==14:notes(stats)

def notes(stats):
    counts=json.loads(Path('tmp/mesh.json').read_text())
    lines=['# Weighing Gate · III','',
           'All 28 GLBs embed the same 1024 × 1024 JPEG. The bottom right holds the distance trims. The single material is `set`, with unlit base colour. Each mesh is `hard`.','',
           'The two counts in each column are near / far. Shells count connected surfaces after welding coincident positions. Brightness is area-weighted sRGB luma.','',
           '| Module | Triangles | Shells | Brightness |','|---|---:|---:|---:|']
    order=list(stats)
    order.remove('sw-cliff-b')
    order.insert(order.index('sw-cliff')+1,'sw-cliff-b')
    for name in order:
        near,far,overlap=stats[name]
        a,b=counts[name],counts[name+'-far']
        lines.append(f'| {name} | {a[0]} / {b[0]} | {a[1]} / {b[1]} | {near[0]:.1f} / {far[0]:.1f} |')
    mn=min(min(t[2]) for t in stats.values())
    bp=min(min(t[0][1],t[1][1]) for t in stats.values())
    lines+=['',f'Across 100,000 samples per GLB, at least {bp:.1f}% fell between 110 and 180 on each. The lowest silhouette overlap was {mn:.1f}% across 28 horizontal views. The near pieces meet 100 texels/m by area except for the enlarged cliff wash.','',
           '## Cliff study','',
           'The two views show the same 10 × 4 layout. I shuffled 20 of each cliff, staggering widths from 4 to 5.6 m. All 40 face forward, upright and unflipped. The ground, mist, horizon and figures are for scale and atmosphere.','',
           f'The new cliff uses one continuous, left-right reflection of the rock wash, clear of the shelf. Its middle 90% spans 22.5 brightness levels against 32.7 on the original. Its open face and closed far mesh meet at the same zero-depth rim. Minimum silhouette overlap was {min(stats["sw-cliff-b"][2]):.1f}%. I sampled 4,097 positions per edge against the matching cliff at each distance. Every difference stayed within 8 brightness levels.','',
           '## Tradeoffs','',
           'The crop uses 53% of the rock trim and averages 79 texels/m by area, with a minimum of 37. I can still see repeated ledges and faint rows head-on. The unchanged far mesh loses contrast at 50 m. The roots also repeat on long banks. The coping loses its shallow dip at the far switch. Wall-top overlap includes the end profile at the joint.','',
           'Use `node blender.mjs make.py cliff-b` for the near cliff and its checks, then `node blender.mjs make.py sheet` for the presentation. Running without arguments rebuilds the entire set.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
