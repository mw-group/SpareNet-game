import mathutils
def intersect(name,coords):
    tree=mathutils.bvhtree.BVHTree.FromPolygons(coords,F)
    pairs=[]
    for i,j in tree.overlap(tree):
        if i<j and not set(F[i])&set(F[j]):pairs.append((i,j))
    reg=Counter()
    for i,j in pairs:
        if tag[i].startswith(('lock','moon','ear')) or tag[j].startswith(('lock','moon','ear')):continue
        reg[(tag[i],int(UV[i][0][1]*100),tag[j],int(UV[j][0][1]*100))]+=1
    if name in ('rest','bend','squat','cross','tuck'):print('contacts',Counter((tag[i],tag[j]) for i,j in pairs).most_common(10))
    print(name,len(pairs),sum(reg.values()),reg.most_common(6))
    if name=='rest':
        print('hair',sum('lock' in tag[j] for i,j in pairs))
        for i,j in pairs:
            if tag[i].startswith(('lock','moon','ear')) or tag[j].startswith(('lock','moon','ear')):continue
            print(tag[i],np.round(UV[i][0],2),tag[j],np.round(UV[j][0],2))
for n in ['rest','idle','squat','tuck','reach','cross','fold','twist','bend','shift','kick']:
    pose(n)
    dg=bpy.context.evaluated_depsgraph_get()
    ev=obj.evaluated_get(dg)
    coords=[tuple(v.co*1000) for v in ev.data.vertices]
    intersect(n,coords)
    print(np.min(coords,axis=0),np.max(coords,axis=0))
