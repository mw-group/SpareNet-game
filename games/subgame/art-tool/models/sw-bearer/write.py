from copy import deepcopy
# Keep the source armature TRS and inverse bind payload intact during export.
ids={i:j for j,i in enumerate(i for i,n in enumerate(hero.nodes) if 'mesh' not in n)}
nodes=[]
for i in ids:
    n=deepcopy(hero.nodes[i])
    if 'children' in n:n['children']=[ids[j] for j in n['children'] if j in ids]
    nodes.append(n)
arm=next(i for i,n in enumerate(nodes) if n['name']=='sw-human')
skin=deepcopy(hero.skin);skin['joints']=[ids[i] for i in skin['joints']]
if 'skeleton' in skin:skin['skeleton']=ids[skin['skeleton']]
g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Bearer'),scene=0,scenes=[dict(nodes=[arm])],nodes=nodes,skins=[skin],accessors=[],bufferViews=[],meshes=[],materials=deepcopy(hero.g['materials']),textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'])
buf=bytearray()
def push(raw):
    view=dict(buffer=0,byteOffset=len(buf),byteLength=len(raw))
    buf.extend(raw);buf.extend(bytes(-len(buf)%4))
    g['bufferViews'].append(view)
    return len(g['bufferViews'])-1
def acc(arr,tp=None,bounds=False):
    comp={'f':5126,'B':5121,'H':5123}[arr.dtype.char]
    a=dict(componentType=comp,count=len(arr),type=tp or 'VEC'+str(arr.shape[1]),bufferView=push(arr.tobytes()))
    if bounds:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
    g['accessors'].append(a)
    return len(g['accessors'])-1
skin['inverseBindMatrices']=acc(hero.fetch(hero.skin['inverseBindMatrices']),'MAT4')
g['images']=[dict(name='Ash linen',mimeType='image/jpeg',bufferView=push(Path('tmp/bearer.jpg').read_bytes()))]
g['materials'][0]['name']='Ash linen'
for m,limit in zip(parts,[1214,2923,884,1164]):
    assert len(m.f)<=limit
    nodes[arm]['children'].append(len(nodes))
    nodes.append(dict(name=m.name,mesh=len(g['meshes']),skin=0))
    data=np.c_[m.f.ravel(),m.pix.reshape(-1,2).round(5)]
    unique,ind=np.unique(data,axis=0,return_inverse=True);ix=unique[:,0].astype(int)
    mesh=m.ob.data
    co=np.array([v.co[:] for v in mesh.vertices])@GL.T
    assert np.max(abs(m.p*.001-co))<1e-6
    joints=np.argsort(-m.W,axis=1)[:,:4]
    ww=np.take_along_axis(m.W,joints,axis=1)
    assert np.allclose(ww.sum(1),1) and np.min(ww)>=0
    attrs=dict(POSITION=acc(co[ix].astype('<f4'),bounds=True),NORMAL=acc(m.N[ix].astype('<f4')),TEXCOORD_0=acc((unique[:,1:]/768).astype('<f4')),JOINTS_0=acc(joints[ix].astype('u1')),WEIGHTS_0=acc(ww[ix].astype('<f4')))
    g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attrs,indices=acc(ind.ravel().astype('<u2'),'SCALAR'),material=0)]))
g['buffers']=[dict(byteLength=len(buf))]
js=json.dumps(g,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
Path('out/sw-bearer.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
saved=File('out/sw-bearer.glb')
assert saved.joints==rig and np.array_equal(saved.ibm,hero.ibm)
for q in saved.models:
    assert np.allclose(np.linalg.norm(q['NORMAL'],axis=1),1,atol=1e-5)
print('Written',len(buf),'bytes')
