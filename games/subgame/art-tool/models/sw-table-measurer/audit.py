"""Measurements are made on the reloaded, linearly skinned GLB."""
from rig import *
from checks import scan, tree
from mathutils import Vector

def shells(m):
    neighbours=[set() for i in m.p]
    for i,j,k in m.f:
        neighbours[i].update([j,k]);neighbours[j].update([i,k]);neighbours[k].update([i,j])
    unvisited=set(range(len(m.p)));sizes=[]
    while unvisited:
        todo=[unvisited.pop()];size=0
        while todo:
            near=neighbours[todo.pop()]&unvisited
            todo.extend(near);unvisited-=near
            size+=1
        sizes.append(size)
    return sizes

def edges(f):return np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0)
def distance(p,f,q,g):
    # Vertex/triangle and edge/edge minima including the knuckles on the cord.
    tp,tq=tree(p,f),tree(q,g)
    d=min(min(tq.find_nearest(x)[3] for x in p[np.unique(f)]),
          min(tp.find_nearest(x)[3] for x in q[np.unique(g)]))
    e=p[edges(f)];h=q[edges(g)]
    i,j=np.nonzero(((e.min(1)[:,None]-d<h.max(1))&(e.max(1)[:,None]+d>h.min(1))).all(2))
    a,b=e[i].transpose(1,0,2);c,y=h[j].transpose(1,0,2)
    u=b-a;v=y-c;n=np.cross(u,v)
    dot=lambda a,b:(a*b).sum(1)
    den=dot(n,n).clip(1e-10)
    t=dot(n,np.cross(c-a,v))/den;s=dot(n,np.cross(c-a,u))/den
    inside=(s>=0)&(s<=1)&(t>=0)&(t<=1)
    return min(d,norm((a+t[:,None]*u-c-s[:,None]*v)[inside],axis=1).min(initial=1e3))

def validate(g,b):
    assert [a['name'] for a in g['animations']]==['table']
    for k in G.keys()-{'animations','accessors','bufferViews','buffers'}:assert g[k]==G[k]
    assert g['accessors'][:19]==G['accessors'][:19] and g['bufferViews'][:20]==G['bufferViews'][:20]
    assert b[:g['bufferViews'][20]['byteOffset']]==B[:G['bufferViews'][20]['byteOffset']]
    tracks1=tracks(g,b)
    assert all(len(a)==181 and np.isfinite(a).all() for a in tracks1.values())
    assert all(np.array_equal(a[0],a[-1]) and np.array_equal(a[1]-a[0],a[-1]-a[-2]) for a in tracks1.values())
    for j in joints:
        q=tracks1[j,'rotation']
        assert abs(norm(q,axis=1)-1).max()<1e-6 and (q[1:]*q[:-1]).sum(1).min()>0
    world1=world(tracks1)
    pal=world1@ib
    assert abs(world1[:,0,:3,3]).max()==0 and abs(pal[:,0]-np.eye(4)).max()<1e-6
    pts,rope,end=[np.stack([deform(m,x) for x in pal]) for m in models]
    full=np.concatenate((pts,rope,end),axis=1)
    low=full[:,:,2].min()
    gap=norm(full[0]-full[-1],axis=1).max()
    seam=norm((full[1]-full[0])-(full[-1]-full[-2]),axis=1).max()*30
    assert low>-15 and gap<.001 and seam<.001
    # Check the table and bowl as solid boxes. A separating box axis for
    # each triangle proves even the thickness of the top is cleared.
    bounds=[((0,620,342),(450,250,18)),((0,550,400),(88,88,40))]
    bounds.extend(((x,y,162),(23.5,23.5,162)) for x in (-400,400) for y in (436,804))
    for m,seq in zip(models,[pts,rope,end]):
        for time in seq:
            lo=time[m.f].min(1);hi=time[m.f].max(1)
            for origin,half in bounds:
                assert ((hi<np.subtract(origin,half))|(lo>np.add(origin,half))).any(1).all()
    # Signed flexion measured from full extension, check the hinge side throughout.
    def unit(a):return a/norm(a,axis=-1,keepdims=True)
    def center(n):return world1[:,names.index(n),:3,3]@per*1000
    def axis(n,d):return per@pal[:,names.index(n),:3,:3]@per@d
    slip={}; angles=[]; joints_ok=[]
    for k,s in [('L',1),('R',-1)]:
        ii=np.isin(body.tag,['foot'+k,'toe'+k,'shin'+k])
        slip[k]=norm(pts[:,ii]-pts[0,ii],axis=2).max()
        for a,l,q,side in [('arm','fore','hand',unit(v(.64,0,s*.766))),('leg','shin','foot',-X)]:
            u=unit(center(l+k)-center(a+k));w=unit(center(q+k)-center(l+k))
            angle=np.degrees(np.arccos((u*w).sum(1)))
            sign=(unit(np.cross(u,w))*unit(axis(a+k,side))).sum(1)
            assert sign.min()>.15 and angle.min()>0 and angle.max()<153
            joints_ok.append(sign.min())
            angles.append(f'{k} '+('elbow' if a=='arm' else 'knee')+f' {angle.min():.1f}–{angle.max():.1f}°')
    assert max(slip.values())<.01
    tip=rope[:,304:460].reshape(181,26,6,3)
    lengths=norm(np.diff(tip.mean(2),axis=1),axis=2)
    ratio=lengths/norm(np.diff(coil.p[304:460].reshape(26,6,3).mean(1),axis=0),axis=1)
    gapp=norm(tip[:,-1,:,None,:]-end[:,None,:6,:],axis=-1).min(2).max()
    assert ratio.max()<1.15 and ratio.min()>.85 and gapp<.001
    seat=norm(tip-tip[0],axis=-1).max()
    centerhand=max(norm(center(n)-center(n)[0],axis=1).max() for n in ('handR','handL','fingersR','fingersL'))
    handgap={}
    span=coil.f[(coil.f.min(1)>=304)&(coil.f.max(1)<460)]
    for k in 'LR':
        f=body.f[np.isin(body.tri,['hand'+k,'fingers'+k])]
        handgap[k]=max(distance(p,f,r,span) for p,r in zip(pts,rope))
    assert max(handgap.values())<1.
    # Closest point to the nose bridge in the sculpt's own head frame
    face=(body.p-P['head'])@R['head']
    nose=pts[:,np.argmin(norm(face-v(0,122,56),axis=1))]
    delta=nose[:,2].max()-nose[:,2].min()
    dip=nose[:,2].argmin()
    acc=norm(np.diff(full,n=2,axis=0),axis=2).max()
    rise=np.ptp(center('chest')[:,2])
    overlap=0
    for i,m in enumerate(pal):
        result=scan(m)
        if result:print('intersection',i,result)
        overlap+=sum(result.values())
    sizes=[shells(m) for m in models]
    report=f"""# The Measurer · table

One 6.00 s loop at 30 fps. Frames 0–180 inclusive, LINEAR keys on all 32 bones. The seated pose is held through a single breath. The nose descends {delta:.1f} mm to its low point at frame {dip}, then lifts. Chest travel in height is {rise:.1f} mm.

## Export

- {sum(len(m.f) for m in models):,} triangles. One embedded 1024 × 1024 JPEG, one unlit material.
- {sum(map(len,sizes))} connected shells after welding UV cuts within each mesh. Body {len(sizes[0])} including the four paper packets, coil {len(sizes[1])}, line {len(sizes[2])}. The main figure is one continuous surface.
- Original nodes, skin, bind matrices, geometry, weights, UVs and texture verified unchanged against sw-measurer.glb. Only the animation data was replaced. The hip control uses uniform compression for the gathered hem, compensated on the child chains.
- Box guides appear only in the pictures. The 900 × 500 mm tabletop is 360 mm high, centred 620 mm forward. The bowl proxy is centred 550 mm forward.

## GLB readback · all 181 frames

- Zero root travel. No game step. Maximum displacement of skinned shin, foot and toe vertices from frame 0 was {slip['L']:.6f} mm left and {slip['R']:.6f} mm right. Lowest vertex {low:.3f} mm relative to the floor.
- Loop seam across all skinned vertices, position error {gap:.6f} mm and velocity difference {seam:.6f} mm/s. Peak second difference {acc:.3f} mm/frame².
- Flexion from straight, {', '.join(angles)}. The hinge direction stays positive throughout, minimum signed alignment {min(joints_ok):.3f}.
- {overlap} non-adjacent triangle intersections, including limbs against trunk. Excludes shared vertices and the line join. All triangles clear the table and bowl.
- Maximum hand and finger control drift {centerhand:.5f} mm. Maximum hand-to-tape gap {handgap['L']:.2f} mm left and {handgap['R']:.2f} mm right. Lap tape drift {seat:.5f} mm. Section lengths {ratio.min()*100:.1f}–{ratio.max()*100:.1f}% of the accepted opening pose. End-ring mismatch {gapp:.6f} mm.
- No attack, warning or hit window. Strike speed does not apply. The black strip shows the profile of the idle loop.

## Review

I would have liked a tighter roll. The large coil rides with the coat and the last 30 cm of line stays on the floor because of the accepted weights. The working length makes one loose roll under her hands.
"""
    print(report)
    assert not overlap
    with open('out/notes.md','w') as file:file.write(report)
    return pal

def playback(pal):
    import os,bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-table-measurer.glb'))
    rig=bpy.data.objects['sw-human']
    print('Blender playback',len(rig.data.bones),[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert {j.name for j in rig.data.bones}==set(names)
    assert len(bpy.data.actions)==1
    a=bpy.data.actions[0]
    assert np.allclose(a.frame_range[:],(0,180))
    if rig.animation_data.action is None:rig.animation_data.action=a
    maxerr=0.
    for i in (0,17,45,69,96,111,127,160,180):
        scene.frame_set(i)
        dg=bpy.context.evaluated_depsgraph_get()
        for m in models:
            ob=bpy.data.objects[m.name].evaluated_get(dg)
            mesh=ob.to_mesh()
            p=np.empty(len(mesh.vertices)*3,dtype='f')
            mesh.vertices.foreach_get('co',p)
            p=p.reshape(-1,3)
            a=np.array(ob.matrix_world)
            p=(p@a[:3,:3].T+a[:3,3])*[1000,-1000,1000]
            expected=deform(m,pal[i])
            err=np.max(abs(np.array([p.min(0),p.max(0)])-np.array([expected.min(0),expected.max(0)])))
            maxerr=max(maxerr,err)
            ob.to_mesh_clear()
    print('Max extent difference in Blender',maxerr,'mm')
    assert maxerr<.1
    with open('out/notes.md') as f:notes=f.read()
    playback=f'- Blender reimport, one action named `table` from 0 to 180. At nine playback samples, mesh bounds matched the GLB calculations within {maxerr:.5f} mm.'
    with open('out/notes.md','w') as f:f.write(notes.replace('\n## Review',playback+'\n\n## Review'))
