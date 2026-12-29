from mathutils.bvhtree import BVHTree
def inspect(bm,source,asset):
    bm.faces.ensure_lookup_table()
    bm.faces.index_update()
    bm.normal_update()
    def find():
        return BVHTree.FromBMesh(bm)
    todo=set(bm.faces)
    shells=[]
    while todo:
        arr=[todo.pop()]
        for f in arr:
            for e in f.edges:
                for g in e.link_faces:
                    if g in todo:
                        todo.remove(g);arr.append(g)
        shells.append(arr)
    for sh in shells:
        if sh[0].material_index==1 or len(sh)<=2:continue
        center=sum((f.calc_center_median() for f in sh),Vector())/len(sh)
        volume=sum((f.calc_center_median()-center).dot(f.normal)*f.calc_area() for f in sh)
        if volume<-.0000001:
            bmesh.ops.reverse_faces(bm,faces=sh)
            bm.normal_update()
    tree=find()
    samples=[Vector((cos(i*2.3999632)*sqrt(1-z*z),sin(i*2.3999632)*sqrt(1-z*z),z)) for i in range(74) for z in [2*(i+.5)/74-1]]
    def visible(pt,d):
        return tree.ray_cast(pt+d*.00005,d)[0] is None
    def direct(f,dirs):
        c=f.calc_center_median()
        for d in dirs:
            if visible(c,d):return True
        for v in f.verts:
            p=v.co*.9+c*.1
            for d in dirs:
                if visible(p,d):return True
        return False
    def test(f,flip):
        n=f.normal*(-1 if flip else 1)
        return direct(f,[n]+[d for d in samples if d.dot(n)>.015])
    invisible=[];suspects=[]
    with open('tmp/'+asset+'.mesh','w') as file:
        for m,sh in enumerate(sorted(shells,key=len,reverse=True)):
            cut=all(f.material_index==1 for f in sh)
            if cut:continue
            front=[];back=[]
            for f in sh:
                if test(f,False):front.append(f)
                elif test(f,True):back.append(f)
            def point(f):
                a=[source[v.index] for v in f.verts]
                return list(np.round(np.mean(a,axis=0),3).tolist())
            inside=[f for f in sh if f not in front and f not in back]
            print(m,point(sh[0]),'total',len(sh),'see',len(front),'reverse',len(back),'inside',len(inside),file=file)
            for f in back:print('R',point(f),file=file)
            for f in inside:print('H',point(f),file=file)
            invisible+=inside;suspects+=back
        pairs=[]
        shellid={f:i for i,sh in enumerate(shells) for f in sh}
        for i,j in tree.overlap(tree):
            if i>=j:continue
            f=bm.faces[i];g=bm.faces[j]
            if f.material_index==1 or g.material_index==1:continue
            if not set(f.verts).intersection(g.verts):pairs.append((f,g))
        selfx=[(f,g) for f,g in pairs if shellid[f]==shellid[g]]
        if selfx:print('internal',[[source[v.index] for v in q.verts] for q in selfx[0]])
        if selfx:print(asset,'internal intersections',len(selfx),[(point(f),point(g)) for f,g in selfx[:3]])
        touched={shellid[f] for pair in pairs for f in pair}
        if len(shells)>1:
            loose=[point(g[0]) for i,g in enumerate(shells) if i not in touched and g[0].material_index!=1]
            if loose:print(asset,'isolated parts',loose)
        print('intersections',len(pairs),file=file)
        for f,g in pairs[:300]:print(point(f),point(g),file=file)
        close=[]
        for f in bm.faces:
            if f.material_index==1:continue
            c=f.calc_center_median()
            for p in [c]+[c*.35+v.co*.65 for v in f.verts]:
                a,n,idx,t=tree.ray_cast(p+.00001*f.normal,f.normal,.00499)
                if n is not None and n.dot(f.normal)>.88 and bm.faces[idx].material_index!=1:
                    close.append((point(f),point(bm.faces[idx]),round(t,5)))
                    break
        print('close',len(close),file=file)
        for pair in close:print(pair,file=file)
    # second pass for grazing sight lines before removing buried faces
    kill=[]
    for f in invisible:
        c=f.calc_center_median()
        if not any(visible(v.co*.985+c*.015,d) for v in f.verts for d in samples if f.normal.dot(d)>.001):
            kill.append(f)
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    print(asset,'removed',len(kill),'close',len(close),'back' ,len(suspects),'hidden',len(invisible),'intersecting pairs',len(pairs))
