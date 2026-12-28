"""Compare the final GLBs directly with the source chunks, including clips and bind matrices."""
from source import *
import hashlib

def border_charts(a):
    tri=a.arr('idx').reshape(-1,3)
    edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
    edges,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    boundary=edges[n==1]
    uv=a.arr('TEXCOORD_0').astype(float)*1024
    for v in shells(a):
        lines=boundary[np.isin(boundary[:,0],v)]
        assert len(lines)
        yield uv[lines],uv[v].min(0),uv[v].max(0)

def distance2(A,B):
    point=A[:,0,None,:]-B[None,:,0,:]
    direction=B[None,:,1,:]-B[None,:,0,:]
    t=((point*direction).sum(-1)/np.maximum(1e-15,(direction**2).sum(-1))).clip(0,1)
    return np.sum((point-t[:,:,None]*direction)**2,axis=-1).min()

def spacing(charts):
    nearest=1e9
    for j,(a,lo,hi) in enumerate(charts):
        for b,L,H in charts[:j]:
            if np.sum(np.maximum(0,np.maximum(lo-H,L-hi))**2)>=nearest:continue
            nearest=min(nearest,distance2(a,b),distance2(b,a))
    return np.sqrt(nearest)

def inspect_topology(a):
    vertices,idx=np.unique(a.arr('POSITION'),axis=0,return_inverse=True)
    tri=idx.ravel()[a.arr('idx').reshape(-1,3)]
    edges=np.concatenate([tri[:,[i,(i+1)%3]] for i in range(3)])
    unique,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    return dict(shells=len(shells(a,'pos')),boundary_edges=int((n==1).sum()),nonmanifold=int((n>2).sum()),triangles=len(tri))

def check(folder,batch=False):
    rows=[]
    together=[]
    for i in range(6):
        a=Glb(path_a(i))
        filename=folder/f'man{i}b.glb'
        b=Glb(filename)
        old=Glb(path_b(i))
        f=filename.read_bytes()
        assert struct.unpack('<4sII',f[:12])==(b'glTF',2,len(f))
        assert len(b.b)==b.g['buffers'][0]['byteLength']
        assert all(v.get('byteOffset',0)%4==0 and v.get('byteOffset',0)+v['byteLength']<=len(b.b) for v in b.g['bufferViews'])
        assert b.g.get('images') and len(b.g['images'])==1 and b.g['images'][0]['mimeType']=='image/jpeg'
        assert a.g.keys()==b.g.keys()
        for k in a.g:
            if k not in ('buffers','bufferViews'):assert a.g[k]==b.g[k],k
        assert not set(b.g).intersection(['cameras','lights'])
        assert not b.mesh.get('targets') and set(b.mesh['attributes'])=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
        assert len(b.g['animations'])==13
        assert len(b.g['bufferViews'])==len(a.g['bufferViews'])
        idxuv=a.mesh['attributes']['TEXCOORD_0']
        uvview=a.g['accessors'][idxuv]['bufferView']
        for j,(v,w) in enumerate(zip(a.g['bufferViews'],b.g['bufferViews'])):
            if j==b.g['images'][0]['bufferView'] or (batch and j==uvview): continue
            assert v['byteLength']==w['byteLength']
            va,wb=v.get('byteOffset',0),w.get('byteOffset',0)
            assert a.b[va:va+v['byteLength']]==b.b[wb:wb+w['byteLength']],(i,j)
        for j in range(len(a.g['accessors'])):
            if batch and j==idxuv:continue
            assert np.array_equal(a.arr(j),b.arr(j)),(i,j)
        tex=b.image()
        assert tex[:2]==b'\xff\xd8' and tex[-2:]==b'\xff\xd9'
        p=tex.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',tex,p+5)==(1024,1024) and tex[p+11]==17
        uv=b.arr(idxuv)
        assert uv.min()>=0. and uv.max()<=1.
        charts=list(border_charts(b))
        together.extend(charts)
        topo=inspect_topology(b)
        assert topo['triangles']<=5700
        pos=b.arr('POSITION')
        size=np.ptp(pos,axis=0)
        previous=np.ptp(old.arr('POSITION'),axis=0)
        diff=(size/previous-1)*100
        assert pos[:,1].min()==0
        entry={'player':filename.stem,**topo,'dimensions_m':size.tolist(),'percent_change':diff.tolist(),
               'source':str(path_a(i)), 'identical_uv':bool(np.array_equal(a.arr(idxuv),uv)),
               'chart_count':len(charts),'margin_pixels':float(spacing(charts)),
               'texture_sha256':hashlib.sha256(tex).hexdigest(),
               'identical_source_accessors':len(a.g['accessors'])-int(batch),
               'joints':len(b.g['skins'][0]['joints']),'animations':[c['name'] for c in b.g['animations']]}
        print(filename,topo,'gap',round(entry['margin_pixels'],3),'px','accessors preserved',entry['identical_source_accessors'],'JPEG',entry['texture_sha256'][:10])
        rows.append(entry)
    if batch:
        assert len(set(r['texture_sha256'] for r in rows))==1
        gap=spacing(together)
        print('Min shared UV island spacing',gap)
        assert gap>=7.999
    wh=struct.unpack_from('>II',(folder/'sheet.png').read_bytes(),16)
    assert wh==(1600,1330)
    Path(f'tmp/comparison-{folder.name}.json').write_text(json.dumps(rows,indent=2)+'\n')
    return rows
if __name__=='__main__':
    check(Path('out'))
    check(Path('shared'),True)

def write_notes(folder,rows,batch=False):
    explanation=(
        'All six GLBs embed the same 1024 × 1024 JPEG. The 250 UV islands were moved, scaled and rotated to share it, with 8 px between islands. The smaller prints and hair look softer up close.'
        if batch else
        'Each GLB keeps its original UVs and embeds its own 1024 × 1024 JPEG. The six source layouts overlap, so a single image requires repacking. The [shared set](../shared/sheet.png) does that for batching.'
    )
    body=['# Ebb Court · Team B','',explanation,'',
          '| Player | Triangles | Shells | Min. UV gap |',
          '| --- | ---: | ---: | ---: |']
    for r in rows:
        body.append(f"| {r['player']} | {r['triangles']:,} | {r['shells']} | {r['margin_pixels']:.2f} px |")
    body.extend(['','Shells count connected surfaces after welding identical positions. The flower on man0b is separate. The geometry, normals, skin weights, 14 bones, names and 13 clips match each finished A player.',
        '', '## Fit and finish','',
        'I kept the finished silhouettes. Compared with the old B models, depth is up 11.8% on man0b, 15.0% on man1b, 8.7% on man4b and 6.1% on man5b. Man4b is also 6.0% wider. Other dimensions are within 5%.',
        '', 'The underarm binding on man0b and man1b still looks a little uneven when the arms lift.',''])
    (folder/'notes.md').write_text('\n'.join(body))
