"""Re-loft selected contours of the near sculpture for the distance mesh."""
from guide import *

def low(ms):
    body,eye,hair,lantern,knot=ms
    b,e,h,l,k=[Mesh(m.name) for m in ms]
    def cp(m,i,dest):
        return dest.add(m.p[i],m.w[i])
    def row(i,js):return [cp(body,i+j,b) for j in js]
    prev=None
    # Same subdivisions on the lower edge of the crown and upper face.
    front=[hair.cap['R'][4][j] for j in [14,11,7,4]]+[hair.cap['L'][4][j] for j in [0,4,7,11,14]]
    for j,(y,w,d) in enumerate([(120,190,878),(270,205,839),(315,205,852),(387,205,819),(480,190,815),(566,152,844),(650,73,876)]):
        m=e if j in (2,3) else b
        line=[]
        for t,a in zip([-1,-.83,-.5,-.17,0,.17,.5,.83,1],[1099,955,872,852,842,852,872,955,1099]):
            A=mix(d,a,smooth(abs(t)*4))
            if j==3:A+=21*(1-abs(t)) if t else 0
            if j>=5:A-=35*abs(t)
            p=point(t*w,A,y-((j-4)*37*t*t if j>4 else 0))
            if j==0:p=hair.pos(front[len(line)])
            line.append(m.add(p,'head',(685+(t*w+255)*.276,790+(unpoint(p)[2]-115)*.284)))
        if j==2:
            b.band(prev,[b.add(e.pos(q),'head',q[1:]) for q in line])
        elif j==3:
            e.band(prev,line)
            line=[b.add(e.pos(q),'head',q[1:]) for q in line]
        elif j:b.band(prev,line)
        prev=line
    neck=row(983,[0,3,5,7,10,13,15,17])
    b.band(remap(prev,565,118,126,False),remap(neck[2:7],565,171,126,False))
    prev=remap(neck,10,524,306)
    loops=[]
    for j,y in [(0,528),(3,587),(6,641),(8,701),(9,717),(12,0)]:
        A=row(body.bodice[j][0][0],[0,2,3,5,7,8,10,12,13,15,17,18])
        q=remap(A,10,y,306)
        if j==12:b.band(remap(loops[-1],526,656,487),remap(A,526,692,487))
        else:b.band(prev,q,skip=[2,3,8,9] if j==6 else [])
        prev=q;loops.append(A)
    prev=remap(loops[-1],10,792,652)
    for j,n in [(1,12),(3,12),(5,16),(7,18),(9,24)]:
        ring=body.skirt[j]
        A=[ring[round(i*len(ring)/n)] for i in range(n)]
        q=remap([cp(body,a[0],b) for a in A],10,A[0][2],652)
        b.band(prev,q);prev=q
    for key,side in sides.items():
        start=6+side*3
        prev=remap([loops[2][start],loops[2][start+side],loops[1][start+side],loops[1][start],loops[1][start-side],loops[2][start-side]],332,527,174)
        for j,y in [(0,544),(1,563),(3,602),(5,626),(7,651),(8,662),(10,677)]:
            ring=body.sleeves[key][j]
            q=remap([cp(body,ring[round(t*len(ring)/14)][0],b) for t in [7,9,12,0,2,5]],332,y,174)
            b.band(prev,q);prev=q
        wrist=row(body.hands[key],[5,3,0,8])
        rim=prev[:-1]
        b.band(remap(rim[-1:]+rim[:-1],332,677,174),remap(wrist,332,774,174))
        prev=remap(wrist,813,20,194)
        # Keep a curved inner wall so even the mitten clears the glass.
        for j,(d,half,sidewall,span) in enumerate([(76,32,-4,10),(108,29,-2,8),(136,22,17,6)]):
            section=[]
            for a,t in ((-1,1),(-1,-1),(1,-1),(1,1)):
                wt='hand'+key if j==0 else ('fingers' if a<0 else 'index')+key
                section.append(b.add(palm(key,d-(a<0)*4,half*a,sidewall+span*t),wt))
            q=remap(section,813,[75,88,99][j],194)
            b.band(prev,q);prev=q
        b.face(*disc(q[:-1],230,754,14))
        foot=body.feet[key]
        for i,t in [(0,10),(1,48),(3,71),(5,102),(7,142),(8,163)]:
            q=remap(row(foot+i*8,[4,6,0,2]),747,t,52)
            if i:b.band(prev,q)
            prev=q
        b.fan(prev[:-1],uv(cp(body,foot+80,b),773,178))
        for j in [0,4,8,12,16,20,23,27,30]:
            q=[uv(cp(body,a[0],b),*a[1:]) for a in body.sash['A' if side>0 else 'B'][j]]
            if j:b.band(prev,q)
            prev=q
    # A reduced crown and continuous narrow ribbons down each lock.
    mapped={}
    def scalp(a):
        if a[0] not in mapped:mapped[a[0]]=h.add(hair.pos(a),'head',a[1:])
        return mapped[a[0]]
    for side in sides:
        arcs=hair.cap[side]
        prev=[scalp(a) for a in arcs[0][::2]]
        q=[scalp(arcs[4][i]) for i in (0,4,7,11,14,16,18,20,22,24)]
        h.band(prev,q[4:])
        prev=q
        for j,n in [(6,8),(8,6),(10,4)]:
            ring=arcs[j]
            q=[scalp(ring[round(t*(len(ring)-1)/n)]) for t in range(n+1)]
            if j==10:q=[uv(a,a[1],a[2]-5*sin(pi*i/n)) for i,a in enumerate(q)]
            h.band(prev,q);prev=q
        h.face(*q)
    nape=[scalp(a) for a in hair.cap['R'][0][0:10:2]+hair.cap['L'][0][::-2]]
    lower=[h.add(h.pos(a)-Z*58,'head') for a in nape]
    h.band(remap(nape,845,723,58,False),remap(lower,845,752,58,False))
    for i,ringlist in enumerate(hair.locks):
        count=4 if i<9 else 6
        for j in range(count):
            rowid=round(j*len(ringlist)/count)
            r=ringlist[rowid]
            q=[]
            for a in [r[0],r[2]]:
                p=mix(hair.pos(r[1]),hair.pos(a),1.29 if i<9 else 1.12)
                q.append(h.add(p,hair.w[a[0]],a[1:]))
            if j:h.band(prev,q)
            prev=q
        end=ringlist[-1][-2][0]+1
        h.face(*prev,h.add(hair.p[end],hair.w[end],(q[0][1]+30,636)))
    for j,y in [(0,362),(2,345),(4,300),(6,260),(10,222)]:
        q=remap([cp(lantern,10*j+i,l) for i in [0,1,3,4,5,6,8,9]],816,y,194)
        if j:l.band(prev,q)
        prev=q
    l.face(*disc(prev[:-1],70,754,14))
    ring=None
    for j in [0,1,3,4,5,7,8]:
        q=[uv(cp(lantern,110+j*3+i,l),702+58*i,718+8*j) for i in [0,1]]
        if ring:l.band(ring,q)
        ring=q
    # Silhouette of the crossing, the two short ends and hanging seal.
    A=[cp(knot,i,k) for i in [1,44,45,31]]
    mid=cp(knot,30,k)
    k.face(*[uv(a,u,t) for a,(u,t) in zip([A[0],A[1],A[2],mid,A[3]],
               [(849,804),(987,804),(987,923),(919,927),(849,923)])])
    for j,upper,lower in ((36,mid,A[2]),(40,A[3],mid)):
        a,b0=[cp(knot,i,k) for i in (j,j+1)]
        k.face(uv(upper,536,709),uv(lower,564,709),uv(b0,564,771),uv(a,536,771))
    k.face(uv(A[1],611,709),uv(A[2],624,709),uv(cp(knot,49,k),624,776),uv(cp(knot,48,k),611,776))
    res=[b,e,h,l,k]
    for m in res:m.snapshot('far')
    print('far total',sum(len(m.f) for m in res))
    return res

def far(arm,objects,meshes,geometry,mats):
    import bpy
    from publish import publish,activate
    activate(arm,'rest')
    far=low(meshes)
    assert sum(len(m.f) for m in far)<=1100
    for ob in objects:
        ob.parent=None
        ob.name='near_'+ob.name;ob.data.name=ob.name
        bpy.context.collection.objects.unlink(ob)
    farobs=[geometry(m,mats) for m in far]
    for ob in farobs:
        ob.parent=arm;ob.modifiers.new('sw-guide','ARMATURE').object=arm
    bpy.context.view_layer.update()
    publish(arm,'sw-guide-far')
    from __main__ import render,emission
    old=[mat.copy() for mat in mats]
    for mat in old:emission(mat)
    for ob in farobs:ob.data.materials[0]=old[int(ob.name=='lamp')]
    render(arm,[('far','lamp',870,940,60,0,858,1860,0,0),('farSide','you',870,940,0,0,858,1860,-62,0),('d30','lamp',700,1050,0,0,852,31200,0,0,30)])
    for ob in farobs:bpy.data.objects.remove(ob,do_unlink=True)
    for ob in objects:
        ob.parent=arm
        ob.name=ob.name[5:];ob.data.name=ob.name
        bpy.context.collection.objects.link(ob)

