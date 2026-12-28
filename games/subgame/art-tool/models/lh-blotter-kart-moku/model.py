"""Moku control cage. Dimensions in millimetres. Each patch shares vertices
at the garment, shoulder, wrist, steering column and bodywork transitions.
UV chart coordinates are texels, measured from the lower left.
"""
from math import *
import mathutils
from mathutils import Vector
from collections import Counter
import numpy as np
V=[];W=[];F=[];UV=[];ID=[];extra=[]
def v(x,y,z,w='cart',a=0,b=0,c=0):
    V.append((x,y,z));extra.append((a,b,c));W.append({w:1} if isinstance(w,str) else w)
    return len(V)-1
def mix(a,b,t):return a+(b-a)*t
def pair(a,b,t):return {a:1-t,b:t}
def tile(r,x,y):
    return (r[0]+r[2]*x,r[1]+r[3]*y)
def face(name,f,uv):
    if len(f)==3:
        F.append(tuple(f));UV.append(tuple(uv));ID.append(name)
    elif len(f)==4:
        d=lambda a,b:sum((i-j)**2 for i,j in zip(V[f[a]],V[f[b]]))
        for ids in ([(0,1,2),(2,3,0)] if d(0,2)<=d(1,3)+1e-5 else [(1,2,3),(3,0,1)]):
            face(name,[f[i] for i in ids],[uv[i] for i in ids])
    else:
        for tri in mathutils.geometry.tessellate_polygon([[Vector(V[i]) for i in f]]):
            face(name,[f[i] for i in tri],[uv[i] for i in tri])
def panel(name,f,coords):
    """Constrained Delaunay fill for planar chassis panels."""
    verts,edges,tris,*_=mathutils.geometry.delaunay_2d_cdt(
        [Vector(x) for x in coords],[],[list(range(len(f)))],1,.0001)
    assert len(verts)==len(f) and len(tris)==len(f)-2
    for ids in tris:
        face(name,[f[i] for i in ids],[coords[i] for i in ids])
def grid(name,r,rows,us=None,ts=None,closed=True,omit=lambda i,j:False,uvfn=None):
    n=len(rows[0])-int(not closed)
    m=len(rows)-1
    if us is None:us=np.linspace(0,1,n+1)
    if ts is None:ts=np.linspace(0,1,m+1)
    for j in range(m):
        for i in range(n):
            if omit(i,j):continue
            ij=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            face(name,[rows[l][k%len(rows[l])] for k,l in ij],[tile(r,*(uvfn(k,l) if uvfn else (us[k],ts[l]))) for k,l in ij])
def tip(name,r,ring,pole,h0,h1,lo=0,hi=1,vert=False):
    for i,a in enumerate(ring):
        b=ring[(i+1)%len(ring)]
        uv=[(mix(lo,hi,j/len(ring)),h) for j,h in [(i,h0),(i+1,h0),(i+.5,h1)]]
        face(name,[a,b,pole],[tile(r,*(p[::-1] if vert else p)) for p in uv])
def connect(name,r,A,B):
    # Join concentric rings with different numbers of edges
    a,b=0,0
    while a<len(A) or b<len(B):
        q=(a+1)/len(A)<=(b+1)/len(B)
        tri=[(A,a,0),(B,b,1),(A,a+1,0) if q else (B,b+1,1)]
        face(name,[s[i%len(s)] for s,i,t in tri],[tile(r,i/len(s),t) for s,i,t in tri])
        if q:a+=1
        else:b+=1
def figure():
    torso=[]
    # Socket, floating hip, spindle, chest, shoulder and neck
    data=[(498,73,68),(548,148,119),(610,176,144),(673,159,127),(713,103,90),(720,87,78),(742,88,78),(754,128,104),(812,187,141),(843,210,147),(898,220,154),(953,215,150),(991,183,131),(1018,116,88),(1020,70,62),(1041,67,60)]
    for j,(z,rx,ry) in enumerate(data):
        row=[]
        for i in range(16):
            a=(i-8)*pi/8
            x=sin(a)*rx
            y=250-cos(a)*ry
            if y>250:y-=min(1,(y-250)/110)*16*max(0,1-abs(z-913)/210)
            zz=z
            w='body'
            if j>=13:w=pair('body','head',[.03,.16,.57][j-13])
            if 9<=j<=11 and abs(i-8) in [3,4,5]:
                k=abs(i-8)-4
                if j==10 and k==0:row.append(None);continue
                y=209+k*(69 if j==10 else 54)
                zz=898+(j-10)*(65 if k==0 else 48)
                x=copysign(211-(8 if k<0 else 0)-abs(j-10)*5,x)
                w=pair('body','armR' if x>0 else 'armL',.095)
            row.append(v(x,y,zz,w))
        torso.append(row)
    grid('body',(665,18,353,169),torso,omit=lambda i,j:9<=j<11 and i in (3,4,11,12))
    tip('body',(665,5,353,13),torso[0],v(0,250,489,'body'),1,0)
    # A single turned head surface with a raised, swept headband
    head=[]
    prof=[(1045,79,72,0),(1063,125,118,0),(1100,173,164,0),(1156,208,197,0),(1217,228,214,2),(1265,236,224,11),(1303,237,225,21),(1331,235,225,34),(1338,247,236,34),(1352,249,237,33),(1411,243,233,32),(1426,238,229,31),(1432,222,214,31),(1492,191,183,20),(1541,139,135,9),(1572,70,68,2)]
    us=[0,.032,.062,.092,.122,.154,.19,.234,.282,.334,.39,.445,.5,.555,.61,.666,.718,.766,.81,.846,.878,.908,.938,.968,1]
    heights=[0,20,44,72,104,133,154,169,178,187,222,231,242,270,294,316]
    for j,(z,rx,ry,tilt) in enumerate(prof):
        row=[]
        for i in range(24):
            ang=(i-12)*pi/12
            x=sin(ang)*rx
            zz=z+tilt*cos(ang)
            y=250-ry*cos(ang)
            if cos(ang)>0:
                y-=max(0,sin(2*ang)**2)*[0,1,6,11,14,11,7,4,4,4,3,2,1,0,0,0][j]
                if i==12:y-=[0,0,0,1,8,2,0][j] if j<7 else 0
            if j in (9,10) and i==22:zz+=11 if j==9 else -11
            row.append(v(x,y,zz,pair('body','head',[.78,.97,1][min(j,2)]),j,ang))
        head.append(row)
    connect('body',(665,187,353,13),torso[-1],head[0])
    grid('head',(5,5,650,1),head,us,heights,omit=lambda i,j:j==9 and i in (21,22))
    pole=v(0,250,1581.54296875,'head',16)
    for i in range(24):
        face('head',[head[-1][i],head[-1][(i+1)%24],pole],[(5+650*u,5+h) for u,h in [(us[i],316),(us[i+1],316),((us[i]+us[i+1])/2,331)]])
    for sign in (1,-1):
        A=[torso[j][8+sign*(4+k)] for j,k in [(10,-1),(11,-1),(11,0),(11,1),(10,1),(9,1),(9,0),(9,-1)]]
        limb(sign,A)
    scarf(head)
def limb(s,A):
    bone='armR' if s>0 else 'armL'
    prof=[(232,201,898,69,69,0,.39),(269,191,891,65,66,13,.68),
          (286,155,868,53,54,53,.97),(290,138,858,59,60,63,1),
          (312,61,808,56,58,80,1),(318,40,795,48,47,90,1),
          (318,7,792,51,50,104,1),(303,-21,794,47,46,120,1),
          (294,-36,797,56,54,124,1),(249,-96,814,52,51,128,1),
          (231,-115,820,43,42,130,1),(222,-125,824,47,46,130,1),
          (213,-136,827,45,45,132,1),(205,-146,831,61,65,138,1),
          (180,-174,834,70,76,146,1),(151,-194,838,62,68,151,1),
          (131,-205,840,44,54,155,1)]
    rows=[A]
    for j,(x,y,z,rx,rz,angle,w) in enumerate(prof):
        row=[]
        alpha=radians(angle)
        for i in range(8):
            q=i*pi/4
            off=rx*cos(q)
            H=rz*sin(q)
            slope=([0,.23,.44,.47,.42,.22,0,-.12,-.2,-.2,-.18,-.18,-.15,-.08,0,0,0][j])
            xx=x-sin(alpha)*off+cos(alpha)*slope*H
            yy=y-cos(alpha)*off-sin(alpha)*slope*H
            if j>=13:
                # fingers hooking around wheel. d runs along the steering axis
                X,D,T,L,M=[(210,21,18,34,67),(206,-22,-18,29,72),(173,-54,-62,23,66),(143,-53,-98,18,56)][j-13]
                h=8+M*sin(q)-10*cos(q)
                xx=X-L*cos(q)*cos(radians(T))-.0026*h*h
                d=D-L*cos(q)*sin(radians(T))
                yy=-200-.61*h+.7924*d
                H=821+.7924*h+.61*d-z
            row.append(v(s*xx,yy,z+H,pair('body',bone,w),j+1,cos(q),sin(q)))
        rows.append(row)
    r=(5 if s==1 else 339,347,324,122)
    ts=np.array([0,16,35,52,63,109,126,141,159,169,207,220,229,238,251,277,299,316])/324
    grid('arm',r,rows,uvfn=lambda i,j:(ts[j],i/8),omit=lambda i,j:j==13 and i==0)
    thumb=[[rows[13][0],rows[13][1],rows[14][1],rows[14][0]]]
    for j,ring in enumerate([[(152,4,52),(155,22,83),(152,63,65),(151,44,44)],
                             [(120,45,45),(122,55,71),(127,74,62),(128,66,47)]]):
        thumb.append([v(s*x,-200-.61*h+.7924*d,821+.7924*h+.61*d,bone,j+1,0,0) for x,h,d in ring])
    rt=(80 if s==1 else 592,583,77,46)
    grid('thumb',rt,thumb,uvfn=lambda i,j:([0,.51,.87][j],i/4))
    tip('thumb',rt,thumb[-1],v(s*113,-191,903,bone,3),.87,1,vert=True)
    tip('arm',r,rows[-1],v(s*122,-246,791,bone,18,0,0),ts[-1],1,vert=True)
def scarf(head):
    # Gather the cloth into a knot on the back, split its outer edge into two flying ends
    a=[head[j][i] for j,i in [(9,21),(9,22),(9,23),(10,23),(10,22),(10,21)]]
    rows=[a]
    for d,rx,rz in [(12,47,44),(39,51,53),(55,34,36)]:
        row=[]
        for i in range(6):
            t=(i-1)*pi/3
            u=rx*sin(t);h=-rz*cos(t)
            row.append(v(124+.32*d-.866*u,454+.92*d+.5*u,1352+h,'head',d,sin(t),cos(t)))
        rows.append(row)
    grid('knot',(665,211,92,125),rows,uvfn=lambda i,j:(j/3,i/6))
    for s in (1,-1):
        b=rows[-1]
        ring=[b[0],b[1],b[4],b[5]] if s==1 else [b[1],b[2],b[3],b[4]]
        # Redirect separate layers toward the right
        sections=[ring]
        prof=([(199,513,1379,12,29),(249,514,1412,14,40),(307,511,1434,15,44),(373,504,1439,12,41),(411,499,1442,9,34)] if s==1 else
              [(171,545,1329,12,27),(216,563,1306,13,38),(280,566,1270,14,44),(346,560,1246,13,44),(393,550,1244,9,38)])
        for j,(x,y,z,dy,dz) in enumerate(prof):
            row=[]
            for i,(k,l) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
                row.append(v(x+(l*18*s if j==4 else -s*l*8),y+k*dy+l*6,z+l*dz,'head',j+1,k,l))
            sections.append(row)
        r=(767,211 if s==1 else 279,251,57)
        grid('tail',r,sections,uvfn=lambda i,j:([0,.12,.33,.56,.79,.946][j],[0,.096,.5,.596,1][i]))
        face('tail',sections[-1],[tile(r,x,y) for x,y in [(1,.096),(.946,.096),(.946,.5),(1,.5)]])
def kart():
    # Loft monocoque from front lip up over the bonnet and back over the reel
    # columns: rolled side outline, inner (well / reel) profile
    outline=np.array([
        (-794,370,-794,370),(-865,390,-883,390),(-891,424,-905,424),(-891,498,-905,500),
        (-870,544,-883,556),(-827,566,-843,582),(-699,593,-708,608),
        (-499,623,-500,638),(-362,636,-362,651),(-261,638,-261,653),
        (-167,620,-167,631),(-78,584,-78,580),(6,562,6,518),(88,556,88,473),
        (286,556,285,466),(365,566,366,481),(401,601,424,530),
        (417,681,456,690),(429,769,482,850),(455,842,495,962),(499,892,518,991),
        (555,916,560,1012),(626,919,620,1019),(691,893,689,1012),
        (739,839,755,992),(766,773,823,953),(777,688,886,891),
        (778,596,933,811),(777,513,957,728),(773,451,956,628),
        (764,414,929,538),(750,388,879,460),(722,370,801,393)
        ],float)
    A=outline[:,:2];B=outline[:,2:]
    def unit(X):return X/np.linalg.norm(X,axis=1)[:,None]
    E=unit(A-np.roll(A,1,axis=0))
    H=E+np.roll(E,-1,axis=0)
    N=H[:,::-1]*np.array([1,-1])/((H*E).sum(axis=1)[:,None])
    # reduce bevel depth at the foot of the roll
    width=np.array([38,39,47,58,58,58,61,62,62,61,55,52,46,45,44,45,49,57,60,63,63,64,64,64,63,60,58,54,47,38,30,27,27])
    N*=width[:,None]
    D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]
    u=D/D[-1]
    rows=[];sides={}
    for sign in (1,-1):
        S=[]
        for k,(x,h) in enumerate([(330,0),(375,.235),(395,.586),(400,1)]):
            S.append([v(sign*x,y,z,'cart',j,k/3,0) for j,(y,z) in enumerate(A+N*h)])
        sides[sign]=S
        def project(p):
            x,y,z=V[p]
            return (5+(sign<0)*512+(y+898)*.298,479+(z-368)*.302)
        for a,b in zip(S,S[1:]):
            for j in range(len(A)-1):
                f=[a[j],b[j],b[j+1],a[j+1]]
                face('side',f,[project(p) for p in f])
        panel('side',S[-1],[project(p) for p in S[-1]])
    def insert(j,sign,x,t,q):
        y,z=mix(A[j],B[j],t)
        return v(sign*x,y,z,'cart',j,0,q)
    # split at the windscreen to give the seat and reel more loops
    for j in range(len(A)):
        l=sides[-1][0][j];r=sides[1][0][j]
        if j<11:
            rows.append([l,insert(j,1,0,1,0),r])
        else:
            f=min(1,(j-11)/3)
            k=min(1,max(0,(j-16)/3))
            def half(s):
                return [insert(j,s,218,.07+(1-f)*.31,0),insert(j,s,200,.15+.68*k,1),
                        insert(j,s,181,1,2)]
            rows.append([l]+half(-1)+half(1)[::-1]+[r])
    r=(5,658,1013,225)
    def chart(i,j):
        return tile(r,u[j],([0,.5,1] if j<11 else [0,.142,.21,.265,.735,.79,.858,1])[i])
    for j in range(len(rows)-1):
        a,b=rows[j:j+2]
        if j==10:
            strips=[[(0,0),(0,1),(1,1)],[(0,0),(1,1),(2,1)],[(0,0),(2,1),(3,1)],[(0,0),(3,1),(1,0)],[(1,0),(3,1),(4,1)]]
            strips+=[[(len(rows[j+t])-1-i,t) for i,t in seq] for seq in strips[:4]]
        else:
            strips=[[(i,0),(i+1,0),(i+1,1),(i,1)] for i in range(len(a)-1)]
        if j in [3,4,7]:continue
        for seq in strips:face('cart',[rows[j+t][i] for i,t in seq],[chart(i,j+t) for i,t in seq])
    start=rows[0]
    end=rows[-1][::-1]
    rim=start+sides[1][1][0:1]+[sides[1][2][0],sides[1][3][0],sides[1][3][-1],sides[1][2][-1],sides[1][1][-1]]+end+[sides[-1][1][-1],sides[-1][2][-1],sides[-1][3][-1],sides[-1][3][0],sides[-1][2][0],sides[-1][1][0]]
    base(rim)
    cutter(rows)
    steering(rows,chart)
def base(rim):
    # Chrome end caps expanding from the running board
    q=np.array([(474,-860,0,-26),(498,-851,17,-17),(510,-827,26,0),
                (510,-778,26,0),(496,-751,19,20),(450,-738,5,26),(426,-694,26,4)],float)
    def flip(q,s,t):return q[::-1]*np.array((s,t,s,t))
    corners=np.concatenate([q,flip(q,1,-1),q*np.array((-1,-1,-1,-1)),flip(q,-1,1)])
    rows=[rim]
    for j,(z,r) in enumerate([(365,.73),(343,.08),(284,0),(247,.22),(229.98046875,.73)]):
        rows.append([v(x-r*a,y-r*b,z,'cart',j+1) for x,y,a,b in corners])
    def params(row):
        P=np.array([V[k][:2] for k in row]);L=np.linalg.norm(P-np.roll(P,1,axis=0),axis=1)
        return np.r_[0,np.cumsum(L[1:]),np.sum(L)]/np.sum(L)
    ub=params(rows[1])
    # seam runs down a corner of the front bumper
    r=(5,894,784,124)
    # First strip uses independent segmentation and matches the bumper radii
    n=len(rim)
    si=next(i for i,p in enumerate(rim) if V[p][0]==400)
    sj=next(i for i,p in enumerate(rim) if V[p][0]==-400)
    # trace clockwise from the front left
    # unpack over full contour including the broad front span
    ub=.83*ub+.17
    ur=np.interp(np.arange(n+1),[0,2,si,si+1,si+4,sj-3,sj,sj+1,n],[.015,.15,ub[6],ub[7],ub[13],ub[14],ub[20],ub[21],.985])
    def piece(seq):
        face('base',[rows[t][i%len(rows[t])] for i,t in seq],[tile(r,(ur if t==0 else ub)[i],0 if t==0 else .264) for i,t in seq])
    # shift bumper seam to the front left corner
    rows[1:]=[row[-1:]+row[:-1] for row in rows[1:]]
    ub=np.r_[0,ub[:-1]]
    ub[-1]=1
    stops=[(0,0),(2,1),(si,7),(si+1,12),(si+4,14),(sj-3,15),(sj,17),(sj+1,22),(n,28)]
    a=b=0
    for aa,bb in stops[1:]:
        while a<aa or b<bb:
            q=b==bb or (a<aa and ur[a+1]<ub[b+1])
            piece([(a,0),(b,1),(a+1,0) if q else (b+1,1)])
            a+=int(q);b+=int(not q)
    grid('base',r,rows[1:],ub,[.264,.47,.716,.87,1])
    f=rows[-1]
    panel('under',f,[(909+V[p][1]*.126,956+V[p][0]*.123) for p in f])
def cutter(hood):
    # seven broad notches, folded steel edge
    rows=[]
    for y,h in [(-935,0),(-905,-4)]:
        outline=[(-378,553),(-378,594)]
        for i in range(7):
            x=-324+108*i
            outline.extend([(x-6,693+h),(x+6,693+h),(x+54,594)])
        outline.append((378,553))
        rows.append([v(x,y,z,'cart') for x,z in outline])
    # shared sections through the bottom of the blade
    for j,row in enumerate(rows):
        # start both faces at a shared edge of the bonnet
        edge=hood[3+j*2]
        row[0]=edge[0];row[-1]=edge[-1]
        def cap(f):
            face('blade',f,[(173+512*j+196*(V[p][0]+378)/756,578+(0 if p in edge else 56 if V[p][2]>620 else 23)) for p in f])
        for i in range(7):cap(row[i*3+1:i*3+5])
        for i in range(3):cap([row[0],row[1+3*i],row[4+3*i]])
        for i in range(4,7):cap([row[-1],row[1+3*i],row[4+3*i]])
        cap([row[0],row[10],edge[1]])
        cap([edge[1],row[10],row[13]])
        cap([row[-1],row[13],edge[1]])
    grid('blade',(672,455,175,14),[row[1:-1] for row in rows],closed=False)
    for i in [0,-1]:
        f=[hood[4][i],hood[3][i],rows[0][1 if i==0 else -2],rows[1][1 if i==0 else -2],hood[5][i]]
        u=858 if i==0 else 945;d=1
        t=[(u+d*x,448+y) for x,y in [(5,0),(0,-19),(72,-9),(70,8),(10,19)]]
        for k in (1,2,3):face('blade',[f[0],f[k],f[k+1]],[t[0],t[k],t[k+1]])
def steering(hood,chart):
    # solid rim in the same oblique plane as the original wheel
    def col(x,h,d,i=0,j=0):
        return v(x,-200-.61*h+.7924*d,821+.7924*h+.61*d,'cart',i,j)
    rows=[]
    count=20
    for k in range(count):
        t=2*pi*k/count
        row=[]
        for i in range(6):
            a=i*pi/3
            row.append(col(sin(t)*(146+26*cos(a)),cos(t)*(150+26*cos(a)),29*sin(a),k,i))
        rows.append(row)
    grid('wheel',(672,347,346,47),rows+[rows[0]],uvfn=lambda i,j:(j/count,i/6),omit=lambda i,j:i==3 and j in (4,15))
    # two spokes connect to a shaft
    rows2=[]
    for h,d,r in [(0,-297,31),(0,-190,29),(0,-48,31),(0,-23,43),(0,11,42),(0,25,28)]:
        rows2.append([col(r*cos(i*pi/4),r*sin(i*pi/4),d) for i in range(8)])
    for p in rows2[0]:
        x,y,z=V[p]
        t=(651+.0942*(y+362)-.04545*abs(x)-z)/(.61-.0942*.7924)
        V[p]=(x,y+.7924*t,z+.61*t)
    # Punch the steering post through the bonnet and stitch it to the rim of the cutout.
    C=rows2[0]
    for s in (1,-1):
        Q=[hood[7][1],hood[7][1+s],hood[8][1+s],hood[8][1]]
        T=[C[(2-s*i)%8] for i in range(5)]
        def puv(p):
            x,y,z=V[p];ua=chart(0,7)[0];ub=chart(0,8)[0]
            return mix(ua,ub,min(1.,(500+y)/137. if abs(x)>320 else (500+y)/138)),770.5+x*(112.5/330)
        for f in [[Q[0],Q[1],T[1]],[Q[0],T[1],T[0]],[Q[1],T[2],T[1]],[Q[1],Q[2],T[2]],[Q[2],T[3],T[2]],[Q[2],Q[3],T[3]],[Q[3],T[4],T[3]]]:
            face('cart',f,[puv(p) for p in f])
    r=(672,405,175,40)
    grid('hub',r,rows2,uvfn=lambda i,j:([.04,.15,.59,.69,.85,.93][j],i/8),omit=lambda i,j:j==3 and i in (0,3))
    tip('hub',r,rows2[-1],col(0,0,30),.93,1,vert=True)
    for s in (1,-1):
        p=4 if s==1 else 15
        k=0 if s==1 else 3
        A=[rows[p][3],rows[p+1][3],rows[p+1][4],rows[p][4]]
        B=[rows2[4][k+1],rows2[4][k],rows2[3][k],rows2[3][k+1]]
        grid('hub',(858 if s==1 else 944,405,74,13),[A,B])

def compact():
    used=sorted(set(i for f in F for i in f))
    idx={i:j for j,i in enumerate(used)}
    for arr in (V,W,extra):arr[:]=[arr[i] for i in used]
    F[:]=[tuple(idx[i] for i in f) for f in F]
