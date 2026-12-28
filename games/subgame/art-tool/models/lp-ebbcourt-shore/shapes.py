from math import *
import random
import numpy as np
from mathutils import Vector as V
from layout import cells
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def begin():
    global P,F,UV
    P=[];F=[];UV=[]
    random.seed(47)
def pt(v):
    P.append(tuple(v));return len(P)-1
def face(ids,key,uv):
    a,b,w,h=cells[key]
    F.append(tuple(ids))
    UV.extend([((a+6+u*(w-12))/1024,1-(b+6+v*(h-12))/1024) for u,v in uv])
def quad(a,b,c,d,key,u=0,v=0,s=1,t=1,trans=False):
    q=[(u,v),(s,v),(s,t),(u,t)]
    face((a,b,c,d),key,[(v,u) for u,v in q] if trans else q)
def join(A,B,key,u=0,s=1,v=0,t=1,trans=False,closed=True):
    n=len(A)
    m=n if closed else n-1
    for i in range(m):
        j=(i+1)%n
        quad(A[i],B[i],B[j],A[j],key,u,v+(t-v)*i/m,s,v+(t-v)*(i+1)/m,trans)
def lid(ids,key='cut',a=0,scale=.95):
    face(ids,key,[(.5+scale*.5*cos(a+i*tau/len(ids)),.5+scale*.5*sin(a+i*tau/len(ids))) for i in range(len(ids))])
def basis(d):
    d=d.normalized()
    b=Z.cross(d) if abs(d.z)<.95 else X.copy()
    b.normalize()
    return b,d.cross(b).normalized()
def pole(A,B,r,key='log',end=None,n=8,caps='ab',bevel=0,lo=0,hi=1):
    A,B=V(A),V(B)
    b,c=basis(B-A)
    if end==None:end=r
    rings=[(0,r),(1,end)]
    if bevel:
        if 'b' in caps:rings[-1:]=[(1-bevel/(B-A).length,end),(1,end-bevel*.75)]
        if 'a' in caps:rings[:1]=[(0,r-bevel*.75),(bevel/(B-A).length,r)]
    last=None
    for k,R in rings:
        # seam toward underside or back
        ids=[pt(A.lerp(B,k)+R*(b*sin(i*tau/n)-c*cos(i*tau/n))) for i in range(n)]
        if last:
            join(last,ids,key,lo+(hi-lo)*prev,lo+(hi-lo)*k,trans=key in ('post','mast','cask'))
        elif 'a' in caps:lid(ids)
        last=ids;prev=k
    if 'b' in caps:lid(ids)
def beam(A,B,w,h,key='timber',side='timber',under='dark',caps='ab',bevel=.18,axis=None):
    A,B=V(A),V(B);b,c=basis(B-A)
    if axis!=None:b=V(axis).normalized();c=(B-A).normalized().cross(b).normalized()
    dw=min(w,h)*bevel
    profile=[(-w/2+dw,h/2),(w/2-dw,h/2),(w/2,h/2-dw),(w/2,-h/2),(-w/2,-h/2),(-w/2,h/2-dw)] if bevel else [(-w/2,h/2),(w/2,h/2),(w/2,-h/2),(-w/2,-h/2)]
    rings=[[pt(O+b*x+c*y) for x,y in profile] for O in (A,B)]
    if bevel:keys=[(key,0,1),(key,.12,.37),(side,.09,1),(under,0,1),(side,1,.08),(key,.4,.12)]
    else:keys=[(key,0,1),(side,0,1),(under,0,1),(side,1,0)]
    for j,(k,v,t) in enumerate(keys):
        if not k: continue
        a,d=rings;i=(j+1)%len(a)
        quad(a[j],d[j],d[i],a[i],k,0,v,1,t)
    for i in range(2):
        if 'ab'[i] in caps:face(rings[i],'timber',[(.5+x/w,.5-y/h) for x,y in profile])
def canoe(blue):
    hue='aqua' if blue else 'red'
    # Both carved ends emerge from the same bottom and sheer line.
    sections=[(0,.487,-.096,.628),(.5,.471,-.08,.638),(.99,.429,-.015,.664),(1.38,.364,.073,.70),(1.70,.284,.193,.756),(1.98,.191,.336,.839),(2.19,.106,.48,.964)]
    rings={}
    for side in (1,-1):
        last=None
        for k,(x,w,z,top) in enumerate(sections):
            if k==0 and side==-1:A=rings[0]
            else:
                h=top-z;f=min(.072,w*.41)
                pp=[(0,z),(.51*w,z+h*.089),(.824*w,z+h*.31),(.968*w,z+h*.63),(.945*w,top-.089),(w,top-.072),(w,top-.022),(w-.018,top),(w-f,top-.002),(w-f-.015,top-.043),((w-f-.018)*.95,z+h*.46),((w-f-.018)*.55,z+h*.25),(0,z+h*.24)]
                A=[[pt((x*side,y*sgn,b)) for y,b in pp] for sgn in (-1,1)]
                A[1][0]=A[0][0];A[1][-1]=A[0][-1]
                rings[side*k]=A
            if last:
                keys=[(hue,1,.887),(hue,.887,.649),(hue,.649,.293),(hue,.293,0),('dark',.72,.32),('cream',.78,.33),('cream',.33,.14),('cream',.17,.53),('rail',.29,1),('timber',.98,.03),('dark',0,1),('belly',.02,.97)]
                for a,b in zip(last,A):
                    for j,(key,v,t) in enumerate(keys):
                        quad(a[j],b[j],b[j+1],a[j+1],key,prev,v,x/2.349,t)
            last=A;prev=x/2.349
        a,b=A
        # solid return above the inner floor
        for j in (8,9,10):
            quad(a[j],b[j],b[j+1],a[j+1],'timber',0,(j-8)/4,1,(j-7)/4)
        face((a[11],b[11],a[12]),'timber',[(0,.75),(1,.75),(.5,1)])
        last=a[:9]+b[8:0:-1]
        for X1,W1,Z1,Z2,lean in [(2.423,.069,.738,1.025,-.124)]:
            new=[]
            for m,id in enumerate(last):
                X0,W0,H0=P[id];rat=(H0-P[last[0]][2])/(P[last[7]][2]-P[last[0]][2])
                new.append(pt((side*(X1+lean*rat+.036-.055*(1-rat)**5-.026*rat**8-(.027 if m in [8,9] else 0)),W1*W0/abs(P[last[5]][1]),Z1+rat*(Z2-Z1))))
            for j in range(len(last)):
                i=(j+1)%len(last)
                idx=min(j,16-j)
                key,v,t=keys[idx]
                if j>8:v,t=t,v
                if j==8:key='cream';v,t=.60,.27
                quad(last[j],new[j],new[i],last[i],key,prev,v,1,t)
            last=new
        # carry the rail and the pinstripe around each stem
        face((last[0],last[1],last[-1]),hue,[(.02,1),(.037,.887),(.003,.887)])
        for j in range(1,8):
            key,v,t=keys[j]
            quad(last[j],last[-j],last[-j-1],last[j+1],key,.002,v,.033,t)
    for x in (-.9,0,.9):
        w=.443 if x else .484
        beam((x,-w,.671),(x,w,.671),.249,.101,'rail',caps='ab')
    # continuous flared, spooned paddle, resting across three thwarts
    d=V((1,.214,.0002)).normalized();b,c=basis(d);o=V((-1.055,-.316,.748))
    A=None
    for l,w,h in [(0,.061,.021),(.096,.063,.025),(.165,.027,.028),(2.51,.028,.028),(2.66,.056,.026),(2.84,.118,.024),(3.04,.11,.02),(3.098,.061,.016)]:
        B=[pt(o+d*l+Z*(.128*max(0,l-2.18)**2)+b*(w*cos(i*tau/8))+c*(h*sin(i*tau/8)+.013*(l/3)**5*cos(i*tau/8)**2)) for i in range(8)]
        if A:join(A,B,'rail' if l<=2.66 else 'cream',prev/3.11,l/3.11)
        else:lid(B)
        prev=l;A=B
    lid(A)
def leaf(o,a,L,w,rise,drop,key,parts=14,twist=0,seed=0):
    d=V((cos(a),sin(a),0));b=Z.cross(d)
    A=None
    for i in range(parts+1):
        t=i/parts
        z=rise*sin(pi*t*.94)-drop*t**2
        center=V(o)+d*(L*t)+b*(L*.065*sin(pi*t)*sin(47*seed))+Z*z
        rad=w*(.10+.94*sin(pi*t**1.14)**.65)
        if i==parts:rad=.026
        thick=min(.072,.043*L)*(.33+.78*sin(pi*t))
        B=[]
        for j in range(4):
            side=[0,1,0,-1][j]
            if not side:
                B.append(pt(center+Z*(.55 if not j else -.55)*thick));continue
            cut=(i+int(seed)+(2 if side<0 else 0))%5==1 and 2<i<parts-1 and parts>7
            r=rad*(.34 if cut else 1+.078*sin(41*i+side*3+seed))
            along=(.36*r if not cut else .01)+(.068 if i>1 and i<parts-1 and parts>7 and (i+int(seed)+(2 if side<0 else 0))%5==0 else 0)
            B.append(pt(center+b*(r*side)+d*along+Z*r*(-.46-.22*t+side*twist*cos(pi*t))))
        if A:
            v=[.49,1,.49,0,.49]
            for j in range(4):
                k=(j+1)%4
                quad(A[j],B[j],B[k],A[k],key,(i-1)/parts,v[j],t,v[j+1])
        else:lid(B,key,0,.12)
        A=B
    lid(B,key,0,.26)
def palm(two):
    height=4.76 if two else 6.36
    dx=-1.04 if two else 1.59;dy=.283 if two else 0
    def trunk(t):
        return V((dx*(1.75*t*t-.75*t**3-.068*sin(pi*t)),dy*t-.332*sin(pi*t),-.32+(height+.32)*t))
    A=None
    for t,r in [(0,.35),(.041,.338),(.082,.266),(.155,.228),(.179,.234),(.185,.221),(.27,.205),(.336,.204),(.35,.188),(.424,.18),(.517,.186),(.525,.172),(.61,.169),(.702,.171),(.715,.156),(.8,.15),(.89,.139),(.95,.153),(.98,.221),(1.01,.188)]:
        o=trunk(t);d=(trunk(t+.001)-trunk(t-.001)).normalized()
        b=Y.cross(d).normalized();c=d.cross(b)
        B=[]
        for i in range(10):
            a=tau*i/10+.11
            B.append(pt(o+(sin(a)*b+cos(a)*c)*r*(1+.065*sin(4*a+.44)+(.14 if t<.083 else 0)*cos(5*a))))
        if A:join(A,B,'bark',prev/1.01,t/1.01)
        else:lid(B)
        prev=t;A=B
    lid(B,'shade',scale=.15)
    # tightly clustered fruit below the leaf bases
    o=trunk(1)
    for i in range(4):
        a=i*tau/4-.71+two*.53
        d=V((cos(a),sin(a),0))
        center=o+d*.279-Z*(.22+.09*(i%2))
        A=None
        for j,(z,r) in enumerate([(.238,.075),(.12,.195),(-.056,.214),(-.199,.148),(-.236,.063)]):
            B=[pt(center+d*(-z*.38)+Z*z+V((r*sin(k*tau/8),r*cos(k*tau/8),0))) for k in range(8)]
            if A:join(A,B,'nut',(j-1)/4,j/4,trans=True)
            else:lid(B,'nut',scale=.4)
            A=B
        lid(B,'cut',scale=.46)
    idx=len(P)
    for i in range(11):
        low=i<7
        a=(i*tau/7 if low else radians([28,125,222,285][i-7]))+(.52 if two else .064)
        L=(2.52 if low else 1.85)*(1+.066*sin(77*i)+.12*sin(a)**2)
        start=o+V((cos(a),sin(a),0))*(.131 if low else .068)+Z*(-.064 if low else .013)
        leaf(start,a,L,.47 if low else .43,.644+.14*sin(17*i) if low else 1.09+.065*cos(4*i),1.05+.31*cos(7.61*i) if low else .217+.15*sin(i*29),'shade' if low and i%3!=1 else 'leaf',13 if low else 12,.47*sin(i*21),i)

    # Match the old crown extents without moving the root
    lo,hi=([(-.7644,-2.3228),(3.9795,2.9983)],[(-3.3074,-2.6807),(1.2718,2.7251)])[two]
    verts=np.array(P[idx:]); d=verts[:,:2]-[dx,dy]
    verts[:,:2]=[dx,dy]+d*np.where(d<0,(lo-np.array([dx,dy]))/d.min(0),(hi-np.array([dx,dy]))/d.max(0))
    P[idx:]=verts.tolist()
def arch():
    # Inner and outer edge of each section, depth, sweep coordinate
    half=[(3.93,-3,8.33,-3,2.59,0),(3.45,-1.76,8.89,-2.1,2.93,.068),
          (3.16,-.63,9.26,-.68,3.18,.142),(3.25,-.15,9.08,.04,2.98,.192),
          (3.15,.16,9.37,.21,3.29,.225),(3.25,1.22,9.13,1.64,3.23,.297),
          (3.34,1.62,8.70,2.10,2.94,.339),(3.31,1.88,8.92,2.37,3.11,.355),
          (3.19,2.54,8.66,3.46,2.99,.431),(3.03,2.68,8.18,3.88,2.59,.468),
          (2.78,3.12,8.06,4.31,2.39,.50),(2.53,3.56,7.09,5.47,2.20,.584),
          (2.05,3.64,6.59,5.67,2.14,.618),(2.28,3.86,6.38,6.02,2.37,.664),
          (1.78,4.24,5.39,7.09,2.34,.743),(1.24,4.51,4.26,7.47,2.28,.805),
          (1.1,4.63,3.92,7.82,2.44,.843),(.81,4.77,2.04,8.09,2.23,.904),
          (0,5.01,0,8.26,2.04,1)]
    half=[f for i,f in enumerate(half) if i not in (1,6,9,12,16)]
    profile=[(0,0),(.045,-.58),(.186,-.92),(.383,-1),(.689,-.98),(.862,-.83),(.963,-.51),(1,0),(.91,.66),(.717,.967),(.39,1),(.12,.832),(.024,.495)]
    seq=[(k,-1) for k in range(len(half))]+[(k,1) for k in reversed(range(len(half)-1))]
    A=None
    for i,(k,sgn) in enumerate(seq):
        xi,zi,xo,zo,r,t=half[k]
        B=[]
        for j,(m,y) in enumerate(profile):
            h=sin(pi*t)
            q=tau*j/len(profile)
            shake=sin(q*3+i*.5)+.5*sin(q*5-i*.28)
            off=.13*sin(2*i+1.1*j)+.135*cos(3*q+i*.24)
            x=sgn*(xi+(xo-xi)*m)+(off+.24*(y+.28)*sin(i*.63))*min(1,6*(1-t))+.69*sin(7*t)*h
            z=zi+m*(zo-zi)+(.20*shake+.12*sin(q-i*.6)+.34*sgn*h if k>0 else 0)
            yy=r*y*(1+.047*shake)+.26*cos(t*11-2.5)+.13*sin(i*.58)-.26
            B.append(pt((x,yy,z)))
        if A:
            vv=[0,.075,.148,.215,.299,.37,.426,.5,.603,.692,.777,.867,.93,1]
            for j in range(len(B)):
                l=(j+1)%len(B)
                ids=[A[j],B[j],B[l],A[l]]
                def ink(n,t,v):
                    x,y,z=P[n]
                    u=min(1,max(0,(z+3-.061*x)/11.72))
                    return (.44*t+.56*u,v)
                face(ids,'stone',[ink(n,tt,vv[b]) for n,tt,b in zip(ids,[prev,t,t,prev],[j,j,j+1,j+1])])
        else:foot=B
        A=B;prev=t
    for ids in [foot,A]:
        face(ids,'stone',[(.074+.055*cos(i*tau/13),.39+.16*sin(i*tau/13)) for i in range(13)])
    # Fan the rosettes out from the actual crest of the eroded stone
    from mathutils.bvhtree import BVHTree
    bed=BVHTree.FromPolygons(P,F)
    def ground(x,y):
        p=bed.ray_cast(V((x,y,12)),-Z)[0]
        return p.z if p else 0.
    for k,(x,y,angles,L) in enumerate([(-4.18,-.47,[-205,-161,-110,-65,100],2.06),(-.42,-.62,[-160,-93,-35,36,115],2.18),(4.38,-.49,[-130,-84,-34,24,86],2.09)]):
        for j,ang in enumerate(angles):
            a=radians(ang);cx=cos(a);cy=sin(a)
            xx=x+.128*cx;yy=y+.128*cy
            z=ground(xx,yy)-.155
            le=L*(1+.137*cos(j*6.9+k))
            end=ground(xx+le*cx,yy+le*cy)
            drop=min(1.44,z-end+.075)
            leaf((xx,yy,z),a,le,.872,.876+.145*sin(j*21+k),drop,'shade' if (j+k)%2 else 'leaf',3,.284,j)
def pier():
    # A single notched deck, chipped edges and small offsets to the board ends
    A=None
    for i in range(20):
        x=-9.96+i*.996
        y1=-1.29+random.uniform(0,.071);y2=1.29-random.uniform(0,.07)
        key='deck2' if i%4 in (0,3) else 'deck'
        for j in range(3+(i==19)):
            dx=[0,.054,.937,.996][j];r=[.056,0,0,.056][j]
            a=x+dx;z=1.067+.016*sin(i*11)-r
            l=y1+r;h=y2-r
            B=[pt((a,b,c)) for b,c in [(l,.875),(l,z-.038),(l+.04,z),(h-.04,z),(h,z-.038),(h,.875)]]
            if A:
                for k in range(6):
                    a1=(k+1)%6
                    if k in (1,2,3):
                        u=[0,0,.023,.977,1]
                        quad(A[k],B[k],B[a1],A[a1],key,[.935,0,.065,.935][j],u[k],1 if j in (0,3) else (.065 if j==1 else .935),u[k+1],True)
                    elif k==5:quad(A[k],B[k],B[0],A[0],'dark',0,0,1,1,True)
                    else:quad(A[k],B[k],B[a1],A[a1],'timber',[.918,0,.08,.918][j],1 if k==0 else 0,[1,.08,.918,1][j],0 if k==0 else 1)
            else:lid(B,'timber')
            A=B
    lid(A,'timber')
    xx=[-9.22,-5.55,-1.82,1.85,5.59,9.27]
    for side in [-1,1]:
        y=side*1.08
        # bearers
        beam((-9.83,y,.747),(9.83,y,.747),.366,.256,None,'strake',bevel=0)
        for i,x in enumerate(xx):
            z=1.90-.034*(i%3)
            pole((x,y,.622),(x+.042*sin(7*i),y,-1.2),.18,'post',.168,n=6,caps='b',lo=.05)
            if side<0:
                pole((x,y,z),(x,y,.962),.173,'post',.179,n=7,caps='a',bevel=.041,hi=.40)
            for sign in [-1,1]:
                if 0<=i+sign<len(xx):
                    beam((x+.08*sign,y,-.025),(x+.987*sign,y,.694),.153,.141,'log','timber',caps='',bevel=0)
    for x1,x2 in zip(xx,xx[1:]):
        A=None
        for i in range(5):
            t=i/4;cx=x1+.16+(x2-x1-.32)*t
            z=1.674-.285*sin(pi*t)
            B=[pt((cx,-1.08+.053*cos(j*tau/5),z+.052*sin(j*tau/5))) for j in range(5)]
            if A:join(A,B,'line',(i-1)%2/2,((i-1)%2+1)/2)
            A=B
def band(A,B,key,v,t):
    n=len(A)-1;m=len(B)-1
    i=j=0
    while i<n or j<m:
        if (i+1)*m==(j+1)*n:
            face((A[i],A[i+1],B[j+1],B[j]),key,[(i/n,v),((i+1)/n,v),((j+1)/m,t),(j/m,t)])
            i+=1;j+=1
        elif (i+1)*m<(j+1)*n:
            face([A[i],A[i+1],B[j]],key,[(i/n,v),((i+1)/n,v),(j/m,t)])
            i+=1
        else:
            face([A[i],B[j+1],B[j]],key,[(i/n,v),((j+1)/m,t),(j/m,t)])
            j+=1
def hut():
    # crown and eaves sweep outward to the corners. One thick continuous roof
    def row(s,y,z,n,radius,cut=0):
        ids=[]
        for i in range(n+1):
            t=2*i/n-1
            rag=cut*((i%2)*(.94+.33*sin(i*23))+.23*sin(71*i))
            xx=t*radius
            zz=z+(.15+.27*y/2)*t**4+.024*sin(i*7+s*2)*sin(pi*t)
            ids.append(pt((xx,s*(y+rag*.62),zz-rag*.84)))
        return ids
    peak=row(0,0,4.737,8,2.895);valley=row(0,0,4.478,8,2.895)
    for s in (-1,1):
        rows=[peak,row(s,.52,4.206,8,3.025),row(s,.649,4.073,16,3.064,.058),
              row(s,.652,4,8,3.064),row(s,1.267,3.693,16,3.164,.091),
              row(s,1.26,3.599,8,3.164),row(s,1.903,3.296,32,3.273,.154),
              row(s,1.871,3.156,32,3.245,.15),row(s,1.478,3.19,8,3.141),valley]
        for i,(key,v,t) in enumerate([('roof',0,.26),('roof',.26,.319),('roof',.316,.383),('roof',.376,.631),('roof',.625,.695),('roof',.69,1),('roof',.965,.996),('timber',.74,1),('dark',.17,.92)]):
            band(rows[i],rows[i+1],key,v,t)
        for j in [0,-1]:
            ids=[a[j] for a in rows]
            face(ids,'timber',[(abs(P[n][1])/2.1,(5-P[n][2])*.49) for n in ids])
    for s in [-1,1]:
        for j in (-1,1):
            x=s*(2.729+.11*j)
            pole((x,j*.315,5.227),(x,-j*.272,4.372),.112,'mast',n=7,caps='ab',lo=.34,hi=1)
    # raised platform and apron
    beam((-2.677,0,1.016),(2.677,0,1.016),3.555,.235,'boards','timber')
    for y in (-1.37,1.37):
        beam((-2.605,y,.802),(2.605,y,.802),.275,.193,None,'dark',bevel=0)
        for x in (-2.245,0,2.245):
            pole((x,y,.714),(x+.048*sin(3*x),y,-.6),.136,'post',.194,7,'b')
            for sign in [-1,1]:
                if abs(x+sign)<2.3:
                    beam((x+.072*sign,y,.123),(x+.782*sign,y,.77),.146,.151,'timber','log',caps='',bevel=0)
        for x in (-2.245,2.245):
            pole((x,y,3.345),(x,y,1.1335),.151,'mast',.163,9,'a')
    # back wall, warm reflected light on the porch side
    front=[pt((x,-1.478,z)) for x,z in [(-2.20,3.398),(2.20,3.398),(2.20,1.134),(-2.20,1.134)]]
    back=[pt((x,-1.248,z)) for x,z in [(-2.20,3.398),(2.20,3.398),(2.20,1.134),(-2.20,1.134)]]
    quad(*front,'wall')
    quad(*back,'boards2')
    for k in [1,3]:
        l=(k+1)%4
        quad(front[k],front[l],back[l],back[k],'dark')
    # tie beams, ridge-end open trusses
    beam((-2.46,1.37,3.305),(2.46,1.37,3.305),.249,.214,'log','timber',bevel=0)
    for s in (-1,1):
        x=s*2.245
        beam((x,-1.37,3.25),(x,1.37,3.25),.18,.162,'timber','dark',caps='',bevel=0)
        pole((x,0,3.31),(x,0,4.612),.098,'log',n=6,caps='ab')
        for j in [-1,1]:
            beam((x,j*1.335,2.692),(x,j*.678,3.245),.133,.134,'log','timber',caps='',bevel=0)
    # service counter with undercut
    beam((-1.866,.926,1.514),(.853,.926,1.514),.537,.758,None,'boards2',None,bevel=0)
    beam((-1.973,.916,1.956),(.939,.916,1.956),.747,.136,'deck2','timber')
    # woven sun towel rolled over the public side of the counter
    A=None
    for y,z,t,a in [(.848,2.043,0,0),(1.246,2.043,.232,0),(1.307,2.018,.286,.73),(1.342,1.887,.41,1.47),(1.356,1.404,1,1.61)]:
        B=[]
        for x,dep in [(-.27,0),(0,.016),(.27,0),(.27,-.033),(0,-.017),(-.27,-.033)]:
            B.append(pt((-1.22+x+.037*t,y+dep*sin(a),z+dep*cos(a)+.058*x*t)))
        if A:
            for j in range(6):
                k=(j+1)%6
                if j in [0,1]:
                    quad(A[j],B[j],B[k],A[k],'sail',prev,1-j/2,t,1-(j+1)/2,True)
                elif j in (2,3,4,5):quad(A[j],B[j],B[k],A[k],'red',.02,.23,.15,.37)
        else:lid(B,'cream',scale=.2)
        A=B;prev=t
    lid(A,'red',scale=.17)
    # barrel staves and forged hoops are painted
    A=None
    for t,r in [(0,.335),(.067,.349),(.45,.415),(.732,.399),(1,.342)]:
        B=[pt((1.568+r*sin(i*tau/11),.609+r*cos(i*tau/11),2.046-.9125*t)) for i in range(11)]
        if A:join(A,B,'cask',prev,t,trans=True)
        else:lid(B,'cut')
        A=B;prev=t
    # forked canvas panels at the open side
    pole((-1.351,1.512,3.154),(1.351,1.512,3.154),.069,'rail',n=7)
    for j,key in enumerate(['first','second','third']):
        x=.808*(j-1)
        sets=[]
        for f in [-1,1]:
            Q=[pt((x+.315*k,1.558+f*.024+y,z)) for k,y,z in [(-1,0,3.147),(0,.02,3.147),(1,0,3.147),(-1,.051,2.211),(0,.112,2.374),(1,.044,2.211)]]
            for l in range(2):
                quad(Q[l],Q[l+1],Q[l+4],Q[l+3],key,1-.5*l,0,.5-.5*l,1)
            sets.append(Q)
        idx=[0,1,2,5,4,3,0]
        for a,b in zip(idx,idx[1:]):
            quad(sets[0][a],sets[0][b],sets[1][b],sets[1][a],key,.8,.36,.93,.74)
    # apron rail at the closed end, stringers and steps at the other
    pole((-2.243,-1.297,1.963),(-2.243,1.318,1.963),.087,'rail',n=6,caps='ab')
    for y in (-.061,.864):
        beam((2.546,y,.826),(3.818,y,-.223),.131,.191,'dark','timber',bevel=0)
    for i in range(4):
        x=2.872+i*.313;z=.817-.279*i
        beam((x,-.225,z),(x,1.025,z),.339,.139,'deck2' if i%2 else 'deck','timber')
def wreck():
    # Frame lines shared by the keel, futtocks and surviving strakes
    def frame(x):
        t=min(1,abs(x)/8.19)
        b=.04+1.22*t**2.65+.128*x/8.2
        h=3.44+1.44*t*t+.48*x/8.2+.23*sin(.89*x+.41)
        w=.395+2.737*(1-t**2.18)**.776
        return b,h,w
    def yz(x,v):
        b,h,w=frame(x)
        return w*(.518+.482*sin(1.53*v)),b+.46+(h-b-.46)*(.57*v+.43*v*v)
    xs=[-7.98]+[k*1.484 for k in range(-5,6)]+[7.96]
    A=None
    for i,x in enumerate(xs):
        b,h,w=frame(x)
        section=[(0,b-.183),(.205,b-.145),(.26,b+.012),(.425*w,b+.22),(.555*w,b+.57),(.49*w,b+.667),(.212*w,b+.412),(0,b+.374)]
        B=[[pt((x,y*s,z)) for y,z in section] for s in [-1,1]]
        B[1][0]=B[0][0];B[1][-1]=B[0][-1]
        if A:
            for old,new in zip(A,B):
                u=(i-1)%4/4
                for j,(key,v,t) in enumerate([('dark',1,.56),('dark',.82,.43),('keel',1,.55),('keel',.55,0),('timber',0,.32),('boards2',0,.74),('boards2',.74,1)]):
                    quad(old[j],new[j],new[j+1],old[j+1],key,u,v,u+.25,t)
        if i in [0,len(xs)-1]:
            lid(B[0]+B[1][-2:0:-1],'keel')
        A=B
    # Cut and intact ribs spring from the chine. Tangent of the curve
    # defines the inner edge of each bent timber.
    cuts=[.91,.98,.54,.92,.77,.66,.87,.33,.95,.72,1.02]
    for ii,x in enumerate(xs[1:-1]):
        for s in [-1,1]:
            length=cuts[ii] if s<0 else [1,.96,.95,.74,.98,.84,.67,1,.60,1,.92][ii]
            A=None
            for j,v in enumerate([-.053,.315*length,.663*length,length]):
                y,z=yz(x,v)
                dx=x*.013*v+sin(ii*13)*.107*v
                B=[]
                for k,(wx,off) in enumerate([(-1,0),(1,0),(1,1),(-1,1)]):
                    t=1-v
                    crack=.113*sin(7*x+k*5) if j==3 else 0
                    B.append(pt((x+dx+wx*(.149+.04*t),s*(y-(.162-.091*t)*off-.058*max(0,1-5*v)),z+.192*t*off+crack)))
                if A:
                    for k,key in enumerate(('timber','dark','log','timber')):
                        l=(k+1)%4
                        quad(A[k],B[k],B[l],A[l],key,prev,.18 if k==2 else .01,v/1.04,.83 if k==2 else 1)
                else:lid(B,'dark')
                A=B;prev=(.014 if j==0 else v)/1.04
            lid(B)
    # Long, twisting runs of planking end in splintered breaks; opposite
    # broadside stripped nearly bare as in the court backdrop.
    def board(s,a,b,v,h,key,damage):
        A=None
        xx=[a]+[x for x in xs if a+.43<x<b-.43]+[b]
        for i,x in enumerate(xx):
            B=[]
            for j,(dv,dep) in enumerate([(h,0),(-h,0),(-h,.167),(h,.167)]):
                dx=(.16 if i==0 else -.17 if i==len(xx)-1 else 0)
                crack=damage*dx*(1+sin(124*x+j*14))*(.25 if abs(x)>7.5 else 1)
                t=v+dv+.016*cos(x*.72+v*13)+.009*sin(x*3)
                y,z=yz(x,t)
                B.append(pt((x+crack,s*(y-.018+dep*(.60+.51*t)),z-dep*.96*(1-t))))
            if A:
                for k,ink in enumerate(['dark','dark',key,'rail' if v>.68 else 'log']):
                    l=(k+1)%4
                    u=(i-1)%3/3
                    quad(A[k],B[k],B[l],A[l],ink,u,1 if k==2 else 0,u+1/3,0 if k==2 else 1)
            else:lid(B,'timber')
            A=B
        lid(A,'timber')
    board(1,-7.96,7.96,.104,.101,'keel',0)
    board(1,-6.6,-1.03,.324,.105,'strake',1)
    board(1,.99,7.79,.354,.093,'strake',1)
    board(1,-7.93,-3.909,.548,.087,'strake',.6)
    board(1,-2.59,4.78,.596,.077,'strake',1)
    board(1,5.65,7.86,.579,.097,'strake',.7)
    board(1,-7.91,-4.98,.777,.07,'strake',.82)
    board(1,2.327,7.927,.782,.088,'strake',1)
    board(-1,-7.961,-4.14,.103,.10,'keel',.62)
    board(-1,1.97,7.92,.122,.109,'keel',.48)
    board(-1,-7.94,-5.17,.304,.091,'strake',.86)
    board(-1,3.73,7.88,.359,.089,'strake',1)
    board(-1,5.717,7.948,.58,.114,'strake',.43)
    # upright stem and sternpost
    for s in [-1,1]:
        A=None
        for i,(x,z,w,d) in enumerate([(7.82,1.17,.36,.304),(8.08,1.737,.403,.369),(8.332,2.85,.441,.269),(8.26,4.783 if s>0 else 3.617,.373,.214)]):
            B=[pt((s*(x+d*a),w*b,z+(.15*a if i==3 else 0))) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            if A:join(A,B,'log',(i-1)/3,i/3)
            else:lid(B,'keel')
            A=B
        lid(B)
    pole((8.07,0,2.845),(12.23,-.094,4.49),.254,'log',.071,8,'ab')
    # stepped mast, spar and broken late hanging rigging
    pole((-1.973,-.748,8.578),(-.42,-.355,.371),.149,'mast',.266,10,'a',.045,lo=.52,hi=1)
    pole((-4.164,-.885,6.413),(.81,-.894,7.254),.119,'log',.089,7)
    # billowing double-sided thick canvas, ragged foot
    A=None
    for i,depth in enumerate([2.23,2.01,1.42,1.32,1.67,1.82,1.246,1.554,2.66,2.076,2.33,1.675,1.813,1.11,1.337,1.239,1.85]):
        u=i/16
        B=[]
        for f in (-1,1):
            row=[]
            for k,q in enumerate([0,.755,depth]):
                fold=sin(7*pi*u+.6*q)
                x=-3.864+u*4.417+.209*q-.13*sin(q*2+u*2)*q
                y=-.965-.302*sin(1.13*q)-.129*q+fold*(.048+.067*q)+.024*f
                z=6.456+.749*u-q
                row.append(pt((x,y,z)))
            B.append(row)
        if A:
            for a,b in zip(A,B):
                quad(a[0],b[0],b[1],a[1],'sail',u-.0625,0,u,.325)
                face([a[1],b[1],b[2],a[2]],'sail',[(u-.0625,.325),(u,.325),(u,min(.998,.325*depth/.755)),(u-.0625,min(.998,.325*last/.755))])
            for k in (0,2):quad(A[0][k],B[0][k],B[1][k],A[1][k],'rail')
        if i in [0,16]:
            for k in range(2):quad(B[0][k],B[1][k],B[1][k+1],B[0][k+1],'rail')
        A=B;last=depth

    # Slack stays running down to the remaining posts
    for a,b,dip in [((-1.89,-.745,8.008),(-8.259,.087,3.341),.714),((-1.863,-.613,7.812),(8.213,.117,4.377),1.33)]:
        a,b=V(a),V(b);A=None
        l,m=basis(b-a)
        for i in range(8):
            t=i/7
            B=[pt(a.lerp(b,t)-Z*(dip*4*t*(1-t))+.043*(l*cos(j*pi*.5)+m*sin(j*pi*.5))) for j in range(4)]
            if A:join(A,B,'log',0,1)
            A=B
