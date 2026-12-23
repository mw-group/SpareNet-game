"""Keep the sampled reference channels and rest skeleton bit for bit, even on constant tracks."""
import os, struct, json, bpy
import numpy as np
from inspectglb import read
from preserve import region,stream,clips,curves
import rig

def restore():
    ref,rb=read('refs/stump.glb')
    g,b=read('tmp/raw.glb')
    assert clips(ref)==clips(g)
    assert curves(ref).keys()==curves(g).keys()
    assert [n['name'] for n in g['nodes']]==[n['name'] for n in ref['nodes']]
    assert g['skins']==ref['skins']
    assert g['skins'][0]['inverseBindMatrices']==6
    assert np.allclose(stream(g,b,6),stream(ref,rb,6),atol=.00002)
    g['nodes']=ref['nodes']
    g['animations']=ref['animations']
    data=bytearray()
    oldviews=g['bufferViews']
    g['bufferViews']=[]
    def store(view,raw):
        data.extend(b'\0'*(-len(data)%4))
        assert len(raw)==view['byteLength']
        g['bufferViews'].append(dict(view,byteOffset=len(data)))
        data.extend(raw)
        return len(g['bufferViews'])-1
    # Both files have exactly three 6-stream primitives and one skin accessor.
    assert min(s['input'] for a in ref['animations'] for s in a['samplers'])==19
    assert [p['indices'] for m in g['meshes'] for p in m['primitives']]==[5,12,18]
    acc=g['accessors'][:19]+ref['accessors'][19:]
    for i,a in enumerate(acc):
        restore=i==6 or i>=19
        source=ref if restore else {'bufferViews':oldviews}
        if restore:a=ref['accessors'][i]
        j=a['bufferView']
        k=store(source['bufferViews'][j],(rb if restore else b)[region(source,j)])
        acc[i]=dict(a,bufferView=k)
    g['accessors']=acc
    assert all(t==g['textures'][0] for t in g['textures'])
    g['textures']=g['textures'][:1]
    for mat in g['materials']:
        mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
        mat.pop('doubleSided',None)
        mat['pbrMetallicRoughness'].pop('roughnessFactor',None)
    assert len(g['images'])==1
    im=g['images'][0]
    jpeg=open('tmp/paint.jpg','rb').read()
    assert im['mimeType']=='image/jpeg'
    im['bufferView']=store({'buffer':0,'byteLength':len(jpeg)},jpeg)
    data.extend(b'\0'*(-len(data)%4))
    g['buffers']=[{'byteLength':len(data)}]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open('out/stump.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(data),b'BIN\x00'));f.write(data)

def check():
    g,b=read('out/stump.glb')
    ref,rb=read('refs/stump.glb')
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins']
    assert np.array_equal(stream(g,b,6),stream(ref,rb,6))
    assert clips(g)==clips(ref) and ref['animations']==g['animations']
    for i in range(19,len(ref['accessors'])):
        assert np.array_equal(stream(g,b,i),stream(ref,rb,i))
    assert len(curves(g))==len(curves(ref))==240
    print('Seconds read from reference and final file')
    for k,(start,end) in clips(ref).items():
        s,t=clips(g)[k];print(k,round(end-start,6),round(t-s,6))
    assert not {'cameras','extensionsRequired'}&g.keys()
    assert len(g['textures'])==len(g['images'])==1
    assert [m['name'] for m in g['meshes']]==['shield','trunk']
    assert [m['name'] for m in g['materials']]==['body','eyes_shine']
    assert [p['material'] for m in g['meshes'] for p in m['primitives']]==[0,0,1]
    for mat in g['materials']:assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
    tris=[]
    for m in g['meshes']:
        tris.append(sum(g['accessors'][p['indices']]['count']//3 for p in m['primitives']))
        for p in m['primitives']:
            a=p['attributes']
            assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
            w=stream(g,b,a['WEIGHTS_0'])
            assert w.shape[1]==4 and np.allclose(w.sum(1),1,atol=.00001)
            assert np.allclose(np.linalg.norm(stream(g,b,a['NORMAL']),axis=1),1,atol=.0001)
            assert np.all((stream(g,b,a['TEXCOORD_0'])>=0)&(stream(g,b,a['TEXCOORD_0'])<=1))
    def bounds(scene,data):
        pos=np.concatenate([stream(scene,data,p['attributes']['POSITION']) for m in scene['meshes'] for p in m['primitives']])
        return np.ptp(pos,axis=0)
    src=bounds(ref,rb);dst=bounds(g,b)
    print('Dimensions reference',src,'export',dst,'change %',100*(dst/src-1))
    assert np.max(abs(dst/src-1))<=.05
    im=b[region(g,g['images'][0]['bufferView'])]
    size=os.stat('out/stump.glb').st_size
    assert im==open('tmp/paint.jpg','rb').read() and len(im)<=260000
    assert sum(tris)<=3000 and size<550000
    print('Verified skeleton, sampled keys,',tris,'triangles by object, JPEG bytes',len(im),'GLB bytes',size)
    return tris,len(im),size

def reopen():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/stump.glb'))
    arm,body,door=(bpy.data.objects[n] for n in ('stump','trunk','shield'))
    rig.action(arm,None,0)
    assert len(arm.data.bones)==8 and len(bpy.data.actions)==10
    for obj in [body,door]:
        assert obj.parent==arm and len(obj.data.uv_layers)==1
        assert max(len(v.groups) for v in obj.data.vertices)<=4
        assert not obj.data.shape_keys and len(obj.data.color_attributes)==0
    im=next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    return arm,body,door,im
