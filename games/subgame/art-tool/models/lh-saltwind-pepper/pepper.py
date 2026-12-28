"""Pepper: lofted skin with branching edge loops at the flying surfaces and undercarriage.
All dimensions in metres. UV chart coordinates in pixels, origin bottom left.
"""
import bpy, bmesh, math, os
import numpy as np
from math import sin,cos,pi,sqrt
from collections import defaultdict,Counter
from mathutils import Vector
V=[]
T=[]

def pt(x,y,z):
    V.append((x,y,z))
    return len(V)-1

def face(p,uv,k):
    if len(p)==4:
        def dist(a,b):
            return sum((x-y)**2 for x,y in zip(V[p[a]],V[p[b]]))
        # Prefer short diagonals but never cut across a reflex UV corner.
        def ok(i):
            a,b,c=uv[i],uv[(i+1)%4],uv[(i+2)%4]
            return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        j=1 if ok(0)*ok(2)<=0 or (ok(1)*ok(3)>0 and dist(1,3)<dist(0,2)) else 0
        for a in (j,j+2):
            idx=[a,(a+1)%4,(a+2)%4]
            face([p[i] for i in idx],[uv[i] for i in idx],k)
    else:
        T.append((p,uv,k))
def patch(rows,uv,k,skip=lambda i,j:False):
    for i in range(len(rows)-1):
        for j in range(len(rows[0])-1):
            if skip(i,j):continue
            ij=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            face([rows[a][b] for a,b in ij],[uv(a,b) for a,b in ij],k)
def perimeter(rows,a,b,c,d):
    return ([rows[i][d] for i in range(a,b)]+[rows[b][j] for j in range(d,c,-1)]
           +[rows[i][c] for i in range(b,a,-1)]+[rows[a][j] for j in range(c,d)])
def cycle(L):return L+[L[0]]
def fan(R,p,uv,up,k):
    for j in range(len(R)):
        face([R[j-1],R[j],p],[uv[j-1],uv[j],up],k)
def lerp(v,tab):return float(np.interp(v,*zip(*tab)))
# Y, half beam, keel, deck. Aft stations include the fairing for the fin.
lines=[
(-3.125,.110,-.210,.010),(-3.05,.175,-.275,.075),(-2.94,.217,-.317,.117),
(-2.835,.232,-.332,.132),(-2.807,.294,-.380,.180),(-2.736,.380,-.421,.247),
(-2.57,.438,-.453,.312),(-2.33,.480,-.475,.377),
(-2.04,.511,-.50,.419),(-1.83,.526,-.511,.438),(-1.64,.537,-.519,.450),
(-1.33,.551,-.530,.472),(-1.16,.557,-.535,.497),
(-1.01,.562,-.538,.624),(-.87,.566,-.541,.728),(-.61,.570,-.541,.866),(-.24,.568,-.534,.970),
(.12,.555,-.511,.995),(.32,.543,-.491,.982),(.53,.527,-.465,.939),(.68,.512,-.443,.892),
(.98,.477,-.394,.756),(1.23,.44,-.341,.598),(1.41,.408,-.297,.476),
(1.62,.366,-.247,.457),(2.05,.288,-.143,.423),(2.37,.235,-.060,.406),
(2.54,.209,-.017,.401),(2.73,.186,.026,.393),(3.0,.154,.082,.385),
(3.30,.127,.143,.374),(3.49,.087,.196,.358),(3.54,.058,.221,.332)]
def fuselage():
    rows=[]
    for i,(y,w,b,t) in enumerate(lines):
        row={}
        mid=(b+min(t,.496 if y<0 else .496-.025*y))/2
        for s in [-1,1]:
            a=[]
            for j in range(14):
                ang=math.radians(([ -90,-72,-54,-36,-18,0,18,36,45,54,63,72,81,90])[j])
                if i<=4 or i>=24:ang=math.radians(j*180/13-90)
                if i>=25:ang=math.radians([-90,-68,-46,-24,-12,0,14,28,39,50,61,72,81,90][j])
                x=w*cos(ang)
                z=mid+(mid-b)*sin(ang)
                if 12<=i<=21 and j in (4,5,6):
                    blend=1 if 13<=i<=20 else .55
                    z-=blend*[.038,.062-.036*math.exp(-((y+.28)/.38)**2),.03][j-4]
                    x=w*math.sqrt(1-((z-mid)/(mid-b))**2)
                if 12<=i<=23 and j>=7:
                    # Windshield sill goes around, then rolls into the compound dome.
                    g=lerp(y,[(-1.16,0),(-1.01,.54),(-.87,.81),(-.61,1),(.53,1),(.98,.85),(1.23,.55),(1.41,0)])
                    sill=.328+.064*(1-g)+.017*(y+.1)**2
                    half=w*(.626+.115*g)
                    if j==7:x,z=half,sill
                    else:
                        knee=sill+.32*(t-sill)*(1-g)+.071*g
                        th=(j-8)*pi/10
                        x=half*(.828+.16*g)*cos(th)
                        z=knee+(t-knee)*sin(th)
                if j in (0,13):
                    x=0
                    if j in row:continue
                row[j if s==1 or j in (0,13) else -j]=pt(s*x,y,z)
        for j in range(1,13):row[26-j]=row[-j]
        row[-13]=row[13]
        rows.append(row)
    for s in [1,-1]:
        R=[[row[s*j] for j in range(14)] for row in rows]
        def uv(i,j):
            y=lines[i][0]
            u=lerp(y,[(-3.125,17),(-2.94,65),(-2.835,82),(-2.807,94),(-2.736,112),(-2.57,144),(-1.16,350),(1.41,739),(2.05,821),(3.54,1005)])
            h=lerp(y,[(-3.125,63),(-2.835,125),(-2.807,138),(-2.736,161),(-2.33,192),(-1.16,231),(-.61,254),(-.24,258),(.53,255),(1.23,203),(1.41,186),(2.05,114),(2.37,99),(3.30,63),(3.54,37)])
            return (u,266+s*h*[1,.914,.828,.742,.656,.57,.484,.398,.338,.27,.203,.135,.067,0][j])
        def skip(i,j):
            return (13<=i<20 and 3<=j<5 or 27<=i<31 and 4<=j<6 or 25<=i<31 and j>=11 or 8<=i<10 and j<1)
        patch(R,uv,'body',skip)
        for i,p,u in [(0,nose,6),(len(R)-1,tail,1017)]:
            for j in range(13):
                face([R[i][j],R[i][j+1],p],[uv(i,j),uv(i,j+1),(u,266)],'body')
        wing(perimeter(R,13,20,3,5),s)
        elevator(perimeter(R,27,31,4,6),s)
    rudder(perimeter(rows,25,31,11,15))
    oleo(perimeter(rows,8,10,-1,1),0)
# each flying surface is a closed airfoil section from leading edge over upper camber and back
def wing(base,s):
    base=base[-1:]+base[:-1]
    # x, leading and trailing edges, centre, thickness factor
    plan=[(.624,-.895,.609,-.214,1.06),(.745,-.853,.581,-.212,1.0),(.922,-.818,.567,-.20,.967),
       (1.119,-.785,.558,-.187,.94),(1.55,-.718,.543,-.157,.905),(2.55,-.59,.514,-.091,.846),
       (3.06,-.52,.492,-.058,.80),(3.52,-.447,.456,-.027,.755),(3.795,-.389,.425,-.005,.7),
       (3.987,-.317,.361,.011,.622),(4.118,-.239,.245,.021,.518),(4.173,-.181,.085,.029,.431)]
    q=[0,.021,.081,.207,.378,.557,.730,.884,.973,1,.973,.884,.730,.557,.378,.207,.081,.021]
    h=[.0,.079,.124,.156,.162,.145,.109,.067,.032,-.003,-.036,-.052,-.065,-.081,-.092,-.093,-.079,-.05]
    rings=[base]
    for i,(x,a,b,z,t) in enumerate(plan):
        r=[]
        for j in range(18):
            r.append(pt(s*x,a+(b-a)*q[j],z+h[j]*t))
        rings.append(r)
    # Lamp lens sits directly in the rounded tip
    rim=[pt(s*4.2,-.1-.060*cos(j*pi/9),.034912+.05578*sin(j*pi/9)) for j in range(18)]
    rings.append(rim)
    for top in [1,-1]:
        R=[[r[j*top] for j in range(10)] for r in rings]
        def uv(i,j):
            u=lerp(i,[(0,0),(1,26),(2,42),(10,456),(11,475),(12,491),(13,500)])
            f=[0,.045,.116,.24,.395,.558,.72,.85,.941,1][j]
            t=lerp(i,[(0,1),(2,.992),(6,.924),(9,.849),(11,.714),(12,.5),(13,.29)])
            c=649 if top==1 else 844
            return ((6 if s>0 else 518)+u,c+(f-.5)*t*(225 if top==1 else 140))
        patch(R,uv,'wing' if top==1 else 'under',lambda i,j:top<0 and 2<=i<4 and 3<=j<5)
    B=[[r[-j] for j in range(10)] for r in rings]
    oleo(perimeter(B,2,4,3,5),s)
    end=pt(s*4.252,-.1,.035)
    u=931 if s>0 else 987
    glass=[pt(s*4.238,-.1-.041*cos(j*pi*2/9),.035+.039*sin(j*pi*2/9)) for j in range(9)]
    def lens(j,r):
        return (u+r*cos(j*pi/9),946+r*sin(j*pi/9))
    for j in range(9):
        for h in [0,1]:
            k=2*j+h
            face([rim[k],rim[(k+1)%18],glass[(j+h)%9]],[lens(k,20),lens(k+1,20),lens(2*(j+h),13)],'light')
        face([rim[j*2+1],glass[j],glass[(j+1)%9]],[lens(j*2+1,20),lens(j*2,13),lens(j*2+2,13)],'light')
    fan(glass,end,[lens(j*2,13) for j in range(9)],(u,946),'light')
def elevator(base,s):
    base=base[-1:]+base[:-1]
    rings=[base]
    q=[0,.049,.234,.51,.782,.94,1,.94,.782,.51,.234,.049]
    h=[0,.042,.071,.065,.045,.027,0,-.025,-.035,-.046,-.049,-.033]
    for x,a,b,t in [(.24,2.57,3.49,1.12),(.39,2.627,3.474,1),(.947,2.769,3.461,.92),(1.193,2.845,3.443,.85),(1.34,2.918,3.405,.772),(1.422,2.997,3.342,.68),(1.449,3.075,3.264,.52)]:
        rings.append([pt(s*x,a+(b-a)*q[j],.262+.017*x+h[j]*t) for j in range(12)])
    p=pt(s*1.46,3.17,.287)
    for top in [1,-1]:
        R=[[r[j*top] for j in range(7)] for r in rings]
        u0=6+165*((s>0)*2+(top>0))
        def uv(i,j):
            u=[0,16,32,87,111,131,143,150][i]
            return (u0+u,971+([0,.08,.269,.514,.758,.906,1][j]-.5)*[92,90,84,73,66,55,41,24][i])
        patch(R,uv,'stab')
        for j in range(6):
            face([R[-1][j],R[-1][j+1],p],[uv(7,j),uv(7,j+1),(u0+155,971)],'stab')
def rudder(base):
    base=base[-2:]+base[:-2]
    rings=[base]
    q=[0,.019,.081,.18,.312,.47,.64,.78,.91,.971,1]
    h=[0,.045,.071,.087,.091,.086,.074,.060,.044,.030,0]
    # curled fillet at the foot of the swept fin
    for a,b,z,t in [(2.267,3.512,.433,1.13),(2.427,3.535,.526,1),(2.592,3.56,.714,.954),
       (2.84,3.62,1.105,.864),(2.949,3.656,1.24,.805),(3.041,3.664,1.311,.711),
       (3.14,3.617,1.348,.56)]:
        rings.append([pt((1 if j>10 else -1)*h[min(j,20-j)]*t,a+(b-a)*q[min(j,20-j)],z) for j in range(20)])
    p=pt(0,3.37,1.358)
    for s in [1,-1]:
        R=[[r[j*s] for j in range(11)] for r in rings]
        def uv(i,j):
            u=[840,851,862,883,918,932,946,956][i]
            w=[1016,1016,1016,1016,1016,1016,1015,1008][i]-u
            v=[0,15,29,54,102,120,132,140][i]
            return (u+w*(j*.034+q[j]*.66),266+s*(123+v*.945))
        patch(R,uv,'fin')
        for j in range(10):
            face([R[-1][j],R[-1][j+1],p],[uv(7,j),uv(7,j+1),(983,266+s*123+137*s)],'fin')
def oleo(base,s):
    if s:
        base=base[6::-1]+base[7:]
    else:base=base[-2:]+base[:-2]
    # at root (-x,-y), (0,-y), (+x,-y), (+x,0), ...
    if s<0:base=base[2::-1]+base[:2:-1]
    X=1.145*s
    Y=-.35 if s else -1.85
    Z=-1.02 if s else -1.0
    u0=665+(s+1)*118
    R=[cycle(base)]
    for i,(x,y,z,w,l) in enumerate([(.952,-.315,-.355,.10,.14),(1.04,-.336,-.549,.068,.104),(1.098,-.353,-.637,.081,.12)]):
        if not s:
            x=0
            y=[-1.818,-1.833,-1.85][i]
            z=[-.553,-.597,-.645][i]
        R.append(cycle([pt(s*x+w*sin((j-1-i*.205)*pi/4),y-l*cos((j-1-i*.205)*pi/4),z) for j in range(8)]))
    A=[pt(X+x,Y+y,Z+.321) for x,y in [(-.12,-.08),(-.062,-.125),(.062,-.125),(.12,-.08),(.12,.095),(.062,.16),(-.062,.16),(-.12,.095)]]
    R.append(cycle(A))
    # transition to the two cheeks, leaving a tyre slot all the way to the axle
    B=[pt(X+x,Y+y,Z+.268) for x,y in [(-.172,-.133),(-.103,-.189),(.103,-.189),(.172,-.133),(.172,.174),(.103,.226),(-.103,.226),(-.172,.174)]]
    R.append(cycle(B))
    patch(R,lambda i,j:(u0+j*13.5,1017-[0,8,21,28,35,41][i]),'gear')
    u=670+(s+1)*78
    C=[pt(X+x,Y+y,Z+.224) for x,y in [(-.101,-.185),(.101,-.185),(.101,.229),(-.101,.229)]]
    patch([[B[1],B[2]],C[:2],C[:1:-1],[B[6],B[5]]],lambda a,b:(u+24*b,[966,961,932,927][a]),'gear')
    for side in [-1,1]:
        start=[B[j] for j in ([1,0,7,6] if side<0 else [2,3,4,5])]
        # softly rolled lip around each of the two open wheel pockets
        lo=[6,66,126][s+1]
        flip=1 if side>0 else -1
        def uv(a,b):return lo+a,6+b if flip==1 else 526-b
        rr=[]
        for z,w,a,b in [(.161,.188,-.232,.323),(.048,.196,-.252,.341),(-.05,.191,-.227,.249),(-.145,.178,-.166,.121),(-.207,.158,-.093,.041)]:
            l=b-a
            rr.append(cycle([pt(X+x*side,Y+y,Z+z) for x,y in [(.101,a+.042),(.108,a),(w-.021,a+.019),(w,a+l*.234),(w,b-l*.283),(w-.021,b-.031),(.108,b),(.101,b-.052)]]))
        # Unwrap seam at inner front shoulder.
        helper=[0,3,6,10,29,34,37,41,50]
        for j,(a,b) in enumerate(zip([0,2,5,6],[2,5,6,8])):
            ca,cb=(C[3],C[0]) if side<0 else (C[2],C[1])
            if j==2:
                face([start[2],start[3],ca],[uv(34,50),uv(37,50),uv(37,46)],'fork')
                face([start[2],ca,rr[0][6],rr[0][5]],[uv(34,50),uv(37,46),uv(37,41),uv(34,41)],'fork')
                continue
            if j==3:
                face([ca,cb,rr[0][8],rr[0][7]],[uv(37,46),uv(50,46),uv(50,41),uv(41,41)],'fork')
                face([ca,rr[0][7],rr[0][6]],[uv(37,46),uv(41,41),uv(37,41)],'fork')
                continue
            face([start[j],start[(j+1)%4],rr[0][b],rr[0][b-1]],
                [uv(helper[a],50),uv(helper[b],50),uv(helper[b],41),uv(helper[b-1],41)],'fork')
            if j==0:
                face([start[0],rr[0][1],cb],[uv(0,50),uv(3,41),uv(0,46)],'fork')
                face([cb,rr[0][1],rr[0][0]],[uv(0,46),uv(3,41),uv(0,41)],'fork')
                continue
            for m in range(b-1,a,-1):
                face([start[j],rr[0][m],rr[0][m-1]],[uv(helper[a],50),uv(helper[m],41),uv(helper[m-1],41)],'fork')
        patch(rr,lambda i,j:uv(helper[j],[41,32,22,14,8][i]),'fork')
        faceids=rr[-1][:-1]
        # cap at the heel, rolled out from a single edge
        cu=[uv(a,b) for a,b in [(12,2),(9,3),(8,6),(10,8),(29,8),(31,6),(30,3),(27,2)]]
        for i,j,k,l in [(0,1,2,3),(0,3,4,7),(4,5,6,7)]:
            face([faceids[m] for m in [i,j,k,l]],[cu[m] for m in [i,j,k,l]],'fork')
def meshdata():
    global nose,tail
    nose,tail=pt(0,-3.16,-.10),pt(0,3.577,.276)
    fuselage()
    edge=Counter(tuple(sorted((a,b))) for p,uv,k in T for a,b in zip(p,p[1:]+p[:1]))
    print('triangles',len(T),Counter(k for p,uv,k in T),'edges',Counter(edge.values()),'verts',len(V))
    for (i,j),n in edge.items():
        if n!=2:print(n,i,j,V[i],V[j])
    assert set(edge.values())=={2}
    bm=bmesh.new()
    v=[bm.verts.new(p) for p in V]
    for p,uv,k in T:bm.faces.new([v[i] for i in p])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.normal_update()
    print('vol',bm.calc_volume(signed=True))
    N=np.array([p.normal[:] for p in v])
    bm.verts.index_update()
    bm.faces.index_update()
    for f in bm.faces:
        p,uv,k=T[f.index]
        new=[w.index for w in f.verts]
        T[f.index]=(new,[uv[p.index(j)] for j in new],k)
    bm.free()
    return np.array(V),N,T
def model(image):
    obs=[]
    for light in [False,True]:
        name='hull-light' if light else 'hull'
        me=bpy.data.meshes.new(name)
        ob=bpy.data.objects.new(name,me)
        bpy.context.scene.collection.objects.link(ob)
        TT=[t for t in T if (t[2]=='light')==light]
        inds=sorted(set(i for p,uv,k in TT for i in p))
        idx={v:i for i,v in enumerate(inds)}
        me.from_pydata([V[i] for i in inds],[],[[idx[v] for v in p] for p,uv,k in TT])
        me.shade_smooth()
        uv=me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',(np.asarray([t[1] for t in TT],np.float32)/1024).ravel())
        mat=bpy.data.materials.new('lit_shine' if light else 'solid')
        mat.use_nodes=True
        nt=mat.node_tree
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=image
        tex.location=(-470,310)
        bs=nt.nodes.get('Principled BSDF')
        nt.links.new(tex.outputs[0],bs.inputs['Base Color'])
        me.materials.append(mat)
        me.update()
        obs.append(ob)
    return obs
