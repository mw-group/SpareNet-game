# Bake to the reference skin in place. Blender's standard exporter would resplit
# seam vertices and repack the texture. Keep all original geometry accessors intact.
import copy
def times(n):
    return [*range(math.ceil(n)),n]
def bake():
    g=copy.deepcopy(j)
    # reclaim the reference's small preview animation
    g['animations']=[]
    g['bufferViews']=[];g['accessors']=[]
    blob=bytearray()
    def append(data,template):
        blob.extend(b'\x00'*(-len(blob)%4))
        template.update(byteOffset=len(blob),byteLength=len(data),buffer=0)
        g['bufferViews'].append(template)
        blob.extend(data)
        return len(g['bufferViews'])-1
    def accessor(data,kind):
        arr=np.array(data,dtype='<f4')
        x=dict(bufferView=append(arr.tobytes(),{}),count=len(arr),componentType=5126,type=kind)
        if kind=='SCALAR':x.update(min=[float(arr.min())],max=[float(arr.max())])
        g['accessors'].append(x)
        return len(g['accessors'])-1
    # Copy every primitive and embedded map directly from the HD master.
    # Only its preview animation and associated buffers are discarded.
    original={}
    def keep(idx):
        if idx not in original:
            a=copy.deepcopy(j['accessors'][idx]);v=a['bufferView']
            a['bufferView']=append(view(j,binary,v),j['bufferViews'][v].copy())
            original[idx]=len(g['accessors'])
            g['accessors'].append(a)
        return original[idx]
    for sk in g['skins']:
        sk['inverseBindMatrices']=keep(sk['inverseBindMatrices'])
    for mesh in g['meshes']:
        for pr in mesh['primitives']:
            pr['attributes']={k:keep(val) for k,val in pr['attributes'].items()}
            pr['indices']=keep(pr['indices'])
    for img in g['images']:
        img['bufferView']=append(view(j,binary,img['bufferView']),{})
    time_map={}
    log={}
    for name,(n,loop,vel) in spec.items():
        ticks=times(n)
        pts=[makepose(name,fr/n if n else 0) for fr in ticks]
        if loop:pts[-1]=pts[0]
        if name.startswith('out-'):
            for k,x in enumerate(ticks):
                if x>=n*.89:pts[k]=pts[-1]
        delta=[p.locals() for p in pts]
        channels=[];samplers=[]
        clipinfo=dict(name=name,channels=channels,samplers=samplers,extras={'loop':loop,'framesPerSecond':30,'speed':round(vel.length,4)})
        if name=='throw':clipinfo['extras']['releaseSeconds']=.25
        def track(node,path,data):
            if n not in time_map:time_map[n]=accessor([x/30 for x in ticks],'SCALAR')
            outid=accessor(data,'VEC4' if path=='rotation' else 'VEC3')
            channels.append(dict(sampler=len(samplers),target=dict(node=node,path=path)))
            samplers.append(dict(input=time_map[n],output=outid,interpolation='LINEAR'))
        if not name.startswith('aim-'):
            track(1,'translation',[(p.p['hips'].x,p.p['hips'].z,-p.p['hips'].y) for p in pts])
        for i,nm in enumerate(names[1:],1):
            if all(sum(k*k for k in tuple(q[nm])[1:])<1e-12 for q in delta):continue
            x,y,z,w=j['nodes'][i]['rotation']
            rest=Q((w,x,y,z))
            rr=[]
            for sample in delta:
                u=(rest@sample[nm]).normalized()
                if rr:same(u,prev)
                rr.append([u.x,u.y,u.z,u.w]);prev=u
            if loop:rr[-1]=rr[0]
            track(i,'rotation',rr)
        g['animations'].append(clipinfo)
        log[name]=dict(ticks=ticks,loop=loop,vel=list(vel),contacts=[p.contacts for p in pts],props=[p.prop for p in pts])
    write(out,g,blob)
    Path('tmp/timing.json').write_text(json.dumps(log))
    print('Packaged',len(spec),'animations',Path(out).stat().st_size,'bytes')
if mode in ['all','export']:bake()
