from mathutils.bvhtree import BVHTree
def orient():
    edges=defaultdict(list)
    for i,abc in enumerate(F):
        for a,b in zip(abc,abc[1:]+abc[:1]):
            edges[min(a,b),max(a,b)].append((i,a>b))
    adj=defaultdict(list)
    for e,r in edges.items():
        if len(r)==2:
            (i,a),(j,b)=r
            adj[i].append((j,a==b));adj[j].append((i,a==b))
    print('edge uses',Counter(map(len,edges.values())))
    rev={}
    shells=[]
    for i in range(len(F)):
        if i in rev:continue
        todo=[i];rev[i]=False;shell=[]
        while todo:
            j=todo.pop();shell.append(j)
            for k,flip in adj[j]:
                c=flip^rev[j]
                if k not in rev:rev[k]=c;todo.append(k)
                assert rev[k]==c
        shells.append(shell)
        vol=0
        for j in shell:
            a,b,c=[Vector(V[k]) for k in F[j]]
            vol+=a.dot(b.cross(c))*(-1 if rev[j] else 1)
        for j in shell:
            if (vol<0)^rev[j]: F[j].reverse();UV[j].reverse()
    print('shells',[(C[s[0]],len(s)) for s in shells])
    return shells
def check():
    tree=BVHTree.FromPolygons(V,F,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
    print('crossings',len(hits),Counter((C[i],C[j]) for i,j in hits))
    for i,j in hits[:12]:print(i,C[i],j,C[j],tuple(np.round(np.mean([V[k] for k in F[i]],axis=0),1).tolist()))
    minimum=min((Vector(V[a])-Vector(V[b])).length for r in F for a,b in zip(r,r[1:]+r[:1]))
    print('Minimum edge in mm',minimum)
    assert minimum>=8 and not hits
def install():
    global body
    bpy.data.objects.remove(body,do_unlink=True)
    me=bpy.data.meshes.new('body')
    me.from_pydata([tuple(Vector(v)*.001) for v in V],[],F)
    me.update()
    body=bpy.data.objects.new('body',me)
    sc.collection.objects.link(body)
    body.parent=rig
    for p in me.polygons:p.use_smooth=True
    groups={b.name:body.vertex_groups.new(name=b.name) for b in rig.data.bones}
    for i,w in enumerate(W):
        assert len(w)<=4 and abs(sum(w.values())-1)<.0001
        for k,val in w.items():groups[k].add([i],float(val),'REPLACE')
    body.modifiers.new('flowers2','ARMATURE').object=rig
    bpy.context.view_layer.update()
def review(clay=False):
    for a,x in zip([0,90,180,-88,36],[-2.10,-1.03,0,1,2.02]):copy_mesh(a,x)
    body.hide_render=True
    camera(5.44,2072,650)
    if clay:
        sc.display.shading.light='STUDIO'
        sc.display.shading.color_type='SINGLE'
        sc.display.shading.show_cavity=True
    shot('tmp/'+('clay' if clay else 'look')+'.png')
def tack(tag,ma,mb,where):
    # Find a pair of facing loops, open both patches and stitch a continuous gusset.
    q=Vector(where)
    def closest(m):
        p=[]
        for k,c in enumerate(C):
            if c not in m:continue
            a,b,d=[Vector(V[i]) for i in F[k]]
            cent=(a+b+d)/3
            norm=(b-a).cross(d-a).normalized()
            p.append(((cent-q).length,k,norm,cent))
        return sorted(p)[:20]
    options=[]
    for da,i,na,ca in closest(ma):
        for db,j,nb,cb in closest(mb):
            delta=cb-ca
            if na.dot(delta)<.4 or nb.dot(delta)>-.4:continue
            a=F[i];b=F[j][::-1]
            for k in range(3):
                b=b[1:]+b[:1]
                dist=sum((Vector(V[x])-Vector(V[y])).length for x,y in zip(a,b))
                options.append((da+db+dist*.56+22*(1+na.dot(nb)),i,j,a,b))
    if not options:print('no tack',tag);return
    _,i,j,a,b=min(options)
    for h in sorted([i,j],reverse=True):
        del F[h],UV[h],C[h]
    chart(tag,48,19)
    bridge(circ(a),circ(b),0,1)

def joins():
    tack('tackBlossom',['wrap'],['underbloom'],(134,-134,1392))
    tack('tackCloth',['wrap'],['knot'],(0,212,1292))
    for s,b in [(1,'R'),(-1,'L')]:
        tack('tackTie'+b,['knotend0'],['tie'+b+'end0'],(14*s,229,1269))
        tack('tackRibbon'+b,['bow'],['ribbon'+b+'end0'],(25*s,133,612))
    tack('tackBow',['bodice'],['bow'],(0,121,641))
    for s,b in [(1,'R'),(-1,'L')]:tack('tackPanel'+b,['bodice'],['apron'+b+'end0'],(76*s,-109,659))
def proximity():
    from mathutils.geometry import closest_point_on_tri,intersect_line_line
    loc=list(map(Vector,V))
    norms=[];hits=[]
    for f in F:
        a,b,c=map(loc.__getitem__,f)
        norms.append((b-a).cross(c-a).normalized())
    boxes=np.asarray(V)[F]
    lower,upper=boxes.min(1),boxes.max(1)
    def candidates():
        for k in range(len(boxes)-1):
            d=np.maximum(0,np.maximum(lower[k+1:]-upper[k],lower[k]-upper[k+1:]))
            for m in np.nonzero(np.sum(d*d,axis=1)<16.0)[0]:
                yield k,k+1+int(m)
    for i,j in candidates():
        if len(set(F[i]+F[j]))<6:continue
        a,b=[list(map(loc.__getitem__,F[z])) for z in (i,j)]
        d=min((x-closest_point_on_tri(x,*y)).length for x,y in [(k,b) for k in a]+[(k,a) for k in b])
        for x0,x1 in zip(a,a[1:]+a[:1]):
            for y0,y1 in zip(b,b[1:]+b[:1]):
                t=intersect_line_line(x0,x1,y0,y1)
                if t and (x0-t[0]).dot(x1-t[0])<=0 and (y0-t[1]).dot(y1-t[1])<=0:d=min(d,(t[0]-t[1]).length)
        if d<4:hits.append((round(d,3),round(norms[i].dot(norms[j]),3),C[i],C[j],i,j,F[i],F[j]))
    print('close pairs',len(hits),Counter((i[2],i[3]) for i in hits))
    assert not hits, sorted(hits)[:10]
def separate_ends():
    # Cutting the attachment holes breaks four end charts into two islands.
    for name in ['apronRend0','apronLend0','tieRend0','tieLend0']:
        ids=[i for i,c in enumerate(C) if c==name]
        a={ids[0]}
        for _ in range(len(ids)):
            for j in ids:
                if any(len(set(F[j])&set(F[i]))==2 for i in a):a.add(j)
        for n,idx in enumerate([list(a),list(set(ids)-a)]):
            if not idx:continue
            tag=name+('split' if n else '')
            charts[tag]=(36,18) if name.startswith('apron') else (16,16)
            points=np.asarray([UV[i] for i in idx])
            lo=points.min((0,1))
            scale=points.max((0,1))-lo
            for i,uv in zip(idx,points):
                C[i]=tag;UV[i]=list((uv-lo)/scale)
def compact():
    alive=sorted(set(i for f in F for i in f))
    mapping={i:k for k,i in enumerate(alive)}
    V[:]=[V[k] for k in alive];W[:]=[W[k] for k in alive]
    F[:]=[[mapping[k] for k in f] for f in F]
