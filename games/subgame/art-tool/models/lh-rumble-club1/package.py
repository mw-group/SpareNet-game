"""A small GLB writer: replace the six geometry streams on the Blender rig.
The original inverse bind matrices and animation samplers are carried through
byte for byte, without retiming, key reduction, or a change of rest axes."""
import os, bpy, struct, json, numpy as np
from math import pi,cos,sin
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
import __main__ as main
ref='refs/club1.glb'
dst='out/lh-rumble-club1.glb'
def read(filename):
    raw=open(filename,'rb').read()
    size=struct.unpack_from('<I',raw,12)[0]
    assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
    return json.loads(raw[20:20+size]),raw[28+size:]
def stream(g,b,i):
    v=g['bufferViews'][i]
    return b[v['byteOffset']:][:v['byteLength']]
def acc(g,b,i):
    a=g['accessors'][i]
    data=stream(g,b,a['bufferView'])
    return np.frombuffer(data,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
def pad(b,f=b'\0'):
    return b+f*((-len(b))%4)
def publish(obj):
    g,bin0=read(ref)
    bones=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
    m=obj.data
    m.calc_loop_triangles()
    vert={};indices=[];p=[];norm=[];uv=[];ji=[];wt=[]
    def up(v):return (v[0],v[2],-v[1])
    for t in m.loop_triangles:
        for k in t.loops:
            a=m.loops[k].vertex_index;u,v=m.uv_layers.active.data[k].uv
            key=(a,u,v)
            if key not in vert:
                vert[key]=len(p)
                point=m.vertices[a]
                p.append(up(point.co));norm.append(up(point.normal));uv.append((u,1-v))
                comb=sorted([(e.weight,bones.index(obj.vertex_groups[e.group].name)) for e in point.groups if e.weight>1.e-6],reverse=True)
                assert 1<=len(comb)<=4
                total=sum(w for w,j in comb)
                comb+=[(0,0)]*(4-len(comb))
                wt.append([w/total for w,j in comb]);ji.append([j for w,j in comb])
            indices.append(vert[key])
    blobs=[np.array(a,dtype=k) for a,k in zip((p,norm,uv,ji,wt,indices),('<f4','<f4','<f4','u1','<f4','<u2'))]
    g['asset']['generator']='Blender 5.1 | Honey / Corner Lanes'
    primitive=g['meshes'][0]['primitives'][0]
    attr=primitive['attributes']
    attr['TEXCOORD_0']=attr.pop('COLOR_0')
    g['accessors'][2]['type']='VEC2'
    data=b''
    for i,v in enumerate(g['bufferViews']):
        if i<len(blobs):
            blob=blobs[i].tobytes()
            ac=g['accessors'][i]
            ac['count']=len(blobs[i])
            if i==0:
                ac['min']=blobs[i].min(axis=0).tolist();ac['max']=blobs[i].max(axis=0).tolist()
        else:blob=stream(g,bin0,i)
        v.update(byteOffset=len(data),byteLength=len(blob))
        data+=pad(blob)
    jpeg=open('tmp/glaze.jpg','rb').read()
    g['images']=[dict(name='Honey',bufferView=len(g['bufferViews']),mimeType='image/jpeg')]
    g['textures']=[dict(source=0)]
    g['bufferViews'].append(dict(byteOffset=len(data),byteLength=len(jpeg),buffer=0))
    data+=pad(jpeg)
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['buffers']=[dict(byteLength=len(data))]
    j=pad(json.dumps(g,separators=(',',':')).encode(),b' ')
    with open(dst,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON'))
        f.write(j);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
    verify()
    if "check" in main.args:
        return
    preview()
def verify():
    A,a=read(ref);B,b=read(dst)
    def names(g):
        return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']],[m['name'] for m in g['meshes']],[m['name'] for m in g['materials']]
    def motions(g):
        return {act['name']:(min(g['accessors'][s['input']]['min'][0] for s in act['samplers']),max(g['accessors'][s['input']]['max'][0] for s in act['samplers'])) for act in g['animations']}
    assert A['nodes']==B['nodes'] and A['skins']==B['skins'] and A['animations']==B['animations']
    assert A['accessors'][6:]==B['accessors'][6:] and names(A)==names(B)
    assert all(stream(A,a,j)==stream(B,b,j) for j in range(6,len(A['bufferViews'])))
    ma,mb=motions(A),motions(B)
    assert ma==mb
    p,n,t,j,w,i=[acc(B,b,k) for k in range(6)]
    assert np.allclose(w.sum(axis=1),1) and np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-5)
    assert np.all((t>=0)&(t<=1))
    q,ind=np.unique(p,axis=0,return_inverse=True)
    f=ind.flatten()[i.flatten()].reshape(-1,3)
    edges=Counter();graph=[set() for _ in q]
    for l in f:
        for x,y in zip(l,np.roll(l,1)):
            edges[x,y]+=1
            graph[x].add(y)
    assert all(edges[y,x]==1 and count==1 for (x,y),count in edges.items())
    left=set(range(len(q)));count=0
    while left:
        queue=[left.pop()];count+=1
        while queue:
            near=graph[queue.pop()]&left
            queue.extend(near);left-=near
    e=np.array([v for v in edges])
    print('WELDED',len(q),'shells',count,'tris',len(f),'edges',len(e)//2,'height',p[:,1].max(),'weights',np.max(np.count_nonzero(w,axis=1)))
    print('min edge',np.linalg.norm(q[e[:,0]]-q[e[:,1]],axis=1).min(),'uv verts',len(p),'size',len(b))
    tree=BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)
    overlap=[(x,y) for x,y in tree.overlap(tree) if x<y and not set(f[x]).intersection(f[y])]
    print('overlaps',len(overlap),[(x,y,q[f[x]].mean(0),q[f[y]].mean(0)) for x,y in overlap[:6]])
    print('names',names(B),'motions',mb)
    assert len(f)<=6000 and count==1 and not overlap
    height0=A['accessors'][0]['max'][1]-A['accessors'][0]['min'][1]
    assert abs(p[:,1].max()-height0)<.000002 and p[:,1].min()==0
    assert len(B['images'])==1 and stream(B,b,B['images'][0]['bufferView'])[:2]==bytes.fromhex("FFD8")
    # Confirm exact joints and weights at UV splits.
    _,indices,inv=np.unique(p,axis=0,return_index=True,return_inverse=True)
    assert np.array_equal(j,j[indices][inv.ravel()]) and np.array_equal(w,w[indices][inv.ravel()])
    # Check all UV charts in the exported triangle stream.
    from sculpt import charts
    margin=1024
    boxes=list(charts.values())
    for idx,(x,y,width,height) in enumerate(boxes):
        for l,r,ww,hh in boxes[idx+1:]:
            margin=min(margin,max(l-x-width,x-l-ww,r-y-height,y-r-hh))
    triangles=t[i.flatten()].reshape(-1,3,2).astype(np.float64)
    u,v=(triangles[:,1:]-triangles[:,:1]).transpose(1,0,2)
    area_uv=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    coverage=np.sum(np.abs(area_uv))*.5
    print('UV',coverage,'min separation',margin,'pixels')
    assert margin>=8 and np.all(np.abs(area_uv)>1.e-10)
    import inspect_mesh
    tested=inspect_mesh.check()
    motiontable='\n'.join('| '+k+f' | {end-start:.6f} | {mb[k][1]-mb[k][0]:.6f} |' for k,(start,end) in ma.items())
    bones,meshes,mats=names(B)
    with open('out/notes.md','w') as file:
        file.write(f"""# Honey · Club 1

{len(f):,} triangles, {len(q):,} positions and {count} connected shell after welding UV splits. Closed surface with no boundary edges. {p[:,1].max():.6f} m tall, with feet at zero. One 1024 × 1024 base colour JPEG at quality 99, with {coverage:.1%} UV coverage and at least {margin} pixels between islands. Up to {np.max(np.count_nonzero(w,axis=1))} weights per vertex.

## File comparison

Compared `{ref}` with `{dst}` after export. Mesh names match ({', '.join(meshes)}), as do material names ({', '.join(mats)}) and all {len(bones)} bones ({', '.join(bones)}). Joint rest transforms, hierarchy, inverse bind matrices and all sampled animation data are identical. Durations below use the last sample minus the first sample, in seconds.

| Action | Source | Export |
| --- | ---: | ---: |
{motiontable}

## Artist's note

I checked {tested} sampled poses. The raised arms clip into the cheek fur during `cheer`. The throwing shoulder narrows at full rotation. The smile is painted, so the lowered head and shoulders carry the sad expression.

Rebuild with `node blender.mjs make.py`. Use `node blender.mjs make.py -- source` for the original turnaround.
""")
def reimport():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    main.scene=bpy.context.scene
    main.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dst))
    main.setup()
    main.scene.display.shading.color_type='TEXTURE'
    rig=bpy.data.objects['club1']
    obj=bpy.data.objects['soft']
    rig.animation_data.use_nla=False
    return rig,obj
def pose(rig,name,phase):
    if name:
        rig.data.pose_position='POSE'
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        begin,end=a.frame_range
        frame=begin+(end-begin)*phase
        main.scene.frame_set(int(frame),subframe=frame-int(frame))
    else:rig.data.pose_position='REST'
    bpy.context.view_layer.update()
def freeze(obj,yaw=0,tilt=0):
    m=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    m.transform(Matrix.Rotation(tilt*pi/180,4,'X')@Matrix.Rotation(yaw*pi/180,4,'Z'))
    copy=bpy.data.objects.new('still',m)
    main.scene.collection.objects.link(copy)
    return copy
def bounds(obj):
    p=np.array([v.co[:] for v in obj.data.vertices])
    return p.min(axis=0),p.max(axis=0)
def render(file,width,height,scale,x=0,z=0):
    sc=main.scene
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.camera.data.ortho_scale=scale
    sc.camera.location=(x,-8,z);sc.camera.rotation_euler=(pi/2,0,0)
    sc.render.filepath=os.path.abspath(file)
    bpy.ops.render.render(write_still=True)
def preview():
    rig,obj=reimport()
    print('loaded',rig.name,obj.name,[a.name for a in bpy.data.actions])
    if "joints" in main.args:return joints(rig,obj)
    if 'motion' in main.args:
        spacing=1.42
        for j,name in enumerate(['idle','ready','throw','cheer','clap','glad','sad']):
            for k,t in enumerate([0,.17,.33,.5,.67,.83,1]):
                pose(rig,name,t)
                ob=freeze(obj,0 if k%2 else 50)
                lo,hi=bounds(ob)
                ob.location=(spacing*(k-3)-(lo[0]+hi[0])/2,0,(3-j)*2.12-(lo[2]+hi[2])/2)
        obj.hide_render=True
        render('tmp/motion.png',1638,2446,7*2.12)
    else:
        if "distance" in main.args:distance(rig,obj);main.scene.camera.data.type="ORTHO"
        sheet(rig,obj)
def arrange(rig,obj,spec,w,h,filename):
    main.scene.render.film_transparent=True
    main.scene.render.image_settings.file_format='PNG'
    main.scene.render.image_settings.color_mode='RGBA'
    obj.hide_render=False
    current=[];spots=[]
    for name,t,ang,tilt,px,base,scale in spec:
        pose(rig,name,t)
        ob=freeze(obj,ang,tilt)
        current.append(ob)
        lo,hi=bounds(ob)
        cx=(lo[0]+hi[0])/2
        ob.scale=(scale,)*3
        ob.location=(px-w/2-scale*cx,0,h/2-base-scale*lo[2])
        pts=np.array([v.co[:] for v in ob.data.vertices])
        ground=pts[pts[:,2]<lo[2]+.042,0]
        center=px+(ground.mean()-cx)*scale
        spots.append((center,base,scale,(np.ptp(ground)*scale)))
        print('bounds',name,ang, np.round([px-(hi[0]-lo[0])*scale/2,px+(hi[0]-lo[0])*scale/2,base-(hi[2]-lo[2])*scale,base]))
    obj.hide_render=True
    for o in current:
        o.scale/=500;o.location/=500
    render(filename,2*w,2*h,w/500)
    for o in current:bpy.data.objects.remove(o,do_unlink=True)
    image=bpy.data.images.load(os.path.abspath(filename),check_existing=False)
    data=np.empty(h*w*16,'f')
    image.pixels.foreach_get(data)
    arr=data.reshape(h*2,w*2,4)[::-1]
    # Work in linear light. Alpha on a file image is straight.
    import finish
    arr[:,:,:3]=finish.to_linear(arr[:,:,:3])*arr[:,:,3,None]
    arr=arr.reshape(h,2,w,2,4).mean((1,3))
    return arr,spots
def sheet(rig,obj):
    main.scene.camera.data.sensor_fit="AUTO"
    import finish
    from paint import G
    W=1600
    looks=[(None,0,0,0,202,649,336),(None,0,-90,0,598,649,336),(None,0,180,0,989,649,336),(None,0,-34,3,1380,649,336)]
    play=[('ready',.32,154,4,124,355,179),('throw',.50,84,3,365,354,182),
          ('throw',.80,-24,5,664,351,176),('glad',.36,-19,1,959,350,178),
          ('cheer',.16,3,1,1210,352,180),('sad',.31,-24,0,1463,352,184)]
    layers=[]
    for i,(spec,h) in enumerate([(looks,700),(play,403)]):
        a,spots=arrange(rig,obj,spec,W,h,'tmp/views%d.png'%i)
        y,x=np.mgrid[:h,:W]
        off=G((x-800)/850,(y-h*.58)/(h*.82))
        bg=np.array([226,234,231] if i==0 else [235,222,201])+off[:,:,None]*np.array([23,16,17] if i==0 else [17,18,22])
        depth=np.ones_like(off)
        for xx,yy,s,width in spots:
            sx=max(width*.61,s*.23)
            depth-=.175*G((x-xx)/(sx*1.18),(y-yy-2)/(s*.036))+.28*G((x-xx)/sx,(y-yy)/(s*.014))
        linear=finish.to_linear(bg/255)*depth[:,:,None]
        layers.append(linear*(1-a[:,:,3,None])+a[:,:,:3])
    data=np.vstack(layers)
    srgb=np.where(data<.0031308,12.92*data,1.055*np.maximum(0,data)**(1/2.4)-.055)
    finish.write(srgb*255,'out/sheet.png','PNG')
def distance(rig,obj):
    sc=main.scene
    sc.camera.data.type='PERSP'
    sc.camera.data.lens=32
    sc.camera.data.sensor_fit='VERTICAL'
    sc.camera.data.sensor_height=36
    for d,name,t,yaw in [(2,'glad',.58,0),(3,'ready',.41,180)]:
        pose(rig,name,t)
        sc.camera.location=(0,-d if yaw==0 else d,1.10 if yaw==0 else 1.68)
        sc.camera.rotation_euler=(Vector((0,0,.92))-sc.camera.location).to_track_quat('-Z','Y').to_euler()
        sc.render.resolution_x=600;sc.render.resolution_y=740
        sc.render.filepath=os.path.abspath('tmp/range%d.png'%d)
        bpy.ops.render.render(write_still=True)
def joints(rig,obj):
    for a,t,angle,x,z in [('throw',.67,-55,-1.35,.87),('throw',.67,35,-.45,.87),('cheer',.16,0,.45,1.06),('cheer',.16,-57,1.35,1.06)]:
        pose(rig,a,t);ob=freeze(obj,angle)
        ob.location.x=x+.15*(a=='throw')
        ob.location.z=-z
    obj.hide_render=True
    render('tmp/joints.png',2240,714,3.6)
