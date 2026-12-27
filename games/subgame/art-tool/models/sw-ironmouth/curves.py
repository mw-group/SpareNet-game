"""Five contours form the returned edge of the iron. Units are metres, UV recipes use
texels of the original JPEG with the origin at its top left."""
import bpy
from mathutils import Vector
from math import atan2, cos, sin, pi, hypot, sqrt, floor

def unit(x): return Vector(x).normalized()
def sculpt(oval,far,path,reference=None):
    W,H,A,B=(5,2.05,4.5,1.75) if oval else (2.4,2.1,1.85,1.85)
    verts=[]; faces=[]; maps=[]; norms=[]
    def vertex(x,y,z):
        co=(x,y,z+H)
        verts.append(tuple(0. if abs(k)<1e-9 else k for k in co))
        return len(verts)-1
    def face(ids,uv,ns):
        a,b,c=[Vector(verts[i]) for i in ids]
        if (b-a).cross(c-a).dot(sum(ns,Vector()))<0:
            ids=ids[::-1]; uv=uv[::-1]; ns=ns[::-1]
        faces.append(tuple(ids));maps.extend(uv);norms.extend(ns)
    patches={}
    def flat(ids,proj,n):
        if not far and proj.__name__ in ('quiet','bridge','flank'):
            label=proj.__name__
            key=(label,side,sx if label!='bridge' else 0,sz if label!='flank' else 0)
            patches.setdefault(key,[]).append(len(faces))
        face(ids,[proj(i) for i in ids],[Vector(n)]*3)
    def ellipse(t,off=0):
        a,b=cos(t),sin(t)
        L=hypot(a/A,b/B)
        return A*a+off*a/(A*L),B*b+off*b/(B*L)
    def inward(t):
        return unit((-cos(t)/A,0,-sin(t)/B))
    def at(v): return verts[v][0],verts[v][2]-H
    def dist(i,j):return (Vector(verts[i])-Vector(verts[j])).length
    def point(t,o,y): 
        x,z=ellipse(t,o)
        return vertex(x,y,z)
    def theta(f):
        a=f*pi*.5
        return a-.082*sin(2*a) if oval else a
    # The centre of each opening runs through the four given extremities.
    steps=10 if oval else 7
    silhouette=steps+1
    if not far:
        middle=[point(theta(i/silhouette),0,0) for i in range(silhouette*4)]
    boundaries={}
    for side in (-1,1):
        plateN=Vector((0,side,0))
        def outer(x,z):return vertex(x,.3*side,z)
        corners={(sx,sz):outer(W*sx,H*sz) for sx in (-1,1) for sz in (-1,1)}
        xr=2.94
        cuts={(x,z):outer(x*xr,z*H) for x,z in corners} if oval and not far else {}
        if far:
            # The two half-step staggered rings form an 18+18 (or 13+13) edged
            # projected aperture. Place tangent chords at the given clear size.
            count=18 if oval else 13
            step=2*pi/count
            phase=0 if side<0 else step/2
            ax=A/cos(step/2); bz=B*(1 if oval else cos(step/4))/cos(step/2)
            ts=[phase+i*step for i in range(count)]
            ring=[vertex(ax*cos(t),side*.388,bz*sin(t)) for t in ts]
            boundaries[side,'ring']=ring
            def quarter(sx,sz):
                q=0 if sx>0 else pi
                d=sx*sz
                def sector(t): return floor((t-phase)/step+.5+1e-7)
                i=sector(q); j=sector(q+d*pi/2)
                return [ring[k%count] for k in range(i,j+d,d)]
        else:
            # Crown, throat and seat. All normals on a given contour flow across
            # UV boundaries. Only the four edges that fit the wall are sharp.
            crest=[point(theta(i/steps),.086,side*.4) for i in range(steps*4)]
            roots={}
            for i in range(4):
                roots[i]=point(i*pi/2,.25,side*.3)
            rails={}
            def quarter(sx,sz):return rails[sx,sz]
            for q in range(4):
                sx,sz=[(1,1),(-1,1),(-1,-1),(1,-1)][q]
                m=steps-int(oval)-1
                tt=[theta(q+i/steps) for i in range(steps+1)]
                rt=[theta(q+i/m) for i in range(m+1)]
                r0=[roots[q]]+[point(t,.25,side*.3) for t in rt[1:-1]]+[roots[(q+1)%4]]
                ids=[i%(steps*4) for i in range(q*steps,(q+1)*steps+1)]
                r1=[crest[i] for i in ids];r2=[middle[(q*silhouette+i)%(4*silhouette)] for i in range(silhouette+1)]
                mt=[theta(q+i/silhouette) for i in range(silhouette+1)]
                if q%2: rt.reverse();tt.reverse();r0.reverse();r1.reverse();r2.reverse();mt.reverse()
                rails[sx,sz]=r0
                # Fractional arclength on the neutral line of each rolled strip.
                def length(tlist,off):
                    result=[0.]
                    for a,b in zip(tlist,tlist[1:]):
                        pts=[ellipse(a+(b-a)*k/6,off) for k in range(7)]
                        result.append(result[-1]+sum(hypot(x-u,z-v) for (x,z),(u,v) in zip(pts,pts[1:])))
                    return result
                def braid(a,b,la,lb,ua,ub,na,nb):
                    i=j=0
                    while i<len(a)-1 or j<len(b)-1:
                        if j==len(b)-1 or (i<len(a)-1 and la[i+1]-lb[j]<lb[j+1]-la[i]+.00001):
                            face([a[i],a[i+1],b[j]],[ua[i],ua[i+1],ub[j]],[na[i],na[i+1],nb[j]])
                            i+=1
                        else:
                            face([a[i],b[j+1],b[j]],[ua[i],ub[j+1],ub[j]],[na[i],nb[j+1],nb[j]])
                            j+=1
                l0,l1=length(rt,.168),length(tt,.168)
                n0=[unit(plateN*.96-inward(t)*.24) for t in rt]
                n1=[unit(plateN*.86+inward(t)*.45) for t in tt]
                n2=[inward(t) for t in mt]
                # A hard, broken edge on the crown. A more extended burnish
                # on the lower return, broken by small patches of oxide.
                rev=side*sx>0
                vb=(699.6 if sz>0 else 650.5)
                va=vb+(18.7 if oval else 22.5)
                span=min(l0[-1]*(va-vb)/.204,465)
                x0=23 if rev else 492-span
                def strip(l,v):return [(x0+span*(1-x/l[-1] if rev else x/l[-1]),v) for x in l]
                braid(r0,r1,l0,l1,strip(l0,va),strip(l1,vb),n0,n1)
                # Unwrap continuous brush bands over the return. The loop
                # silhouetted against the paper gets four more edges than the
                # crest. Account for that extra vertex when joining each arc.
                l,m=length(tt,.043),length(mt,.043)
                def inside(lo,hi,ml,mh,u0,u1,v0,v1):
                    a0=min(l[lo],m[ml]); a1=max(l[hi],m[mh])
                    def coords(lengths,a,b,v):
                        return [(u0+(u1-u0)*(s-a0)/(a1-a0),v)
                                for s in lengths[a:b+1]]
                    braid(r1[lo:hi+1],r2[ml:mh+1],l[lo:hi+1],m[ml:mh+1],
                          coords(l,lo,hi,v0),coords(m,ml,mh,v1),n1[lo:hi+1],n2[ml:mh+1])
                if sz>0:
                    j=6 if oval else 4
                    k=j+1
                    inside(0,j,0,k,501,275,950+side*(35 if oval else 49),950)
                    inside(j,steps,k,silhouette,275,501 if oval else 425,950+side*(32 if oval else 44),950)
                else:
                    # Carry untreated dark iron a half metre below the
                    # equator before the first burnished brush tips.
                    knee=2 if oval else 1
                    inside(0,knee,0,knee,501,454,950+side*39,950)
                    u0,u1=(42,437) if sx>0 else (470,70)
                    if not oval:u0,u1=((52,249) if sx>0 else (462,243))
                    inside(knee,steps,knee,silhouette,u0+side*5,u1+side*4,843,869)
        # The corners are cut from the quiet field of the first two iron panels.
        # Fit complete, differently spaced fastener heads into three of them.
        for sx,sz in corners:
            arc=quarter(sx,sz)
            corner=corners[sx,sz]
            pair=sx*side>0 and sz>0
            single=(sx*side<0)
            stud=not far and (single or pair)
            def local(i):
                x,z=at(i)
                return W-sx*x,H-sz*z
            def quiet(i):
                a,b=local(i)
                if sx*sz*side>0:
                    return 308+66*a,32+66*b
                return 212-66*a,202-66*b
            if stud:
                mt=.96 if pair else (.76 if sz>0 else .81)
                edge=outer(sx*W,sz*(H-mt))
                start=min(range(len(arc)),key=lambda j:abs(local(arc[j])[1]-mt))
                def studded(i):
                    a,b=local(i)
                    u=12.5+86*a
                    v=(45 if pair else (83 if sz>0 else 128))+84*b
                    return (u if sx<0 else 256-u,v)
                flat([corner,edge,arc[start]],studded,plateN)
                for i in range(start):flat([edge,arc[i],arc[i+1]],quiet,plateN)
            else:
                start=0
                edge=corner
                studded=quiet
            boundaries[side,'edge',sx,sz]=edge
            boundaries[side,'mouth',sx,sz]=arc[0]
            end=len(arc)-1
            if oval:
                stop=min(range(len(arc)),key=lambda j:abs(local(arc[j])[0]-2.1))
            else:
                stop=end
            def distant(ids):
                # Lower LOD has no second band. Use the painted hem of the
                # same panel to retain a flash of bright iron at the aperture.
                a,b,c=ids
                length=dist(b,c)
                run=(dist(a,b)**2-dist(a,c)**2+length**2)/(2*length)
                rise=sqrt(dist(a,b)**2-run**2)
                mn=min(0,run)
                width=max(run,length)-mn
                v=223 if sz<0 else 218
                if rise<1.02:
                    sc=min(85,374/width,66/rise)
                    x=253-sc*(width/2+mn)
                    y=266.8 if sz<0 else 268
                    uv=[(x+run*sc,y+rise*sc),(x,y),(x+length*sc,y)]
                else:
                    sc=min(87,185/width,175/rise)
                    x=390-sc*(width/2+mn)
                    uv=[(x+run*sc,v-rise*sc),(x,v),(x+length*sc,v)]
                face(ids,uv,[plateN]*3)
            for j in range(start,stop):
                if far:distant([corner,arc[j],arc[j+1]])
                else:flat([corner,arc[j],arc[j+1]],studded,plateN)
            if oval:
                if not far:
                    cut=cuts[sx,sz]
                    flat([corner,cut,arc[stop]],studded,plateN)
                else:cut=corner
                def bridge(i):
                    x,z=at(i)
                    d=H-sz*z
                    return (252+62*x,(288 if sz==1 else 473)+62*d)
                for j in range(stop,end):
                    if far:
                        distant([cut,arc[j],arc[j+1]])
                    else:flat([cut,arc[j],arc[j+1]],bridge,plateN)
            boundaries[side,'pole',sz]=arc[-1]
        # Complete the long faces, including the straight lower and upper sills.
        for sx in (-1,1):
            a,b=[boundaries[side,'edge',sx,sz] for sz in (-1,1)]
            v=boundaries[side,'mouth',sx,1]
            def flank(i):
                x,z=at(i)
                return (252+79*z, (282 if sx==1 else 281)+79*(W-sx*x))
            flat([a,b,v],flank,plateN)
            boundaries[side,'outerX',sx]=list(dict.fromkeys([corners[sx,-1],a,b,corners[sx,1]]))
        for sz in (-1,1):
            a,b=corners[-1,sz],corners[1,sz]
            pole=boundaries[side,'pole',sz]
            if oval and not far:
                c,d=cuts[-1,sz],cuts[1,sz]
                flat([c,d,pole],bridge,plateN)
                line=[a,c,d,b]
            elif not oval and not far:
                line=[a,pole,b]
            else:
                def top(i):
                    x,z=at(i)
                    s=47 if oval else 73
                    return 256+s*x,((714 if oval else 716) if sz>0 else (665 if oval else 667))-s*(H-sz*z)
                flat([a,b,pole],top,plateN)
                line=[a,b]
            boundaries[side,'outerZ',sz]=line
    # Seal the four rectangular edge walls. Retain every boundary vertex.
    for along in ('outerX','outerZ'):
        for sign in (-1,1):
            u,v=[boundaries[s,along,sign] for s in (-1,1)]
            isx=along=='outerX'
            k=2 if isx else 0
            n=(sign,0,0) if isx else (0,0,sign)
            def outline(i):
                x,y,z=verts[i]
                if isx:return (250+85*(z-H),305+y*85)
                if not oval:return (249+75*x,305+y*75)
                return (256+46*x,616+46*y)
            i=j=0
            while i+1<len(u) or j+1<len(v):
                if j+1==len(v) or (i+1<len(u) and verts[u[i+1]][k]<=verts[v[j+1]][k]):
                    flat([u[i],v[j],u[i+1]],outline,n)
                    i+=1
                else:
                    flat([u[i],v[j],v[j+1]],outline,n)
                    j+=1
    if far:
        a,b=boundaries[-1,'ring'],boundaries[1,'ring']
        for k in range(count):
            i=(k+1)%count
            t=(k+.5)*step
            # One arc-length per triangle, with the back rim half a pitch on.
            for ids,angle in [([a[k],a[i],b[k]],t),([b[k],b[i],a[i]],t+step*.5)]:
                l=dist(ids[0],ids[1])
                x=(dist(ids[0],ids[2])**2-dist(ids[1],ids[2])**2+l*l)/2/l
                h=sqrt(dist(ids[0],ids[2])**2-x*x)
                if sin(angle)<-.4:
                    xx,v=115+(k*87)%164,274
                    if sin(angle)<-.91:xx,v=262,274
                else:
                    xx,v=271+(k*64)%85,918
                uv=[(xx,v),(xx+82*l,v),(xx+82*x,v+82*h)]
                face(ids,uv,[inward(atan2(at(idx)[1]/B,at(idx)[0]/A)) for idx in ids])
    image=bpy.data.images.load(str(path))
    if not far:
        from match import match
        maps=match(verts,faces,maps,patches,image)
    else:
        from match import lod
        maps=lod(verts,faces,maps,image,reference)
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    for poly in mesh.polygons:poly.use_smooth=True
    layer=mesh.uv_layers.new(name='UVMap')
    for loop,(x,y) in zip(layer.data,maps):
        loop.uv=(x/1024,1-y/1024)
    mesh.normals_split_custom_set(norms)
    ob=bpy.data.objects.new('hard',mesh)
    bpy.context.collection.objects.link(ob)
    mat=bpy.data.materials.new('set')
    mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mesh.materials.append(mat)
    return ob
