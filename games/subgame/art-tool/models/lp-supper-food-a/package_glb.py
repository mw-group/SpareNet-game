"""Minimal GLB writer for triangle meshes with one byte-identical JPEG atlas."""
import numpy as np
import struct,json,hashlib
from mathutils.bvhtree import BVHTree

limits=dict(zip(['egg-raw','egg-fried','fish-raw','fish-cut','fish-boiled','fish-fried','prawn-raw','prawn-boiled','prawn-fried','burnt'],[360,440,550,540,400,400,540,540,540,400]))
def write(me,jpg,dest):
    me.calc_loop_triangles()
    # The only splits are UV seams. Normals come from the welded Blender mesh.
    P=[];N=[];T=[];I=[];assigned={}
    for f in me.loop_triangles:
        for li in f.loops:
            idx=me.loops[li].vertex_index
            u,v=me.uv_layers.active.data[li].uv
            key=(idx,u,v)
            if key not in assigned:
                a=me.vertices[idx]
                assigned[key]=len(P)
                P.append((a.co.x,a.co.z,-a.co.y))
                N.append((a.normal.x,a.normal.z,-a.normal.y))
                T.append((u,1-v))
            I.append(assigned[key])
    binary=bytearray()
    views=[];access=[]
    def push(raw,target=None):
        d={'buffer':0,'byteOffset':len(binary),'byteLength':len(raw)}
        if target:d['target']=target
        views.append(d)
        binary.extend(raw)
        binary.extend(bytes(-len(binary)%4))
        return len(views)-1
    def attr(values,kind,bounds=False):
        integer=kind=='SCALAR'
        ar=np.array(values,dtype='<u2' if integer else '<f4')
        d={'bufferView':push(ar.tobytes(),34963 if integer else 34962),'componentType':5123 if integer else 5126,'count':len(ar),'type':kind}
        if bounds:d.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        access.append(d)
        return len(access)-1
    prim={'attributes':{'POSITION':attr(P,'VEC3',True),'NORMAL':attr(N,'VEC3'),'TEXCOORD_0':attr(T,'VEC2')},'indices':attr(I,'SCALAR'),'material':0,'mode':4}
    tex=push(jpg)
    j={'asset':{'version':'2.0','generator':'Blender 5.1 / Galley'},'extensionsUsed':['KHR_materials_unlit'],
       'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'soft','mesh':0}],'meshes':[{'name':'soft','primitives':[prim]}],
       'materials':[{'name':'wax','extensions':{'KHR_materials_unlit':{}},'pbrMetallicRoughness':{'metallicFactor':0,'baseColorTexture':{'index':0}}}],
       'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
       'images':[{'bufferView':tex,'mimeType':'image/jpeg','name':'Galley'}],
       'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(binary)}]}
    js=json.dumps(j,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    out=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(binary),len(js),0x4e4f534a)+js+struct.pack('<II',len(binary),0x004e4942)+binary
    dest.write_bytes(out)

def distance_pairs(tri):
    # Test vertex-to-face and edge-to-edge distances on non-adjacent faces
    # whose expanded bounds can come within 5 mm.
    lo=tri.min(1);hi=tri.max(1)
    pairs=np.all(lo[:,None]<hi[None]+.005,axis=2)
    i,j=np.nonzero(np.triu(pairs & pairs.T,1))
    joint=(np.sum((tri[i,:,None]-tri[j,None,:])**2,axis=-1)<1.e-14).any(axis=(1,2))
    i=i[~joint];j=j[~joint]
    A=tri[i];B=tri[j]
    def unit(t):
        a,b,c=t.transpose(1,0,2)
        n=np.cross(b-a,c-a)
        return n/np.linalg.norm(n,axis=-1)[:,None]
    na=unit(A);nb=unit(B)
    dot=lambda x,y:(x*y).sum(-1)
    def pt_face(a,t,n):
        a=a[:,None,:]
        D=t-a
        E=np.roll(t,-1,axis=1)-t
        on=(dot(np.cross(E,n[:,None]),D)>=0).all(1)
        plane=abs(dot(D[:,0],n))
        param=np.clip(-dot(D,E)/dot(E,E),0,1)
        edge=np.linalg.norm(D+param[:,:,None]*E,axis=2).min(1)
        return np.where(on,plane,edge)
    D=np.full(len(A),100.)
    for k in range(3):
        D=np.minimum(D,pt_face(A[:,k],B,nb))
        D=np.minimum(D,pt_face(B[:,k],A,na))
        r=A[:,(k+1)%3]-A[:,k]
        for l in range(3):
            offset=B[:,l]-A[:,k]
            s=B[:,(l+1)%3]-B[:,l]
            n=np.cross(r,s)
            div=dot(n,n)
            d=np.maximum(div,1e-22)
            x=dot(np.cross(offset,s),n)/d
            y=dot(np.cross(offset,r),n)/d
            ok=(div>1e-22)&(x>=0)&(x<=1)&(y>=0)&(y<=1)
            D=np.minimum(D,np.where(ok,abs(dot(offset,n))/np.sqrt(d),100.))
    return i,j,D,dot(na,nb)
def inspect(a):
    co,inverse=np.unique(a['co'],axis=0,return_inverse=True)
    f=inverse.ravel()[a['faces']]
    edges={}
    graph=[set() for p in co]
    for tri in f:
        for x,y in zip(tri,np.roll(tri,-1)):
            assert x!=y and (x,y) not in edges
            edges[(x,y)]=1
            graph[x].add(y);graph[y].add(x)
    assert all((y,x) in edges for x,y in edges)
    seen=set();groups=[]
    for i in range(len(co)):
        if i in seen:continue
        group=[i];seen.add(i)
        for v in group:
            for z in graph[v]:
                if z not in seen:seen.add(z);group.append(z)
        groups.append(group)
    tree=BVHTree.FromPolygons(co,f,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(f[i])&set(f[j])]
    assert not hits,hits
    tris=co[f]
    norm=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    assert np.linalg.norm(norm,axis=1).min()>1e-7
    for group in groups:
        sel=np.isin(f[:,0],group)
        assert np.sum(tris[sel,0]*norm[sel])>0
    minedge=np.linalg.norm(tris-np.roll(tris,1,axis=1),axis=-1).min()
    assert minedge>=.010
    i,j,d,align=distance_pairs(tris)
    bad=(align>.85)&(d<.005-1e-7)
    if bad.any():print('Nearby faces:',[(int(u),int(v),round(float(z*1e3),2),round(float(w),2)) for u,v,z,w in zip(i[bad],j[bad],d[bad],align[bad])][:20])
    return len(groups),minedge,bad.sum()

def margin(models):
    # Check the closest UV boundary segments of every pair of atlas charts.
    charts={}
    for s in models.values():
        for patch in sorted(set(s.patches)):
            q=s.uv[np.array(s.patches)==patch].reshape(-1,3,2)
            e=np.concatenate([q[:,[a,(a+1)%3]] for a in range(3)])
            edges={}
            for a,b in np.round(e,5):
                pair=tuple(sorted([tuple(a),tuple(b)]))
                edges[pair]=edges.get(pair,0)+1
            charts[patch]=np.array([pair for pair,x in edges.items() if x==1])
    gap=1024
    def dist(a,b):
        p=a.reshape(-1,1,2)
        u=b[:,0];ab=b[:,1]-u
        t=np.clip(((p-u)*ab).sum(-1)/(ab*ab).sum(-1),0,1)
        return np.linalg.norm(p-u-t[...,None]*ab,axis=-1).min()
    for i,a in enumerate(charts.values()):
        for b in list(charts.values())[:i]:
            gap=min(gap,dist(a,b),dist(b,a))
    return gap
def compare(out,refs,read,models,usage):
    shared=None
    rows=[]; minimum=1
    def names(j):
        return [[e['name'] for e in j[k]] for k in ['nodes','meshes','materials']]
    def vec(x):
        return ' / '.join('%.4f'%a for a in x)
    for key,limit in limits.items():
        r,_,ref=refs[key]
        doc,blob,a=read(out/(key+'.glb'))
        assert names(doc)==names(r)==[['soft'],['soft'],['wax']]
        assert doc['nodes']==r['nodes']==[{'name':'soft','mesh':0}]
        assert all(k not in doc for k in ('animations','cameras','skins','lights'))
        assert set(doc['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert np.max(abs(np.linalg.norm(a['NORMAL'],axis=1)-1))<.001
        assert len(doc['images'])==1 and doc['images'][0]['mimeType']=='image/jpeg'
        im=doc['bufferViews'][doc['images'][0]['bufferView']]
        b=blob[im['byteOffset']:im['byteOffset']+im['byteLength']]
        if shared is None:shared=b
        assert b==shared and b.startswith(b'\xff\xd8')
        assert a['TEXCOORD_0'].min()>0 and a['TEXCOORD_0'].max()<1
        assert len(a['faces'])<=limit
        lo,hi=a['co'].min(0),a['co'].max(0)
        dif=max(np.max(abs(lo-ref['co'].min(0))),np.max(abs(hi-ref['co'].max(0))))
        assert dif<1e-6
        shells,edge,bad=inspect(a)
        assert shells==len(models[key].shells) and bad==0
        expected_uv=models[key].uv
        actual_uv=a['TEXCOORD_0'][a['faces']]*1024
        assert abs(expected_uv-actual_uv).max()<.001
        e0=actual_uv[:,1]-actual_uv[:,0]
        e1=actual_uv[:,2]-actual_uv[:,0]
        assert np.min(abs(e0[:,0]*e1[:,1]-e0[:,1]*e1[:,0]))>1e-4
        minimum=min(edge,minimum)
        print(key,'verified',shells,'shells, edge min',round(edge*1000,2),'mm, proximity flags',bad,flush=True)
        rows.append(f'| {key} | {len(a["faces"])} / {limit} | {shells} | {vec(lo)} | {vec(hi)} | {dif*1000:.4f} | match |')
    gap=margin(models)
    print('Atlas margin',gap,flush=True)
    assert gap>=8
    desc=f"""# Galley food

All ten exports use the same 1024 × 1024 sRGB JPEG at quality 99. The image occupies {len(shared):,} bytes per file. The UV islands cover {usage:.1f}% of the atlas with {gap:.1f} pixels of minimum separation. All light and texture are in the unlit base colour.

JPEG SHA-256 `{hashlib.sha256(shared).hexdigest()}`

## Export checks

I read each GLB back and compared it to its namesake in refs. Every row marked match has the same mesh object and mesh data name `soft`, the same material `wax` and the same identity transform at the origin (0, 0, 0). Both box corners are in Blender X / Y / Z metres. Error is the largest difference across their six coordinates. The small offsets from floor height follow the originals.

| Asset | Triangles / limit | Shells | Minimum | Maximum | Error (mm) | Names and origin |
|---|---:|---:|---|---|---:|---|
"""+'\n'.join(rows)+f"""

Shells are counted after welding coincident positions across UV seams. Each is closed with outward winding. I found no triangle intersections or separate surfaces within 5 mm facing the same way. The shortest mesh edge is {minimum*1000:.2f} mm. Separate shells represent individual eggs, slices or bites.

## Art review

The forked tail and prawn fan still have angular tips in close-up. The subtle white flakes on the boiled fish soften at the far end of the game view.

## Rebuild

Run `node blender.mjs make.py` here. The build creates the meshes in Blender, paints the shared atlas, writes the GLBs, checks them and renders the sheet. The turnaround in `concept.png` guided the shapes and palette.

The unlit distance study in `tmp/game.png` approximates a 720p screen with a 45° vertical field of view. The rows show 6 m and 9 m from the front, followed by the same distances from the reverse angle. Ground shadows only appear on the presentation sheet.
"""
    (out/'notes.md').write_text(desc)
