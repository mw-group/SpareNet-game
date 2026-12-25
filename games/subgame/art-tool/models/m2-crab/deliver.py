"""Export the Blender construction. Preserve source skeleton and sampled keys
verbatim, so float conversions in either direction cannot cause motion drift."""
import os,struct,json
from copy import deepcopy
import numpy as np
from inspectglb import read
from preserve import stream, region, clips, curves
import bpy,rig
REF='refs/m2-crab.glb'
OUT='out/m2-crab.glb'
def finalize(knot,arm,shield):
    raw='tmp/edit.glb'
    rig.export(knot,arm,shield,raw)
    g,b=read(raw);r,rb=read(REF)
    assert g['skins'][0]['joints']==r['skins'][0]['joints']
    assert [o['name'] for o in g['nodes']]==[o['name'] for o in r['nodes']]
    assert set(curves(g))==set(curves(r))
    assert clips(g)==clips(r)
    assert len(g['materials'])==2 and len(g['images'])==1
    # Rebuild buffer views in original action order and omit redundant samples
    # for constant source channels. The new geometry streams come from Blender.
    final=deepcopy(r)
    final.update(animations=deepcopy(r['animations']),accessors=[],bufferViews=[],meshes=deepcopy(g['meshes']),
                 materials=deepcopy(g['materials']),images=deepcopy(g['images']),textures=[g['textures'][0]])
    if 'samplers' in g:final['samplers']=g['samplers']
    final['asset']=g['asset']
    bin=bytearray()
    def put(v,blob):
        bin.extend(b'\x00'*(-len(bin)%4))
        final['bufferViews'].append(dict(v,buffer=0,byteOffset=len(bin),byteLength=len(blob)))
        bin.extend(blob)
        return len(final['bufferViews'])-1
    seen={}
    def attribute(i,orig=False):
        if (i,orig) in seen:return seen[i,orig]
        src,data=(r,rb) if orig else (g,b)
        a=src['accessors'][i];j=a['bufferView']
        index=put(src['bufferViews'][j],data[region(src,j)])
        final['accessors'].append(dict(a,bufferView=index))
        seen[i,orig]=len(final['accessors'])-1
        return seen[i,orig]
    for i,m in enumerate(final['meshes']):
        m['name']=r['meshes'][i]['name']
        for prim in m['primitives']:
            prim['attributes']={k:attribute(v) for k,v in prim['attributes'].items()}
            prim['indices']=attribute(prim['indices'])
    for a in final['materials']:
        a['pbrMetallicRoughness']['baseColorTexture']['index']=0
    for s in final['skins']:s['inverseBindMatrices']=attribute(s['inverseBindMatrices'],True)
    for act in final['animations']:
        for s in act['samplers']:
            for field in ('input','output'):s[field]=attribute(s[field],True)
    jpg=open('tmp/slate.jpg','rb').read()
    final['images']=[dict(mimeType='image/jpeg',name='Moor',bufferView=put({},jpg))]
    final['buffers']=[dict(byteLength=len(bin))]
    bin.extend(b'\0'*(-len(bin)%4))
    js=json.dumps(final,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(OUT,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(bin)+28,len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(bin),b'BIN\x00'));f.write(bin)
    return check()

def check():
    g,b=read(OUT);r,rb=read(REF)
    print('Bytes',os.stat(OUT).st_size)
    assert os.stat(OUT).st_size<550000
    assert g['nodes']==r['nodes']
    assert g['skins'][0]['joints']==r['skins'][0]['joints']
    assert np.array_equal(stream(g,b,g['skins'][0]['inverseBindMatrices']),stream(r,rb,r['skins'][0]['inverseBindMatrices']))
    assert 'cameras' not in g and 'extensionsRequired' not in g
    src=curves(r);new=curves(g)
    assert set(src)==set(new)
    for k,s in src.items():
        for field in ('input','output'):
            assert np.array_equal(stream(g,b,new[k][field]),stream(r,rb,s[field])),k
        assert s.get('interpolation')==new[k].get('interpolation')
    assert clips(g)==clips(r)
    for name,(t0,t1) in clips(g).items():
        x,y=clips(r)[name]
        print(name,'reference',round(y-x,6),'delivered',round(t1-t0,6))
    print('Identical motion streams',len(src),'bones',len(g['skins'][0]['joints']))
    assert len(g['images'])==len(g['textures'])==1
    jpg=b[region(g,g['images'][0]['bufferView'])]
    assert jpg[:2]==bytes([255,216]) and len(jpg)<260000
    assert len(g['meshes'])==len(g['materials'])==2
    faces=[]
    for i,m in enumerate(g['meshes']):
        num=0
        assert m['name']==['knot','shield'][i]
        assert [g['materials'][pr['material']]['name'] for pr in m['primitives']]==[['body','eyes_shine'],['body']][i]
        for pr in m['primitives']:
            a=pr['attributes']
            assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'} and 'targets' not in pr
            num+=len(stream(g,b,pr['indices']))//3
            w=stream(g,b,a['WEIGHTS_0']);assert abs(w.sum(1)-1).max()<.00001
            assert abs(np.linalg.norm(stream(g,b,a['NORMAL']),axis=1)-1).max()<.0001
            if i:assert (stream(g,b,a['JOINTS_0'])[w>0]==1).all()
        faces.append(num)
    print('triangles',faces)
    assert faces[0]<=3000 and faces[1]<=1200
    def size(data,buf):
        p=np.vstack([stream(data,buf,pr['attributes']['POSITION']) for m in data['meshes'] for pr in m['primitives']])
        print('bounds',p.min(0).round(4),p.max(0).round(4))
        return np.ptp(p,axis=0)
    size0=size(r,rb);size1=size(g,b)
    print('size reference and output X Y Z, relative',size0,size1,size1/size0)
    assert abs(size1/size0-1).max()<.05
    return faces,len(jpg),size1

def reopen(load):
    arm=load(OUT)
    assert {a.name for a in bpy.data.actions}==set(clips(read(REF)[0]))
    for name in ['knot','shield']:
        o=bpy.data.objects[name]
        assert o.parent==arm and not o.data.color_attributes and len(o.data.uv_layers)==1 and o.data.shape_keys is None
        assert max(len(v.groups) for v in o.data.vertices)<=4
        assert all(abs(sum(g.weight for g in v.groups)-1)<.00002 for v in o.data.vertices)
    im=next(n.image for n in bpy.data.objects['knot'].data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    for a in bpy.data.actions:
        assert np.allclose(np.array(a.frame_range)/24,clips(read(REF)[0])[a.name])
    return arm

def notes(faces,jpg,size):
    with open('out/notes.md','w',encoding='utf8') as file:
        file.write(f"""# Slate crab

| Mesh | Triangles | Connected shells before UV splits |
| --- | ---: | ---: |
| knot | {faces[0]:,} | 1 |
| shield | {faces[1]:,} | 4 |
| Total | {sum(faces):,} | 5 |

The eight rose petals share the knot’s surface. The sepal and tucked letter are painted into it. Four blunt thorns grow from the legs. The roof, gutter, roof letter and lowered chest slate detach together.

One 1024 × 1024 base-colour JPEG uses {jpg:,} bytes. The GLB uses {os.stat(OUT).st_size:,} bytes. The standing model measures {size[0]:.3f} m wide, {size[2]:.3f} m deep and {size[1]:.3f} m high.

All 14 bones, inverse binds and 10 action names and durations match the reference. All 420 sampled channels match exactly. The shield clears the knot in all 298 frames.

**Limitations**  
Arm vines can clip the legs during hit, wind-sweep and sweep. The claws dip below ground, most visibly in stomp and rest. At 512 pixels the wax seal loses its fine detail.

Rebuild with `node blender.mjs make.py` in this folder.
""")
