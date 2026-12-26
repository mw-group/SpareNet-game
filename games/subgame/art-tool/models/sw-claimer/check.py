from glb import *
from mathutils.bvhtree import BVHTree
def audit(parts):
 for m in parts:
    coords=m.P
    fractions=m.U*1024
    v=fractions[:,1]-fractions[:,0];w=fractions[:,2]-fractions[:,0]
    area=abs(v[:,0]*w[:,1]-v[:,1]*w[:,0])*.5
    print(m.name,'texels',area.sum(),'smallest',area.min())
    ps=np.column_stack([fractions.reshape(-1,2),np.zeros(3*len(fractions))])
    tree=BVHTree.FromPolygons(ps.tolist(),np.arange(len(ps)).reshape(-1,3).tolist(),all_triangles=True)
    overlaps=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(m.F[i])&set(m.F[j])]
    print('overlap uv',len(overlaps),overlaps[:6])
    tree=BVHTree.FromPolygons(coords.tolist(),m.F.tolist(),all_triangles=True)
    neighbor=[set() for i in coords]
    for tri in m.F:
        for a in tri:neighbor[a].update(tri)
    near=[];remaining=set(range(len(coords)));shells=[]
    while remaining:
        shell=[remaining.pop()]
        for i in shell:
            add=neighbor[i]&remaining
            shell.extend(add);remaining-=add
        shells.append(len(shell))
    for i,p in enumerate(coords):
        for co,n,j,d in tree.find_nearest_range(p,.006):
            if not set(m.F[j])&neighbor[i] and n.dot(Vector(m.N[i]))>.64:
                near.append((i,m.F[j].tolist(),round(d*1e3,2)))
    print('shells',shells,'close',len(near),near[:70])
    if m.name=='body':tb=tree
    if m.name=='frame':print('frame vs body',set(j for i,_ in tree.overlap(tb) for j in m.F[i].tolist()),set(j for _,i in tree.overlap(tb) for j in parts[0].F[i].tolist()))
def reimport():
 import bpy
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene
 scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-claimer.glb'))
 rig=bpy.data.objects['sw-human']
 print('rig',len(rig.data.bones),[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
 print('tracks',[(a.name,a.mute,a.strips[0].action.name) for a in rig.animation_data.nla_tracks])
 print('objects',list(bpy.data.objects.keys()),rig.animation_data.action)
 return rig
from mathutils import Vector
def motion(parts,skin):
 m,carrier,block,load=parts
 for name,dur in lengths.items():
    history={}
    def group(i):
        if i<224:return 'tails'
        if i<324:return 'chest'
        if i<464:return 'collar'
        if i<931:return 'head'
        if i<1099:return 'armR'
        if i<1181:return 'handR'
        if i<1349:return 'armL'
        if i<1431:return 'handL'
        return 'feet'
    def trace(key,t):
        if key not in history:history[key]=set()
        history[key].add(t)
    for t in range(dur+1):
        f=pose(name,t)
        d=palette(f)
        x=skin(m,d)
        prop=load if name in ('holds','talk2') or name=='lifts' and t>=36 else block
        p=skin(prop,d)
        tb=BVHTree.FromPolygons(x.tolist(),m.F.tolist(),all_triangles=True)
        tp=BVHTree.FromPolygons(p.tolist(),prop.F.tolist(),all_triangles=True)
        for i,j in tb.overlap(tp):trace('cube-'+group(m.F[i].min()),t)
        for i,j in tb.overlap(tb):
            if i>=j:continue
            a,b=sorted([group(m.F[i].min()),group(m.F[j].min())])
            if 'hand' not in a and 'hand' not in b:continue
            if set(m.F[i])&set(m.F[j]):continue
            trace(a+'-'+b,t)
    print('motion',name,[(k,min(v),max(v),len(v)) for k,v in history.items()])
def test(rig,parts,skin):
    import bpy
    scene=bpy.context.scene
    for name,dur in lengths.items():
        rig.animation_data.action=bpy.data.actions[name]
        for time in set([0,36,dur//2,dur]):
            scene.frame_set(time)
            f=palette(pose(name,time))
            deps=bpy.context.evaluated_depsgraph_get()
            maxerr=0
            for m in parts:
                p=skin(m,f)
                ob=bpy.data.objects[m.name].evaluated_get(deps)
                vert=np.array([v.co[:] for v in ob.data.vertices])*[-1,-1,1]
                err=max(min(np.linalg.norm(v-p,axis=1)) for v in vert[::3])
                maxerr=max(err,maxerr)
            print('reimport error',name,time,round(maxerr*1000,4),'mm')
def margins(parts):
    # Join adjacent UV edges. Distances of every boundary vertex to every
    # other chart boundary include the small charts packed inside the rails.
    uv=np.concatenate([m.U for m in parts[:3]])*1024
    links={}; edges={}
    for tri in uv:
        for i in range(3):
            a=tuple(tri[i]);b=tuple(tri[i-1])
            links.setdefault(a,set()).add(b)
            links.setdefault(b,set()).add(a)
            e=tuple(sorted([a,b]))
            edges[e]=edges.get(e,0)+1
    island={}
    for a in links:
        if a in island:continue
        stack=[a]
        for p in stack:
            if p in island:continue
            island[p]=a
            stack.extend(links[p])
    edge=[e for e,n in edges.items() if n==1]
    ids=np.array([island[e[0]] for e in edge])
    a,b=np.array(edge).transpose(1,0,2)
    d=b-a
    for pts in [a,b]:
        dist=pts[:,None,:]-a[None,:,:]
        t=np.clip((dist*d).sum(2)/(d*d).sum(1),0,1)
        sep=np.linalg.norm(dist-d*t[:,:,None],axis=2)
        sep[(ids[:,None,:]==ids[None,:,:]).all(2)]=1e4
        i,j=np.unravel_index(sep.argmin(),sep.shape)
        print('UV margin',sep[i,j],pts[i],a[j],b[j])
def gap(m,skin):
    for name,ts in [('stay',[0,135,148]),('talk',[84,86,89,92,95])]:
        for t in ts:
            x=skin(m,palette(pose(name,t)))
            tri=m.F.max(1)
            if name=='stay':
                faces=m.F[tri<224]
            else:faces=m.F[(tri>931)&(tri<1099)]
            tree=BVHTree.FromPolygons(x.tolist(),faces.tolist(),all_triangles=True)
            print('gap mm',name,t,[round(min(tree.find_nearest(y)[3] for y in x[i:i+82])*1000,2) for i in (1099,1349)])
