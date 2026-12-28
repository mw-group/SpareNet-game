"""Write the evaluated Blender geometry and preserve the sampled rig streams,
including timing, rotations and inverse bind matrices, byte for byte."""
import numpy as np
import json,struct
from pathlib import Path
from analyze import readglb
from copy import deepcopy
src='refs/crust.glb'
dst='out/lh-tallow-crust.glb'
def export(models):
    ref,ar,data=readglb(src)
    g=deepcopy(ref)
    buf=bytearray()
    g['asset']={'version':'2.0','generator':'Crust | Blender 5.1'}
    g['accessors']=[];g['bufferViews']=[]
    def view(b):
        buf.extend(b'\0'*(-len(buf)%4))
        i=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteLength=len(b),byteOffset=len(buf)))
        buf.extend(b)
        return i
    def array(a,kind,bounds=False):
        b=a.tobytes()
        d=dict(bufferView=view(b),componentType={'B':5121,'H':5123,'f':5126}[a.dtype.char],count=len(a),type=kind)
        if bounds:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(d)
        return len(g['accessors'])-1
    def y_up(p):return p[:,[0,2,1]]*np.array([1,1,-1],'f')
    joint={g['nodes'][k]['name']:i for i,k in enumerate(g['skins'][0]['joints'])}
    g['images']=[dict(name='Honey and umber',mimeType='image/jpeg',bufferView=view(Path('tmp/wax.jpg').read_bytes()))]
    g['textures']=[dict(source=0,sampler=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]
    for mat in g['materials']:
        mat.pop('emissiveFactor',None)
        mat['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
    for mesh in g['meshes']:
        m=models[mesh['name']]
        p=mesh['primitives'][0]
        uv=m.uv.reshape(-1,2).astype('f')
        uv[:,1]=1-uv[:,1]
        # split only on UV seams
        _,idx,fi=np.unique(np.column_stack([m.f.ravel(),uv]),return_index=True,return_inverse=True,axis=0)
        ids=m.f.ravel()[idx]
        pos=y_up(np.array([v.co[:] for v in m.me.vertices],'f')[ids])
        norm=y_up(np.array([v.normal[:] for v in m.me.vertices],'f')[ids])
        j=np.zeros((len(ids),4),'B')
        w=np.zeros((len(ids),4),'f')
        for i,a in enumerate(ids):
            for k,(bone,q) in enumerate(sorted(m.w[a].items(),key=lambda x:-x[1])):
                j[i,k]=joint[bone];w[i,k]=q
        p['attributes']=dict(POSITION=array(pos,'VEC3',True),NORMAL=array(norm,'VEC3'),TEXCOORD_0=array(uv[idx],'VEC2'),
            JOINTS_0=array(j,'VEC4'),WEIGHTS_0=array(w,'VEC4'))
        p['indices']=array(fi.astype('H').ravel(),'SCALAR')
    remap={}
    def preserve(i):
        if i in remap:return remap[i]
        old=ref['accessors'][i].copy()
        old['bufferView']=view(ar(i).tobytes())
        remap[i]=len(g['accessors']);g['accessors'].append(old)
        return remap[i]
    for skin in g['skins']:skin['inverseBindMatrices']=preserve(skin['inverseBindMatrices'])
    for clip in g['animations']:
        for s in clip['samplers']:
            for key in ['input','output']:s[key]=preserve(s[key])
    buf.extend(b'\0'*(-len(buf)%4))
    g['buffers']=[dict(byteLength=len(buf))]
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    with open(dst,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(buf),len(j),b'JSON'))
        f.write(j);f.write(struct.pack('<I4s',len(buf),b'BIN\0'));f.write(buf)
def compare():
    g,ar,b=readglb(src)
    h,nr,c=readglb(dst)
    assert g['nodes']==h['nodes']
    assert g['skins'][0]['joints']==h['skins'][0]['joints']
    assert np.array_equal(ar(g['skins'][0]['inverseBindMatrices']),nr(h['skins'][0]['inverseBindMatrices']))
    def names(f,key):return [m['name'] for m in f[key]]
    for key in ('animations','materials','meshes'):assert names(g,key)==names(h,key)
    assert [m['primitives'][0]['material'] for m in g['meshes']]==[m['primitives'][0]['material'] for m in h['meshes']]
    def bones(f):return [f['nodes'][i]['name'] for i in f['skins'][0]['joints']]
    assert bones(g)==bones(h)
    def duration(a,r):
        v=[r(x['input']) for x in a['samplers']]
        return float(max(t.max() for t in v)-min(t.min() for t in v))
    rows=[]
    for a,d in zip(g['animations'],h['animations']):
        assert a['channels']==d['channels'] and len(a['samplers'])==len(d['samplers'])
        for s,t in zip(a['samplers'],d['samplers']):
            for k in ('input','output'):assert np.array_equal(ar(s[k]),nr(t[k]))
            assert s.get('interpolation','LINEAR')==t.get('interpolation','LINEAR')
        rows.append('| %s | %.6f | %.6f |'%(a['name'],duration(a,ar),duration(d,nr)))
    def extent(f,r):
        v=np.concatenate([r(m['primitives'][0]['attributes']['POSITION']) for m in f['meshes']])
        return (v.min(0),v.max(0))
    lower,upper=extent(g,ar)
    base,top=extent(h,nr)
    assert abs((top[1]-base[1])-(upper[1]-lower[1]))<.000001 and abs(base[1])<.000001
    print('function check',[(l.tolist(),u.tolist()) for l,u in [extent(g,ar),extent(h,nr)]])
    print('same bones',bones(h),'same meshes',names(h,'meshes'),'same materials',names(h,'materials'))
    print('\n'.join(rows))
    return bones(h),names(h,'meshes'),rows
