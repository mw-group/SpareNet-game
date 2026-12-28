# Compare the two files including every time/value pair.
j0,b0=readglb(source)
j1,b1=readglb(target)
def census(j,b):
    bones=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    meshes=[m['name'] for m in j['meshes']]
    times={}
    for a in j['animations']:
        alltimes=np.concatenate([array(j,b,sm['input']) for sm in a['samplers']])
        times[a['name']]=(float(alltimes.min()),float(alltimes.max()))
    return bones,meshes,times
names,mesh_names,clips=census(j1,b1)
assert census(j0,b0)==(names,mesh_names,clips)
assert j0['nodes']==j1['nodes'] and j0['skins']==j1['skins'] and j0['animations']==j1['animations']
for i in [6,*range(13,len(j0['accessors']))]:
    assert np.array_equal(array(j0,b0,i),array(j1,b1,i))
print(mesh_names,names,clips)
def matrices(a,frame):
    import mathutils
    local={}
    for ch in a['channels']:
        node=ch['target']['node'];path=ch['target']['path']
        sm=a['samplers'][ch['sampler']]
        times=array(j1,b1,sm['input']).flatten()*24
        values=array(j1,b1,sm['output'])
        k=np.clip(np.searchsorted(times,frame),1,len(times)-1)
        t=clip((frame-times[k-1])/(times[k]-times[k-1]))
        p,q=values[k-1:k+1]
        if path=='rotation':
            tr=lambda x: mathutils.Quaternion((x[3],*x[:3]))
            value=tr(p).slerp(tr(q),t)
        else:value=Vector(mix(p,q,t))
        local.setdefault(node,{})[path]=value
    skin=j1['skins'][0]
    bind=array(j1,b1,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    result={}
    def descend(node,world):
        obj=j1['nodes'][node];attr=local[node]
        world=world@Matrix.LocRotScale(attr['translation'],attr['rotation'],attr['scale'])
        result[node]=world
        for child in obj.get('children',[]):descend(child,world)
    descend(skin['joints'][0],Matrix.Identity(4))
    return np.array([result[q] for q in skin['joints']])@bind
def posecoords(action,frame):
    a=next(a for a in j1['animations'] if a['name']==action)
    m=matrices(a,frame)
    out=[]
    for i in [0,7]:
        verts=array(j1,b1,i)
        bones=array(j1,b1,i+3)
        weights=array(j1,b1,i+4)
        blend=np.einsum('ijkl,ij->ikl',m[bones],weights)
        vs=np.einsum('ikl,il->ik',blend[:,:3,:3],verts)+blend[:,:3,3]
        out.append(vs[:,[0,2,1]]*[1,-1,1])
    return out
# Map split GLB corners back to the closed surface to test animation
globalpts=[q for f,g in zip(F,G) if not g for q in f]+[q for f,g in zip(F,G) if g for q in f]
def pose(action,frame):
    body,eyes=posecoords(action,frame)
    points=np.zeros_like(xyz)
    points[globalpts]=np.concatenate((body[array(j1,b1,5).ravel()],eyes[array(j1,b1,12).ravel()]))
    return points
if 'motion' in opts or 'final' in opts:
    from collections import Counter
    contacts={}
    for name,(start,end) in clips.items():
        print(name)
        byarea=Counter()
        worst=0;few=[]
        for fr in range(1,round(end*24)+1):
            pos=pose(name,fr)
            tree=BVHTree.FromPolygons(pos,F,all_triangles=True)
            pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])]
            byarea.update((T[a][0],T[b][0]) for a,b in pairs)
            if len(pairs)>worst:
                worst=len(pairs);few=[fr,*[(F[a],F[b]) for a,b in pairs[:4]]]
        contacts[name]=worst
        print('contacts',byarea.most_common(10),'peak',worst,few)

if 'distance' in opts or 'final' in opts:exec(open('distance.py').read())
exec(open('sheet.py').read())
if 'final' in opts:exec(open('report.py').read())
