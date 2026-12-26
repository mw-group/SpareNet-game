# Deliberately transcribe source joint nodes and inverse binds verbatim.
# The only index change is the removal of the weapon and old part nodes.
from copy import deepcopy
index={i:j for j,i in enumerate(k for k,n in enumerate(nodes) if 'mesh' not in n)}
jointnodes=[]
for i in index:
    joint=deepcopy(nodes[i])
    if 'children' in joint:joint['children']=[index[j] for j in joint['children'] if j in index]
    jointnodes.append(joint)
sk=deepcopy(skin)
sk['joints']=[index[j] for j in skin['joints']]
armindex=index[ids['sw-human']]
g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Scribe'),scene=0,scenes=[dict(nodes=[armindex])],nodes=jointnodes,
       skins=[sk],accessors=[],bufferViews=[],images=[],meshes=[],materials=deepcopy(ref['materials']),
       textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'])
buf=bytearray()
sourcepart('bind','def chunk','g[\'images\']')
sk['inverseBindMatrices']=acc(ibm,'MAT4')
jpg=open('tmp/reader.jpg','rb').read()
g['images']=[dict(name='Chalk',mimeType='image/jpeg',bufferView=chunk(jpg))]
g['materials'][0]['name']='Chalk'
chartBounds={}
for m,limit in zip(models.values(),(1300,2600,900,1000)):
    assert len(m.f)<=limit
    g['nodes'][armindex]['children'].append(len(jointnodes))
    jointnodes.append(dict(name=m.label,mesh=len(g['meshes']),skin=0))
    for tag in set(m.group):
        pts=m.uv[np.array(m.group)==tag]
        cross=np.linalg.det(pts[:,1:]-pts[:,:1])
        if np.any(np.abs(cross)<1e-5) or np.any(cross*cross[0]<=0):print('check UV',tag,cross.min(),cross.max())
        assert np.min(pts)>=4 and np.max(pts)<=764
        lo=pts.min((0,1));hi=pts.max((0,1))
        for key,(a,b) in chartBounds.items():assert max(np.max(a-hi),np.max(lo-b))>=8,(tag,key)
        chartBounds[tag]=(lo,hi)
    data=np.column_stack([m.F.ravel(),m.uv.reshape(-1,2)])
    uniq,ind=np.unique(data,axis=0,return_inverse=True)
    vi=uniq[:,0].astype(int)
    points=(np.array(m.p)[vi]@GL.T*.001).astype('<f4')
    uv=(uniq[:,1:]/768).astype('<f4');uv[:,1]=1-uv[:,1]
    normals=(m.N[vi]@GL.T).astype('<f4')
    weights=np.zeros((len(vi),4),'<f4');joints=np.zeros((len(vi),4),'u1')
    for i,j in enumerate(vi):
        for col,(b,r) in enumerate(m.w[j].items()):
            weights[i,col]=r;joints[i,col]=skin['joints'].index(ids[b])
    attributes=dict(POSITION=acc(points,mins=True),NORMAL=acc(normals),TEXCOORD_0=acc(uv),JOINTS_0=acc(joints),WEIGHTS_0=acc(weights))
    g['meshes'].append(dict(name=m.label,primitives=[dict(attributes=attributes,indices=acc(ind.ravel().astype('<u2'),'SCALAR'),material=0)]))
savegl('out/sw-robe.glb',g,buf)
check,data=readgl('out/sw-robe.glb')
assert 'animations' not in check and len(check['meshes'])==4
assert np.array_equal(ibm,fetch(check,data,check['skins'][0]['inverseBindMatrices']))
for i,j in index.items():
    assert np.allclose(worldmat(check)[j],world[i])
for m,o in zip(check['meshes'],models.values()):
    p=m['primitives'][0]
    attrs={k:fetch(check,data,i) for k,i in p['attributes'].items()}
    assert set(attrs)==set('POSITION NORMAL TEXCOORD_0 WEIGHTS_0 JOINTS_0'.split())
    assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=1e-5)
    assert np.allclose(attrs['WEIGHTS_0'].sum(1),1,atol=1e-6)
    assert len(fetch(check,data,p['indices']))==len(o.f)*3
    assert max(attrs['JOINTS_0'].ravel())<len(allbones)
    print(m['name'],len(o.f),'triangles',len(o.shells),'shells')
print(len(chartBounds),'charts, >= 8 px separation')
