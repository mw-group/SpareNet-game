"""Validation of the two GLBs, independent of the modelling arrays."""
from bundle import read,ref,dst
import numpy as np
import bpy,poses,math
from pathlib import Path
from collections import Counter,defaultdict
def data(doc,i):
    glb,raw=doc
    a=glb['accessors'][i]
    v=glb['bufferViews'][a['bufferView']]
    offset=v.get('byteOffset',0)+a.get('byteOffset',0)
    comps={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
    return np.frombuffer(raw,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],count=a['count']*comps,offset=offset).reshape(a['count'],comps)
def clipinfo(doc):
    clips={}
    for a in doc[0]['animations']:
        frames=[data(doc,s['input']) for s in a['samplers']]
        clips[a['name']]=(min(float(t.min()) for t in frames),max(float(t.max()) for t in frames))
    return clips
def names(doc,typ):
    j=doc[0]
    if typ=='bones':return [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    if typ=='materials':return [j['materials'][m['primitives'][0]['material']]['name'] for m in j['meshes']]
    return [m['name'] for m in j[typ]]
def shells(fs):
    parent={}
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for a,b,c in fs:
        for i in (a,b,c):parent.setdefault(i,i)
        parent[root(b)]=root(a);parent[root(c)]=root(a)
    return Counter(root(f[0]) for f in fs)
def verify(sc,rig,obs):
    orig=read(ref);new=read(dst)
    src,glb=orig[0],new[0]
    assert src['nodes']==glb['nodes']
    assert src['skins'][0]['joints']==glb['skins'][0]['joints']
    assert np.array_equal(data(orig,src['skins'][0]['inverseBindMatrices']),data(new,glb['skins'][0]['inverseBindMatrices']))
    for ty in ['meshes','bones','materials','animations']:assert names(orig,ty)==names(new,ty)
    a,b=clipinfo(orig),clipinfo(new)
    assert a==b
    for p,q in zip(src['animations'],glb['animations']):
        assert p['channels']==q['channels']
        assert len(p['samplers'])==len(q['samplers'])
        for l,r in zip(p['samplers'],q['samplers']):
            assert l.get('interpolation','LINEAR')==r.get('interpolation','LINEAR')
            for k in ['input','output']:assert np.array_equal(data(orig,l[k]),data(new,r[k]))
    assert len(glb['images'])==1 and len(glb['textures'])==1
    im=glb['images'][0]
    assert im['mimeType']=='image/jpeg'
    v=glb['bufferViews'][im['bufferView']]
    assert new[1][v['byteOffset']:][:2]==b'\xff\xd8'
    assert tuple(obs[0].data.materials[0].node_tree.nodes.get('Image Texture').image.size)==(1024,1024)
    def extent(doc):
        return np.vstack([data(doc,m['primitives'][0]['attributes']['POSITION']) for m in doc[0]['meshes']])
    old=extent(orig);newv=extent(new)
    assert np.allclose(old.min(0),newv.min(0),atol=.00001)
    assert np.allclose(old.max(0),newv.max(0),atol=.00001)
    gather={};faces=[];nparts=[];um=0;area=0;maxw=0
    for m in glb['meshes']:
        pr=m['primitives'][0]
        attrs={k:data(new,v) for k,v in pr['attributes'].items()}
        assert set(attrs)=={'POSITION','JOINTS_0','WEIGHTS_0','TEXCOORD_0','NORMAL'}
        assert np.max(abs(np.linalg.norm(attrs['NORMAL'],axis=1)-1))<.0001
        assert np.all(attrs['JOINTS_0']<len(names(new,'bones')))
        w=attrs['WEIGHTS_0']
        assert np.all(w>=0) and np.allclose(w.sum(1),1)
        maxw=max(maxw,(w>0).sum(1).max())
        t=data(new,pr['indices']).reshape(-1,3)
        uv=attrs['TEXCOORD_0']
        assert uv.min()>=0 and uv.max()<=1
        U,H,J=uv[t].transpose(1,0,2)
        uvarea=.5*abs(np.linalg.det(np.stack([H-U,J-U],1)))
        assert uvarea.min()>1e-9
        area+=uvarea.sum()
        verts=np.array([gather.setdefault(tuple(pt),len(gather)) for pt in attrs['POSITION']])
        fs=verts[t];faces.extend(fs)
        nparts.append(len(shells(fs)))
        X,Y,Z=attrs['POSITION'][t].transpose(1,0,2)
        assert np.min(np.linalg.norm(np.cross(Y-X,Z-X),axis=1))>1.e-7
        print(m['name'],len(t),'triangles',nparts[-1],'parts')
    n=len(faces);ns=len(shells(faces))
    assert n<=4000
    count=0
    ob=next(o for o in obs if o.name=='frame')
    dep=bpy.context.evaluated_depsgraph_get()
    ind=np.array([p.vertices[:] for p in ob.data.polygons])
    def triangle_area(co):
        x,y,z=co[ind].transpose(1,0,2)
        return np.linalg.norm(np.cross(y-x,z-x),axis=1)
    rest=triangle_area(np.array([v.co[:] for v in ob.data.vertices]))
    for name,(start,end) in b.items():
        rmin,smax=1,1
        for t in np.linspace(start,end,round((end-start)*24)+1):
            poses.setpose(sc,rig,name,float(t)*sc.render.fps)
            o=ob.evaluated_get(dep)
            co=np.empty(len(o.data.vertices)*3,'f')
            o.data.vertices.foreach_get('co',co)
            ratio=triangle_area(co.reshape(-1,3))/rest
            assert np.isfinite(ratio).all() and np.min(ratio)>.0001
            if ratio.min()<min(rmin,.20) or ratio.max()>max(smax,4):print('stress',name,round(t,3),ratio.argmin(),round(ratio.min(),3),ratio.argmax(),round(ratio.max(),3))
            rmin=min(rmin,np.min(ratio));smax=max(smax,np.max(ratio))
            count+=1
        print(name,'area range',rmin,smax)
    lines=['# Olle · Windbend','',
        f'{n:,} triangles · one 1024 × 1024 base-color JPEG · {ns} loose shells after welding matching positions across UVs and materials.',
        f'Counting each mesh separately gives {nparts[0]} in `frame` and {nparts[1]} in `frame-light`. The light panels share their rims with the bodywork.',
        f'The UV triangles cover {100*area:.1f}% of the atlas with 10 px between chart boxes. The largest number of bone influences is {maxw}.',
        '', '## GLB comparison','',
        f'Both files span {old[:,1].min():.6f} to {old[:,1].max():.6f} m vertically in the rest pose. Both use meshes `frame` and `frame-light` with `solid` and `lit_shine`, respectively.',
        '',f'All {len(names(new,"bones"))} joint names, rest transforms and inverse bind matrices match.','',
        ', '.join('`'+x+'`' for x in names(new,'bones'))+'.','',
        'All six clips have identical channel targets, interpolation, sample times and values. Length is the last key time minus the first key time.','',
        '| Motion | Original length (s) | Export length (s) | Key range in both files (s) |','|---|---:|---:|---:|']
    for name,(t0,t1) in a.items():
        lines.append(f'| {name} | {t1-t0:.6f} | {b[name][1]-b[name][0]:.6f} | {t0:.6f}–{t1:.6f} |')
    lines+=['',f'I reimported the GLB in Blender and checked the mesh at {count} poses across all six motions.','', '## What I would refine','',
        'The hip crease still looks angular in the widest stunt split. Fingers share a curled glove surface, so the painted gaps soften at distance. The original wait pose lifts the hands clear of the grips.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
