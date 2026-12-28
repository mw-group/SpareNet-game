import numpy as np, json,struct,math,os,hashlib,collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from layout import slots
limits={'bookpile':940,'bookrow':830,'notes':320,'notes2':320,'envelope':220,'calc':1270,'keyboard':1020,'phone':310,'globe':1250}
def parse(f):
    b=open(f,'rb').read()
    magic,version,size,length,typ=struct.unpack_from('<4s4I',b)
    assert magic==b'glTF' and version==2 and size==len(b)
    d=json.loads(b[20:20+length]);blob=b[28+length:]
    def view(i):
        bv=d['bufferViews'][i]
        s=bv.get('byteOffset',0)
        return blob[s:s+bv['byteLength']]
    def a(i):
        acc=d['accessors'][i]
        return np.frombuffer(view(acc['bufferView']),dtype={5126:'f',5123:'H',5125:'I'}[acc['componentType']],offset=acc.get('byteOffset',0)).reshape(acc['count'],-1)
    assert len(d['meshes'])==len(d['nodes'])==len(d['materials'])==1
    assert len(d['meshes'][0]['primitives'])==1
    p=d['meshes'][0]['primitives'][0];attr=p['attributes']
    assert all(t not in d['nodes'][0] for t in ['translation','rotation','scale','matrix'])
    assert not set(['animations','cameras','skins','extensionsRequired'])&d.keys()
    assert 'targets' not in p
    ident=(d['nodes'][0]['name'],d['meshes'][0]['name'],d['materials'][p['material']]['name'])
    verts=a(attr['POSITION'])
    bounds=np.array([verts.min(0),verts.max(0)])
    if 'images' not in d:return ident,bounds
    assert len(d['textures'])==len(d['images'])==1
    assert d['images'][0]['mimeType']=='image/jpeg'
    assert d['materials'][0]['pbrMetallicRoughness']['baseColorTexture']=={'index':0}
    assert set(attr)=={'NORMAL','POSITION','TEXCOORD_0'}
    assert np.max(abs(np.linalg.norm(a(attr['NORMAL']),axis=1)-1))<.0001
    img=view(d['images'][0]['bufferView'])
    assert img==open('tmp/Desk.jpg','rb').read()
    assert img[:2]==b'\xff\xd8' and struct.unpack_from('>HH',img,img.index(b'\xff\xc0')+5)==(1024,1024)
    return ident,bounds,verts,a(p['indices']).reshape(-1,3),a(attr['TEXCOORD_0']),img

def check(name,debug=False):
    ident,old=parse('refs/'+name+'.glb')
    new,box,v,f,uv,img=parse('out/'+name+'.glb')
    assert new==ident==('hard','hard','solid')
    assert len(f)<=limits[name]
    assert abs(box-old).max()<1.e-4
    # Weld positions split by the GPU at normal/UV seams.
    xyz,idx=np.unique(v,axis=0,return_inverse=True)
    idx=idx.flatten();tri=idx[f]
    u=uv[f]*1024
    assigned=np.zeros(len(f),dtype=int)
    for k,(x,y,w,h) in slots.items():
        assigned+=((u-[x+4.99,y+4.99]>=0)&(u-[x+w-4.99,y+h-4.99]<=0)).all(axis=(1,2))
    if (assigned!=1).any():print("MARGIN",name,u[assigned!=1][:3]);assert debug
    ax=u[:,1]-u[:,0];ay=u[:,2]-u[:,0]
    areas=abs(ax[:,0]*ay[:,1]-ax[:,1]*ay[:,0])*.5
    assert areas.min()>.000001
    if debug:
        print('uvzero',name,(areas<.00001).sum(),areas.min())
        if min(areas)<.00001: print(u[areas<.00001][:3])
    q=xyz[tri]
    lengths=np.linalg.norm(q-np.roll(q,1,axis=1),axis=2)
    assert lengths.min()>=.01
    normals=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    assert np.linalg.norm(normals,axis=1).min()>.000002
    directed=collections.Counter()
    adj=collections.defaultdict(set)
    for i,j,k in tri:
        for a,b in [(i,j),(j,k),(k,i)]:
            adj[a].add(b);directed[(a,b)]+=1
    assert all(q==1 and directed.get((b,a))==1 for (a,b),q in directed.items())
    todo=set(adj);shells=0
    while todo:
        shells+=1
        group=set();stack=[todo.pop()]
        while stack:
            a=stack.pop();group.add(a)
            stack.extend(adj[a]&todo);todo-=adj[a]
        pick=np.isin(tri[:,0],list(group))
        vol=(normals[pick]*q[pick,0]).sum()/6
        assert vol>0,vol
    tree=BVHTree.FromPolygons(xyz.tolist(),tri.tolist(),all_triangles=True)
    assert not probe_surface(xyz,tri,tree,q,normals)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tri[i])&set(tri[j])]
    print('CHECK',name,len(f),shells,'min edge',lengths.min(),'intersections',len(hits))
    if debug:
        for i,j in hits[:3]:print(i,j,q[i],q[j])
    else:assert not hits
    return box,old,len(f),shells,hashlib.sha256(img).hexdigest(),v,f

def probe_surface(xyz,tri,tree,q,normals):
    # Probe centroids and the three quarter-points. Ignore edge neighbours,
    # which naturally converge at every join.
    n=normals/np.linalg.norm(normals,axis=1)[:,None]
    issues=[]
    for i,face in enumerate(q):
        center=face.mean(0)
        for p in [center]+list(center*.25+face*.75):
            for sign in [1,-1]:
                direction=Vector(n[i])*sign
                loc,other,index,dist=tree.ray_cast(Vector(p)+direction*.0002,direction,.03978)
                if index!=None and index!=i and n[i].dot(n[index])>.85 and not set(tri[i]).intersection(tri[index]):
                    issues.append((i,index,dist))
    if issues:print('close',issues[:8])
    return issues

def report():
    data={n:check(n) for n in limits}
    assert len({d[4] for d in data.values()})==1
    # Index numbers for UV seam copies vary with the island coordinates.
    # Compare all 858 oriented triangle corners in order after indexing.
    def corners(n):
        v,f=data[n][5:7]
        return v[f]
    assert np.array_equal(corners('notes'),corners('notes2'))
    msg=['# Blotter  /  Writing desk','',
    f"{sum(q[2] for q in data.values()):,} triangles across nine static meshes. Each GLB embeds the same **1024 × 1024 RGB JPEG** in Base Color. The map includes painted shading. The scene uses metres with the front towards Blender −Y. All views use unlit colour.",'',
    '## Export checks','',
    'I read back the exported GLBs and compared them with their counterparts in `refs/`. All nine use one node and mesh named `hard`, one material named `solid` and the original identity transform at (0, 0, 0). The box columns give the shared reference and export bounds in glTF XYZ metres, with +Y up. The error column is the largest absolute change across the six bounds.','',
    '| File | Triangles / cap | Shells | Minimum XYZ | Maximum XYZ | Max error (m) | Names / origin |',
    '| --- | ---: | ---: | --- | --- | ---: | --- |']
    def point(x):return ', '.join(f'{float(t)+0:.3f}' for t in x)
    for n,(bounds,old,count,shells,digest,_,_) in data.items():
        msg.append(f'| {n}.glb | {count} / {limits[n]} | {shells} | {point(bounds[0])} | {point(bounds[1])} | {float(abs(old-bounds).max()):.6f} | match |')
    msg.extend(['',
    'Shells count connected surfaces after welding coincident positions across UV and normal splits. The pile is joined at the cover contacts. The upright volumes are separate. The globe and its stand are separate shells. Both note pads have identical geometry.','',
    'Every shell is closed with consistent winding. The files contain positions, normals and UVs. All nine copies of the JPEG match byte for byte. Distinct painted regions have 10 pixels of separation. Repeated surfaces reuse the same UVs.','',
    '## Finish notes','',
    'The globe has a slightly faceted outline close up. At 80 m the keyboard legends and small spine numerals lose clarity first. The large colour groups and silhouettes still read.','',
    'Rebuild from the project folder with `node blender.mjs make.py`.'])
    open('out/notes.md','w').write('\n'.join(msg)+'\n')
