"""Read the final GLBs independently, with no Blender data blocks or source geometry."""
from pathlib import Path
import struct,json
import numpy as np
def load(path):
    raw=Path(path).read_bytes()
    assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
    end=20+struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:end]),raw[end+8:]
def block(g,b,v):
    q=g['bufferViews'][v];j=q.get('byteOffset',0)
    return b[j:j+q['byteLength']]
def array(pair,i):
    g,b=pair;q=g['accessors'][i]
    n=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[q['type']]
    return np.frombuffer(block(g,b,q['bufferView']),dtype={5121:'u1',5123:'<u2',5126:'<f4',5125:'<u4'}[q['componentType']],count=q['count']*n,offset=q.get('byteOffset',0)).reshape(-1,n)
def clips(pair):
    g,b=pair
    return {x['name']:max(float(np.ptp(array(pair,k['input']))) for k in x['samplers']) for x in g.get('animations',[])}
def joints(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
def check_jpg(buf,size):
    assert buf[:2]==b'\xff\xd8'
    k=2
    while k<len(buf):
        code,length=struct.unpack_from('>HH',buf,k)
        if code==0xffdb and buf[k+4]==0:
            assert buf[k+5:k+9]==bytes([2,1,1,1])
        if code==0xffc0:
            assert struct.unpack_from('>HH',buf,k+5)==(size,size)
            return
        k+=2+length
    raise ValueError('missing JPEG frame')
def margins(uv,tri):
    # A box separation gives a conservative lower bound on the island gap.
    labels=np.arange(len(uv))
    edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
    for k in range(200):
        old=labels.copy()
        for a,b in [edges.T,edges.T[::-1]]:np.minimum.at(labels,a,labels[b])
        labels=labels[labels]
        if np.array_equal(old,labels):break
    patches=[uv[labels==t]*4096 for t in np.unique(labels)]
    gap=4096.
    for i,p in enumerate(patches):
        for q in patches[:i]:
            gap=min(gap,np.linalg.norm(np.maximum(0,np.maximum(p.min(0)-q.max(0),q.min(0)-p.max(0)))))
    print('Charts',len(patches),'min. box spacing',gap)
    return gap
def inspect(pair,far):
    g,b=pair
    assert len(g['meshes'])==1 and g['meshes'][0]['name']=='body'
    assert len(g['images'])==(3 if far else 6)
    for i in g['images']:
        assert i['mimeType']=='image/jpeg'
        check_jpg(block(g,b,i['bufferView']),1024 if far else 4096)
    p=[];f=[];weights=[];joints=[];spacing=[]
    for prim in g['meshes'][0]['primitives']:
        a={k:array(pair,v)for k,v in prim['attributes'].items()}
        assert all(np.isfinite(x).all() for x in a.values())
        assert np.allclose(a['WEIGHTS_0'].sum(1),1)
        assert (np.abs(np.linalg.norm(a['TANGENT'][:,:3],axis=1)-1)<1e-4).all()
        assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1)
        tri=array(pair,prim['indices']).reshape(-1,3).astype(int)
        assert 'COLOR_0' not in a and 'targets' not in prim
        assert 'extensions' not in prim
        t=a['TEXCOORD_0'];assert t.min()>=0 and t.max()<=1
        if not far:
            spacing.append(margins(t,tri))
            assert spacing[-1]>=16
        area=t[tri[:,1]]-t[tri[:,0]];d=t[tri[:,2]]-t[tri[:,0]]
        print('UV fold check',len(tri),'zero',np.sum(np.abs(area[:,0]*d[:,1]-area[:,1]*d[:,0])<1e-11))
        f.append(tri+sum(map(len,p)))
        p.append(a['POSITION'])
        joints.append(a['JOINTS_0']);weights.append(a['WEIGHTS_0'])
    xyz=np.concatenate(p);f=np.concatenate(f)
    assert abs(xyz[:,1].min())<1.e-5 and abs(xyz[:,1].max()-1.88)<1.e-5
    assert len(f)<=(9000 if far else 40000)
    # weld only the export splits, then count closed components
    v,ii,remap=np.unique(xyz,axis=0,return_index=True,return_inverse=True)
    w=np.concatenate(weights);j=np.concatenate(joints)
    assert np.array_equal(w[ii][remap],w) and np.array_equal(j[ii][remap],j)
    f=remap[f]
    edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    e,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(count==2)
    labels=np.arange(len(v))
    for i in range(200):
        before=labels.copy()
        for a,b in [e.T,e.T[::-1]]:np.minimum.at(labels,a,labels[b])
        labels=labels[labels]
        if (before==labels).all():break
    print('Verified bounds',xyz.min(0),xyz.max(0),'welded points',len(v))
    return len(f),len(np.unique(labels)),spacing
def report():
    reference=load('refs/cv-moves.glb')
    near=load('out/cv-cop-2.glb')
    far=load('out/cv-cop-2-far.glb')
    stats=[inspect(p,i) for i,p in enumerate((near,far))]
    bones=joints(reference[0]);sources=clips(reference)
    assert bones==joints(near[0])==joints(far[0])
    assert sources==clips(near) and not clips(far)
    assert near[0]['nodes']==far[0]['nodes']
    assert near[0]['nodes'][1:]==reference[0]['nodes'][1:]
    assert near[0]['nodes'][0]['scale']==[1.88/1.78]*3
    for x,y in zip(reference[0]['animations'],near[0]['animations']):
        assert x['channels']==y['channels'] and x['name']==y['name']
        assert len(x['samplers'])==len(y['samplers'])
        for l,r in zip(x['samplers'],y['samplers']):
            for k in ['input','output']:
                assert np.array_equal(array(reference,l[k]),array(near,r[k]))
    print('All bone names and clips OK',len(bones),len(sources))
    import motion
    trials=motion.check()
    bodygap,headgap=stats[0][2]
    out=['# Breacher · cv-cop-2','',
         '| Export | Triangles | Connected shells¹ | Embedded textures |',
         '|---|---:|---:|---|',
         '| Main | {:,} | {} | Watch and head, each 3 × 4096² |'.format(*stats[0]),
         '| Far | {:,} | {} | Watch, 3 × 1024² |'.format(*stats[1]),'',
         '¹ Counted after rejoining matching position and skin data at UV and material boundaries. Both surfaces are closed. Height is 1.880 m, with the soles at the origin.',
         '',
         'The 2,085,888-triangle sculpt supplies visibility, curvature and tangent normals. Both meshes use sRGB base colour, +Y tangent normals and linear occlusion, roughness and metallic in RGB order. All maps are embedded JPEGs at quality 95.',
         '',
         'Minimum separation between UV island bounds is {:.1f} px on Watch and {:.1f} px on head. The harness, webbing and pouches share the garment surface. The two back keepers join the roll to the yoke.'.format(bodygap,headgap),'',
         '## File comparison','',
         'The binary check against `refs/cv-moves.glb` passed. Both skeletons match all %d joint names in order. Only the root carries the 1.88/1.78 height adjustment. All %d main clip names, lengths, channel targets, times and values match exactly. The largest duration difference is 0 seconds. The far export contains no clips.'%(len(bones),len(sources)),'',
         'The exported skin reproduced both rest meshes within 0.01 mm. The deformation check evaluated all {:,} keyed samples on each mesh and found finite positions throughout.'.format(trials),'',
         'I reviewed three samples of every action with a temporary rifle on `hold.R`. The rifle is only in the review renders. I did not measure the 2 cm penetration limit at every intermediate pose.',
         '',
         '## Remaining compromises','',
         'I would give the radio grille, boot laces and pouch fasteners more depth at extreme close range. The smallest details rely on the bake. The inside of the sleeve stretches at full reach and cloth compresses behind the knees in deep crouches. The far mesh softens the gloves and beard.',
         '',
         'Rebuild with `node blender.mjs make.py` in this directory. The optional stages `-- check bake`, `-- reuse paint export` and `-- reuse audit sheet` allow separate Blender runs. `verify.py` reads the finished files to regenerate these comparisons.',
         '',
         '<details><summary>Matched clip durations in seconds</summary>','',
         '| Clip | Reference | Export |','|---|---:|---:|']
    for key,t in sources.items():out.append('| `%s` | %.6f | %.6f |'%(key,t,clips(near)[key]))
    out+=['','</details>','']
    Path('out/notes.md').write_text('\n'.join(out))
if __name__=='__main__':report()
