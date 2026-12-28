"""Control cage for Gomu. Distances are in metres, Z up.
Each loft is an ordered sequence of edges. Windows cut into the cage are
stitched directly to the next loft, including the ears, shoulders and paws.
"""
from math import *
from mathutils import Vector
from collections import Counter
V=[];W=[];F=[];UV=[];T=[];A=[]
def pt(p,b=0):
    V.append(tuple(p))
    W.append({b:1.} if isinstance(b,int) else b)
    return len(V)-1
def face(ids,uv,k,attr=None):
    if not attr:attr=[(0.,0.)]*len(ids)
    # keep the shorter diagonal on curved patches
    def dist(a,b):return sum((x-y)**2 for x,y in zip(V[ids[a]],V[ids[b]]))
    idx=[(0,1,2)] if len(ids)==3 else ([(0,1,2),(0,2,3)] if dist(0,2)<=dist(1,3) else [(1,2,3),(1,3,0)])
    for indices in idx:
        F.append([ids[i] for i in indices])
        UV.append([uv[i] for i in indices])
        T.append(k)
        A.append([attr[i] for i in indices])
def quad(r,s,i,l,u,a,b,k,at=None):
    j=(i+1)%len(r)
    face([r[i],r[j],s[j],s[i]],[(l,a),(u,a),(u,b),(l,b)],k,at)
def strip(rows,rect,k,ts=None,us=None,skip=None,attr=None):
    n=len(rows[0]);x,y,r,t=rect
    if ts==None:ts=[i/(len(rows)-1) for i in range(len(rows))]
    if us==None:us=[i/n for i in range(n+1)]
    for h in range(len(rows)-1):
        for i in range(n):
            if skip and skip(h,i):continue
            a,b=[y+w*(t-y) for w in ts[h:h+2]]
            j=(i+1)%n
            l,u=[x+w*(r-x) for w in us[i:i+2]]
            at=[attr(h,i),attr(h,i+1),attr(h+1,i+1),attr(h+1,i)] if attr else None
            if type(rows[h+1])==int:
                face([rows[h][i],rows[h][j],rows[h+1]],[(l,a),(u,a),((l+u)/2,b)],k,at and at[:3])
            else:quad(rows[h],rows[h+1],i,l,u,a,b,k,at)
def window(rings,j,k,a,b):
    ls=[(j,i) for i in range(a,b)]+[(h,b) for h in range(j,k)]+[(k,i) for i in range(b,a,-1)]+[(h,a) for h in range(k,j,-1)]
    return [rings[h][i%len(rings[h])] for h,i in ls]
def disc(row,rect,k,center=None,plane=(0,1)):
    coords=[(V[i][plane[0]],V[i][plane[1]]) for i in row]
    x0,y0=map(min,zip(*coords));x1,y1=map(max,zip(*coords))
    a,b,c,d=rect
    def uv(i):
        x,y=[V[i][j] for j in plane]
        return (a+(x-x0)/(x1-x0)*(c-a),b+(y-y0)/(y1-y0)*(d-b))
    if center==None:center=pt([sum(V[i][j] for i in row)/len(row) for j in range(3)],W[row[0]])
    for i,j in zip(row,row[1:]+row[:1]):face([i,j,center],[uv(i),uv(j),uv(center)],k)
def polar(rows,k,rect,rad,offset=0):
    # round ears, with a recessed bowl
    x,y,r,t=rect
    n=len(rows[0])
    def uv(i,h):
        a=i*2*pi/n+offset
        return (x+(r-x)*(.5+.5*rad[h]*cos(a)),y+(t-y)*(.5+.5*rad[h]*sin(a)))
    for h in range(len(rows)-1):
        for i in range(n):
            ids=[rows[h][i],rows[h][(i+1)%n]]
            ids+= [rows[h+1]] if isinstance(rows[h+1],int) else [rows[h+1][(i+1)%n],rows[h+1][i]]
            face(ids,[uv(i,h),uv(i+1,h),uv(i+1,h+1),uv(i,h+1)],k,[(h,i),(h,i+1),(h+1,i+1),(h+1,i)])
def curve(a,p=1):return copysign(abs(a)**p,a)
def relax(ids,n,f=.48):
    ids=set(ids)
    adj={i:set() for i in ids}
    for row in F:
        for j in row:
            if j in ids:adj[j].update(row)
    for _ in range(n):
        new={}
        for i in ids:
            near=adj[i]-{i}
            new[i]=tuple(Vector(V[i]).lerp(sum((Vector(V[q]) for q in near),Vector())/len(near),f))
        for i in ids:V[i]=new[i]
def head():
    # z, width, fore depth, aft depth, nose and cheek profile
    levels=[
    (1.006,.146,.133,.130,[0]),(1.036,.207,.202,.178,[.009]),
    (1.074,.263,.239,.218,[.018,.017,.012,.005]),
    (1.114,.299,.261,.243,[.012,.011,.016,.014,.01,.006]),
    (1.158,.317,.272,.264,[.042,.053,.049,.024,.013,.01]),
    (1.187,.329,.277,.273,[.068,.061,.046,.019,.01,.009]),
    (1.220,.333,.278,.279,[.063,.052,.028,.009,.003,.003]),
    (1.251,.32,.278,.278,[.021,.015,.002,-.002,-.003]),
    (1.31,.308,.277,.27,[.002,0,-.004,-.005,-.006]),
    (1.378,.288,.257,.248,[0]),
    (1.445,.25,.224,.213,[0]),
    (1.498,.188,.174,.164,[0]),
    (1.533,.109,.1,.1,[0])]
    angles=[0,6,12,18,26,36,48,61,75,90,105,120,134,147,159,170,180]
    # Both ends of the head unwrap meet behind the neck.
    rows=[]
    for h,(z,w,f,d,delta) in enumerate(levels):
        row=[]
        for i in range(-16,16):
            j=abs(i);a=copysign(radians(angles[j]),i)
            if h>=9:a+=(i*pi/16-a)*min(1,(h-8)/3)
            cx=.243
            x=w*sin(a)
            y=cx-(f if cos(a)>0 else d)*cos(a) - (delta[j] if j<len(delta) else 0.)
            zz=z
            if h in [3,4,5,6,7] and j in [6,7,8,9]:
                x+=copysign([.007,.002,-.002,.002,.003][h-3]*sin(a)**2,i)
                zz+=.012*cos(2*(a-pi/2))
            if h in [4,5] and j==0:zz+=.007
            if h==2 and j<3:zz-=.003*(3-j)
            if h>=10 and j<=4:zz-=.014*(1-j/5)
            row.append(pt((x,y,zz),{1:.32,2:.68} if h==0 else ({1:.10,2:.9} if h==1 else 2)))
        rows.append(row)
    rows.append(pt((0,.24,1.552),2))
    def omit(h,i):
        return 9<=h<11 and (24<=i<27 or 5<=i<8) or 10<=h<12 and 12<=i<20
    strip(rows,(6,6,1018,308),'head',[(l[0]-1.006)/.546 for l in levels]+[1],skip=omit)
    for sign in [-1,1]:
        # base edge runs up from front-low to rear-low to rear-high to front-high
        ids=window(rows,9,11,24,27) if sign>0 else window(rows,9,11,5,8)
        if sign<0:ids=ids[3::-1]+ids[:3:-1]
        # bell shaped pinnae turn forwards. Basis relative to outward ear axis
        ear=[ids]
        for dc,yc,ru,rv,tilt in [
            (.051,.309,.067,.049,.08),
            (.092,.333,.086,.056,.69),
            (.119,.29,.104,.072,1.16),
            (.127,.25,.111,.091,1.26),
            (.126,.211,.096,.079,1.32),
            (.12,.196,.063,.053,1.41),
            (.12,.22,.049,.041,1.41)]:
            ring=[]
            for i in range(10):
                a=(i-1.5)*pi/5
                u=-cos(a)*ru;v=sin(a)*rv
                d=dc+sin(tilt)*v
                d+=.013*max(0,-v/.08)**1.5
                ring.append(pt((sign*(.202+d*.74-u*.673),yc+cos(tilt)*v,1.413+d*.673+u*.74),2))
            ear.append(ring)
        ear.append(pt((sign*.286,.24,1.49),2))
        polar(ear,'ear',(138 if sign<0 else 274,910,262 if sign<0 else 398,1018),[1,.92,.82,.70,.60,.49,.35,.23,0])
        relax(ids+ear[1]+ear[2],3,.38)
        close=[i for ring in ear[1:6] for i in (ring[-2],ring[-1],ring[0])]
        relax(ids+close,3,.34)
        for h,ring in enumerate(ear[1:-1]):
            for j in ring:
                x,y,z=V[j]
                off=(x*sign-.29)
                amt=[.3,.52,.9,1,1,1,1][h]
                V[j]=((x*sign+amt*(.15*off-.015))*sign,y, z+amt*(.08*(z-1.49)-.006-.1*off))
        x,y,z=V[ear[-1]]
        V[ear[-1]]=(x-sign*.016,y,z-.006)
        for j in ids+close+ear[1]:
            x,y,z=V[j]
            V[j]=(x-sign*.011,y,z-.006)
        relax(ids+close+ear[1]+ear[2],6,.45)
    # Swept crest emerges directly from the crown
    ids=window(rows,10,12,12,20)
    curls=[ids]
    for h,(x,y,z,dx,dy,dz,lean) in enumerate([
       (-.014,.088,1.487,.143,.088,.064,-.10),
       (.003,.100,1.536,.125,.09,.066,-.35),
       (.014,.114,1.574,.09,.066,.044,-.43),
]):
        ring=[]
        for i in range(20):
            a=(i-4)*pi/10
            fluting=1+.044*cos(5*a+.35*h)
            ring.append(pt((x+dx*sin(a)*fluting,y-dy*cos(a)*fluting,z+dz*(lean*sin(a)-.61*cos(a))*fluting),2))
        curls.append(ring)
    curls.append(pt((-.003,.127,1.599),2))
    strip(curls,(848,636,1018,746),'tuft',attr=lambda h,i:(h,i))
    relax(ids+curls[1],3,.35)
    relax(curls[2]+curls[3],1,.35)
    for v,(x,y,z) in enumerate(V):
        amt=min(1,max(0,(z-1.02)/.21))
        y-=amt*(.013+.078*max(0,y-.10))
        x*=1-.04*amt-.052*max(0,min(1,(z-1.418)*11))
        if z<1.38 and y>.235:
            x*=1-.15*min(1,(y-.235)/.19)*max(0,min(1,(z-1)/.2,(1.38-z)/.09))
        # Soften the flare of the ears in the frontal projection.
        ax=abs(x)
        dx=ax-.254;dz=z-1.484
        field=min(1,max(0,(.213-hypot(dx,dz))/.109))*min(1,max(0,(y-.061)/.1))
        d=(dx+dz)*.5;u=(dx-dz)*.5
        ax+=field*(.30*d-.16*u-.016)
        # Round the cap up to the ear sockets
        z+=min(.019,max(0,(ax-.095)*.2))*max(0,min(1,(z-1.33)/.11))*max(0,min(1,(1.55-z)/.08))*(1-.7*field)
        if y>.11 and abs(x)>.085:
            ax+=.014*min(1,(ax-.07)/.084)*max(0,1-abs(1.407-z)/.12)
        z+=field*(.30*d+.16*u+.003)
        soft=exp(-((z-1.217)/.151)**2)
        turned=max(0,min(1,(y-.162)/.129))
        ax-=.027*soft*turned*min(1,ax/.22)
        y-=.017*soft*max(0,min(1,(y-.033)/.232))
        V[v]=(copysign(ax,x),y,z)
    return rows[0]
def driver():
    neck=head()
    # shoulder apertures are 2 columns by 3 courses
    levels=[(.51,.109,.11),(.563,.195,.181),(.655,.26,.212),(.737,.269,.229),(.808,.249,.232),
            (.872,.237,.23),(.929,.222,.213),(.961,.187,.16)]
    body=[]
    for h,(z,w,r) in enumerate(levels):
        row=[]
        for i in range(16):
            a=(i-8)*pi/8
            xx=w*sin(a);yy=.244-r*cos(a)
            if h in [4,5,6,7] and abs(i-8)==4:yy-=.031
            if h in [4,5,6,7] and abs(i-8)==5:yy-=.034
            if h==4 and abs(i-8)==3:yy-=.019
            wgt=.32 if h==7 else 0
            row.append(pt((xx,yy,z),{1:1-wgt,2:wgt} if wgt else 1))
        body.append(row)
    for h,wgt in enumerate([.62,.56,.49,.34,.19,.06]):
        for j in body[h]:W[j]={0:wgt,1:1-wgt}
    strip(body,(376,650,836,730),'coat',skip=lambda h,i:h>=4 and (3<=i<5 or 11<=i<13))
    # join 16 edges to 32 around collar
    for i in range(16):
        a,b=body[-1][i],body[-1][(i+1)%16]
        c,d,e=[neck[(i*2+j)%32] for j in [2,1,0]]
        u=376+460*i/16;du=460/16
        for ids,uv in [([a,b,d],[(u,730),(u+du,730),(u+du/2,746)]),([a,d,e],[(u,730),(u+du/2,746),(u,746)]),([b,c,d],[(u+du,730),(u+du,746),(u+du/2,746)])]:face(ids,uv,'coat')
    v=pt((0,.245,.5),{0:.62,1:.38})
    for i in range(16):
        u=376+460*i/16
        face([body[0][i],body[0][(i+1)%16],v],[(u,650),(u+460/16,650),(u+230/16,636)],'coat')
    for sign in [-1,1]:
        ids=window(body,4,7,11,13) if sign>0 else window(body,4,7,3,5)
        if sign<0:ids=ids[2::-1]+ids[:2:-1]
        limb=[ids]
        # shoulder, crook, elbow, wrist, rolled-in knuckles.
        for h,(x,y,z,rad,rv,phi,slope,wt) in enumerate([
            (.302,.19,.88,.102,.102,66,-15,.53),(.333,.137,.845,.085,.094,33,-24,.81),
            (.343,.07,.842,.079,.081,11,-28,1),(.34,.005,.83,.082,.081,-4,-9,1),
            (.332,-.055,.821,.078,.078,-23,6,1),(.31,-.107,.819,.071,.074,-40,12,1),
            (.29,-.121,.833,.061,.064,-57,12,1),(.241,-.168,.828,.074,.081,-58,10,1),
            (.222,-.196,.836,.078,.086,-66,8,1),(.203,-.226,.833,.068,.08,-59,2,1),
            (.177,-.254,.823,.050,.069,-55,0,1),(.146,-.267,.818,.034,.053,-75,0,1)]):
            ring=[]
            ph,sl=map(radians,[phi,slope])
            for i in range(10):
                a=(i-1)*pi/5
                u=curve(sin(a),.83 if h>=8 else 1)
                v=-curve(cos(a),.9 if h>=8 else 1)
                # cross axis points outwards at the elbow and forwards at the finger tips
                dx=rad*u*cos(ph)-rv*v*sin(sl)*sin(ph)
                dy=rad*u*sin(ph)+rv*v*sin(sl)*cos(ph)
                dz=rv*v*cos(sl)
                if h>=7:
                    # Fingers in the local frame of the inclined rim, with a concave grip.
                    xc,dc,off,span,depth,tilt=[
                        (.269,.06,.012,.068,.047,-65),
                        (.249,.051,.014,.079,.063,-78),
                        (.224,.045,.020,.078,.06,-85),
                        (.201,.048,.031,.071,.047,-90),
                        (.173,.053,.033,.064,.035,-94)][h-7]
                    q=off+v*span
                    t=radians(tilt)
                    xx=xc+depth*u*cos(t)-.27*q
                    if h>=9:
                        xx+=[.006,.011,.015][h-9]*max(0,.27-.72*v-.37*u)
                    dd=dc+depth*u*sin(t)
                    yy=-.20-.64*q+.768*dd
                    zz=.835+.768*q+.64*dd
                    if h==7:
                        xx=.6*xx+.4*(x+dx);yy=.6*yy+.4*(y+dy);zz=.6*zz+.4*(z+dz)
                    x1,y1,z1=xx,yy,zz
                else:x1,y1,z1=x+dx,y+dy,z+dz
                ring.append(pt((sign*x1,y1,z1),{1:1-wt,3+(sign>0):wt} if wt<1 else 3+(sign>0)))
            limb.append(ring)
        limb.append(pt((.141*sign,-.19,.903),3+(sign>0)))
        strip(limb,(376 if sign<0 else 648,758,636 if sign<0 else 908,887),'arm',attr=lambda h,i:(h,i))
        relax(ids+limb[1]+limb[2],3,.40)
        for idx in ids:
            x,y,z=V[idx]
            wt=.177 if z>.932 else .32
            W[idx]={1:1-wt,3+(sign>0):wt}
        relax(limb[7]+limb[8]+limb[9],2,.35)
        relax(limb[11]+limb[12],1,.17)
        relax([r[i] for r in limb[6:11] for i in (7,8,9,0)],4,.41)
        relax(limb[3]+limb[4]+limb[5]+limb[6],1,.22)
def clean():
    from collections import defaultdict
    E=defaultdict(list)
    for i,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]):E[min(a,b),max(a,b)].append((i,a<b))
    print('edges',Counter(map(len,E.values())))
    flip={};parts=[]
    for i in range(len(F)):
        if i in flip:continue
        flip[i]=False;queue=[i];parts.append(queue)
        for q in queue:
            f=F[q]
            for a,b in zip(f,f[1:]+f[:1]):
                for j,way in E[min(a,b),max(a,b)]:
                    if j!=q and j not in flip:
                        flip[j]=flip[q]^(way==(a<b));queue.append(j)
        vol=sum((-1 if flip[j] else 1)*Vector(V[F[j][0]]).dot(Vector(V[F[j][1]]).cross(Vector(V[F[j][2]]))) for j in queue)
        if vol<0:
            for j in queue:flip[j]=not flip[j]
    for i,b in flip.items():
        if b:
            for l in [F,UV,A]:l[i].reverse()
    print('pieces',len(parts),'tris',len(F),Counter(T))
    used=sorted(set(i for f in F for i in f))
    ind={j:i for i,j in enumerate(used)}
    V[:]=[V[j] for j in used];W[:]=[W[j] for j in used]
    F[:]=[[ind[j] for j in f] for f in F]
def diagnose(v=None,verbose=0):
    from mathutils.bvhtree import BVHTree
    verts=V if v is None else v
    bvh=BVHTree.FromPolygons(verts,F,all_triangles=True)
    overlap=[(i,j)for i,j in bvh.overlap(bvh) if i<j and not set(F[i])&set(F[j])]
    if v==None:print('contacts',Counter((T[i],T[j]) for i,j in overlap))
    for i,j in overlap[:verbose]:
        print(i,j,T[i],T[j],*(tuple(round(sum(verts[a][b] for a in F[k])/3,3) for b in range(3)) for k in [i,j]))
    return overlap
def perimeter(z,w,f,b,rad,flare=0):
    ring=[]
    for side in [1,-1]:
        y0,y1=(f,b) if side==1 else (-b,-f)
        wr=w+flare
        ring.append(pt((-side*(wr-rad),side*y0,z)))
        for i in range(4):
            a=i*pi/6
            ring.append(pt((side*(wr-rad+rad*sin(a)),side*(y0+rad-rad*cos(a)),z)))
        for o in (-1,1):
            ring.append(pt((side*w,side*((y0+y1)*.5+(y1-y0)*min(.365,.49-(rad+.02)/(y1-y0))*o),z)))
        for i in range(3):
            a=i*pi/6
            ring.append(pt((side*(wr-rad+rad*cos(a)),side*(y1-rad+rad*sin(a)),z)))
    return ring
def machine():
    rows=[perimeter(*a) for a in [
      (.22998046875,.396,-.817,.817,.052,.065),
      (.248,.423,-.852,.852,.049,.079),
      (.274,.432,-.86,.86,.044,.08314),
      (.325,.432,-.86,.86,.044,.08314),
      (.343,.419,-.845,.845,.048,.077),
      (.352,.403,-.804,.804,.052,.052),
      (.362,.436,-.692,.60,.075),
      (.373,.48,-.716,.614,.065),
      (.396,.496,-.728,.627,.065),
      (.423,.5,-.73,.63,.065),
      (.61,.50,-.73,.63,.065),
      (.648,.494,-.724,.624,.065),
      (.672,.467,-.711,.612,.058),
      (.68,.436,-.688,.605,.052)]]
    ts=[0,7,15,33,42,48,54,59,66,74,137,150,160,166]
    us=[0,362,378,394,410,460,916,966,982,998,1012]
    for j in range(2):
        for h in range(len(rows)-1):
            for i in range(10):
                quad(rows[h],rows[h+1],i+j*10,6+us[i],6+us[i+1],320+158*j+ts[h]*146/166,320+158*j+ts[h+1]*146/166,'wall')
    disc(rows[0],(6,911,125,1018),'sole')
    # Flat upper edge, lip and deep seat opening. Chart in XY with the Y axis across the atlas.
    lid=[rows[-1],perimeter(.68,.34,-.108,.502,.139),perimeter(.655,.323,-.088,.496,.136),perimeter(.613,.319,-.082,.493,.131),perimeter(.49,.30,-.066,.49,.127)]
    def liduv(i,h):
        x,y,_=V[i]
        return (185.5+(y+.047)*(277 if h==0 else [0,277,255,227,180][h]),767.5+x*[300,300,278,240,190][h])
    global upper
    upper=lid[:2]
    for h,(a,b) in enumerate(zip(lid,lid[1:])):
        if h==0:continue
        for i in range(20):
            j=(i+1)%20
            face([a[i],a[j],b[j],b[i]],[liduv(a[i],h),liduv(a[j],h),liduv(b[j],h+1),liduv(b[i],h+1)],'deck')
    center=pt((0,.234,.494))
    for i in range(20):
        a,b=lid[-1][i],lid[-1][(i+1)%20]
        face([a,b,center],[liduv(a,4),liduv(b,4),liduv(center,4)],'deck')
def matches():
    for j in range(5):
        n=8
        s=j-2
        origin=Vector((.13*s,.553,.68))
        dest=Vector((.149*s,[.834,.811,.775,.823,.78][j],[1.04,1.061,1.081,1.054,1.073][j]))
        d=(dest-origin).normalized()
        v=d.cross(Vector((1,0,0))).normalized()
        u=v.cross(d)
        rows=[]
        for h,(t,r,p) in enumerate([(-1,.033,.57),(-.088,.033,.57),(-.066,.046,.84),(-.027,.057,1),(.022,.059,1),(.06,.044,1)]):
            ring=[]
            for i in range(n):
                a=i*2*pi/n-pi*.5
                vec=r*(curve(cos(a),p)*u+curve(sin(a),p)*v)
                vec=dest+d*t+vec if h else origin+vec-d*(vec.z/d.z)
                if h==0:vec.z=.68
                ring.append(pt(vec))
            rows.append(ring)
        rows.append(pt(dest+.084*d))
        upper.append(rows[0])
        strip(rows,(410+80*j,899,478+80*j,1018),'match',ts=[0,.46,.53,.66,.79,.91,1],attr=lambda h,i:(h,i))
def steering():
    # Rim and spoked hub built in a common tilted frame.
    X=Vector((1,0,0));D=Vector((0,.768,.64));U=Vector((0,-.64,.768))
    C=Vector((0,-.20,.835))
    def spoke(a):return X*cos(a)+U*sin(a)
    n=18
    ring=[]
    for j in range(6):
        row=[]
        for i in range(n):
            a=pi*2*i/n+pi/2+radians([0,-9,-4,0,4,9][i%6])*(1 if 2<=j<=4 else .1)
            b=j*pi/3
            row.append(pt(C+spoke(a)*(.151+.022*cos(b))+D*(.022*sin(b))))
        ring.append(row)
    strip(ring+[ring[0]],(810,899,1018,944),'wheel',skip=lambda h,i:h in [2,3] and i%6 in (5,0))
    # Three spokes, each spans a rim window and the corresponding edge of the boss
    hub=[]
    for r,d in [(.028,-.232),(.028,-.049),(.045,-.025),(.044,.006),(.035,.023)]:
        row=[]
        for i in range(9):
            a=pi/2+(i-1)*2*pi/9
            p=C+D*d+spoke(a)*r
            if d<-.2:p+=D*((.68-p.z)/D.z)
            row.append(pt(p))
        hub.append(row)
    upper.append(hub[0])
    strip(hub,(810,956,900,1018),'hub',ts=[0,.35,.56,.81,1.],skip=lambda h,i:h in (1,2) and i%3!=2)
    disc(hub[-1],(913,956,964,1018),'cap',plane=(0,2))
    for i in range(3):
        a=window(ring,2,4,i*6-1,i*6+1)
        b=window(hub,1,3,i*3,i*3+2)
        # same tangent at hub and rim. register the face toward the driver
        b=[b[(6-j)%8] for j in range(8)]
        strip([a,b],(920+i*36,758,944+i*36,887),'spoke')
def kart():
    machine();matches();steering()
    # All sockets terminate at actual holes in the top of the box.
    from mathutils.geometry import delaunay_2d_cdt
    indices=[i for row in upper for i in row]
    coords=[Vector(V[i][:2]) for i in indices]
    def poly(row):return [indices.index(i) for i in row]
    loops=list(map(poly,upper))
    edges=[(a,b) for row in loops for a,b in zip(row,row[1:]+row[:1])]
    _,_,tris,mapping,_,origin=delaunay_2d_cdt(coords,edges,[],0,.0000001)
    def inside(row,p):
        return all((coords[b]-coords[a]).cross(p-coords[a])>=0 for a,b in zip(row,row[1:]+row[:1])) or all((coords[b]-coords[a]).cross(p-coords[a])<=0 for a,b in zip(row,row[1:]+row[:1]))
    for tri,zone in zip(tris,origin):
        p=sum((coords[mapping[i][0]] for i in tri),Vector((0.,0.)))/3
        if not any(inside(q,p) for q in loops[1:]):
            ids=[indices[mapping[i][0]] for i in tri]
            face(ids,[(185.5+(V[i][1]+.047)*277,767.5+V[i][0]*300) for i in ids],'deck')
    top=max(p[2] for p in V)
    print('height max before adjustment',top)
    for i,(x,y,z) in enumerate(V):
        if z>1.45:z=1.45+(z-1.45)*(.14912109375/(top-1.45))
        if W[i].get(0,0)==1:
            x*=.51513671875/.51514
            y*=.904296875/.9054758548736572 if y>=0 else .85986328125/.86
        V[i]=(x,y,z)
