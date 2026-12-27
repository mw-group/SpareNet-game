"""Half-buried casts. Shapes are continuous skins cut on the street plane.
Coordinates local to each cast. UV landmarks are in the old paint chart's pixels."""
import numpy as np
from math import cos, sin, radians, pi
from sculpt import Surface, arc, dist

# Patches in the two lead ingots, the scratched lead wash and the dark pane.
INK=(580,484,611,505)
CONTACT=(832,980,888,992)
DARK=(60,964,102,993)
SHADE=(200,958,258,985)
MID=(542,932,642,977)
SOFT=(635,950,703,997)
BACK=(67,868,174,912)
PALE=(548,956,581,977)
RIM=(65,936,180,954)
BURNISH=(137,856,243,878)

def build(far):
    s=Surface('firstcasts',far)
    s.soft=set()
    s.wash={}
    for f,x,y,a in [(kettle,-.876,-.650,39), (hound,-.018,-.044,0), (chair,.972,.591,32)]:
        i=len(s.v)
        j=len(s.faces)
        f(s,far)
        c,d=cos(radians(a)),sin(radians(a))
        for k,(u,v,w) in enumerate(s.v[i:],i):
            if f==kettle:u,v=u*.964,v*.96
            if f==chair:u,v=u*.865,v*.743
            if f==hound:v*=.835
            s.v[k]=(x+c*u-d*v,y+d*u+c*v,w)
        if f!=chair:
            s.soft.update(range(j,len(s.faces)))
    return s

def panel(s,p,rect,axes=None):
    if axes is None:
        # Project onto the face plane. Long edge first, if not explicitly oriented.
        a=np.array(p)
        u=a[1]-a[0]
        u/=np.linalg.norm(u)
        n=np.cross(u,a[-1]-a[0])
        n/=np.linalg.norm(n)
        pts=a@np.array([u,np.cross(n,u)]).T
    else:
        pts=np.array(p)[:,axes]
    x,y,r,b=rect
    scale=min(np.abs([r-x,b-y])/np.maximum(.0000001,np.ptp(pts,axis=0)))
    uv=(pts-(pts.min(0)+pts.max(0))/2)*scale*np.sign([r-x,y-b])+[(x+r)/2,(y+b)/2]
    s.face(p,list(map(tuple,uv)))

def sew(s,row,nextrow,r):
    for i,rec in enumerate(r):
        a,b,c,d=row[i],row[i+1],nextrow[i+1],nextrow[i]
        p=[a,b,c,d]
        if a==d:p.pop()
        if b==c:p.pop(1)
        panel(s,p,rec)

def kettle(s,far):
    if far:return kettle_lod(s)
    # A full silhouette, a dark lower return, a light rolled shoulder.
    # The first and last pairs of the hoop are part of the shoulder.
    foot,belly,neck,lid=[arc(0,0,z,r,r,n,-.5) for z,r,n in
                          [(0,.215,10),(.091,.258,10),(.203,.225,10),(.259,.148,10)]]
    for i in range(10):
        j=(i+1)%10
        x=33+(i%5)*59
        s.face([foot[i],foot[j],belly[j],belly[i]],(x,958,x+59,1007))
        if i!=5:
            x=47+(i%5)*56
            s.face([belly[i],belly[j],neck[j],neck[i]],(x,865,x+56,913))
        if i not in (0,5):
            x=75+((i-1)%5)*46
            s.face([neck[i],neck[j],lid[j],lid[i]],(x,937,x+46,966))
    # A domed lid and stout central grip. A line of ink under the rim is on
    # the metal, so it reads even at grazing incidence.
    grip=arc(0,0,.291,.048,.048,5)
    crown=arc(0,0,.338,.055,.055,5)
    for i in range(5):
        a,b,c=lid[2*i],lid[2*i+1],lid[(2*i+2)%10]
        d,e=grip[(i+1)%5],grip[i]
        p=[b,c,d,e,a]
        s.face(p,[(129+156*x,333-156*y) for x,y,z in p])
        x=826+21*i
        s.face([e,d,crown[(i+1)%5],crown[i]],(x,819,x+21,846))
    s.cap(crown,(155,857,178,880))
    # Cast bow, triangular section. Open air through the entire hoop.
    rings=[[neck[0],neck[1],lid[1],lid[0]]]
    for i in range(1,8):
        a=pi*i/8
        def at(r,t):
            return (r*cos(a),t+.012*sin(a),.262+(r+.052)*sin(a))
        rings.append([at(.236,0),at(.177,.037),at(.177,-.037)])
    rings.append([neck[6],neck[5],lid[5],lid[6]])
    for i,(p,q) in enumerate(zip(rings,rings[1:])):
        # Open the first and last triangular sections into square sockets.
        if len(p)==4:
            a,b,c,d=p; e,f,g=q
            regions=[[a,b,e],[b,c,f,e],[c,d,g,f],[d,a,e,g]]
        elif len(q)==4:
            a,b,c,d=q; e,f,g=p
            regions=[[a,b,e],[b,c,f,e],[c,d,g,f],[d,a,e,g]]
        else:
            a,b,c=p;e,f,g=q
            regions=[[a,e,f,b],[b,f,g,c],[c,g,e,a]]
        for k,face in enumerate(regions):
            shade=([MID,RIM,DARK,RIM] if len(regions)==4 else [RIM,DARK,RIM])[k]
            panel(s,face,shade)
    # The spout is a continuation of a single missing belly panel.
    # A slight lift on the outer lip makes the pouring edge readable.
    base=[belly[5],belly[6],neck[6],neck[5]]
    def sp(a,z,w,b,h,t):
        return [(a,w,z),(a,-w,z),(b,-t,h),(b,t,h)]
    bend=sp(-.343,.152,.067,-.28,.236,.057)
    throat=sp(-.399,.279,.042,-.32,.303,.043)
    mouth=sp(-.50,.353,.047,-.372,.349,.04)
    for p,q in ((base,bend),(bend,throat),(throat,mouth)):
        for j,patch in enumerate([MID,DARK,BACK,PALE]):
            panel(s,[p[j-1],q[j-1],q[j],p[j]],patch)
    s.face(mouth,[(576,466),(600,466),(600,504),(576,504)])

def chair(s,far):
    if far:return chair_lod(s)
    # The back is a single perforated casting. Its stiles lean as a pair.
    def seat(x,y):return .273*(.28-x)+.235*(.15-y)
    def p(x,y,z):
        return (x+.19*z,y+.30*z,z)
    layers=[]
    for y in [.15,.24]:
        def base(x):return p(x,y,0 if x>0 and y>.2 else max(0,seat(x,y)))
        def q(x,h,dy=0):return p(x,y+dy,h-.225*x)
        a,b,c,d=map(base,[-.28,-.193,.193,.28])
        e,f=[q(x,.213) for x in [-.194,.194]]
        g,h=[q(x,.295) for x in [-.20,.20]]
        i,j=[q(x,.378,.008) for x in [-.202,.202]]
        k,l=[q(x,.368,.008) for x in [-.29,.29]]
        m,n=[q(x,.478,.005) for x in [-.30,.30]]
        mid=q(0,.512,.015)
        # Rail ends are continuous with the posts on both faces.
        for pts,r in (([a,b,e,k],DARK),([k,e,g],SHADE),([k,g,i],SHADE),
                      ([d,c,f,l],SHADE),([l,f,h],SHADE),([l,h,j],DARK)):
            panel(s,pts,(873,716,898,787),(0,2))
        s.face([e,f,h,g],(80,936,241,959))
        def crest(v):
            t=(v[0]-.19*v[2])/.3
            return (176+92*t,856+(.512-.034*abs(t)-.0675*t-v[2])*285)
        for u,v in [(k,i),(i,j),(j,l),(l,n),(m,k)]:
            pp=[u,v,mid]
            s.face(pp,[crest(pt) for pt in pp])

        layers.append([a,b,c,d,e,f,g,h,i,j,k,l,m,n,mid])
    A,B=layers
    for u,v,r in [(0,10,DARK),(10,12,DARK),(3,11,SHADE),(11,13,SHADE),
                  (12,14,BURNISH),(14,13,BURNISH),(1,4,DARK),(2,5,DARK),
                  (4,5,CONTACT),(6,7,RIM),(6,8,SHADE),(7,9,SHADE),(8,9,CONTACT)]:
        panel(s,[A[u],A[v],B[v],B[u]],r)
    # Seat and one exposed foot. The opposite front corner is in the ground.
    x1,x2=-.28,.28
    y1,y2=-.233,-.148
    a,b,c,d=A[:4]
    e,f,g,h=B[:4]
    def top(x):return p(x,y1,seat(x,y1))
    u,v=top(x1),top(x2)
    s.strip([u,v],[a,b,c,d],(536,929,642,995))
    s.face([b,c,g,f],(220,870,343,892))
    # Bevel of the front edge and bottom return into the paving.
    def underside(x,y):
        return p(x,y,max(0,seat(x,y)-.09001))
    j,k,l,m=[underside(x,y) for x,y in [(x1,y1),(-.193,y1),(-.193,y2),(x1,y2)]]
    w=underside(x2,y1)
    r=p(x1,.24,seat(x1,.24)-.09001)
    t=p(.28-(.09001+.235*.09)/.273,.24,0)
    s.strip([j,k,w],[u,v],(17,854,204,886))
    s.strip([j,m,r],[u,a],(107,938,231,968))
    s.face([w,v,d],( (75,978),(75,952),(187,978) ))
    panel(s,[m,l,r],DARK)
    panel(s,[l,k,w,t,r],(17,976,247,1007))
    panel(s,[e,a,r],DARK)
    panel(s,[r,t,g,f,e],SHADE)
    down=[p(x,y,0) for x,y in [(x1-.022,y1-.018),(-.19,y1-.018),(-.19,y2),(x1-.022,y2)]]
    s.belt(down,[j,k,l,m],[(783,714,810,752),DARK,SHADE,SHADE])

def hound(s,far):
    if far:return dog_lod(s)
    start=len(s.faces)
    shade={}
    def tone(row,values):shade.update(zip(row,values))
    # Head has its own frame. A slight turn tucks the dog's nose in towards
    # the curve of its tail. The top of the muzzle rests between both feet.
    def P(x,y,z):
        return (.235+.994*x+.11*y,.025-.11*x+.994*y,z*.95)
    def sym(v,m=None):
        return [P(*p) for p in v]+([P(0,*m)] if m else [])+[P(-x,y,z) for x,y,z in reversed(v)]
    collar=sym([(-.18,-.013,0),(-.181,-.005,.144),(-.113,.030,.238)],(.072,.267))

    # Each cross-section runs from the tucked belly, over the backbone,
    # then down the long uninterrupted outside curve.
    shoulder=[(-.017,-.104,0),(-.01,-.031,.112),(.008,.085,.22),(.175,.194,.259),
              (.293,.251,.211),(.373,.219,.123),(.384,.175,0)]
    spine=[(-.114,-.118,0),(-.092,-.082,.124),(-.093,.037,.221),(-.033,.18,.278),
           (.002,.317,.215),(.042,.366,.129),(.069,.37,0)]
    hip=[(-.242,-.153,0),(-.239,-.148,.111),(-.24,-.054,.236),(-.21,.091,.28),
         (-.208,.25,.224),(-.196,.33,.13),(-.188,.328,0)]
    side=[(-.445,-.095,0),(-.402,-.084,.118),(-.352,-.025,.205),(-.34,.064,.235),
          (-.333,.163,.186),(-.349,.227,.115),(-.337,.248,0)]
    rump=[(-.454,-.02,0),(-.431,.049,.13),(-.426,.13,0)]
    for j,(p,q) in enumerate(zip([collar,shoulder,spine,hip],[shoulder,spine,hip,side])):
        k=int(j==3)
        sew(s,p[k:],q[k:],[DARK,SOFT,PALE,MID,BACK,SHADE][k:])
    s.strip(rump[:2],side[:4],(88,946,128,993))
    s.strip(rump[1:],side[3:],(198,945,255,993))
    panel(s,rump,DARK)
    # Tail grows from one end of the flank and rolls around it, with
    # a tapered end aiming in towards the feet.
    # Flank to haunch, replacing the two floor-facing triangles of the hip.
    a=[side[0],side[1],hip[1],hip[0]]
    b=[(-.422,-.167,0),(-.42,-.145,.09),(-.319,-.192,.126),(-.232,-.201,0)]
    c=[(-.354,-.265,0),(-.353,-.248,.105),(-.28,-.229,.14),(-.187,-.205,0)]
    d=[(-.209,-.331,0),(-.216,-.306,.088),(-.193,-.24,.135),(-.151,-.175,0)]
    e=[(-.099,-.326,0),(-.098,-.31,.073),(-.106,-.258,.116),(-.113,-.193,0)]
    f=[(-.018,-.256,0),(-.044,-.247,.076),(-.071,-.169,0)]
    for z,w in zip([a,b,c,d],[b,c,d,e]):
        sew(s,z,w,[SHADE,SOFT,DARK])
    s.strip(e,f,(790,721,834,776))
    panel(s,f,SHADE)
    for row in (b,c,d,e):tone(row,[58,92,116,63])
    tone(f,[58,106,73])
    # Brow with broad swept ears. The dark inner planes are folds of the
    # same skin, continuing straight on into the ruff.
    cheek=sym([(-.174,-.065,0),(-.187,-.072,.12),(-.171,-.088,.207),
               (-.103,-.107,.273)],(-.089,.287))
    for u,v,k in ((collar,cheek,1),(collar[::-1],cheek[::-1],-1)):
        p,q,r,t=u[:4];a,b,c,d,e=v[:5]
        panel(s,[p,a,b,q],DARK)
        panel(s,[q,b,c],SHADE)
        tip=P(-.218*k,-.022,.371)
        rim=P(-.16*k,.023,.354)
        fold=P(-.181*k,-.079,.326)
        panel(s,[q,c,tip],DARK)
        panel(s,[tip,fold,c],SHADE)
        panel(s,[tip,rim,fold],BACK)
        panel(s,[tip,q,r],SHADE)
        panel(s,[tip,r,rim],DARK)
        panel(s,[rim,d,fold],CONTACT)
        panel(s,[fold,d,c],DARK)
        panel(s,[r,d,rim],SHADE)
        panel(s,[r,t,e,d],MID)
        tone([tip,fold,rim],[115,44,94])
    brow=sym([(-.148,-.153,0),(-.167,-.175,.088),(-.135,-.205,.164),(-.072,-.195,.223)],(-.19,.231))
    for u,v in ((cheek,brow),(cheek[::-1],brow[::-1])):
        sew(s,u,v,[DARK,SHADE,MID,SOFT])
    # Closed lids are taken from the ink line at the bottom of a bar of lead.
    bridge=sym([(-.133,-.24,0),(-.131,-.232,.071),(-.085,-.241,.093),(-.058,-.24,.172)],(-.24,.177))
    for u,v in ((brow,bridge),(brow[::-1],bridge[::-1])):
        sew(s,u[:3],v[:3],[DARK,MID])
        # Place the old ink seam across two triangles like a shut eyelid.
        for z,sign in ((v[2],-1),(u[3],1)):
            a,b,c=np.asarray([u[2],v[3],z])
            axis=(b-a)/np.linalg.norm(b-a)
            uv=(84+sign*387*np.linalg.norm(np.cross(axis,c-a)),655+387*np.dot(c-a,axis))
            s.face([u[2],v[3],z],[(84.5,655),(84,655+387*dist(u[2],v[3])),uv])
        panel(s,[u[3],u[4],v[4],v[3]],PALE)
    nose=sym([(-.062,-.319,.082),(-.048,-.36,.141)],(-.358,.157))
    for u,v in ((bridge,nose),(bridge[::-1],nose[::-1])):
        sew(s,u[2:],v,[PALE,PALE])
    chin=sym([(-.032,-.394,.096)])
    panel(s,[nose[0],nose[1],chin[0]],SHADE)
    panel(s,[nose[-1],nose[-2],chin[-1]],SHADE)
    panel(s,[*nose[1:4],chin[-1],chin[0]],INK)
    paws=sym([(-.128,-.394,0),(-.111,-.424,.056),(-.054,-.436,.071),(-.028,-.428,0)])
    for i,(u,v,n,h) in enumerate(((bridge,paws,nose,chin[0]),(bridge[::-1],paws[::-1],nose[::-1],chin[-1]))):
        panel(s,[v[0],u[0],u[1],v[1]],SHADE)
        panel(s,[v[1],u[1],u[2],n[0],v[2]],PALE)
        panel(s,[v[2],n[0],h],DARK)
        panel(s,v[:4],MID)
    notch=P(0,-.308,0)
    for n,z in [(chin[0],paws),(chin[1],paws[::-1])]:
        panel(s,[n,z[2],z[3],notch],DARK)
    panel(s,[chin[0],chin[1],notch],SHADE)
    tone(collar,[57,67,89,119,101,78,52])
    tone(shoulder,[53,76,111,132,101,83,52])
    tone(spine,[51,75,108,121,106,79,53])
    tone(hip,[59,85,115,129,103,80,56])
    tone(side,[60,82,101,109,91,77,57])
    tone(rump,[52,82,52])
    tone(cheek,[54,77,77,109,125,110,70,70,51])
    tone(brow,[52,98,96,118,145,118,94,94,50])
    tone(bridge,[63,82,103,109,131,106,103,84,62])
    tone(nose,[79,114,133,110,79])
    tone(paws,[67,110,132,78,78,132,110,67])
    shade={tuple(round(float(x),7) for x in p):v for p,v in shade.items()}
    keys=lambda row:set(tuple(round(float(x),7) for x in p) for p in row)
    for tri in range(start,len(s.faces)):
        pts=[s.v[i] for i,uv in s.faces[tri]]
        if all(p in shade for p in pts):
            if len(set(pts)&keys([brow[2],bridge[3],brow[-3],bridge[-4]]))==2:continue
            if all(p in keys(nose) for p in pts):continue
            if any(p in keys(nose) for p in pts) and any(p in keys(paws) for p in pts):continue
            s.wash[tri]={i:shade[s.v[i]] for i,uv in s.faces[tri]}

def low(s,verts,faces):
    for face,r in faces:
        p=[verts[i] for i in face]
        panel(s,p,r)

# The three distance shapes are fitted against the near silhouettes in
# profile, elevation, plan and the walk-up views. The hole in the kettle
# survives, and the two rails come from the rotated old-floor chair.
def kettle_lod(s):
    v=[(-0.1882, -0.1527, 0.0),
       (0.2066, -0.1764, 0.0),
       (0.2687, 0.0842, 0.0),
       (-0.1015, 0.2036, 0.0),
       (-0.0266, -0.2768, 0.1581),
       (0.0484, 0.2899, 0.1285),
       (-0.177, -0.032, 0.329),
       (0.149, -0.028, 0.327),
       (0.01, -0.028, 0.49),
       (-0.177, 0.032, 0.329),
       (0.149, 0.028, 0.327),
       (0.01, 0.028, 0.49),
       (-0.138, 0, 0.542),
       (0.169, 0.003, 0.542),
       (-0.508, 0.008, 0.37),
       (-0.248, 0, 0.251)]
    f=[]
    for i,j,k,l,m,n in [(0,1,4,6,7,8),(3,2,5,9,10,11)]:
        f+=[((i,j,k),(47,953,156,1005)),((i,k,l),(77,873,167,924)),((j,k,m),(191,871,333,919)),((l,m,k),(103,310,170,348)),
            ((i,l,15),(40,962,108,994)),((l,12,15),DARK),((l,n,12),MID),((j,m,13),(213,949,317,994)),((m,n,13),MID),((n,12,13),RIM)]
    f+=[((6,7,10,9),(249,856,327,878)),((6,8,11,9),DARK),((7,8,11,10),DARK),((13,1,2),(104,950,237,1002)),
        ((14,0,3),(206,944,366,1006)),((0,14,15),BACK),((3,14,15),SOFT)]
    low(s,v,f)

def dog_lod(s):
    v=[(-0.4871, -0.0861, 0.0),
       (-0.232, -0.3607, 0.0),
       (0.0058, -0.2517, 0.0),
       (0.3255, -0.3711, 0.0),
       (0.4096, 0.1897, 0.0),
       (-0.155, 0.3926, 0.0),
       (-0.3523, 0.1881, 0.2443),
       (0.162, 0.30, 0.267),
       (0.028, 0.01, 0.34),
       (0.419, -0.017, 0.348),
       (0.218, -0.3852, 0.1026),
       (-0.2636, -0.261, 0.1401)]
    f=[((0,1,11),DARK),((1,2,11),SHADE),((0,11,6),SOFT),((0,5,6),DARK),
       ((5,6,7),BACK),((4,5,7),SHADE),((4,7,9),SOFT),((4,9,10),MID),
       ((3,4,10),SHADE),((2,3,10),DARK),((2,10,8),BACK),((7,10,8),MID),
       ((7,10,9),MID),((2,8,11),SHADE),((6,7,8),SOFT),((6,8,11),MID)]
    tones=[62,57,55,57,54,58,123,113,105,99,68,115]
    for face,r in f:
        if 10 in face and 7 in face:
            uv={7:(138,304),8:(169,347),9:(169,347),10:(132,396)}
            s.face([v[i] for i in face],[uv[i] for i in face])
        elif 10 in face:
            # Register the very dark bottom of a bar on the tip of the nose.
            start=list(face).index(10)
            q=face[start:]+face[:start]
            a,b,c=[np.array(v[i]) for i in q]
            e=b-a;g=c-a
            axis=(e/np.linalg.norm(e)+g/np.linalg.norm(g))
            axis/=np.linalg.norm(axis)
            axis2=np.cross(axis,np.cross(e,g))
            axis2/=np.linalg.norm(axis2)
            pp=[a,b,c]
            s.face(pp,[(129+134*np.dot(k-a,axis2),396-130*np.dot(k-a,axis)) for k in pp])
        else:
            low(s,v,[(face,r)])
            s.wash[len(s.faces)-1]={s.vertex(v[i]):tones[i] for i in face}

def chair_lod(s):
    v=[(-0.3, -0.246, 0.0),
       (0.289, -0.183, 0.0),
       (0.289, 0.206, 0.0),
       (-0.252, 0.244, 0.0),
       (-0.228, -0.159, 0.244),
       (0.296, -0.212, 0.089),
       (-0.258, 0.2, 0.15),
       (-0.222, 0.348, 0.549),
       (0.404, 0.336, 0.411),
       (0.066, 0.426, 0.504)]
    f=[((0,1,5,4),(31,854,191,914)),((1,2,5),(44,961,98,996)),((0,3,6,4),(93,950,185,992)),((4,5,2,6),(602,934,719,1000)),
       ((6,7,8,2),MID),((3,7,9),SHADE),((3,9,2),SHADE),((9,8,2),SHADE),((7,8,9),BURNISH),((6,7,3),(163,958,247,985))]
    for face,r in f:
        if face in ((3,7,9),(3,9,2),(9,8,2)):
            tex={3:(342,293),7:(270,293),9:(270,250),8:(270,209),2:(342,209)}
            s.face([v[i] for i in face],[tex[i] for i in face])
        elif r==MID:
            s.face([v[i] for i in face],[(342,293),(270,293),(270,209),(342,209)])
        else:low(s,v,[(face,r)])
