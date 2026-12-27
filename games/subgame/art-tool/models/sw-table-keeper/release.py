"""Write only animation data, keeping the accepted file up to the first clip intact."""
from pose import *
import bpy
path='out/sw-table-keeper.glb'

def bake():
    frames=[pose(t) for t in range(181)]
    # The source has a contiguous, independent block of animation buffers.
    out=deepcopy(g)
    begin=min(s[k] for a in out['animations'] for s in a['samplers'] for k in ('input','output'))
    head=g['accessors'][begin]['bufferView']
    offset=g['bufferViews'][head]['byteOffset']
    buf=bytearray(raw[:offset])
    out['accessors']=out['accessors'][:begin]
    out['bufferViews']=out['bufferViews'][:head]
    anim=dict(name='table',samplers=[],channels=[])
    out['animations']=[anim]
    def acc(arr,kind):
        arr=np.array(arr,dtype='<f4')
        desc=dict(bufferView=len(out['bufferViews']),componentType=5126,count=len(arr),type=kind)
        if kind=='SCALAR':
            desc.update(min=[0.],max=[6.])
        out['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        buf.extend(arr.tobytes())
        out['accessors'].append(desc)
        return len(out['accessors'])-1
    clock=acc(np.arange(181)/30,'SCALAR')
    def track(node,key,values):
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=node,path=key)))
        anim['samplers'].append(dict(input=clock,output=acc(values,'VEC4' if key=='rotation' else 'VEC3'),interpolation='LINEAR'))
    # Convert the IK solution to parent-relative channels in the original
    # glTF joint frames. Clavicle, elbows, knees and wrists use bind offsets.
    for n,i in zip(names,joints):
        qs=[];loc=[];scales=[]
        for d in frames:
            if n=='root':
                q=np.array(nodes[i]['rotation'])
            else:
                par=parent[n]
                p,r=d[n]
                pp,pr=d[par]
                a=np.linalg.inv(pr@ref[par])
                local=a@r@ref[n]
                scale=np.linalg.norm(local,axis=0)
                if n=='hips':scales.append([S]*3)
                if n in ('handL','handR'):scales.append([1/S]*3)
                if n in ('skirtF','skirtB'):scales.append([1.,1.,.47 if n=='skirtF' else .55])
                if n in ('hips','cape2','skirtF','skirtB'):loc.append(a@(p-pp))
                q=np.roll(Matrix(local/scale).to_quaternion().normalized(),-1)
            if qs and np.dot(qs[-1],q)<0:q=-q
            qs.append(q)
        track(i,'rotation',qs)
        if loc:track(i,'translation',loc)
        if scales:track(i,'scale',scales)
    out['buffers']=[dict(byteLength=len(buf))]
    info=json.dumps(out,separators=(',',':')).encode()
    info+=b' '*(-len(info)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(info)+len(buf),len(info),b'JSON'))
        f.write(info);f.write(struct.pack('<I4s',len(buf),b'BIN\0'));f.write(buf)
    final=glb(path)
    for k in g:
        if k not in ['accessors','bufferViews','animations','buffers']:assert g[k]==final[0][k]
    assert g['accessors'][:begin]==final[0]['accessors'][:begin]
    assert g['bufferViews'][:head]==final[0]['bufferViews'][:head]
    assert final[1][:offset]==raw[:offset]
    print('Preserved',offset,'bytes. File size',os.stat(path).st_size)
    return frames
def readback():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['sw-human']
    assert len(arm.pose.bones)==32
    action=bpy.data.actions['table']
    print('Blender actions',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(bpy.data.actions)==1 and action.frame_range[:]==(0.,180.)
    ad=arm.animation_data
    for tr in ad.nla_tracks:tr.mute=True
    ad.action=action
    for o in bpy.data.objects:o.hide_render=True
    tracks=channels(glb(path))
    for t in [0,45,112,180]:
        scene.frame_set(t)
        bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        pal=palette(fk(tracks,t))
        for m,n in zip([body,box],['body','parcel']):
            ev=bpy.data.objects[n].evaluated_get(deps)
            me=ev.to_mesh()
            p=np.array([v.co[:] for v in me.vertices])
            p=(p@np.array(ev.matrix_world)[:3,:3].T+np.array(ev.matrix_world)[:3,3])*[-1,-1,1]
            ev.to_mesh_clear()
            q=m.deform(pal)
            dif=np.abs(np.array([p.min(0)-q.min(0),p.max(0)-q.max(0)])).max()
            print(n,t,'max bounds difference in Blender (mm)',round(dif*1000,5))
            assert dif<.0001

def shells(m):
    links=[set() for _ in m.unique]
    for f in m.fm:
        for i in f:links[i].update(f)
    seen=set()
    ret=[]
    for i in range(len(links)):
        if i not in seen:
            visited={i}; fringe=[i]
            for vtx in fringe:
                for j in links[vtx]-visited:
                    visited.add(j)
                    fringe.append(j)
            ret.append(len(visited))
            seen.update(visited)
    return ret
def resample(tracks,steps):
    result={}
    for (name,prop),v0 in tracks.items():
        a=v0.astype(float)
        u=(np.arange(180*steps)%steps)[:,None]/steps
        prev=a[:-1].repeat(steps,0)
        nxt=a[1:].repeat(steps,0)
        if prop=='rotation':
            dot=(prev*nxt).sum(1,keepdims=True)
            assert np.min(dot)>.99
            theta=np.arccos(dot.clip(0,1))
            mask=theta>1e-5
            d=np.where(mask,np.sin(theta),1)
            p=np.where(mask,np.sin((1-u)*theta)/d,1-u)
            q=np.where(mask,np.sin(u*theta)/d,u)
        else:p,q=1-u,u
        result[name,prop]=np.vstack((prev*p+nxt*q,a[-1]))
    return result
def limits(arr):
    return f'{min(arr):.2f}–{max(arr):.2f}'
def verify(frames):
    from plates import props
    final=glb(path)
    [clip]=final[0]['animations']
    assert clip['name']=='table'
    for sm in clip['samplers']:
        assert sm['interpolation']=='LINEAR'
        assert np.array_equal(data(final,sm['input']).ravel(),np.float32(np.arange(181)/30))
    tracks=channels(final)
    assert {n for n,k in tracks if k=='rotation'}==set(names)
    for (n,prop),arr in tracks.items():
        assert np.all(np.isfinite(arr))
        if prop=='rotation':assert np.max(abs(np.linalg.norm(arr,axis=1)-1))<1.e-6
        assert len(arr)==181 and np.array_equal(arr[0],arr[-1])
        assert np.array_equal(arr[1]-arr[0],arr[-1]-arr[-2])
    assert np.all(tracks['root','rotation']==tracks['root','rotation'][0])
    steps=4
    keys=resample(tracks,steps)
    # Props are temporary closed boxes, used for staging and clearance checks only.
    import plates
    plates.slab=plates.cup=None
    solid=[BVHTree.FromPolygons(p.tolist(),f) for p,f,_,_ in props()]
    samples={};peak=0;cross=Counter()
    def measure(k,x):samples.setdefault(k,[]).append(float(x))
    footmask={k:np.isin(body.tags,['sole'+k,'boot'+k])&(body.P[:,2]<.16) for k in sides}
    prints={}
    for i in range(180*steps+1):
        m=fk(keys,i)
        D=toframe(m)
        p=lambda n:D[n][0]
        assert np.array_equal(p('root'),O)
        pal=palette(m)
        A=body.deform(pal)
        B=box.deform(pal)
        if not i:initial=A;startB=B
        if not i%steps:
            j=i//steps
            a,b=geom(frames[j])
            peak=max(peak,np.max(abs(a-A)),np.max(abs(b-B)))
            prints[j]=(A,B)
        measure('floor',min(A[:,2].min(),B[:,2].min())*1000)
        measure('seat',A[(body.tags=='tail')&(A[:,1]<.08),2].min()*1000)
        measure('linen',A[body.tags=='linen',2].min()*1000)
        measure('head',degrees(np.arcsin(-unit(D['head'][1]@Y)[2])))
        measure('shoulder',1000*p('armR')[2])
        measure('parcel',np.max(np.linalg.norm(B-startB,axis=1))*1000)
        for k,s in sides.items():
            mask=footmask[k]
            measure('toe'+k,np.max(np.linalg.norm(A[mask]-initial[mask],axis=1))*1000)
            measure('heel'+k,np.min(A[mask,2])*1000)
            for a,b,c,key,pole in [('leg','shin','foot','knee',v(.38*s,0,1)),('arm','fore','hand','elbow',v(.5*s,-1,-.5))]:
                r=p(a+k);u=p(b+k);h=p(c+k)
                line=unit(h-r)
                # Signed bend. A flipped joint is on the wrong side of the pole.
                side=(u-r-line*((u-r)@line))@pole
                assert side>0
                measure(key+k,angle(u-r,h-u))
        ta=tree(A);tb=tree(B,box)
        cross+=collisions(ta,tb)
        for key,dist in lapgap(A,B,tb).items():measure(key,dist)
        for block in solid:
            if ta.overlap(block) or tb.overlap(block):cross['staging']+=1
    aa=np.array([np.vstack(pair) for pair in prints.values()])
    vel=np.diff(aa,axis=0)*30
    delta=np.linalg.norm(aa[-1]-aa[0],axis=1).max()*1000
    speed=np.linalg.norm(vel[-1]-vel[0],axis=1).max()*1000
    nose=body.tags=='visage'
    noseid=np.flatnonzero(nose)[np.argmax(body.P[nose,1])]
    z=aa[:,noseid,2]
    counts=[shells(m) for m in [body,box]]
    print('Shells',counts,'bake error mm',peak*1000,'seam',delta,speed,'intersections',cross)
    print('Extrema',[(k,min(x),max(x)) for k,x in samples.items()])
    print('nose',np.argmax(z),np.argmin(z),np.ptp(z)*1000,'max speed',np.linalg.norm(vel,axis=2).max())
    assert not cross and peak<.00005 and min(samples['floor'])>=0
    assert max(max(samples['toe'+k]) for k in sides)<.02 and delta==speed==0
    return prints,samples,counts,delta,speed,peak,round(np.ptp(z)*1000,2),np.argmin(z)

def notes(prints,m,counts,delta,speed,peak,drop,low):
    text=f"""# Doorkeeper · table

One 6.00 s loop at 30 fps, with 181 linear keys per bone including the closing pose. His shoulders rise {np.ptp(m['shoulder']):.1f} mm as he breathes in. The tip of his nose drops {drop:.1f} mm to frame {low}, then rises again. The parcel moves at most {max(m['parcel']):.2f} mm.

## Asset

{len(body.F)+len(box.F):,} triangles, one 1024 × 1024 unlit JPEG and {sum(map(len,counts))} connected shells after joining UV seams (keeper, towel, duster, parcel). The original mesh buffers, skin, image and inverse binds match byte for byte. All 32 joints retain their hierarchy and rest transforms. Only the clip changed. The table and bowl are staging boxes in the pictures.

## Checks on the saved GLB

All 181 frames and three intermediate samples per interval gave 721 poses.

| Test | Result |
| --- | --- |
| Root and game travel | Both zero throughout |
| Maximum boot drift from start, left / right | {max(m['toeL']):.5f} / {max(m['toeR']):.5f} mm |
| Lowest vertex | {min(m['floor']):.2f} mm above ground |
| Rear fold under seat | {limits(m['seat'])} mm above ground |
| Nearest glove vertices to coat, left / right | {limits(m['gloveL'])} / {limits(m['gloveR'])} mm |
| Knee flexion, left / right | {np.mean(m['kneeL']):.2f}° / {np.mean(m['kneeR']):.2f}° |
| Elbow flexion, left / right | {limits(m['elbowL'])}° / {limits(m['elbowR'])}° |
| Reversed knee or elbow bends | 0 by signed pole test |
| Nonadjacent triangle crossings, including limbs against trunk, parcel and staging boxes | 0 |
| Loop seam, maximum vertex position and velocity mismatch | {delta:g} mm and {speed:g} mm/s |
| Warning, hit and striking speed | No attack in this loop |

## Review

Three passes of twelve views per angle. I straightened the back, lowered the coat to the ground and adjusted the wrists for lap contact. The left towel still flares out more than I would like because it is weighted entirely to the forearm.
"""
    with open('out/notes.md','w',encoding='utf-8') as file:file.write(text)
