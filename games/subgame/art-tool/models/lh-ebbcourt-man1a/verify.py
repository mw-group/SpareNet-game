"""Read the shipped GLB back independently from the build arrays."""
import collections,struct,os,math
import numpy as np
from mathutils.bvhtree import BVHTree
from deliver import read,arr,src,dest
def components(faces,n):
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for a,b,c in faces:
        parent[root(b)]=root(a);parent[root(c)]=root(a)
    return np.array([root(i) for i in range(n)])
def edges(faces):
    return np.vstack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
def validate():
    a,s=read(src);g,b=read(dest)
    def names(d,k):return [o['name'] for o in d[k]]
    def joints(d):return [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
    def spans(d,data):
        out={}
        for clip in d['animations']:
            time=np.concatenate([arr(d,data,x['input']).ravel() for x in clip['samplers']])
            out[clip['name']]=(float(time.min()),float(time.max()))
        return out
    old=spans(a,s);new=spans(g,b)
    assert old==new
    print('ranges',new)
    assert joints(a)==joints(g)
    for key in ('materials','meshes','animations'):assert names(a,key)==names(g,key)
    assert a['nodes']==g['nodes'] and a['skins']==g['skins'] and a['animations']==g['animations']
    for i in {c[k] for anim in g['animations'] for c in anim['samplers'] for k in ('input','output')}|{g['skins'][0]['inverseBindMatrices']}:
        assert arr(a,s,i).tobytes()==arr(g,b,i).tobytes()
    assert len(g['images'])==len(g['textures'])==len(g['materials'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    bv=g['bufferViews'][g['images'][0]['bufferView']]
    jpg=b[bv['byteOffset']:][:bv['byteLength']]
    assert jpg==open('tmp/wax.jpg','rb').read() and jpg.startswith(b'\xff\xd8')
    p=g['meshes'][0]['primitives'][0]
    attrs={k:arr(g,b,i) for k,i in p['attributes'].items()}
    assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
    for ar in attrs.values():assert np.isfinite(ar).all()
    assert np.allclose(attrs['WEIGHTS_0'].sum(axis=1),1,atol=2e-6)
    assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=1e-5)
    assert attrs['JOINTS_0'].max()<len(joints(g))
    weights=(attrs['WEIGHTS_0']>0).sum(axis=1).max()
    pos,lookup=np.unique(attrs['POSITION'],axis=0,return_inverse=True)
    lookup=lookup.ravel()
    assert pos[:,1].min()==0 and pos[:,1].max()==np.ptp(arr(a,s,0)[:,1])
    raw=arr(g,b,p['indices']).reshape(-1,3)
    f=lookup[raw]
    assert len(f)<=5600
    comp=components(f,len(pos));shells=len(set(comp))
    assert shells==1
    ed=edges(f)
    pairs=collections.Counter(map(tuple,ed))
    assert all(n==1 and pairs[(u,v)]==1 for (v,u),n in pairs.items())
    assert len(pos)-len(ed)//2+len(f)==2
    tree=BVHTree.FromPolygons(pos.tolist(),f.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(f[i])&set(f[j])]
    assert not hits,hits[:4]
    # Confirm UV edges in distinct charts have the required space.
    tex=attrs['TEXCOORD_0'].astype(float)*1024
    assert tex.min()>=8 and tex.max()<=1016
    charts=components(raw,len(tex))
    bound=collections.Counter(map(tuple,np.sort(edges(raw),axis=1)))
    border=np.array([k for k,v in bound.items() if v==1])
    x,y=tex[border].transpose(1,0,2)
    dist=1024
    for i in np.unique(charts):
        pt=tex[charts==i];mask=charts[border[:,0]]!=i
        e=y[mask]-x[mask];q=pt[:,None,:]-x[mask][None,:,:]
        t=np.clip(np.sum(q*e,axis=2)/np.sum(e*e,axis=1),0,1)
        dist=min(dist,float(np.sqrt((((q-t[:,:,None]*e)**2).sum(axis=2)).min())))
    assert dist>=8,dist
    u,v,w=tex[raw].transpose(1,0,2)
    v-=u.copy();w-=u
    area=np.abs(v[:,0]*w[:,1]-v[:,1]*w[:,0])*.5
    assert area.min()>.0001
    use=area.sum()/1024**2
    print('Checked surface',len(pos),len(f),shells,'islands',len(set(charts)),dist,use)
    text=f"""# Low tide · man1a

{len(f):,} triangles, {len(pos):,} geometric vertices and {shells} connected shell including hair and fingers. The rest surface is closed with no intersecting nonadjacent triangles. Height is {pos[:,1].max():.6f} m, matching the source span. The old soles were 6.84 mm above zero. The new soles sit at zero.

One embedded 1024 × 1024 quality-99 JPEG supplies the base colour of `wax`. The {len(set(charts))} UV islands occupy {use:.1%} of the atlas with a minimum gap of {dist:.1f} pixels. Normals and UVs are present. Maximum joint influences per vertex are {weights}.

## GLB comparison

Read both files after export. The single mesh `soft` and material `wax` match. All {len(joints(g))} joint names, node transforms, parent links and inverse bind matrices match.

{', '.join('`'+j+'`' for j in joints(g))}

All {len(new)} sampled actions match by name, start, end and channel. The time and value arrays are byte-identical. Times below are seconds on the original timeline.

| Motion | Source end | Export end | Keyed span in both |
| --- | ---: | ---: | ---: |
"""
    for name,(lo,hi) in new.items():
        text+=f"| {name} | {old[name][1]:.6f} | {hi:.6f} | {hi-lo:.6f} |\n"
    text+="""
## Remaining compromises

The shoulders narrow at full overhead reach. At 24 Hz I saw the hand or forearm clip the hair or head in `glad`, `serve` and `spike`. The smile stays fixed even in sad. Toe separation is painted.

## Rebuild

Run `node blender.mjs make.py` here. The build uses the reference rig and the generated portrait, then reimports the GLB for the unlit sheet. The turnaround and portrait prompts are in `concept.txt`.
"""
    open('out/notes.md','w').write(text)
