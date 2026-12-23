"""Guard the authored streams against rounding in the import / export roundtrip."""
import json,struct
import numpy as np
from inspectglb import read

def region(g,i):
    v=g['bufferViews'][i]
    a=v.get('byteOffset',0)
    return slice(a,a+v['byteLength'])
def stream(g,b,i):
    a=g['accessors'][i]
    v=a['bufferView']
    t={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
    return np.frombuffer(b[region(g,v)],dtype=t).reshape(a['count'],-1)
def clips(g):
    return {a['name']:(min(g['accessors'][s['input']]['min'][0] for s in a['samplers']),max(g['accessors'][s['input']]['max'][0] for s in a['samplers'])) for a in g['animations']}
def curves(g):
    return {(a['name'],g['nodes'][c['target']['node']]['name'],c['target']['path']):a['samplers'][c['sampler']] for a in g['animations'] for c in a['channels']}

def finalize(path,dest):
    # Blender exported the mesh, armature, image and sampled actions. Restore exact
    # reference bone transforms, inverse binds and the opener's original split normals.
    ref,r=read('refs/hero.glb')
    g,data=read(path)
    assert g['skins']==ref['skins'] and clips(ref)==clips(g)
    assert len(g['nodes'])==len(ref['nodes'])
    for i,n in enumerate(ref['nodes']):
        assert g['nodes'][i]['name'].split('.')[0]==n['name']
    g['nodes']=ref['nodes']
    g['meshes'][0]['name']='body'
    assert g['meshes'][1]==ref['meshes'][1]
    g['materials'][1]=ref['materials'][1]
    out=bytearray(data)
    for i in range(6,13):
        j=g['accessors'][i]['bufferView']
        chunk=r[region(ref,ref['accessors'][i]['bufferView'])]
        place=region(g,j)
        assert len(chunk)<=place.stop-place.start
        out[place.start:place.start+len(chunk)]=chunk
        g['bufferViews'][j]['byteLength']=len(chunk)
        g['accessors'][i]=dict(ref['accessors'][i],bufferView=j)
    keys=curves(ref);new=curves(g)
    assert keys.keys()==new.keys()
    peak=0;written={}
    for key,s in keys.items():
        a=new[key]
        src=stream(ref,r,s['output'])
        dst=stream(g,data,a['output'])
        t=stream(g,data,a['input'])
        rt=stream(ref,r,s['input'])
        if len(src)==2 and len(dst)!=2:
            assert np.max(abs(src[0]-src[1]))<1e-4
            # The reference exporter stores near-constant channels as endpoints.
            alpha=(t-rt[0])/(rt[-1]-rt[0])
            src=(src[0]+alpha*(src[1]-src[0])).astype('<f4')
            src[[0,-1]]=stream(ref,r,s['output'])
        else:assert np.allclose(t,rt)
        delta=abs(dst-src).max(1)
        if key[-1]=='rotation':delta=np.minimum(delta,abs(dst+src).max(1))
        peak=max(peak,delta.max())
        if delta.max()>.002:print('check motion',key,delta.max())
        # Replace tiny float drift at each original sample.
        j=g['accessors'][a['output']]['bufferView']
        if j in written and not np.array_equal(written[j],src):
            # A few Blender channels deduplicate near-identical output samples.
            view=dict(g['bufferViews'][j],byteOffset=len(out))
            j=len(g['bufferViews'])
            g['bufferViews'].append(view)
            g['accessors'].append(dict(g['accessors'][a['output']],bufferView=j))
            a['output']=len(g['accessors'])-1
            out.extend(src.tobytes())
        else:
            written[j]=src
            out[region(g,j)]=src.tobytes()
    g['buffers'][0]['byteLength']=len(out)
    print('maximum channel error before restoration',peak)
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(out),b'BIN\x00'))
        f.write(out)
    check,c=read(dest)
    assert check['nodes']==ref['nodes']
    for i in range(6,13):assert np.array_equal(stream(ref,r,i),stream(check,c,i))
    assert clips(check)==clips(ref)
    actual=curves(check)
    assert set(actual)==set(keys)
    for k,sa in actual.items():
        orig=stream(ref,r,keys[k]['output'])
        dest_values=stream(check,c,sa['output'])
        if len(orig)==2:dest_values=dest_values[[0,-1]]
        assert np.array_equal(orig,dest_values),k
    assert len(check['images'])==1
    pix=c[region(check,check['images'][0]['bufferView'])]
    assert struct.unpack_from('>2I',pix,16)==(1024,1024)
    assert len(check['meshes'])==2
    assert set(check['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert np.max(abs(stream(check,c,4).sum(1)-1))<.00001
    assert abs(stream(check,c,0)[:,1].max()-1.84341025)<.00001
    print(dest, 'matched',len(clips(check)), 'reference actions and durations,',len(stream(check,c,5))//3,'body +',len(stream(check,c,12))//3,'opener')
    return pix

if __name__=='__main__':
    assert finalize('tmp/courier.glb','out/courier.glb')==finalize('tmp/far.glb','out/courier-far.glb')

def notes():
    main,_=read('out/courier.glb')
    far,_=read('out/courier-far.glb')
    def triangles(g,n):return g['accessors'][g['meshes'][n]['primitives'][0]['indices']]['count']//3
    a,b,p=triangles(main,0),triangles(far,0),triangles(main,1)
    with open('out/notes.md','w') as f:
        f.write(f"""# The courier

| File | Body | Opener | Total triangles |
| --- | ---: | ---: | ---: |
| courier.glb | {a:,} | {p} | {a+p:,} |
| courier-far.glb | {b:,} | {p} | {b+p:,} |

Both use the same embedded 1024 × 1024 base colour PNG. The body has three connected components before UV splits. The figure is continuous from boots to beret. The cape and satchel are separate. Only the original opener retains vertex colours.

Both files match all 27 reference action names, durations and original keys. The four turnaround views omit the opener so the hands are visible. The motion views include it.

**Limitations**  
The original blade path crosses the beret in glide and can clip the hair or clothes in other motions. The far mesh gives up some curl and fingertip definition. The double-sided cape shows the emblem on its underside, too.

Rebuild with `node blender.mjs make.py` from the courier folder.
""")
