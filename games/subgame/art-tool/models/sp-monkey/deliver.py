"""Write the two skinned Blender surfaces using the source file's unchanged
skeleton, inverse bind matrices, channel targets and sampled animation data."""
import json,struct,copy,math,os
from pathlib import Path
import numpy as np
import model as M
def read(path):
    src=Path(path).read_bytes()
    assert src[:4]==b'glTF' and len(src)==struct.unpack_from('<I',src,8)[0]
    ln=struct.unpack_from('<I',src,12)[0]
    return json.loads(src[20:20+ln]),src[28+ln:]
def accessor(g,b,i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]
    cols={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
    fmt={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
    return np.frombuffer(b,fmt,a['count']*cols,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,cols)
def bones(g):return [g['nodes'][n]['name'] for n in g['skins'][0]['joints']]
def pack(m,texpath,dest):
    src,buf=read('refs/sp-moves.glb')
    g={k:copy.deepcopy(src[k]) for k in ['scene','scenes','nodes','skins','animations','samplers','extensionsUsed']}
    g.update(asset=dict(version='2.0',generator='Blender 5.1 / sp-monkey'),meshes=[],materials=[],accessors=[],bufferViews=[])
    binary=bytearray()
    def append(data,target=0):
        binary.extend(b'\0'*(-len(binary)%4))
        v=dict(buffer=0,byteOffset=len(binary),byteLength=len(data))
        if target:v['target']=target
        g['bufferViews'].append(v);binary.extend(data)
        return len(g['bufferViews'])-1
    def array(data,kind,component=5126,target=0,bounds=False):
        data=np.ascontiguousarray(data,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[component])
        d=dict(bufferView=append(data.tobytes(),target),componentType=component,count=len(data),type=kind)
        if bounds:d.update(min=data.min(axis=0).tolist(),max=data.max(axis=0).tolist())
        g['accessors'].append(d)
        return len(g['accessors'])-1
    cache={}
    def transfer(i):
        if i not in cache:
            a=src['accessors'][i]
            cache[i]=array(accessor(src,buf,i),a['type'],a['componentType'],bounds='max' in a)
        return cache[i]
    g['skins'][0]['inverseBindMatrices']=transfer(src['skins'][0]['inverseBindMatrices'])
    for a in g['animations']:
        for sampler in a['samplers']:
            for k in ['input','output']:sampler[k]=transfer(sampler[k])
    joint=bones(g)
    g['images']=[dict(name='Cinnamon',bufferView=append(Path(texpath).read_bytes()),mimeType='image/jpeg')]
    g['textures']=[dict(source=0,sampler=0)]
    uvs=m.uv_layers.active.data
    m.calc_loop_triangles()
    def yup(v):return (v.x,v.z,-v.y)
    # Smooth across the colour boundary at neck, pom and collar
    for team,name in enumerate(['body','team']):
        g['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions={'KHR_materials_unlit':{}}))
        pos=[];nor=[];uv=[];joints=[];weights=[];idx=[];mapping={}
        for tri in m.loop_triangles:
            if (M.T[tri.polygon_index] in M.teamtags)!=bool(team):continue
            for l in tri.loops:
                v=m.loops[l].vertex_index;tc=uvs[l].uv
                key=(v,*tc)
                if key not in mapping:
                    mapping[key]=len(pos)
                    pos.append(yup(m.vertices[v].co));nor.append(yup(m.vertices[v].normal));uv.append([tc.x,1-tc.y])
                    w=sorted([(a,joint.index(n)) for n,a in M.W[v].items()],reverse=True)
                    assert 0<len(w)<=4
                    w+=[(0.,0)]*(4-len(w))
                    weights.append([a for a,j in w]);joints.append([j for a,j in w])
                idx.append(mapping[key])
        attr=dict(POSITION=array(pos,'VEC3',target=34962,bounds=True),NORMAL=array(nor,'VEC3',target=34962),TEXCOORD_0=array(uv,'VEC2',target=34962),
                  JOINTS_0=array(joints,'VEC4',5121,34962),WEIGHTS_0=array(weights,'VEC4',5126,34962))
        prim=dict(attributes=attr,indices=array(idx,'SCALAR',5123,34963),material=team)
        print('Export',name,len(pos),len(idx)//3)
        g['meshes'].append(dict(name=name,primitives=[prim]))
    g['buffers']=[dict(byteLength=len(binary))]
    binary.extend(b'\0'*(-len(binary)%4))
    hdr=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    hdr+=b' '*(-len(hdr)%4)
    Path(dest).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(hdr)+len(binary),len(hdr),0x4E4F534A)+hdr+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
def verify(dest):
    g,b=read(dest);ref,br=read('refs/sp-moves.glb')
    assert g['nodes']==ref['nodes'] and bones(g)==bones(ref)
    assert np.array_equal(accessor(g,b,g['skins'][0]['inverseBindMatrices']),accessor(ref,br,ref['skins'][0]['inverseBindMatrices']))
    actions=[]
    for a,r in zip(g['animations'],ref['animations'],strict=True):
        assert a['name']==r['name'] and a['channels']==r['channels']
        for s,t in zip(a['samplers'],r['samplers'],strict=True):
            assert s['interpolation']==t['interpolation']
            for key in ('input','output'):assert np.array_equal(accessor(g,b,s[key]),accessor(ref,br,t[key]))
        def length(g,b,a):
            ts=[accessor(g,b,s['input']) for s in a['samplers']]
            return float(max(t.max() for t in ts)-min(t.min() for t in ts))
        actions.append((a['name'],length(ref,br,r),length(g,b,a)))
    shells=[];counts=[];merged={};all_edges={}
    for mesh in g['meshes']:
        p=mesh['primitives'][0];attr={k:accessor(g,b,v) for k,v in p['attributes'].items()}
        assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        assert np.allclose(attr['WEIGHTS_0'].sum(axis=1),1)
        assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=1e-5)
        assert attr['TEXCOORD_0'].min()>=0 and attr['TEXCOORD_0'].max()<=1
        ts=accessor(g,b,p['indices']).reshape(-1,3);counts.append(len(ts))
        pos=attr['POSITION'];adj={}
        for i,row in enumerate(pos):
            xyz=tuple(row)
            skin=(attr['JOINTS_0'][i].tobytes(),attr['WEIGHTS_0'][i].tobytes())
            assert merged.setdefault(xyz,skin)==skin
        for tri in ts:
            verts=[tuple(pos[i]) for i in tri]
            for i,v in enumerate(verts):
                u=verts[i-1]
                adj.setdefault(u,set()).add(v);adj.setdefault(v,set()).add(u)
                all_edges[(u,v)]=all_edges.get((u,v),0)+1
        shells.append(0)
        while adj:
            stack=[next(iter(adj))];shells[-1]+=1
            while stack:stack.extend(adj.pop(stack.pop(),()))
    assert all(n==1 and all_edges.get((v,u))==1 for (u,v),n in all_edges.items())
    assert sum(counts)<=5500
    print('Verified',counts,shells,len(actions),len(bones(g)))
    return counts,shells,actions,bones(g)

def notes(audit,gap,coverage,island_count):
    counts,parts,actions,names=audit
    rows='\n'.join(f'| {name} | {a:.3f} | {b:.3f} |' for name,a,b in actions)
    Path('out/notes.md').write_text(f"""# Cinnamon · SP-Monkey

{sum(counts):,} triangles. The body uses {counts[0]:,} and the team wool uses {counts[1]:,}.

There are {sum(parts)} surface shells after welding UV splits within each mesh. The body is one continuous shell. The scarf and bobble are the two parts of `team`. They share weighted boundary positions with the body. Welding the material boundaries gives one closed surface.

One embedded 1024 × 1024 JPEG serves both unlit materials. The {island_count} UV islands cover {coverage:.1%} of the atlas before padding. The closest pair is {gap:.1f} pixels apart. The sheet previews a red team tint over the neutral wool.

## Motion check

I read `refs/sp-moves.glb` and the exported `sp-monkey.glb`. All {len(names)} joint names and their order, the joint hierarchy, rest transforms and inverse bind matrices match. All {len(actions)} action names, targets, sample times and values match. The two columns below give durations in seconds.

| Action | Reference | Monkey |
| --- | ---: | ---: |
{rows}

### Matching joints

{', '.join('‘'+n+'’' for n in names)}.

## Remaining issue

Some close contacts still exceed 2 cm, especially at the hips in deep folds and where the raised arm passes the ear. The shared animation curves are unchanged.

## Rebuild

Run `node blender.mjs make.py` in this directory. The sheet uses a fresh import of the exported GLB.
""",encoding='utf-8')
