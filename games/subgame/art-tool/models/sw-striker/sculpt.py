from controls import *
import pour
from collections import defaultdict
# Sculpt in transverse loops. UV charts are measured in texels, top to bottom.
class Mesh:
    def __init__(m,name):
        m.name=name;m.ps=[];m.ws=[];m.faces=[];m.sizes={};m.charts=[]
    def add(m,p,w):
        m.ps.append(np.array(p))
        q=np.zeros(len(names))
        for a,b in ({w:1} if isinstance(w,str) else w).items():q[names.index(a)]=max(0,b)
        m.ws.append(q/q.sum());return len(m.ps)-1
    def chart(m,key,w,h):
        m.key=key;m.sizes[key]=(w,h)
    def poly(m,ids,uv):
        if len(ids)==3:ii=[(0,1,2)]
        elif len(ids)==4:
            a,b,c,d=[m.ps[i] for i in ids]
            # Across the cloth at the instep the opposite diagonal lets the fold
            # close at toe-off without crossing. Keep every vertex and weight.
            instep=m.key.startswith('leg') and uv[0]==(.7,.835)
            ii=[(0,1,2),(2,3,0)] if (norm(a-c)<=norm(b-d)) != instep else [(0,1,3),(1,2,3)]
        else:
            ii=[];l=0;r=len(ids)-1
            while r-l>=2:
                ii.append((l,l+1,r));l+=1
                if r-l>=2:ii.append((l,r-1,r));r-=1
        for seq in ii:
            m.faces.append([ids[i] for i in seq]);m.charts.append((m.key,[uv[i] for i in seq]))
    def band(m,a,b,v0,v1,skip=(),seam=0):
        n=len(a);assert n==len(b)
        for l in range(n):
            i=(l+seam)%n;j=(i+1)%n
            if i in skip:continue
            m.poly([a[i],a[j],b[j],b[i]],[(l/n,v0),((l+1)/n,v0),((l+1)/n,v1),(l/n,v1)])
    def cap(m,a,key,w,h,coords=None):
        m.chart(key,w,h)
        if coords is None:coords=[(.5+.5*cos(i*tau/len(a)),.5+.5*sin(i*tau/len(a))) for i in range(len(a))]
        m.poly(a,coords)
    def finish(m):
        # Propagate winding through the half-edges before orienting each closed surface.
        used=sorted(set(sum(m.faces,[])));mapping={j:i for i,j in enumerate(used)}
        m.P=np.array(m.ps)[used];m.W=np.array(m.ws)[used]
        m.F=np.array([[mapping[i] for i in f] for f in m.faces]);m.U=np.array([u for k,u in m.charts])
        m.tags=np.array([k for k,u in m.charts])
        links=defaultdict(list)
        for i,t in enumerate(m.F):
            for a,b in zip(t,np.roll(t,1)):links[tuple(sorted((a,b)))].append((i,1 if a>b else -1))
        # Redistribute very short loop edges at the jaw, crown and ankle.
        # Preserve each pair's midpoint and the plane of bilateral symmetry.
        if m.name=='body':
            edges=np.asarray(list(links),dtype=int)
            for _ in range(90):
                a,b=edges.T
                d=m.P[a]-m.P[b];lengths=np.linalg.norm(d,axis=1)
                push=d*(np.maximum(.0122-lengths,0)/lengths)[:,None]*.5
                np.add.at(m.P,a,push);np.add.at(m.P,b,-push)
            assert lengths.min()>=.012
        adj=defaultdict(list)
        for edge,L in links.items():
            assert len(L)==2,(edge,L,m.P[list(edge)],m.tags[L[0][0]])
            (i,u),(j,vv)=L;adj[i].append((j,-u*vv));adj[j].append((i,-u*vv))
        signs=np.zeros(len(m.F));m.shells=[]
        for i in range(len(m.F)):
            if signs[i]:continue
            signs[i]=1;comp=[i]
            for j in comp:
                for q,d in adj[j]:
                    if not signs[q]:signs[q]=d*signs[j];comp.append(q)
                    assert signs[q]==d*signs[j]
            a,b,c=m.P[m.F[comp]].transpose(1,0,2)
            if np.sum((np.cross(a,b)*c).sum(1)*signs[comp])<0:signs[comp]*=-1
            m.shells.append(len(comp))
        inv=signs<0;m.F[inv]=m.F[inv,::-1];m.U[inv]=m.U[inv,::-1]
        a,b,c=m.P[m.F].transpose(1,0,2)
        fn=np.cross(b-a,c-a);areas=np.linalg.norm(fn,axis=1);m.fn=fn/areas[:,None]
        assert areas.min()>1.e-8
        m.N=np.zeros_like(m.P)
        for i in range(3):np.add.at(m.N,m.F[:,i],m.fn)
        m.N/=np.linalg.norm(m.N,axis=1)[:,None]
        print(m.name,m.shells,len(m.F),'triangles',len(m.P),'verts',sum(w*h for w,h in m.sizes.values()))
        return m
def blend(a,b,f):return {a:1-f,b:f}
def power(a,e):return copysign(abs(a)**e,a)
def body():
    m=Mesh('body')
    # The waist pinches into the binding, the shoulder yoke is pitched forward.
    specs=[ # z, half width, ant, post, centre, chart height
      (855,231,139,165,0,0),(925,239,150,179,0,.10),(1000,216,145,150,0,.21),
      (1050,205,143,138,0,.28),(1092,211,146,146,0,.34),(1121,223,151,158,-4,.39),
      (1228,238,171,168,-4,.54),(1300,243,179,179,-3,.63),
      (1397,239,173,176,0,.75),(1480,224,142,155,5,.855),
      (1531,178,104,122,14,.927),(1558,120,96,106,30,1)]
    T=[];m.chart('shirt',400,234)
    for i,(z,w,a,b,c,r) in enumerate(specs):
        ring=[]
        for j in range(16):
            th=tau*j/16;l=-cos(th);u=sin(th);f=abs(u)
            if i in (7,8,9,10) and j%8 in (3,5):
                u=np.sign(u)*.806;l=np.sign(l)*.648
            x=w*power(u,.84)
            y=c+(a if l>0 else b)*power(l,.89)
            h=z
            if i==0:h+=22*f-26*l*l
            if i in (1,2,5,6): h+=sin(3*th+.52*i)*9
            if i in (6,7,8): x*=1-[.108,.24,.10][i-6]*abs(u)**6
            if i in (6,7,8): y+=max(l,0)**2*(16*sin(2*th)**2-5*l*l)
            if i>=9:h-=[21,24,13][i-9]*f**2+max(l,0)**4*[9,12,32][i-9]
            wt=blend('hips','spine',smooth((z-990)/190)) if z<1190 else blend('spine','chest',smooth((z-1170)/156))
            if i>=7:
                wt=blend('chest','shoulder'+('R' if x>0 else 'L'),[.17,.55,.77,.72,.25][i-7]*smooth((abs(x)-70)/122))
                if i==11:wt={'chest':.62,'neck':.38}
            if i==0 and j==8:wt={'hips':.64,'legR':.18,'legL':.18}
            if i==0 and j in (7,9):wt=blend('hips','legR' if j==7 else 'legL',.29)
            if i==1 and j in (7,9):wt=blend('hips','legR' if j==7 else 'legL',.1)
            ring.append(m.add(v(x,y,h)*.001,wt))
        T.append(ring)
    pour.shoulders(m,T)
    for i in range(1,len(T)):
        cut=[14,15,0,1]
        if i in [8,9,10]:cut+=[3,4,11,12]
        if i==9:cut+=[6,7,8,9]
        m.band(T[i-1],T[i],specs[i-1][-1],specs[i][-1],cut,seam=4)
    pour.channels(m,T)
    head(m,T[-1])
    bridge=m.add(v(0,0,.79),'hips')
    for k,s in sides.items():
        idx=lambda j:j%16 if s==1 else -j%16
        opening=[T[0][idx(j)] for j in range(9)]+[bridge]
        leg(m,opening,k,s)
        opening=[T[7][idx(j)] for j in (4,5)]+[T[h][idx(5)] for h in (8,9,10)]+[T[10][idx(4)]]+[T[h][idx(3)] for h in (10,9,8,7)]
        arm(m,opening,k,s)
    apron(m,T)
    pour.sculpt_edges(m,T)
    return m.finish()
def head(m,prev):
    # skull sections indexed from bridge of nose via cheekbone and temporal line to nape
    # Front and profile portrait landmarks in pixel units. 
    m.chart('throat',197,42)
    for i in [1]:
        a=[]
        for j in range(16):
            u,l=sin(j*pi/8),-cos(j*pi/8)
            x=86*u;y=60+84*l
            z=1575-39*max(l,0)**2-8*abs(u)
            a.append(m.add(v(x,y,z)*.001,blend('neck','head',[.15,.55][i])))
        pour.collar(m,a)
        m.band(prev,a,0,1)
        prev=a
    # y is the line under the chin to the crown. Continuous loops turn under jaw and grow over the vault.
    rows=[
    (802, [0,38,92,157,209,238], [923,925,940,987,1075,1178], 1600,1430),
    (754, [0,43,108,171,219,244], [888,890,907,953,1048,1170],1617,1460),
    (664, [0,49,114,178,226,246], [868,874,889,944,1040,1160],1638,1480),
    # Wax lip, bridge, two shallow impressions and a low, planed-off crown.
    (610, [0,39,89,161,231,251], [852,863,884,920,1004,1149],1653,1488),
    (563, [0,42,92,167,233,261], [783,801,838,887,977,1147],1668,1497),
    (509, [0,47,98,164,228,266], [790,813,844,883,970,1148],1686,1500),
    (445, [0,48,101,166,232,270], [811,835,866,890,970,1152],1699,1504),
    (382, [0,49,105,176,240,272], [812,823,845,866,966,1159],1712,1507),
    (307, [0,48,111,178,243,273], [823,831,847,880,978,1164],1731,1500),
    (191, [0,51,115,186,242,257], [878,881,897,932,1021,1168],1761,1468),
    (103, [0,48,107,168,205,222], [936,941,953,989,1056,1173],1783,1409),
    (52, [0,38,80,111,143,163], [1020,1023,1038,1058,1090,1178],1795,1347)]
    H=[]
    for i,(line,xs,ys,nz,ny) in enumerate(rows):
        a=[]
        for j in range(20):
            h=min(j,20-j);s=1 if j<10 else -1
            z0=1800-(line-32)/3.03
            if h<=5:
                x=xs[h];y=ys[h]
                z=mix(z0,nz,(h/5)**3*.66)
                if i==4:
                    z-=[10,6,0,8,15,5][h]
                    if h==4 and s==1:z+=5
                if i==3 and h>=3:z-=[4,10,5][h-3]
                if i==3 and h<2:z-=3
            else:
                th=(h-5)*pi/10;x=xs[5]*cos(th);y=mix(ys[5],ny,sin(th))
                z=mix(z0,nz,.66+.34*sin(th))
            pos=v(s*x*.335,111+(1170-y)*.335,z)*.001
            a.append(m.add(pour.crown(pos,h,s,i),'head' if i>0 or h<5 else blend('neck','head',.8)))
        H.append(a)
    # transition from the sixteen neck edges to twenty at the jaw
    prev=[prev[(8-i)%16] for i in range(16)]
    m.chart('chin',206,22)
    for side in (1,-1):
        p=q=0
        def uv(i,n,h):return (.5+side*i/n*.5,h)
        for j in range(10):
            a=prev[(side*p)%16];c=H[0][side*j]
            d=H[0][side*(j+1)%20]
            if j in (1,6):
                m.poly([a,c,d],[uv(p,8,0),uv(j,10,1),uv(j+1,10,1)])
            else:
                m.poly([a,c,d,prev[side*(p+1)%16]],[uv(p,8,0),uv(j,10,1),uv(j+1,10,1),uv(p+1,8,0)])
                p+=1
    m.chart('face',430,228)
    for i in range(1,len(rows)):
        m.band(H[i-1],H[i],(802-rows[i-1][0])/750,(802-rows[i][0])/750,(),10)
    top=m.add(pour.crown(v(0,.107,1.80),0,1,12),'head')
    m.chart('crown',72,72)
    for j in range(20):
        uv=lambda j:(.5+.5*sin(j*pi/10),.5+.5*cos(j*pi/10))
        m.poly([top,H[-1][j],H[-1][(j+1)%20]],[(.5,.5),uv(j),uv(j+1)])
def leg(m,opening,k,s):
    # full upper leg, folded knee, bunched gaiter and boot over a slab of wood
    specs=[ # level x y width ant post tilt
      (802,126,13,113,133,150,-8),(739,137,18,114,130,125,11),
      (631,148,23,107,100,126,-13),(568,156,33,114,113,111,19),
      (532,155,36,93,105,92,-8),(484,158,23,92,87,107,-16),
      (415,164,10,99,88,124,7),(363,171,6,108,102,115,18),
      (328,171,2,90,84,99,-9),(302,172,1,81,82,76,5),
      (283,175,1,61,65,69,-9),(224,179,-2,64,65,69,5),
      (190,181,-1,67,75,75,8),(170,181,2,57,70,63,-3),
      (133,182,1,63,95,74,0),(108,182,23,71,159,101,0),
      (82,182,49,77,164,127,0),(46,182,49,78,168,131,0),
      (37,182,49,81,170,133,0),(0,182,49,81,170,133,0)]
    m.chart('leg'+k,193,344)
    prev=opening
    heights=[0,.085,.143,.244,.31,.361,.422,.505,.576,.629,.674,.71,.769,.805,.835,.868,.902,.927,.946,.980,1]
    for i,(z,x,y,w,a,b,tilt) in enumerate(specs):
        if i in (1,17):continue
        ring=[]
        for j in range(10):
            t=(j-4)*pi/5;u=cos(t);l=sin(t)
            if i>=14:
                u,l=[(-.84,-.65),(-.45,-1),(.48,-.99),(.86,-.64),(.99,.14),(.92,.76),(.52,1),(-.65,.98),(-1,.7),(-.92,.11)][j]
            h=z+tilt*(u-.45*l)
            if i in (2,3,5,6,7):w+=8*max(u,0)
            if i==0:h-=37+max(-u,0)*9
            xx=x+w*u+(12*max(0,-u) if i==0 else 0); yy=y+(a if l>0 else b)*l
            if i>=14:
                xx=x+w*(u+.08*l)
                if i in (14,15,16):h-=max(l,0)**2*[9,15,1][i-14]
            if i in (2,3,4,5,6):yy+=.16*b*min(l,0)**2
            if i<=2:wt=blend('hips','leg'+k,[.53,.89,1][i])
            elif i<12:wt=blend('leg'+k,'shin'+k,mix(smooth((625-h)/197),.50+.50*(525-h)/218,max(0,-l)**.5))
            else:wt=blend('shin'+k,'foot'+k,smooth((196-h)/80))
            ring.append(m.add(v(xx*s,yy,h)*.001,wt))
        if i==16:
            for j,ix in enumerate(ring):
                r=m.ps[ix]-v(.182*s,.049,0)
                m.ps[ix][:2]+=r[:2]*(.10+.10*sin(j*3.1+1)*s)*(.5 if s<0 else 1.)
                m.ps[ix][2]+=.009*cos(j*1.7+1)
                m.ps[ix][1]=min(.220,m.ps[ix][1])
        if i==18:pour.foot(m,prev,ring,s,heights[17],heights[19])
        else:m.band(prev,ring,heights[i-1 if i==2 else i],heights[i+1],seam=9)
        prev=ring
    m.cap(ring,'sole'+k,54,96,[(.5+(m.ps[j][0]*s-.188)*5.6,(m.ps[j][1]+.085)*3.26) for j in ring])
def arm(m,opening,k,s):
    A=origin('arm'+k);D=direct('arm'+k)
    B=lean(-36*s)@(s*X)
    scale=1.135 if k=='R' else .855
    specs=[ # distance, inside, outside, depth, skew
      (53,102,105,108,-7),(133,94,97,98,6),
      (177,83,88,87,6),(194,94,97,101,13),(235,98,99,99,4),
      (266,86,96,95,-10),(276,68,69,71,-10),
      (319,65,72,69,5),(361,67,83,73,12),(419,78,90,79,4),
      (483,69,78,72,2),(561,52,53,53,0),(603,42,46,48,0),
      (641,47,48,56,0),(664,55,54,63,0),(710,62,60,67,0),
      (751,48,51,57,0),(767,32,33,39,0)]
    m.chart('arm'+k,204 if k=='R' else 172,320)
    prev=opening;R=[]
    heights=[0,.088,.182,.24,.28,.338,.388,.413,.475,.528,.602,.672,.76,.811,.852,.885,.938,.978,1]
    for i,(dist,inside,outside,depth,skew) in enumerate(specs):
        if i==2:R.append(None);continue
        a=[]
        for j in range(10):
            t=j*pi/5;u=-cos(t);l=sin(t)
            sc=scale if i<12 else (1.045 if k=='R' else .975)
            # The large arm swells below the cuff, then narrows into the lead socket.
            if k=='R' and 6<=i<=12:
                sc=[1.15,1.216,1.28,1.28,1.285,1.28,1.17][i-6]
                sc*=1+[.01,.027,.046,.058,.06,.044,.02][i-6]*sin(3*t+1.2*sin(15*dist))
            d=dist+skew*(u-.74*l)
            w=u*(inside if u<0 else outside);y=depth*l
            if 7<=i<=12:y+= [-9,-2,6,9,5,1][i-7]
            if 2<=i<=9:y*=1-.18*max(0,l)**2
            if i==0:d-=19*max(u,0);w+=max(0,u)*7
            if i>=13:
                # Rounded seamless grips with a single socket bored around the shaft.
                u,l=[(-1,0),(-.77,.66),(-.33,.98),(.36,.97),(.79,.66),(1,0),(.78,-.69),(.34,-.98),(-.35,-.98),(-.78,-.67)][j]
                w=u*(inside if u<0 else outside);y=depth*l
                if i>=16:d+=l*(2 if i==16 else 3)
            p=A+.001*(D*d+sc*(w*B+y*Y))
            if i<=4:p+=v(.032*s,0,.01)*max(-u,0)**1.5*[.62,1,.75,.49,.25][i]
            if i<2:
                if i==0:p=mix(p,mix(m.ps[opening[j]],A+.14*D+.1*sc*(u*B+l*Y),.49),.57*max(.05,-u))
                if i==0:p+=v(-.016*s,0,.012)*max(u,0)+v(.022*s,0,.012)*max(-u,0)
                wt=blend('shoulder'+k,'arm'+k,[.60+.15*u,.96][i])
            elif i<=10:wt=blend('arm'+k,'fore'+k,mix(smooth((d-226)/218),.50+.50*(d-335)/215,max(0,l)**.5))
            else:wt=blend('fore'+k,'hand'+k,smooth((d-555)/106))
            a.append(m.add(p,wt))
        if k!='R' or i>=13:m.band(prev,a,heights[i-1 if i==3 else i],heights[i+1],skip=[1,2,3,6,7,8] if i in (15,16) else ())
        prev=a;R.append(a)
    if k=='R':pour.new_arm(m,A,D,B,R,opening,heights)
    m.chart('fist'+k,48,48)
    at=m.add(A+.776*D,'hand'+k)
    for j in range(10):
        uv=lambda i:(.5+.5*cos(i*pi/5),.5+.5*sin(i*pi/5))
        m.poly([a[j],a[(j+1)%10],at],[uv(j),uv(j+1),(.5,.5)])
    # Through the fist, clearance to the tapered wooden grip. No capped cylinders.
    rings=[]
    for sign in (1,-1):
        def id(i,j):return R[i][(j*sign)%10]
        p=[id(14,j) for j in range(1,5)]+[id(15,4)]+[id(16,j) for j in range(4,0,-1)]+[id(15,1)]
        a=[]
        for j in range(10):
            th=(j-1.5)*pi/5
            a.append(m.add(origin('grip'+k)+.029*(sin(th)*B-cos(th)*D)+sign*.055*sc*Y,'hand'+k))
        rings.append(a)
        m.chart('thumb'+k+str(sign),80,16)
        m.band(p,a,0,1)
    m.chart('palm'+k,48,26);m.band(*rings,0,1)
def apron(m,T):
    # Bridge a real opening in the shirt to the top of the breast casting.
    # The flexible waist return joins the two rigid plates around the whole rim.
    for q in [0,1]:
        bone='apron'+str(q+1)
        spec=([(1418,148,215),(1399,154,220),(1211,179,221),(1114,216,215),(1068,214,214)] if not q else
              [(1054,213,215),(1005,223,220),(641,243,246),(387,254,265),(354,222,268)])
        rows=[]
        for j,(z,w,y) in enumerate(spec):
            row=[]
            for u in [-1,0,1]:
                h=z
                if not q and j==0:h+=[6,-3,3][u+1]
                if q and j==4:h-=u*2
                f=y-(21 if q else (15 if j<=1 else 24))*abs(u)**2
                row.append([m.add(v(u*w,f-t,h)*.001,bone) for t in (0,23)])
            rows.append(row)
        P=np.array(rows)
        for t in range(2):
            m.chart(('lead' if not t else 'lining')+str(q),[174,193][q] if t==0 else 98,([142,267] if t==0 else [72,135])[q])
            uv=lambda id:((m.ps[id][0]/(spec[-2][1]*.002)+.5),(6+spec[0][0]-1000*m.ps[id][2])/(12+spec[0][0]-spec[-1][0]))
            for j in range(4):
                for i in range(2):
                    ids=P[j:j+2,i:i+2,t].ravel()[[0,1,3,2]]
                    m.poly(ids,[uv(x) for x in ids])
        # side returns
        edge=np.vstack([P[0,:-1],P[:-1,-1],P[-1,:0:-1],P[:0:-1,0]])
        if q:m.chart('edge1',410,12)
        vl=[m.ps[j] for j in edge[:,0]]
        d=np.linalg.norm(vl-np.roll(vl,-1,axis=0),axis=1)
        d[0:2]=0
        if not q:d[[5,6,7,8]]=0
        d=np.r_[0,np.cumsum(d)];d/=d[-1]
        for i in range(len(edge)):
            if d[i]==d[i+1]:continue
            lo,hi=d[i:i+2]
            if not q:
                if i<5:
                    m.chart('edge0R',115,12)
                    lo/=d[5];hi/=d[5]
                else:
                    m.chart('edge0L',115,12)
                    lo=(lo-d[8])/(1-d[8]);hi=(hi-d[8])/(1-d[8])
            m.poly([*edge[i],*edge[(i+1)%len(edge)][::-1]],[(lo,0),(lo,1),(hi,1),(hi,0)])
        def border(b):return [*b[:,0],*b[::-1,1]]
        if q:
            m.chart('hinge',302,12)
            m.band(waist,border(P[0]),0,1)
            continue
        waist=border(P[-1])
        # zip both edges of the opening, leaving the side returns to flow up the deltoids
        for t in range(2):
            m.chart('yoke'+str(t),148 if not t else 79,40 if not t else 16)
            A=P[0,:,t];B=T[9-t][6:11][::-1]
            for j in range(2):
                a,b=A[j:j+2];c,d,e=B[2*j:2*j+3]
                for ids,us in [([a,c,d],[0,0,1]),([a,d,b],[0,1,2]),([b,d,e],[2,1,2])]:
                    m.poly(ids,[((2*j+u)*.25,int(o in B)) for o,u in zip(ids,us)])
        for j,s in enumerate([-1,1]):
            ids=[*P[0,2*j],T[8][10-4*j],T[9][10-4*j]]
            m.chart('lapel'+str(j),24,32)
            m.poly(ids[:2]+[ids[3]],[(0,0),(1,0),(0,1)])
            m.poly(ids[1:],[(1,0),(1,1),(0,1)])
            prev=[*P[3,j*2],*P[4,j*2,::-1]]
            a=[m.add(v(s*x,.071,h),blend('spine','chest',.34)) for x,h in [(.231,1.109),(.215,1.109),(.215,1.055),(.231,1.055)]]
            key='hide'+str(j);m.chart(key,51,54)
            m.band(prev,a,0,1);m.cap(a,'stop'+str(j),16,12)
def hammer():
    m=Mesh('hammer')
    g=origin('gripR');D=direct('handR');B=np.cross(D,Y)
    def add(x,y,z):return m.add(g+.001*(x*D+y*B+z*Y),'gripR')
    # Stepped bevels, slightly flared ends, forged socket integrated into the head
    spec=[(-300,130,148,19),(-277,150,170,27),(-65,138,150,23),(0,138,150,23),(65,138,150,23),(277,150,170,27),(300,130,148,19)]
    H=[];m.chart('billet',347,216)
    for j,(x,w,h,r) in enumerate(spec):
        a=[add(x,y,1110+z) for y,z in [(-w+r,-h),(0,-h),(w-r,-h),(w,-h+r),(w,h-r),(w-r,h),(-w+r,h),(-w,h-r),(-w,-h+r)]]
        H.append(a)
        if j:
            u=[0,.108,.216,.25,.465,.498,.75,.781,.967,1]
            for i in range(9):
                if j in [3,4] and i in [0,1]:continue
                ids=[H[-2][i],H[-2][(i+1)%9],a[(i+1)%9],a[i]]
                lo,hi=(spec[j-1][0]+300)/600,(x+300)/600
                m.poly(ids,[(u[i],lo),(u[i+1],lo),(u[i+1],hi),(u[i],hi)])
    for r in [0,-1]:
        m.cap(H[r],'peen'+str(r),100,107,[(.07,0),(.5,0),(.93,0),(1,.07),(1,.93),(.93,1),(.07,1),(0,.93),(0,.07)])
    H=[None]+H
    prev=[H[5][1],H[5][2],H[4][2],H[3][2],H[3][1],H[3][0],H[4][0],H[5][0]]
    m.chart('haft',75,330)
    for j,(z,r,t) in enumerate([(960,53,.076),(928,45,.107),(914,30,.132),(874,25,.18),(15,21,.86),(-92,24,.955),(-107,28,.976),(-120,24,1)]):
        a=[add(r*cos(i*pi/4),r*sin(i*pi/4),z) for i in range(8)]
        m.band(prev,a,0 if not j else tt,t);tt=t;prev=a
    m.cap(a,'butt',26,26)
    return m.finish()
if __name__=='__main__':body();hammer()
