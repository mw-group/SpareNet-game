# Validate binary output with a fresh read of indices, positions and UV values.
limits={'hall':2600,'hall-far':120,'hall-roof':350,'door-hall':450,'tower':2600,'tower-far':170,'mill':1800,'mill-far':150,'sails':700,'sails-far':60,'light':2200,'light-far':160}
def read_glb(path):
    buf=open(path,'rb').read()
    sig,version,size,sz,header=struct.unpack_from('<4sIII4s',buf)
    assert sig==b'glTF' and version==2 and size==len(buf) and header==b'JSON'
    data=json.loads(buf[20:20+sz]);payload=buf[28+sz:]
    def by(idx):
        ref=data['bufferViews'][idx];i=ref.get('byteOffset',0)
        return payload[i:i+ref['byteLength']]
    def source(idx):
        ref=data['accessors'][idx]
        return np.frombuffer(by(ref['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[ref['componentType']],offset=ref.get('byteOffset',0)).reshape(ref['count'],-1)
    return data,by,source
def extent(label):
    d,by,src=read_glb('refs/'+label+'.glb')
    pos=np.vstack([src(p['attributes']['POSITION']) for m in d['meshes'] for p in m['primitives']])
    return np.ptp(pos,axis=0)
def check_coverage(name,triangles):
    # Use actual GLB windings (+Y up) so that reversed triangles cannot
    # pass just because the two sides look alike in a two-sided renderer.
    p=triangles.astype('f8')
    area=.5*np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    if name=='hall-roof':
        assert len(p)<=258+60
        # Exclude the turned-down outer lip beyond the stonework.
        ceiling=(p[:,:,1].max(1)<5.2)&(abs(p[:,:,0]).max(1)<4.5)&(abs(p[:,:,2]).max(1)<4.8)
        q=p[ceiling]
        assert (area[ceiling,1]<0).all()
        x,y,z=q.transpose(2,0,1)
        assert np.all((abs(x)<=3.90001)&(abs(z)<=4.40001)&(y>=5))
        bevel=np.where(z>0,.105,.21)
        assert np.all((3.9-abs(x))/bevel+(4.4-abs(z))/.21>=.9999)
        covered=-area[ceiling,1].sum()
        assert abs(covered-(7.8*8.8-.105*.21-.21*.21))<.0001
        log('Timber ceiling',round(covered,4),'square metres facing down')
    if name=='hall-far':
        edges=Counter((tuple(t[j-1]),tuple(t[j])) for t in p for j in range(3))
        assert all(count==1 and edges[b,a]==1 for (a,b),count in edges.items())
        rear=area[p[:,:,1].max(1)>5,2]
        profile=(1.84+1.416)*.46+2*1.416*1.298+(1.416+1.27)*.193
        for sign in [-1,1]:
            assert abs(np.maximum(0,sign*rear).sum()-profile)<.0001
        log('Envelope closed on both sides',round(profile,4),'square metres each')
def verify():
    rows=[]
    for name,budget in limits.items():
        d,by,src=read_glb('out/'+name+'.glb')
        near=not name.endswith('-far')
        lamps=name in ('light','mill')
        assert [m['name'] for m in d['meshes']]==(['hard','hard-light'] if lamps else ['hard'])
        assert [m['name'] for m in d['materials']]==(['set','lit_shine'] if lamps else ['set'])
        assert len(d['images'])==1 and by(d['images'][0]['bufferView'])==jpeg
        count=0;V=[];uvmin=1024
        for mesh in d['meshes']:
            for p in mesh['primitives']:
                a=p['attributes'];assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
                index=src(p['indices']).reshape(-1,3);count+=len(index)
                v=src(a['POSITION']);T=src(a['TEXCOORD_0'])[index]*1024
                if name in ('hall-roof','hall-far'):check_coverage(name,v[index])
                assert np.isfinite(T).all() and T.min()>=4.98 and T.max()<=1019.02
                assert np.abs(np.linalg.norm(src(a['NORMAL']),axis=1)-1).max()<.001
                V.append(v)
                if near:
                    Q=v[index];e,f=(Q[:,1:]-Q[:,:1]).transpose(1,0,2)
                    g,h=(T[:,1:]-T[:,:1]).transpose(1,0,2)
                    S=np.linalg.norm(np.cross(e,f),axis=1)
                    assert S.min()>.000001,(name,S.min())
                    uvmin=min(uvmin,float(np.sqrt(abs(g[:,0]*h[:,1]-g[:,1]*h[:,0])/S).min()))
                    assert uvmin>=70,(name,uvmin)
        delta=np.ptp(np.vstack(V),axis=0)/extent(name.removesuffix('-far'))-1
        log('verified',name,count,'bounds difference %',np.round(delta*100,2),'minimum density',round(uvmin,2) if near else 'distance')
        assert np.max(abs(delta))<=.05
        assert count==stats[name][0] and count<=budget
        assert near or stats[name][1:]==(1,0)
        rows.append(f'| {name} | {count} / {budget} | {stats[name][1]} |')
    with open('out/notes.md','w') as out:
        out.write("""# The Valley Post

All twelve models embed the same 1024 × 1024 JPEG at quality 97. The shared trims have 10 px of padding between patches. Every near triangle has at least 70 px/m measured from UV area divided by surface area, taking the square root.

| Asset | Triangles / limit | Connected shells |
| --- | ---: | ---: |
"""+'\n'.join(rows)+"""

The glass shares its boundary with the frame and exports as `hard-light` with `lit_shine`. Counts include the glass.

The roof gained 56 triangles. Two timber beams divide the ceiling into three recessed bays. The open border in the underside view rests on the walls. The grass and planks share the original grass patch of the atlas.

The hall faces +Y. Seat the door at (0, 5, 0) and the roof at the hall origin. The sail hub sits at (0, −3.55, 8.6) in Blender coordinates.

The emblem and shingles still soften at 60 m. Some paving and board grain repeat. The distant lamp room has four supports and the distant windows keep their daytime colour.

Rebuild with `node blender.mjs make.py`. Add `-- review` for six views per file and close-ups in `tmp/`. See `tmp/timbers.png`, `tmp/sorting-room.png` and `tmp/60m.png`.
""")
verify()
