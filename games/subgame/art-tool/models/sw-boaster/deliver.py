"""Use the original character's full skin basis, down to the original floating point precision."""
import json,struct
import bpy
from mathutils import Matrix,Quaternion
from puppet import *
S=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
out='out/sw-boaster.glb'
def read(path):
    data=open(path,'rb').read()
    size=int.from_bytes(data[12:16],'little')
    return json.loads(data[20:20+size]),data[28+size:]
def chunk(data,what):
    data+= (b' ' if what==b'JSON' else b'\x00')*(-len(data)%4)
    return struct.pack('<I4s',len(data),what)+data
def arr(g,buf,i):
    a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
    d={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]
    return np.frombuffer(buf[b.get('byteOffset',0):][:b['byteLength']],dtype=d).reshape(a['count'],-1)
def save(skins):
    hero,data=read('refs/sw-hero.glb')
    g={key:hero[key] for key in ('nodes','scene','scenes','skins')}
    g['nodes']=g['nodes'][:35]
    g['nodes'][30]['children']=[28,29,27]
    glnodes=g["nodes"]
    for i,n in enumerate(['body','chair']):glnodes[i+28]=dict(name=n,mesh=i,skin=0)
    g.update(asset={'version':'2.0','generator':'Blender 5.1 / Boaster'},meshes=[],materials=hero['materials'],extensionsUsed=['KHR_materials_unlit'],accessors=[],bufferViews=[],animations=[])
    binary=bytearray()
    def blob(raw,target=0):
        binary.extend(b'\0'*(-len(binary)%4))
        spec=dict(buffer=0,byteOffset=len(binary),byteLength=len(raw))
        if target:spec['target']=target
        g['bufferViews'].append(spec)
        binary.extend(raw)
        return len(g['bufferViews'])-1
    def add(values,kind='VEC3',dtype=5126,bound=False,target=0):
        a=np.ascontiguousarray(values,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[dtype])
        spec=dict(bufferView=blob(a.tobytes(),target),componentType=dtype,count=len(a),type=kind)
        if bound:spec.update(min=a.reshape(len(a),-1).min(axis=0).tolist(),max=a.reshape(len(a),-1).max(axis=0).tolist())
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    js=g['skins'][0]['joints']
    names=[glnodes[i]['name'] for i in js]
    assert set(names)==set(bones)
    ibm=arr(hero,data,hero['skins'][0]['inverseBindMatrices'])
    add(ibm,'MAT4')
    restglobal=np.linalg.inv(ibm.astype(float).reshape(-1,4,4).transpose(0,2,1))
    maps={name:r[:3,:3] for name,r in zip(names,restglobal)}
    assert max(norm(a[:3,3]-S@rest[n][0]) for n,a in zip(names,restglobal))<1e-5
    g['images']=[dict(name='Ink and chalk',bufferView=blob(open('tmp/washi.jpg','rb').read()),mimeType='image/jpeg')]
    g['textures']=[dict(source=0,sampler=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    def remap(a):return [a[0],a[2],-a[1]]
    for skin in skins:
        mesh=skin.mesh
        ids={};pts=[];normals=[];uv=[];joints=[];weights=[];indices=[]
        for p in mesh.polygons:
            for li in p.loop_indices:
                i=mesh.loops[li].vertex_index
                u,v=mesh.uv_layers.active.data[li].uv
                key=(i,u,v)
                if key not in ids:
                    ids[key]=len(ids)
                    pts.append(remap(mesh.vertices[i].co))
                    normals.append(remap(mesh.vertices[i].normal))
                    uv.append((u,1-v))
                    pairs=sorted([(w,names.index(n)) for n,w in skin.W[i].items()],reverse=True)
                    assert len(pairs)<=4
                    pairs+=[(0,0)]*(4-len(pairs))
                    weights.append([w for w,j in pairs]);joints.append([j for w,j in pairs])
                indices.append(ids[key])
        print('streams',mesh.name,len(ids),len(indices)//3,'shortest normal',np.linalg.norm(normals,axis=1).min())
        att=dict(POSITION=add(pts,bound=True,target=34962),NORMAL=add(normals,target=34962),TEXCOORD_0=add(uv,'VEC2',target=34962),JOINTS_0=add(joints,'VEC4',5121,target=34962),WEIGHTS_0=add(weights,'VEC4',target=34962))
        g['meshes'].append(dict(name=mesh.name,primitives=[dict(attributes=att,indices=add(indices,'SCALAR',5123,target=34963),material=0)]))
    for name,duration in clips.items():
        times=np.arange(duration+1)
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        time=add(times/30,'SCALAR',bound=True)
        rotations={n:[] for n in names};translations={n:[] for n in names}
        for t in times:
            f=pose(name,t)
            if t in [0,1,duration-1,duration]:f=pose('talk',0)
            rq={n:S@f.rot(n)@S.T@maps[n] for n in names}
            for n,i in zip(names,js):
                parent=bones[n][0]
                if parent:
                    r=rq[parent].T@rq[n]
                    q=Matrix(r).to_quaternion().normalized()
                    if rotations[n] and q.dot(rotations[n][-1])<0:q.negate()
                    loc=rq[parent].T@S@(f.pos(n)-f.pos(parent))
                else:
                    x,y,z,w=glnodes[i]['rotation']
                    q=Quaternion((w,x,y,z))
                    loc=O
                rotations[n].append(q);translations[n].append(loc)
        for n,i in zip(names,js):
            def channel(path,a):
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(path=path,node=i)))
                anim['samplers'].append(dict(input=time,output=a,interpolation='LINEAR'))
            channel('rotation',add([(q.x,q.y,q.z,q.w) for q in rotations[n]],'VEC4'))
            channel('translation',add(translations[n]))
    g['buffers']=[dict(byteLength=len(binary))]
    block=chunk(json.dumps(g,separators=(',',':')).encode(),b'JSON')+chunk(bytes(binary),b'BIN\0')
    open(out,'wb').write(struct.pack('<4sII',b'glTF',2,len(block)+12)+block)
def verify(skins):
    g,buf=read(out)
    chains=g['skins'][0]['joints']
    nodes=g["nodes"]
    ibm=arr(g,buf,0).reshape(-1,4,4).transpose(0,2,1)
    names=[nodes[i]["name"] for i in chains]
    back={}
    for i in chains:
        for j in nodes[i].get('children',[]):back[j]=i
    def getatt(p):return {k:arr(g,buf,a) for k,a in p['primitives'][0]['attributes'].items()}
    streams=[getatt(p) for p in g['meshes']]
    # Reconstruct welded topology from the GLB streams for contact checks.
    from mathutils.bvhtree import BVHTree
    geo=[];tags=[];offset=0
    for mesh,A,m in zip(g['meshes'],streams,skins):
        _,unique,weld=np.unique(A['POSITION'],axis=0,return_index=True,return_inverse=True)
        weld=weld.reshape(-1)
        assert len(unique)==len(m.V)
        A['unique']=unique
        ids=arr(g,buf,mesh['primitives'][0]['indices']).reshape(-1,3)
        geo.extend((offset+weld[ids]).tolist())
        tags.extend(m.tags)
        offset+=len(unique)
        assert abs(A['WEIGHTS_0'].sum(axis=1)-1.).max()<1.e-6
        assert len(ids)==len(m.F)
    shared=[set(f) for f in geo]
    assert len(geo)<=3500
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    assert len(g['meshes'])==2 and set(g['meshes'][i]['name'] for i in [0,1])=={'body','chair'}
    assert np.min(streams[1]['POSITION'][:,1])<-.05999
    assert set(a['name'] for a in g['animations'])==set(clips)
    for clip in g['animations']:
        name=clip['name'];duration=clips[name]
        x={}
        for ch in clip['channels']:
            c=clip['samplers'][ch['sampler']]
            x[ch['target']['node'],ch['target']['path']]=arr(g,buf,c['output'])
        time=arr(g,buf,c['input'])
        assert len(time)==duration+1 and abs(time[-1,0]-duration/30)<1e-6
        assert all(np.allclose(a[0],a[-1]) for a in x.values())
        frames=[]
        for t in range(duration+1):
            w={}
            for i in chains:
                a,b,c,d=x[i,'rotation'][t]
                r=np.eye(4);r[:3,:3]=np.array(Quaternion((d,a,b,c)).to_matrix())
                r[:3,3]=x[i,'translation'][t]
                if 'scale' in nodes[i]:r[:3,:3]*=nodes[i]['scale']
                w[i]=w[back[i]]@r if i in back else r
            frames.append(np.array([w[j] for j in chains])@ibm)
        frames=np.array(frames)
        def skinframe(A,frame):
            p=A['POSITION'];j=A['JOINTS_0'];ww=A['WEIGHTS_0']
            return np.einsum('ijkl,ij,il->ik',frame[j,:3,:],ww,np.c_[p,np.ones(len(p))])
        f=pose(name,duration//2)
        for A in streams:
            P=skinframe(A,frames[duration//2])
            Q=np.array([np.column_stack((S@r[:,:3]@S.T,S@r[:,3])) for r in f.palette(names)])
            assert np.max(abs(P-skinframe(A,Q)))<.00001
        feet=np.array([i for i,n in enumerate(names) if n.startswith(('foot','toe'))])
        legs=np.array([i for i,n in enumerate(names) if n.startswith(('leg','shin'))])
        assert np.max(abs(frames[:,0]-np.eye(4)))<1.e-6
        assert np.max(abs(frames[:,1]-frames[0,1]))<1.e-6
        A=streams[0]
        sel=np.isin(A['JOINTS_0'][:,0],feet)
        footpoints={k:q[sel] for k,q in A.items() if k!='unique'}
        p0=skinframe(footpoints,frames[0])
        def grip(p):
            z=np.argmin(p[:,1])
            return p[z]
        err=0
        for fr in frames:
            p=skinframe(footpoints,fr)
            for sign in [-1,1]:
                a=p0[:,0]*sign>0
                heel=a&(p0[:,1]<.002)&(p0[:,2]<.726)
                if heel.any():err=max(err,np.max(np.linalg.norm((p-p0)[heel],axis=1)))
        print(name,'contact drift mm',round(err*1000,4))
        assert err<.005
        if 'inspect' not in __import__('sys').argv:
            import collections
            hits=collections.Counter()
            first=skinframe(streams[1],frames[0])
            for t,fr in enumerate(frames):
                pts=[skinframe(A,fr) for A in streams]
                assert np.max(abs(pts[1]-first))<1.e-6
                verts=np.concatenate([p[a['unique']] for a,p in zip(streams,pts)])
                tree=BVHTree.FromPolygons(verts.tolist(),geo,all_triangles=True)
                for i,j in tree.overlap(tree):
                    if i<j and not shared[i]&shared[j]:hits[(tags[i],tags[j],t)]+=1
            print('baked intersections',name,len(hits),list(hits)[:12])
            assert not hits

        if name=='point':
            A=streams[0]
            ix=names.index('fingersL')
            tipmask=(A['JOINTS_0'][:,0]==ix)
            tips=[]
            for t in range(21,58):
                p=skinframe(A,frames[t])
                tip=p[tipmask][p[tipmask,0].argmax()]
                tips.append(tip)
            print('tip range',np.min(tips,axis=0),np.max(tips,axis=0))
            assert min(q[0] for q in tips)>.9
    return g
def reimport():
    bpy.ops.import_scene.gltf(filepath=__import__('os').path.abspath(out))
    arm=bpy.data.objects['sw-human']
    print('reimport',[(a.name,a.frame_range[:]) for a in bpy.data.actions],len(arm.data.bones))
    for mat in bpy.data.materials:
        if mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type=='TEX_IMAGE':mat.node_tree.nodes.active=node
    for tr in arm.animation_data.nla_tracks:
        tr.mute=True
    print([t.name for t in arm.animation_data.nla_tracks])
    return arm
def write_notes(counts):
    n,s=counts['body']
    a,b=counts['chair']
    report=f"""# The Boaster

{n+a:,} triangles total. The body and keepsakes use {n:,}. The chair uses {a}. One embedded 1024 × 1024 JPEG supplies the unlit base colour. Packed charts have 10 px gutters.

Counting connected surfaces before UV splits gives {s} on `body` (the figure with keepsakes, the collar and two coat tails) and {b} wooden pieces on `chair`. That makes {s+b} shells, {s+b-1} separate from the main body.

**Point goes to positive GLB X.** His left index tip holds at +0.922 m from frame 21 to frame 57, or 0.7–1.9 s at 30 fps. The player sees it on the right.

The curls are painted on the continuous scalp. The four raised tufts stay within the {counts['hair']*1000:.1f} mm maximum measured hair depth. The cloth has rubbed knees and seat and a broken 17–25 mm rim.

Start in `stay`. The standing bind pose overlaps the chair before playback. The back legs extend 6 cm below zero. The chair stays rigid on `root`, so his shoulders and coat convey the creak in `flinch`.

The folded fingers still look angular in close profile. The silent laugh comes from the head and shoulders. His smile is painted.
"""
    open('out/notes.md','w').write(report)
