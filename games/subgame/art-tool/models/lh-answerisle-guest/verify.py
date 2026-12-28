import struct, json, numpy as np, collections, math
from mathutils import Vector,geometry
from mathutils.bvhtree import BVHTree
def file(path):
    src=open(path,'rb').read()
    assert src[:4]==b'glTF'
    n=struct.unpack_from('<I',src,12)[0]
    g=json.loads(src[20:20+n])
    buf=src[n+28:]
    return g,buf
def read(g,buf,i):
    a=g['accessors'][i];view=g['bufferViews'][a['bufferView']]
    c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
    return np.frombuffer(buf,dtype,a['count']*c,view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
def manifest(fn):
    g,buf=file(fn)
    joints=sorted(set(g['nodes'][i]['name'] for skin in g.get('skins',[]) for i in skin['joints']))
    meshes=sorted((node['name'],g['meshes'][node['mesh']]['name']) for node in g['nodes'] if 'mesh' in node)
    clips={}
    for a in g.get('animations',[]):
        frames=np.concatenate([read(g,buf,s['input']) for s in a['samplers']])
        clips[a['name']]=float(frames.max()-frames.min())
    parts={node['name']:[g['materials'][p['material']]['name'] for p in g['meshes'][node['mesh']]['primitives']] for node in g['nodes'] if 'mesh' in node}
    return (meshes,joints,clips,parts)
def shells(fs):
    d=collections.defaultdict(set)
    for a,b,c in fs:
        d[a].update((b,c));d[b].update((a,c));d[c].update((a,b))
    seen=set();count=0
    for k in d:
        if k in seen:continue
        todo={k};count+=1
        while todo:
            v=todo.pop()
            seen.add(v);todo.update(d[v]-seen)
    return count
def check(name):
    import cottage as ct
    ref='refs/guest.glb'
    a=manifest(ref);b=manifest(name)
    print('REFERENCES',a,b)
    assert a==b
    g,buf=file(name)
    print('materials',g['materials'])
    print('nodes',g['nodes'])
    print('images',g['images'])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    assert len(g['textures'])==1
    assert not g.get('cameras') and not g.get('extensionsUsed')
    img=g['bufferViews'][g['images'][0]['bufferView']]
    off=img.get('byteOffset',0)
    jpg=buf[off:off+img['byteLength']]
    assert jpg[:2]==b'\xff\xd8'
    marker=jpg.find(b'\xff\xc0')
    assert struct.unpack_from('>HH',jpg,marker+5)==(1024,1024)
    print('JPEG',len(jpg),jpg==open('tmp/sunlit.jpg','rb').read())
    pts=[];triangles=[];names=[];ts=[];sums={}
    for mesh in g['meshes']:
        fs=[]
        for prim in mesh['primitives']:
            attrs=prim['attributes'];assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0'}
            assert 'targets' not in prim
            verts=read(g,buf,attrs['POSITION'])
            uv=read(g,buf,attrs['TEXCOORD_0'])
            ix=read(g,buf,prim['indices']).reshape(-1,3)
            assert np.isfinite(verts).all() and np.isfinite(uv).all()
            assert np.min(uv)>0 and np.max(uv)<1
            ts.extend(uv[ix])
            fs.extend(ix+len(pts))
            pts.extend(verts)
            names.extend([mesh['name']]*len(ix))
        triangles.extend(fs)
    verts,indices=np.unique(np.array(pts),axis=0,return_inverse=True)
    faces=indices.ravel()[np.array(triangles)]
    for cat in set(names):
        f=faces[np.array(names)==cat]
        sums[cat]=(shells(f),len(f))
    print('Shells and triangles',sums,shells(faces),len(faces),'points',len(verts),len(pts))
    print('bounds',verts.min(axis=0),verts.max(axis=0))
    assert len(faces)<=5500
    assert np.allclose(verts[:,1].min(),-.06982421875,atol=2.e-6)
    assert np.allclose(verts[:,1].max(),3.69482421875,atol=2.e-6)
    e=collections.Counter((f[i-1],f[i]) for f in faces for i in range(3))
    assert all(n==1 and e[b,a]==1 for (a,b),n in e.items())
    ps=verts[faces]
    nrm=np.cross(ps[:,1]-ps[:,0],ps[:,2]-ps[:,0])
    area=np.linalg.norm(nrm,axis=1)
    ls=np.linalg.norm(ps-np.roll(ps,1,axis=1),axis=2)
    print('min edge',ls.min(),'min area',area.min(),'small',np.sum(area<1e-6))
    for i in np.where(area<1e-6)[0][:7]:print('zero',i,ps[i])
    ts=np.array(ts)*1024
    delta=ts[:,1:]-ts[:,:1]
    sq=abs(delta[:,0,0]*delta[:,1,1]-delta[:,0,1]*delta[:,1,0])
    print('min UV area',sq.min(),'zero',np.sum(sq<1e-5))
    for i in np.where(sq<1e-5)[0][:5]:print('UV',ts[i],ps[i])
    for key,uvs in zip(ct.tags,ct.uvs):
        x,y,w,h=ct.charts[key]
        for u,v in uvs:
            assert -.01<=u*1024-x<=w+.01 and -.01<=(1-v)*1024-y<=h+.01, key
    v=[Vector(p) for p in verts]
    ft=[set(f) for f in faces]
    tree=BVHTree.FromPolygons(v,faces,all_triangles=True)
    cross=[(a,b) for a,b in tree.overlap(tree) if a<b and not ft[a]&ft[b]]
    print('final crosses',len(cross))
    for i,j in cross[:6]:print('cross',i,j,ps[i],ps[j])
    lo=ps.min(axis=1);hi=ps.max(axis=1)
    pairs=[]
    # Broad phase for a strict 4 mm clearance check, independent of triangle intersections.
    order=lo[:,0].argsort()
    for k,i in enumerate(order):
        idx=order[k+1:np.searchsorted(lo[order,0],hi[i,0]+.004)]
        idx=idx[(hi[idx,1]+.004>lo[i,1])&(hi[idx,2]+.004>lo[i,2])&(lo[idx,1]-.004<hi[i,1])&(lo[idx,2]-.004<hi[i,2])]
        pairs.extend((i,j) for j in idx if not ft[i]&ft[j] and nrm[i].dot(nrm[j])>0)
    def vp(i,j):
        a,b,c=faces[j]
        return min((v[p]-geometry.closest_point_on_tri(v[p],v[a],v[b],v[c])).length for p in faces[i])
    def edges(i,j):
        d=100
        for k in range(3):
            a,b=v[faces[i,k-1]],v[faces[i,k]]
            for l in range(3):
                c,r=v[faces[j,l-1]],v[faces[j,l]]
                q=geometry.intersect_line_line(a,b,c,r)
                if q is not None:
                    u,w=q
                    if (a-u).dot(b-u)<0 and (c-w).dot(r-w)<0:
                        d=min(d,(u-w).length)
        return d
    nearpairs=[(min(vp(i,j),vp(j,i),edges(i,j)),i,j) for i,j in pairs]
    bad=sorted((d,i,j) for d,i,j in nearpairs if d<.004)
    gap=min(max(x-X-W,X-x-w,y-Y-H,Y-y-h) for x,y,w,h in ct.charts.values() for X,Y,W,H in ct.charts.values() if (x,y)!=(X,Y))
    print('gap',gap,'mm min distance',min(nearpairs)[0]*1000)
    print('near pairs',len(pairs),'too close',len(bad))
    for d,i,j in bad[:6]:print('close',d,i,j,ps[i],ps[j])
    assert not bad and not cross and ls.min()>=.008 and area.min()>0 and sq.min()>0 and gap>=8
    assert all(not any(t in node for t in ['rotation','scale','translation','matrix']) for node in g['nodes'])
    assert all(m['pbrMetallicRoughness']['baseColorTexture']['index']==0 for m in g['materials'])
    old,source=file(ref)
    oldpts=np.vstack([read(old,source,p['attributes']['POSITION']) for m in old['meshes'] for p in m['primitives']])
    bounds=lambda v:np.array([v.min(axis=0),v.max(axis=0)])
    assert np.abs(bounds(verts)-bounds(oldpts)).max()<.000001
    assert not a[1] and not a[2] and not g.get('skins') and not old.get('skins')
    assert shells(faces)==1
    def meshes(r):
        return ', '.join(f'`{name}`' for name,data in r[0])
    def materials(r):
        return ', '.join(f'`{r[3][name][0]}`' for name,data in r[0])
    with open('out/notes.md','w') as f:
        f.write(f"""# Island guest cottage

{len(faces):,} triangles · {np.ptp(verts[:,1]):.6f} m total height · one embedded 1024 × 1024 JPEG base colour texture.

The cottage forms one closed shell when matching positions are joined. Counting loose parts within each mesh gives {sums['hard'][0]} in `hard` (building and lantern foot) and {sums['hard-light'][0]} in `hard-light` (20 panes and the lantern glass). The glass completes the surface. Repeated details share UVs. Distinct atlas regions have at least {gap} px between them.

## File comparison

| Read from both GLBs | refs/guest.glb | lh-answerisle-guest.glb |
| --- | --- | --- |
| Object and mesh names | {meshes(a)} | {meshes(b)} |
| Materials in mesh order | {materials(a)} | {materials(b)} |
| Bone names | None | None |
| Motion names and lengths | None | None |

Both files have the same bounds to 0.001 mm, including the 70 mm foundation below ground. The source is a static cottage, so the six lower panels show three views at 9 m and three details at 2.5 m.

The flower boxes look a little angular in profile, and the painted door hardware looks flat at a grazing angle.

Rebuild with `node blender.mjs make.py` from the project folder.
""")

def merge_texture_slots(path):
    g,buf=file(path)
    assert len(g['images'])==1 and all(x==g['textures'][0] for x in g['textures'])
    g['textures']=g['textures'][:1]
    for m in g['materials']:m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sLLL4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js)
        f.write(struct.pack('<L4s',len(buf),b'BIN\0')+buf)
