"""Berthe. Dimensions in millimetres, second coordinate is depth towards viewer."""
import bpy,bmesh,numpy as np
from math import *
from collections import Counter
V=[];W=[];F=[];UV=[];tags=[];boxes={}
def tile(name,x,y,w,h):
    for k,(l,t,a,b) in boxes.items():
        assert max(x-l-a,l-x-w,t-y-h,y-t-b)>=9,(name,k)
    assert x+w<=1019 and y+h<=1019,name
    boxes[name]=x,y,w,h
    return name
def pt(x,d,z,wt='head'):
    if isinstance(wt,str):wt={wt:1}
    V.append(np.array([x,d,z],float));W.append(wt)
    return len(V)-1
def mix(a,b,u):
    u=max(0,min(1,u));return {a:1-u,b:u}
def face(tag,*corners):
    if len(corners)==4:
        a,b,c,d=corners
        def q(a,b):
            r=V[a[0]]-V[b[0]]
            return r@r
        if q(a,c)>q(b,d)*1.035:a,b,c,d=b,c,d,a
        face(tag,a,b,c);face(tag,c,d,a);return
    x,y,w,h=boxes[tag]
    F.append([a[0] for a in corners]);tags.append(tag)
    UV.append([(x+u*w,y+v*h) for i,u,v in corners])
def join(name,a,b,skip=None):
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        l=a[i+1][1] if i<len(a)-1 else 99
        r=b[j+1][1] if j<len(b)-1 else 99
        s=[a[i]]
        if l<=r+.00001:i+=1;s.append(a[i])
        if r<=l+.00001:j+=1;s.append(b[j])
        s.append(b[j-1] if r<=l+.00001 else b[j])
        if not skip or not skip(sum(c[1] for c in s)/len(s)):face(name,*s)
def line(row,v,st=0):
    return [(row[(i+st)%len(row)],i/len(row),v) for i in range(len(row)+1)]
def disc(row,name,r=.5,angle=0):
    return [(j,.5+r*sin(2*pi*i/len(row)+angle),.5-r*cos(2*pi*i/len(row)+angle)) for i,j in enumerate(row)]
def band(name,a,b):
    for i in range(len(a)):face(name,a[i-1],a[i],b[i],b[i-1])
def fill(name,uv,mid=None):
    if mid!=None:
        for i in range(len(uv)):face(name,uv[i-1],uv[i],(mid,.5,.5))
    else:
        for i in range(2,len(uv)):face(name,uv[0],uv[i-1],uv[i])
def link(rows,ts,tag,st=0):
    for i in range(len(rows)-1):join(tag,line(rows[i],ts[i],st),line(rows[i+1],ts[i+1],st))
def headpt(x,d,v,wt='head'):
    return pt(x*.62,d*.62+12,1703.77469-.62*(v-10),wt)
def head():
    # cheek, nasal bridge, orbicular pad, jaw and temple loops
    tile('face',5,5,435,294);tile('bob',450,5,569,185)
    # v, x scale, depths (centre to ear), side v
    profile=[
    (263,1.05,[343,343,340,336,322,298,261,217,150],340),
    (320,1.03,[337,335,330,324,318,302,252,191,114],400),
    (375,1.02,[329,328,325,324,312,289,249,182,91],462),
    (417,1,   [317,311,308,304,290,261,216,150,80],487),
    (453,1,   [319,313,311,307,294,264,210,141,75],515),
    (483,1.01,[360,323,308,305,292,268,215,146,74],540),
    (526,1.03,[406,393,345,319,305,274,221,153,77],568),
    (551,1.03,[402,382,342,312,299,268,216,152,78],590),
    (572,1.03,[363,344,328,302,292,259,210,157,92],609),
    (603,1.02,[360,353,335,308,277,246,205,162,102],630),
    (642,1,   [349,344,330,311,288,247,207,161,112],659),
    (694,.94, [368,362,342,316,284,234,183,120,63],708),
    (735,.80, [341,332,317,285,252,204,155,103,51],741),
    (762,.65, [286,281,269,246,208,158,122,87,41],771)]
    xs=[0,39,73,103,146,185,210,222,223]
    f={};b={}
    hairrows=[0,1,2,4,6,8,10,11,12,13]
    # sculpted contour sections around the blunt cut
    hs=[
    [(289,69),(316,-12),(348,-123),(329,-211),(288,-282),(216,-358),(116,-385),(0,-405)],
    [(297,68),(338,7),(365,-113),(353,-204),(299,-279),(224,-368),(118,-387),(0,-421)],
    [(232,-55),(308,-56),(351,-36),(391,-132),(351,-234),(266,-340),(147,-416),(0,-431)],
    [(223,-76),(318,-83),(370,-56),(411,-126),(375,-241),(294,-357),(139,-425),(0,-438)],
    [(215,-80),(324,-89),(379,-82),(408,-144),(403,-237),(310,-366),(153,-407),(0,-444)],
    [(214,-70),(307,-63),(367,-67),(407,-163),(388,-269),(325,-351),(182,-417),(0,-434)],
    [(214,-44),(294,0),(361,-47),(398,-140),(357,-260),(322,-322),(180,-421),(0,-422)],
    [(216,12),(287,12),(343,-38),(372,-114),(342,-221),(290,-308),(145,-395),(0,-415)],
    [(183,14),(241,1),(290,-46),(300,-125),(283,-202),(238,-282),(111,-365),(0,-365)],
    [(157,-2),(174,-55),(186,-96),(189,-135),(160,-168),(130,-193),(71,-230),(0,-248)]]
    for k,(v,scale,ds,side) in enumerate(profile):
        f[k]={}
        for j in range(-8,9):
            l=abs(j)
            if l==8 and k not in hairrows:continue
            z=v+(side-v)*[0,0,0,.02,.09,.26,.50,.76,1][l]
            if k in (5,7,8) and l==2:z-=6
            if k in (8,9,10) and l in (2,3,4):z-=4 if j>0 else -3
            f[k][j]=headpt(copysign(xs[l]*scale,j),ds[l],z)
        if k in hairrows:
            b[k]={}
            for j in range(8,25):
                l=min(j,32-j)
                if l==8:b[k][j]=f[k][8 if j==8 else -8];continue
                x,d=hs[hairrows.index(k)][l-9]
                t=(l-8)/8
                h=side+([0,24,83,72,76,80,87,65,35,12][hairrows.index(k)])*sin(t*pi/2)
                if k==0:h=376-d*.292
                if k==1:h=416-d*.256
                if k==12:h+=9*sin(19*t)-11
                if k==13:h+=6*sin(15*t)+1
                if k in [10,11,12,13] and l in (9,10):h-=17 if l==10 else 4
                b[k][j]=headpt(x if j<=16 else -x,d,h)
    def front(k):
        u=[0,39,73,103,146,185,220,265,321]
        return [(i,.5+copysign(u[abs(j)]/642,j),(profile[k][0]-263)/499) for j,i in f[k].items()]
    for k in range(13):
        # alternate rows stop one column early by the ear
        a=front(k);c=front(k+1)
        if k not in hairrows or k+1 not in hairrows:
            odd=k if k not in hairrows else k+1
            for sign in [1,-1]:
                if k==odd-1:
                    i=0 if sign<0 else -1
                    m=a[i];n=front(odd+1)[i];o=front(odd)[i]
                    face('face',m,n,o)
                    face("face",m,a[1 if sign<0 else -2],o)
                    face("face",n,front(odd+1)[1 if sign<0 else -2],o)
                if sign==1:
                    a=a[:-1] if k in hairrows else a
                    c=c[:-1] if k+1 in hairrows else c
                else:
                    a=a[1:] if k in hairrows else a
                    c=c[1:] if k+1 in hairrows else c
        join('face',a,c)
    for i,(k,l) in enumerate(zip(hairrows,hairrows[1:])):
        def back(q,r):return [(idx,(j-8)/16,[0,.105,.24,.36,.48,.60,.72,.84,.93,1][r]) for j,idx in b[q].items()]
        join('bob',back(k,i),back(l,i+1),lambda u:k in (2,4,6,8) and (u<.0625 or u>.9375))
    for s in [-1,1]:
        name=tile('ear'+str(s),5 if s<0 else 76,309,61,83)
        boundary=[f[k][s*8] for k in [10,8,6,4,2]]+[b[k][9 if s>0 else 23] for k in [2,4,6,8,10]]
        rim=[(253,50,637),(238,75,606),(239,62,559),(235,59,504),(259,39,477),
             (280,5,478),(299,-32,505),(305,-37,544),(292,-22,589),(275,4,624)]
        p=[headpt(s*x,d,z) for x,d,z in rim]
        a=disc(boundary,name,.5,-pi*.89);c=disc(p,name,.403,-pi*.89)
        band(name,a,c)
        fill(name,c,headpt(253*s,18,555))
    top=list(f[0].values())+list(b[0].values())[1:-1]
    bot=list(f[13].values())+list(b[13].values())[1:-1]
    print('head',len(V))
    helmet(top)
    return bot[8:]+bot[:8]
def helmet(top):
    tile('helmet',450,200,569,135)
    rows=[]
    # Tilt brim up at the brow. Soft overhang, turned lip, narrowed hatband.
    for i,(n,a,r,h) in enumerate([(24,400,450,370),(24,397,447,343),(20,340,371,289),
                                 (20,327,354,226),(20,272,296,130),(20,163,191,56),(12,83,87,25)]):
        row=[]
        for j in range(n):
            t=j*2*pi/n
            d=r*cos(t)-25
            z=h-(d+25)*[.293,.293,.281,.251,.196,.106,.045][i]
            if i in [2,3,4] and (j<=1 or j==n-1):
                z=[220 if j==0 else 205,130,48 if j==0 else 67][i-2]
            row.append(headpt(a*sin(t),d,z))
        rows.append(row)
    tag='helmet'
    ts=[1,.89,.846,.689,.53,.321,.146,.054]
    def capline(row,t):return line(row,t,len(row)//2)
    rr=[top[8:]+top[:8]]+rows
    for i in range(len(rr)-1):
        a=capline(rr[i],ts[i]);b=capline(rr[i+1],ts[i+1])
        join(tag,a,b,lambda u: i in (3,4) and .45<u<.55)
    pole=headpt(0,-29,10)
    cap=capline(rows[-1],ts[-1])
    for k in range(len(cap)-1):
        face(tag,cap[k],cap[k+1],(pole,.5,0))
    # Lamp grows from opening in crown, with rounded bezel return and convex lens
    name=tile('lamp',147,309,96,96)
    boundary=[rows[4][0],rows[4][1],rows[3][1],rows[2][1],rows[2][0],rows[2][-1],rows[3][-1],rows[4][-1]]
    a=disc(boundary,name)
    for rad,d,r in [(94,374,.41),(93,404,.355),(72,415,.271)]:
        p=[headpt(rad*sin(t*pi/6),d-10*cos(t*pi/6),110-rad*cos(t*pi/6)) for t in range(12)]
        c=disc(p,name,r)
        if len(a)==8:
            # zip 8 by 12
            for i in range(4):
                l,m,n=a[2*i],a[2*i+1],a[(2*i+2)%8]
                o,p,q,t=c[3*i],c[3*i+1],c[3*i+2],c[(3*i+3)%12]
                face(name,l,m,p,o);face(name,m,p,q);face(name,m,n,t,q)
        else:band(name,a,c)
        a=c
    fill(name,a,headpt(0,426,115))
    print('helmet',len(V))
def create(arm):
    selected=set(j for f in F for j in f)
    print('unused',set(range(len(V)))-selected)
    mesh=bpy.data.meshes.new("body")
    mesh.from_pydata(np.array(V)*[.001,-.001,.001],[],F)
    obj=bpy.data.objects.new("body",mesh)
    bpy.context.scene.collection.objects.link(obj)
    attr=mesh.attributes.new("cloth",'INT','FACE')
    attr.data.foreach_set("value",np.array([list(boxes).index(t) for t in tags],dtype='i'))
    uv=mesh.uv_layers.new()
    uv.data.foreach_set("uv",np.ascontiguousarray((np.array(UV)-[0,1024])/[1024,-1024],dtype='f').ravel())
    mesh.update()
    for b in arm.data.bones:
        group=obj.vertex_groups.new(name=b.name)
        for i,w in enumerate(W):
            if w.get(b.name,0)>.0001:group.add([i],w[b.name],'REPLACE')
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if len(v.link_faces)==0],context='VERTS')
    bad=[tuple(v.index for v in e.verts) for e in bm.edges if not e.is_manifold]
    print('open',len(bad),bad[:50])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for f in bm.faces:f.smooth=True
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    print('size',len(mesh.vertices),len(mesh.polygons),Counter(tags))
    return obj

def garment(z):
    if z>911:return {'chest':1.}
    if z>775:return mix('spine','chest',(z-775)/136)
    return mix('hips','spine',(z-664)/111)
def body(neck):
    tile('scarf',623,697,396,115)
    tile('coat',5,415,608,353)
    rr=[]
    for k,(n,w,r,c,z,dip) in enumerate([
        (16,100,106,16,1209,6),(20,143,145,12,1202,12),(20,182,157,19,1184,20),
        (20,205,179,23,1157,52),(20,216,173,23,1139,72),
        (20,270,221,27,1044,20),(20,249,228,22,940,0),(20,238,211,17,882,2),
        (20,224,197,19,861,0),(20,239,207,15,855,0),(20,244,209,17,790,0),
        (20,232,201,13,776,0),(20,273,221,11,697,0),(20,305,233,8,536,0),
        (20,320,240,6,443,0),(20,311,231,6,426,0),(20,273,184,6,435,0)]):
        row=[]
        for j in range(n):
            a=2*pi*j/n
            h=abs(sin(a));ch=cos(a)
            add=0
            if k==5 and .84<h:row.append(None);continue
            if k in [2,3,4,5]:add=exp(-((a-.88)/.25)**2)*[22,34,16,0][k-2]
            if k in [12,13,14,15]:
                add=sin(8*a+.3)*6+cos(11*a-.45)*5+h*3
            zz=z-dip*max(0,(abs(ch)-.48)/.52)**2*(1 if ch>0 else .56)
            if k==4:zz+=15*h**4
            if k>=12:zz+=cos(5*a+.4)*3+8*h
            if 9<=k<=11:zz-=ch*5
            xx=(w+add)*sin(a)
            dd=c+(r+add)*ch
            if k==6:xx*=1-.073*h**4
            if k==4 and h>.9:xx*=1.064
            if k==4 and h>.79:zz-=10
            if k==3 and h>.79:xx*=.955
            if k==5 and h>.8:dd*=.93
            if k in [3,4] and j==0:dd+=19
            wt=garment(zz)
            if k==0:wt={'neck':.72,'head':.28}
            elif k==1:wt=mix('chest','neck',.47)
            elif k==2:wt=mix("chest","neck",.22)
            elif k in [3,4,5,6] and h>.79:
                b='armR' if xx>0 else 'armL'
                wt=mix("chest",b,[.155,.28,.395,.16][k-3]*(1 if h>.9 else .55))
            elif k>=12:
                wt=mix('hips','legR' if xx>0 else 'legL',min(1,h*2)*[.08,.45,.67,.7,.76][k-12])
            row.append(pt(xx,dd,zz,wt))
        rr.append(row)
    # Transition from under the chin to a close, turned neckerchief
    for i,(p,q) in enumerate(zip([neck]+rr[:4],rr[:5])):
        v=[0,.305,.46,.64,.856,1]
        join('scarf',line(p,v[i],len(p)//2),line(q,v[i+1],len(q)//2))
    rows=rr[4:]
    ts=[0,.142,.282,.362,.388,.409,.503,.522,.635,.845,.965,.985,1]
    for i,(p,q) in enumerate(zip(rows,rows[1:])):
        join('coat',line(p,ts[i],-5),line(q,ts[i+1],-5),lambda u:i<=1 and (abs(u-.5)<.1 or u<.1 or u>.9))
    print('body',len(V))
    crotch=pt(0,-4,462,'hips')
    for s in [-1,1]:
        def ring(k,j):return rows[k][s*j%20]
        # top of arm socket is +X +Z; wrap from front towards the lateral plane
        socket=[ring(1,3)]+[ring(0,j) for j in range(3,8)]+[ring(1,7)]+[ring(2,j) for j in range(7,2,-1)]
        arm(socket,s)
        knee=[rr[-1][s*i%20] for i in range(11)]+[crotch]
        leg(knee[2:]+knee[:2],s)
    roll()
    print('total',len(V))
def leg(knee,s):
    name=tile('leg'+str(s),5 if s<0 else 314,778,299,241)
    sole=tile('sole'+str(s),253 if s<0 else 353,309,88,95)
    sign='R' if s>0 else 'L'
    shin,foot,leg=['shin'+sign,'foot'+sign,'leg'+sign]
    # stepped roll-over top to boot, sloped vamp to a deep squared sole
    rows=[knee]
    for k,(cx,c,z,rx,r,n) in enumerate([
        (124,11,402,114,139,12),(130,6,354,113,121,10),(127,3,309,89,90,10),
        (126,1,298,111,112,10),(126,1,274,117,119,10),(126,3,191,118,117,10),
        (126,2,197,92,88,10),(125,14,153,92,115,12),(127,50,133,106,166,12),
        (127,70,96,116,188,12),(127,70,61,119,193,12),(127,71,49,125,199,12),
        (127,71,6,125,198,12),(127,70,0,111,184,12)]):
        row=[]
        for j in range(n):
            a=2*pi*j/n
            q=cos(a)
            t=sin(a)
            if k>=7:
                q=copysign(abs(q)**.78,q);t=copysign(abs(t)**.76,t)
            p=c+r*q
            x=cx+rx*t*(1 if k<7 else (1+q*.086))+.14*p
            zz=z
            if k in [0,1,2]:zz+=sin(3*a+k*1.45)*9
            if k in [3,4]:zz+=q*6+5*t
            if k in [5,6]:zz+=22*max(0,q)**3-9*t
            if k==7:zz+=10*max(0,q)
            if k==8:zz-=21*max(0,q)-10*abs(t)
            if k==9:zz-=8*q
            if k>=10:zz+=4*max(0,q)
            if k>=12:zz+=7*exp(-((p-3)/43)**2)
            wg=mix(leg,shin,(465-zz)/158) if k<4 else mix(shin,foot,(213-zz)/134)
            row.append(pt(x*s,p,zz,wg))
        rows.append(row)
    ts=[0,.09,.178,.251,.296,.335,.475,.52,.606,.691,.765,.829,.867,.963,1]
    for i in range(len(rows)-1):
        p,q=rows[i:i+2]
        join(name,line(p,ts[i],len(p)//2),line(q,ts[i+1],len(q)//2))
    fill(sole,disc(rows[-1],sole),pt(s*135,70,0,foot))
def relax(rr,amount):
    vset={v:q for row,q in zip(rr,amount) for v in row}
    adj={k:set() for k in vset}
    for f in F:
        for k in f:
            if k in adj:adj[k].update(f)
    new={}
    for i,a in adj.items():
        if len(a)<4:continue
        a.discard(i)
        p=np.array([V[j] for j in a])
        new[i]=V[i]+vset[i]*(p.mean(0)-V[i])
    for i,p in new.items():V[i]=p

def arm(socket,s):
    name=tile('arm'+str(s),632 if s<0 else 830,345,188 if s<0 else 189,342)
    side='R' if s>0 else 'L'
    upper,fore,hand='arm'+side,'fore'+side,'hand'+side
    # Cross sections normal to the centreline. Outside rolls, inner elbow and palm.
    rows=[socket]
    for k,(x,d,z,w,r,ang,n) in enumerate([
        (258,7,1067,101,137,53,12),(309,2,1010,118,128,43,10),
        (345,3,965,125,122,41,10),(361,3,944,107,108,40,10),
        (373,4,933,118,123,39,10),(399,7,909,122,122,39,10),
        (416,8,881,112,109,39,10),(408,9,884,86,85,39,10),
        (451,13,834,80,80,38,10),
        (469,15,815,95,95,37,10),(489,18,793,96,93,36,10),
        (517,25,742,87,82,30,10),(511,26,745,71,66,30,10),
        (529,35,709,65,65,24,10),(543,43,669,76,82,19,12),
        (550,62,610,68,93,10,12),(548,65,570,60,87,0,12),
        (530,76,532,49,79,-23,12),(513,77,515,30,65,-32,12)]):
        if k>=9:k+=1
        row=[]
        for j in range(n):
            a=2*pi*j/n
            sn=sin(a);cs=cos(a);A=radians(ang)
            if k>=15:sn=copysign(abs(sn)**.81,sn)
            off=w*sn
            dy=0
            if k==0:off*=1-.025*sn
            offset=[53,75,82,78,76,69,56,56,40,34,32,24,19,19,13,9,5,2,1,0][k]
            xpush=offset*(.55-.45*sn)
            if k<=7:off+=xpush*.41
            if k in [1,2,3]:dy=9*sin(3*a+k*2)
            if k in [4,5,6,7]:dy=6*cs
            if k in [11,12,13]:dy=-10*cs
            if k>=16:dy=-8*cs-8*abs(sn)+13*abs(cs)**3
            xx=x+off*cos(A)-dy*sin(A)+xpush*(.66 if k<=7 else 1)
            zz=z+off*sin(A)+dy*cos(A)-xpush*.09
            if k<=3:zz-=13*(1-sn**2)
            if k==1:xx-=6*sn
            if k==3:xx-=4*sn
            if k==0:zz+=6
            if k==0:
                zz-=32*max(0,sn)**2
                xx-=26*max(0,sn)**2
            if k==1:zz-=8*max(0,sn)
            dd=d+r*cs
            if k>=15:
                xx+=.18*r*cs
                dd-=.20*off
            wt=mix(upper,fore,[0,.03,.126,.19,.225,.378,.60,.6,.82,.92,1][min(k,10)])
            if k==0:wt=mix('chest',upper,.72+.03*sn)
            if k==1:wt={upper:.857,fore:.05,"chest":.093}
            if k>=11:wt=mix(fore,hand,[.13,.40,.443,.71,.94,1][min(k-11,5)])
            row.append(pt(s*xx,dd,zz,wt))
        rows.append(row)
    ts=[0,.074,.15,.205,.24,.26,.31,.357,.385,.445,.493,.532,.603,.63,.68,.747,.825,.89,.959,1]
    for i,(p,q) in enumerate(zip(rows,rows[1:])):
        join(name,line(p,ts[i],len(p)//2),line(q,ts[i+1],len(q)//2),lambda u:i in [15,16] and .25<u<.417)
    # Roll the deltoid into the coat and soften the crook of the elbow.
    relax(rows[0:5],[.27,.38,.35,.20,.07])
    relax(rows[0:5],[.16,.18,.24,.12,.08])
    relax(rows[15:],[.09,.22,.21,.12,.09])
    tip=tile('tips'+str(s),623 if s<0 else 707,822,74,53)
    fill(tip,disc(rows[-1],tip),pt(501*s,77,510,hand))
    # Thumb webbing into the palm
    edge=[rows[15][j] for j in (-1,-2,-3)]+[rows[16][-3]]+[rows[17][j] for j in (-3,-2,-1)]+[rows[16][-1]]
    name=tile('thumb'+str(s),623 if s<0 else 707,885,74,134)
    thumb=[edge]
    for k,(x,d,z,rad) in enumerate([(481,131,627,39),(462,150,599,37),(456,151,570,30)]):
        thumb.append([pt(s*(x+rad*cos(a*pi/4+1.35)),d+rad*sin(a*pi/4+1.35),z+7*sin(a*pi/4+1.35),hand) for a in range(8)])
    link(thumb,[0,.35,.7,.88],name)
    relax(thumb,[.16,.14,.07,.08])
    for i,j in enumerate(thumb[-1]):
        if i==0:pole=pt(459*s,149,550,hand)
        face(name,(j,i/8,.88),(thumb[-1][(i+1)%8],(i+1)/8,.88),(pole,.5,1))
def roll():
    name=tile('plan',791,822,144,197)
    rows=[]
    for i,(z,r) in enumerate([(919,39),(905,43),(788,42),(781,50),(728,51),(720,43),(591,41),(578,38)]):
        row=[]
        for j in range(8):
            a=j*pi/4
            x=169+.177*(z-760)+r*sin(a)*.985
            d=234-3.4*exp(-((z-752)/35)**2)-.154*(z-760)+max(0,(z-794)*.15)+max(0,(719-z)*.082)+r*cos(a)
            h=z+55-r*.165*sin(a)+.185*r*cos(a)
            row.append(pt(x,d,h,garment(816+(z-760)*.53)))
        rows.append(row)
    link(rows,[0,.05,.382,.411,.548,.585,.951,1],name,4)
    for j,row in enumerate([rows[0],rows[-1]]):
        n=tile('paper'+str(j),945,822+j*84,74,74)
        fill(n,disc(row,n),pt(*np.mean([V[i] for i in row],axis=0),garment(816+((919 if j==0 else 578)-760)*.53)))
