"""Repack the sampled Blender export with the original authoring precision."""
import os,json,struct,numpy as np
from inspectglb import read
from preserve import region,stream,clips,curves

def finish():
    ref,old=read('refs/m3-crab.glb')
    raw,source=read('tmp/export.glb')
    assert clips(ref)==clips(raw) and set(curves(ref))==set(curves(raw))
    assert [n['name'] for n in ref['nodes']]==[n['name'] for n in raw['nodes']]
    assert raw['skins'][0]['joints']==ref['skins'][0]['joints']
    g={k:ref[k] for k in ('asset','scene','scenes','nodes','skins','animations')}
    g.update({k:raw[k] for k in ('materials','meshes','samplers')})
    g.update(accessors=[],bufferViews=[],textures=[{'sampler':0,'source':0}])
    data=bytearray()
    def put(b,**kw):
        k=len(g['bufferViews'])
        g['bufferViews'].append(dict(kw,buffer=0,byteOffset=len(data),byteLength=len(b)))
        data.extend(b);data.extend(bytes(-len(data)%4))
        return k
    seen={}
    def copy(original,i):
        key=original,i
        if key in seen:return seen[key]
        a,b=(ref,old) if original else (raw,source)
        ac=a['accessors'][i].copy();j=ac['bufferView']
        opts={k:v for k,v in a['bufferViews'][j].items() if k in ('target','byteStride')}
        ac['bufferView']=put(b[region(a,j)],**opts)
        seen[key]=len(g['accessors'])
        g['accessors'].append(ac)
        return seen[key]
    for m in g['meshes']:
        m['name']=m['name'].split('.')[0]
        for p in m['primitives']:
            p['attributes']={k:copy(False,i) for k,i in p['attributes'].items()}
            p['indices']=copy(False,p['indices'])
    g['skins'][0]['inverseBindMatrices']=copy(True,ref['skins'][0]['inverseBindMatrices'])
    for a in g['animations']:
        for s in a['samplers']:
            for k in ['input','output']:s[k]=copy(True,s[k])
    jpg=source[region(raw,raw['images'][0]['bufferView'])]
    assert jpg==open('tmp/color.jpg','rb').read() and len(jpg)<=260000
    g['images']=[dict(name='Salvage',mimeType='image/jpeg',bufferView=put(jpg))]
    for mat in g['materials']:mat['pbrMetallicRoughness']={'baseColorTexture':{'index':0},'metallicFactor':0}
    g['buffers']=[{'byteLength':len(data)}]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    total=28+len(js)+len(data)
    print('packed',total,'bytes including',len(jpg),'JPEG')
    assert total<550000
    with open('out/m3-crab.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,total,len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
    compare()

def compare():
    g,b=read('out/m3-crab.glb');r,rb=read('refs/m3-crab.glb')
    assert r['nodes']==g['nodes'] and r['skins'][0]['joints']==g['skins'][0]['joints']
    assert np.array_equal(stream(g,b,g['skins'][0]['inverseBindMatrices']),stream(r,rb,r['skins'][0]['inverseBindMatrices']))
    assert clips(r)==clips(g) and len(clips(g))==9
    for name,(t0,t1) in clips(r).items():
        print('clip',name,'reference',round(t1-t0,7),'final',round(clips(g)[name][1]-clips(g)[name][0],7))
    a=curves(g);ra=curves(r)
    assert set(a)==set(ra)
    for k,s in a.items():
        for att in ['input','output']:assert np.array_equal(stream(g,b,s[att]),stream(r,rb,ra[k][att]))
        assert s.get('interpolation')==ra[k].get('interpolation')
    print(len(a),'bone curves checked, bit-identical')
    def extent(file,blob):
        return np.ptp(np.concatenate([stream(file,blob,p['attributes']['POSITION']) for m in file['meshes'] for p in m['primitives']]),0)
    print('extents',extent(g,b),extent(r,rb))
    assert np.max(abs(extent(g,b)/extent(r,rb)-1))<=.05
    counts=[];shells=[]
    for m in g['meshes']:
        tris=0;pieces={}
        def root(t):
            while pieces[t]!=t:t=pieces[t]
            return t
        for p in m['primitives']:
            attr={k:stream(g,b,j) for k,j in p['attributes'].items()}
            assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
            assert np.allclose(attr['WEIGHTS_0'].sum(1),1)
            assert abs(np.linalg.norm(attr['NORMAL'],axis=1)-1).max()<.0001
            assert np.all((attr['TEXCOORD_0']>0)&(attr['TEXCOORD_0']<1))
            if m['name']=='shield':assert np.all(attr['JOINTS_0'][attr['WEIGHTS_0']>0]==3)
            ix=stream(g,b,p['indices']).reshape(-1,3)
            tris+=len(ix)
            for face in attr['POSITION'][ix]:
                assert min(np.linalg.norm(face-np.roll(face,1,0),axis=1))>.014
                x,y,z=map(tuple,face)
                for item in (x,y,z):pieces.setdefault(item,item)
                for item in (y,z):pieces[root(item)]=root(x)
        counts.append(tris);shells.append(len(set(map(root,pieces))))
    print('triangles',counts,'connected components',shells)
    assert counts[0]<=3500 and sum(counts)<=4000
    return counts,shells

def notes():
    counts,shells=compare()
    g,b=read('out/m3-crab.glb')
    n=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
    size=os.stat('out/m3-crab.glb').st_size
    with open('out/notes.md','w') as f:
        f.write(f"""# Mailbox crab

| Mesh | Triangles | Loose shells before UV splits |
| --- | ---: | ---: |
| crab | {counts[0]:,} | {shells[0]} |
| shield | {counts[1]:,} | {shells[1]} |
| Total | {sum(counts):,} | {sum(shells)} |

One 1024 × 1024 base-colour JPEG ({n:,} bytes) in a {size:,}-byte GLB. The crab from eye stalks to claws and feet is one continuous surface. The box, lid and their attachments account for the other shells.

The rest dimensions are within 3.5% of the reference on every axis. The kelp reaches 2.23 m above the ground. All nine action ranges, original samples and inverse binds match the source.

**What still bothers me**  
The limbs overlap inside the box in hide and briefly touch during walk. The swinging arm clips the cheek and feeler. The original motions dip below ground, especially in dazed and rest, where the new curved claw reaches about 1.2 m below the origin.

Rebuild with `node blender.mjs make.py`. The sheet shows the reimported GLB.
""")
