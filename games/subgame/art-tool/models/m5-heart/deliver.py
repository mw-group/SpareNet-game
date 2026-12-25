"""Keep the sampled takes and rest transforms byte-exact across glTF roundtrips."""
import os,struct,json,bpy,numpy as np
from copy import deepcopy
from preserve import read,stream,region,clips,curves
import rig

def write(arm,obs,models):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in [arm,*obs]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/press.glb'),use_selection=True,
        export_format='GLB',export_apply=False,export_yup=True,export_force_sampling=True,
        export_animation_mode='ACTIONS',export_animations=True,export_frame_step=2,export_frame_range=False,
        export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,
        export_influence_nb=4,export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    ref,src=read('refs/m5-heart.glb');g,b=read('tmp/press.glb')
    print('Blender export',[(m['name'],g['accessors'][m['primitives'][0]['indices']]['count']) for m in g['meshes']],clips(g))
    assert clips(ref)==clips(g)
    joints=lambda doc:[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    assert joints(g)==joints(ref)
    a,baked=curves(ref),curves(g)
    assert set(a)==set(baked)
    err=0
    for key,r in a.items():
        s=baked[key]
        pre=stream(ref,src,r['output']);post=stream(g,b,s['output'])
        t=stream(g,b,s['input']);t0=stream(ref,src,r['input'])
        if len(pre)==2 and len(post)!=2:
            assert np.max(abs(pre[0]-pre[1]))<1e-4
            post=post[[0,-1]];t=t[[0,-1]]
        assert np.allclose(t0,t)
        delta=abs(post-pre).max(1)
        if key[-1]=='rotation':delta=np.minimum(delta,abs(post+pre).max(1))
        err=max(err,float(delta.max()))
    print('Roundtrip max before restoring samples:',err)
    # The new mesh attributes come from Blender. Restore the action streams and
    # inverse binds from source, removing even one-ulp changes in bone poses.
    out=deepcopy(ref);blob=bytearray();out['bufferViews']=[];out['accessors']=[]
    def append(buf,view={}):
        blob.extend(b'\0'*(-len(blob)%4))
        i=len(out['bufferViews'])
        out['bufferViews'].append(dict(view,buffer=0,byteOffset=len(blob),byteLength=len(buf)))
        blob.extend(buf)
        return i
    memo={}
    def take(doc,buf,i):
        key=(id(doc),i)
        if key not in memo:
            a=doc['accessors'][i]
            v=a['bufferView']
            j=append(buf[region(doc,v)],doc['bufferViews'][v])
            memo[key]=len(out['accessors'])
            out['accessors'].append(dict(a,bufferView=j))
        return memo[key]
    out['meshes']=[]
    for m in models:
        row=next(me for me in g['meshes'] if me['name']==m.name)
        p=row['primitives'][0]
        p['attributes']={k:take(g,b,i) for k,i in p['attributes'].items()}
        p['indices']=take(g,b,p['indices']);p['material']=0
        out['meshes'].append(row)
    skin=out['skins'][0]
    skin['inverseBindMatrices']=take(ref,src,skin['inverseBindMatrices'])
    for clip in out['animations']:
        for s in clip['samplers']:
            for k in ('input','output'):s[k]=take(ref,src,s[k])
    out['materials']=[{'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0}}]
    out['textures']=[{'source':0}]
    out['images']=[{'name':'Heart','mimeType':'image/jpeg','bufferView':append(open('tmp/heart.jpg','rb').read())}]
    blob.extend(b'\0'*(-len(blob)%4))
    out['buffers']=[{'byteLength':len(blob)}]
    for key in ('extensionsRequired','extensionsUsed'):out.pop(key,None)
    data=json.dumps(out,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    path='out/m5-heart.glb'
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(blob),len(data),b'JSON'))
        f.write(data)
        f.write(struct.pack('<I4s',len(blob),b'BIN\0'))
        f.write(blob)
    verify(path)

def verify(path='out/m5-heart.glb'):
    ref,src=read('refs/m5-heart.glb');g,b=read(path)
    print('Container',os.path.getsize(path),'binary',len(b))
    assert g['nodes']==ref['nodes']
    assert clips(g)==clips(ref)
    assert np.array_equal(stream(g,b,g['skins'][0]['inverseBindMatrices']),stream(ref,src,ref['skins'][0]['inverseBindMatrices']))
    orig=curves(ref);cur=curves(g)
    assert cur.keys()==orig.keys()
    for k,s in orig.items():
        for attr in ('input','output'):
            assert np.array_equal(stream(ref,src,s[attr]),stream(g,b,cur[k][attr]))
    print('Clips compared with source (seconds, ref/output)')
    for name,(lo,hi) in clips(ref).items():
        beg,end=clips(g)[name];print(name,round(hi-lo,6),round(end-beg,6))
    total=0
    for m in g['meshes']:
        p=m['primitives'][0]
        n=g['accessors'][p['indices']]['count']//3;total+=n
        if m['name']!='letter':assert n<=350
        a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        pos=stream(g,b,a['POSITION'])
        print(m['name'],n,len(pos),'bounds',pos.min(0),pos.max(0),np.ptp(pos,axis=0))
        assert np.allclose(stream(g,b,a['WEIGHTS_0']).sum(axis=1),1)
        assert np.allclose(np.linalg.norm(stream(g,b,a['NORMAL']),axis=1),1,atol=.0001)
        if m['name']=='letter':
            size=np.ptp(pos,axis=0)
            print('extent ratios',size/np.ptp(stream(ref,src,0),axis=0))
    print('All',len(orig),'sampler streams exact |',total,'triangles')
    assert total<=4000
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    assert g['bufferViews'][g['images'][0]['bufferView']]['byteLength']<300000
    assert os.path.getsize(path)<700000

def notes(ms,boxes):
    path='out/m5-heart.glb'
    g,b=read(path)
    jpeg=b[region(g,g['images'][0]['bufferView'])]
    assert jpeg[:2]==b'\xff\xd8'
    off=jpeg.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',jpeg,off+5)==(1024,1024)
    assert len(g['materials'])==1 and g['materials'][0]['name']=='body'
    assert len(g['meshes'])==5
    p=stream(g,b,g['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    size=np.ptp(p,axis=0)
    ref,src=read('refs/m5-heart.glb')
    assert np.max(abs(size/np.ptp(stream(ref,src,0),axis=0)-1))<.05
    for i,m in enumerate(ms):
        a=g['meshes'][i]['primitives'][0]
        assert g['accessors'][a['indices']]['count']==3*len(m.f)
        assert g['meshes'][i]['name']==m.name
        assert np.max(stream(g,b,a['attributes']['JOINTS_0']))<len(g['skins'][0]['joints'])
    rect=list(boxes.values())
    gap=min(max(l-X,L-x,t-Y,T-y)+10 for k,(l,t,x,y,_) in enumerate(rect) for L,T,X,Y,_ in rect[:k])
    assert gap>=8
    print('Verified UV gap',gap)
    curves0=clips(g)
    values=', '.join(f'{k} {hi-lo:.3f}' for k,(lo,hi) in curves0.items())
    rows='\n'.join(f'| `{m.name}` | {len(m.f):,} | {len(m.shells)} |' for m in ms)
    with open('out/notes.md','w') as f:
        f.write(f"""# The Unopened

| Mesh | Triangles | Connected shells |
| --- | ---: | ---: |
{rows}
| All states | {sum(len(m.f) for m in ms):,} | {sum(len(m.shells) for m in ms)} |

Show `letter` (node `heart`, as in the reference) with one wax state at a time. The paper and hinged flap form one closed shell. The other 27 shells are four clasping vines, four hanging ends, two roses, sixteen leaves and the small letter. Thorns grow from the vine topology. Counts precede UV splits.

The {os.path.getsize(path):,}-byte GLB uses one `body` material with a 1024 × 1024 base-colour JPEG ({len(jpeg):,} bytes). The {len(boxes)} UV charts have at least {gap} pixels of separation. Rest bounds including vines are {size[0]:.2f} × {size[1]:.2f} × {size[2]:.2f} m, width × height × depth.

All 11 rest transforms, inverse binds and 264 animation channels match the source exactly. Durations in seconds are {values}. The grey figures on the sheet are 1.6 m tall.

**Limitations**  
The tightest curls still look angular up close. The roots can clip the paper and other vines as the ends swing, especially in the low poses and release. As in the source, the bow takes some tips below floor level. The painted shadows stay in place when the vines let go.

Rebuild from this folder with `node blender.mjs make.py`. The source painting is `pigments.png`. The turnaround is `concept.png`.
""")
