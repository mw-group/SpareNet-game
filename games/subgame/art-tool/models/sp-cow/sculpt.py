"""Calf sculpture. Dimensions are in mm until the Blender mesh is made.
Loops all share indices, including the edges of the colour-change panels."""
from rig import *
from math import sin,cos,pi,exp,sqrt,atan2
from collections import Counter,defaultdict
V=[]; W=[]; F=[]; T=[];G=[]; A=[];cuts=set()
def mix(*pairs):
    D=defaultdict(float)
    for a,b in zip(pairs[::2],pairs[1::2]):
        if isinstance(a,str):a={a:1}
        for k,v in a.items(): D[k]+=b*v
    d=dict(sorted(((k,v) for k,v in D.items() if v>1.e-6),key=lambda t:-t[1])[:4])
    return {k:v/sum(d.values()) for k,v in d.items()}
def blend(a,b,t):return mix(a,1-t,b,t)
def point(x,y,z,w,u=0,v=0):
    V.append(np.array([x,y,z],float)); W.append(mix(w,1));A.append([u,v]);return len(V)-1
def edge(a,b):return tuple(sorted((a,b)))
def face(f,t,g=None):
    f=list(dict.fromkeys(f))
    if len(f)<3:return
    F.append(f);T.append(t);G.append(g or t)
def link(a,b,t,g=None,closed=True,seam=None):
    assert len(a)==len(b),(len(a),len(b))
    for i in range(len(a)-int(not closed)):
        k=(i+1)%len(a)
        face([a[i],a[k],b[k],b[i]],t,g(i) if callable(g) else g)
    if seam!=None:cuts.add(edge(a[seam],b[seam]))
def fan(a,p,t,g=None):
    for i,x in enumerate(a):face([x,a[(i+1)%len(a)],p],t,g)
def circle(n,cb,offset=0):
    return [cb(2*pi*(i+offset)/n,i) for i in range(n)]
def loopgrid(rows,holes,t,g=None):
    n=len(rows[0]); loops=[]
    for i0,i1,j0,j1 in holes:
        ids=[(x,j0) for x in range(i0,i1)]+[(i1,y) for y in range(j0,j1)]+[(x,j1) for x in range(i1,i0,-1)]+[(i0,y) for y in range(j1,j0,-1)]
        loops.append([rows[y][x%n] for x,y in ids])
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            if any((i-i0)%n<i1-i0 and j0<=j<j1 for i0,i1,j0,j1 in holes):continue
            k=(i+1)%n
            face([a[i],a[k],b[k],b[i]],t,g(i,j) if g else t)
    return loops
def signed(x):return 1 if x>0 else -1
def lr(s):return '.L' if s==1 else '.R'
def spow(x,p):return signed(x)*abs(x)**p
def smoothstep(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def align(loop,ring):
    return min([np.roll(l,i).tolist() for l in (loop,loop[::-1]) for i in range(len(l))],key=lambda ll:sum(np.linalg.norm(V[x]-V[y])**2 for x,y in zip(ll,ring)))
def bridge(a,b,t,g=None):link(align(a,b),b,t,g)
def torso():
    rows=[]
    for z,r,d,y,w in [(218,177,114,-3,'hips'),(258,199,152,-7,blend('hips','spine',.2)),(328,202,177,-12,blend('hips','spine',.58)),(394,193,171,-12,blend('spine','chest',.25)),(446,179,150,-7,blend('spine','chest',.64)),(505,166,132,0,'chest'),(551,158,123,0,blend('chest','neck',.08)),(582,143,122,0,blend('chest','neck',.34))]:
        def v(a,i):
            x=r*sin(a);q=y-d*cos(a)
            b=w
            if z<=328 and abs(x)>45:b=blend(w,'leg1'+lr(signed(x)),min(1,(abs(x)-45)/63)*{218:.6,258:.34,328:.05}[z])
            if z>=446 and abs(x)>94:b=mix(w,.62,'shoulder'+lr(signed(x)),.38)
            return point(x,q,z-(24*abs(sin(a))**3 if z==582 else 0),b)
        rows.append(circle(20,v))
    al,ar,ta=loopgrid(rows,[(3,7,4,7),(13,17,4,7),(9,11,1,3)],'coat',lambda i,j:'coatF' if (i<5 or i>=15) else 'coatB')
    mid=[rows[0][0]]+[point(0,y,z,'hips') for y,z in [(-71,199),(0,194),(70,201)]]+[rows[0][10]]
    for s,arm in [(1,al),(-1,ar)]:
        leg(s,[rows[0][s*i] for i in range(10)]+mid[:0:-1]);sleeve(s,arm)
    tail(ta)
    return rows[-1]
def leg(s,loop):
    L='leg1'+lr(s);K='leg2'+lr(s);H='foot'+lr(s);D='toe'+lr(s)
    for z,x,y,r,d,w in [(182,110,-8,89,87,mix(L,.6,K,.23,"hips",.17)),(148,113,-7,80,80,blend(L,K,.58)),(111,115,-3,83,82,blend(K,H,.27)),(90,118,-28,95,112,blend(K,H,.68)),(72,121,-48,101,132,blend(K,H,.89)),(44,123,-52,105,139,H),(17,124,-52,103,139,H),(2,124,-52,91,132,H)]:
        def v(a,i):
            q=spow(cos(a),.81);p=spow(sin(a),.84)
            cleft=1 if i==0 and z<=72 else 0
            yy=y-q*d+cleft*(18 if z<60 else 9)
            xx=x+p*r-.083*(yy-y)
            b=blend(w,D,smoothstep(-68,-159,yy)*(.60 if z<=72 else .3))
            return point(s*xx,yy,z+cleft*(6 if z<72 else 0),b)
        new=circle(14,v)
        if z==182:loop=align(loop,new)
        link(loop,new,'leg','leg'+lr(s),seam=10)
        loop=new
    fan(loop,point(s*122,-52,0,H),'sole','sole'+lr(s))
def sleeve(s,loop):
    side=lr(s);S,U,E,H,D,B=[n+side for n in ['shoulder','arm1','arm2','hand','fingers','thumb']]
    # Hand x and z are palm normal and thumb directions respectively
    m=rest[names.index('hand.L')];X=m[:3,0];Y=m[:3,1];Z=m[:3,2]
    def palm(p,q,r,w):
        xyz=m[:3,3]*1000+X*(p+2)+Y*q+Z*r
        return point(* (xyz*[s,1,1]),w,p,r)
    rows=[]
    for x,y,z,r,t,w in [(208,-1,498,64,.35,mix(S,.11,U,.74,"chest",.15)),(236,-3,481,69,.52,blend(S,U,.93)),(269,-7,455,69,.70,blend(U,E,.19)),(294,-11,431,66,.75,blend(U,E,.49)),(318,-18,404,65,.79,blend(U,E,.78)),(343,-26,376,58,.82,blend(E,H,.19))]:
        def v(a,i):
            u=cos(a)*.7+sin(a)*.714;v=sin(a)*.7-cos(a)*.714
            return point(s*(x+sin(t)*u*r),y+v*r,z+cos(t)*u*r,w)
        ring=circle(12,v)
        if rows:link(rows[-1],ring,'arm','arm'+side,seam=8)
        else:
            # 14 to 12 at armpit
            a=align(loop,ring[:3]+[ring[3]]+ring[3:9]+[ring[9]]+ring[9:])
            link(a,ring[:3]+[ring[3]]+ring[3:9]+[ring[9]]+ring[9:],'arm','root'+side)
        rows.append(ring)
    rows=rows[-1:]
    for q,p,r,w in [(5,49,58,blend(E,H,.64)),(32,45,70,H),(62,41,72,blend(H,D,.18)),(78,36,68,blend(H,D,.57))]:
        ring=circle(12,lambda a,i:palm(cos(a)*p,q,sin(a)*r,w))
        if len(rows)==1: rows[0]=align(rows[0],ring)
        rows.append(ring)
    th,=loopgrid(rows,[(7,11,1,3)],'palm',lambda i,j:'hand'+side)
    for a,b in zip(rows,rows[1:]):cuts.add(edge(a[3],b[3]))
    for q,r,rp,rr,w in [(30,-77,29,22,blend(H,B,.55)),(48,-95,27,21,B),(64,-100,21,18,B)]:
        n=circle(12,lambda a,i:palm(6+rp*cos(a),q+rr*.83*sin(a),r+rr*.53*sin(a),w))
        if q==30:th=align(th,n)
        link(th,n,'thumb','thumb'+side,seam=6);th=n
    fan(th,palm(7,76,-104,B),'thumb','thumb'+side+'cap')
    # Three arched lobes, shared web vertices
    a=rows[-1]
    b=palm(0,80,-23,blend(H,D,.60));c=palm(0,80,23,blend(H,D,.6))
    for k,(r,lp) in enumerate([(-46,[a[7],a[8],a[9],a[10],a[11],b]),(0,[a[11],a[0],a[1],c,a[5],a[6],a[7],b]),(46,[a[1],a[2],a[3],a[4],a[5],c])]):
        label='finger'+side+str(k)
        q=118 if k==1 else 110
        for h,rp,rr,w in [(94,31,23,blend(H,D,.85)),(q,24,19,D)]:
            next=circle(len(lp),lambda a,i:palm(rp*cos(a)-.17*(h-78),h,r+(r*.02)+rr*sin(a),w))
            if h==94:lp=align(lp,next)
            link(lp,next,'finger',label,seam=0);lp=next
        fan(lp,palm(-10,q+11,r,D),'finger',label)
def tail(loop):
    for x,y,z,r,w in [(-10,182,331,35,blend('hips','tail1',.43)),(-39,218,323,24,blend("hips","tail1",.77)),(-97,271,301,21,"tail1"),(-146,315,273,21,"tail1"),(-169,339,252,23,"tail1"),(-186,358,233,37,"tail1"),(-202,380,209,52,"tail1"),(-215,402,182,58,"tail1"),(-220,418,149,43,"tail1"),(-218,427,123,23,"tail1")]:
        u=smoothstep(-90,-220,x)
        def v(a,i):
            side=cos(a)*r;down=sin(a)*r
            return point(x+side*(.69+.16*u)-down*(.45*u+.16)+28*u,y+side*(.74-.21*u)+down*(.52*u+.16)+20*u,z+down*(.96-.48*u)+40*u,blend(w,"hips",u*.18))
        n=circle(8,v)
        if x==-10:loop=align(loop,n)
        link(loop,n,'tail','tail',seam=1)
        loop=n
    fan(loop,point(-183,447,140,blend("tail1","hips",.18)),'tail','tail')
teamtags=['pom','scarf','end']
def scarf(loop):
    N='neck';C='chest';H='head'
    rows=[loop]
    for z,x,y,w,v in [(570,164,149,.4,.06),(584,185,174,.55,.14),(598,190,179,.66,.22),(614,186,176,.77,.32),(632,168,159,.91,.46),(647,184,176,1.07,.56),(662,188,179,1.21,.65),(677,182,174,1.36,.77),(690,166,157,1.51,.92),(699,140,128,1.65,1)]:
        b=blend(C,N,w) if w<1 else blend(N,H,w-1)
        def vert(a,i):
            return point(x*sin(a),-y*cos(a),z+sin(a+.5+v*4)*11*sin(v*pi)+6*cos(2*a)*sin(2*v*pi),b,0,v)
        rows.append(circle(20,vert))
    first=len(F)
    hole,=loopgrid(rows,[(0,2,0,2)],'scarf')
    for i in range(first,len(F)):
        if all(abs(V[u][0])<62 and V[u][1]>85 for u in F[i]):
            T[i]=G[i]='keeper' 

    for z,x,y,r,d,w,v in [(555,53,-158,53,22,blend(C,N,.22),.08),(523,54,-170,53,21,C,.31),(486,55,-185,57,22,blend(C,'spine',.17),.65),(457,54,-196,58,23,blend(C,'spine',.31),.81),(436,51,-201,56,23,blend(C,'spine',.4),.97)]:
        def vert(a,i):
            u=spow(sin(a),.62)
            return point(x+r*u,y-spow(cos(a),.65)*d+u*11,z+u*8,w,u,v)
        n=circle(8,vert)
        if z==555:hole=align(hole,n)
        link(hole,n,'end','end',seam=4);hole=n
    fan(hole,point(51,-203,423,w,0,1),'end','end')
    return rows[-1]
def head(loop):
    h='head';rows=[]
    for z,r,d,cy in [(709,158,150,0),(727,210,201,-6),(743,250,230,-10),(777,278,248,-12),(817,294,258,-12),(866,300,265,-9),(914,295,264,-8),(943,286,260,-7),(988,273,252,-4),(1040,260,235,0),(1090,240,216,3),(1131,210,190,6),(1163,162,151,8),(1186,100,98,10)]:
        def vert(a,i):
            c=cos(a);x=r*sin(a);y=cy-d*c;zp=z;b=h
            ff=max(c,0)**5
            y-=ff*{693:5,713:13,743:33,777:36,817:24,866:21,914:13}.get(z,0)
            if z<777:
                b=mix(h,1,'neck',.53*smoothstep(790,680,z)*(1-.5*ff),'jaw',ff*(.72 if z==743 else .25))
                zp-=ff*(8 if z==743 else 0)
            if z==777:b=blend(h,'jaw',.32*ff)
            if z==817:zp+=ff*5
            if 943<=z<=1090 and min(i,32-i)<=4:
                m=min(i,32-i)
                X=[0,42,98,161,213][m];x=signed(x)*X
                y=cy-d*sqrt(max(.01,1-(X/r)**2))
                if z==943:zp+=[38,27,-5,-13,-16][m]
                if z==988:zp+=3
                if z==1090:zp+=[22,17,14,6,-7][m]
            if z==1131 and min(i,32-i)<5:zp+=5
            return point(x,y,zp,b)
        rows.append(circle(32,vert))
    # neck transition with 5:8 meridians per quadrant
    lp=rows[0]
    link([loop[round(i*20/32)%20] for i in range(32)],lp,'head','under')
    holes=[(-4,4,4,7),(-3,3,2,4),(1,4,7,10),(-4,-1,7,10),(7,9,8,10),(23,25,8,10),(6,10,11,13),(22,26,11,13)]
    muzzleloop,mouthloop,el,er,earl,earr,hl,hr=loopgrid(rows,holes,'head',lambda i,j:('headF' if (i<8 or i>=24) else 'headB') if j<12 else 'crown')
    fan(rows[-1],point(0,9,1200,h),'head','crown')
    for s,loop1,loop2,loop3 in [(1,el,earl,hl),(-1,er,earr,hr)]:
        eye(s,loop1)
        ear(s,loop2)
        horn(s,loop3)
    muzzle(muzzleloop);mouth(mouthloop)
def eye(s,loop):
    side=lr(s)
    rows=[]
    for j in range(9):
        row=[]
        for i in range(9):
            a=(i-4)/4;d=sqrt(1-a*a*.94)
            x=125+64*a;lo=985-29*d-8*a;hi=985+31*d-8*a
            z=[lo-6,lo,lo+(hi-lo)*.30,lo+(hi-lo)*.66,hi,hi+10,1044-7*a+5*d,1061-12*a+8*d,1077-11*a+7*d][j]
            dep=np.interp(z,[930,980,1040,1100],[268,258,235,210])
            r=np.interp(z,[930,980,1040,1100],[290,275,260,239])
            y=-dep*sqrt(1-(x/r)**2)-d*[1,6,13,15,12,10,7,7,3][j]
            if j<=5:
                lid=[0,0,.28,.66,1,1][j]*d
                b=blend('head','lid'+side,lid)
            else:b=mix('head',1-[.45,.84,.49][j-6],'brow'+side,[.45,.84,.49][j-6],'lid'+side,.12 if j==6 else 0)
            row.append(point(s*x,y,z,b,a,(z-lo)/(hi-lo)))
        rows.append(row)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):link(a,b,'eye' if 1<=j<=3 else 'orbit','eye'+side,False)
    outer=rows[0][:-1]+[r[-1] for r in rows[:-1]]+rows[-1][:0:-1]+[r[0] for r in rows[:0:-1]]
    # connect rectangular loops with exactly matched corners
    old=align(loop,[outer[i] for i in [0,3,5,8,11,13,16,19,21,24,27,29]])
    link([old[round(i*3/8)%12] for i in range(32)],outer,'orbit','eye'+side)
def muzzle(loop):
    # underside lifted for the smile
    for rx,rz,z,depth,rounding in [(164,77,893,299,40),(169,87,892,316,37),(160,87,890,344,34),(140,76,892,366,24),(99,53,895,380,13),(47,24,897,387,5)]:
        def vert(a,i):
            t=cos(a);u=spow(sin(a),.93)
            return point(rx*u,-depth+rounding*u*u+4*max(t,0),z-rz*t+max(t,0)**4*5+10*u*u-3*exp(-(u/.21)**2),blend('head','jaw',.05*max(t,0)),u,t)
        new=circle(22,vert)
        if rx==164:loop=align(loop,new)
        link(loop,new,'nose' if rx!=164 else 'rim','nose')
        loop=new
    fan(loop,point(0,-390,897,'head'),'nose','nose')
def mouth(loop):
    for k,(r,top,bot,mid,d) in enumerate([(98,816,750,818,288),(84,810,763,809,299),(69,803,777,802,302),(66,813,760,795,271),(61,823,755,792,211)]):
        def vert(a,i):
            u=sin(a);v=cos(a);c=abs(u)**2.4
            z=(top if v<0 else bot)+(mid-(top if v<0 else bot))*(1-abs(v))
            side='mouth'+lr(signed(u))
            mw=abs(u)**2.6*(.68 if k<=2 else .49)
            jaw=(1-mw)*(.76 if v>0 else .10)*(1 if k<=2 else .88 if k==3 else .62)
            return point(r*u,-d+u*u*16,z,mix('head',1-mw-jaw,'jaw',jaw,side,mw),u,v)
        new=circle(16,vert)
        if k==0:loop=align(loop,new)
        link(loop,new,'lip' if k<=1 else 'inside','lips' if k<=2 else 'cavity',seam=0 if k>=3 else None)
        loop=new
    # tongue emerges from the back of the cavity
    for k,(r,y,z,d,amount) in enumerate([(36,-199,781,9,.05),(34,-228,782,9,.18),(33,-259,785,9,.55),(28,-281,787,9,.85),(18,-289,788,7,1)]):
        new=circle(16,lambda a,i:point(r*sin(a),y,z-d*cos(a),mix('jaw',(1-amount)*.7,'head',(1-amount)*.3,'tongue',amount),sin(a),k))
        link(loop,new,'inside' if k==0 else 'tongue','throat' if k==0 else 'tongue',seam=0)
        loop=new
    fan(loop,point(0,-294,788,'tongue',0,5),'tongue','tongue')
def ear(s,loop):
    side=lr(s)
    for k,(x,y,z,r,d,w) in enumerate([(254,0,1049,36,40,.05),(283,-7,1048,41,43,.29),(316,-17,1038,64,52,.55),(356,-17,1021,78,57,.69),(402,-21,998,77,54,.78),(437,-25,984,60,48,.82),(462,-28,978,37,32,.85)]):
        def vert(a,i):
            p=sin(a);q=cos(a)
            b=mix('head',1-w*.22,'ear1'+side,w*.18,'ear2'+side,w*.04)
            return point(s*(x+p*r*.30),y-q*d+max(q,0)**5*[0,9,59,69,57,31,3][k],z+p*r,b,p,k)
        new=circle(12,vert)
        if k==0:
            a=[new[round(i*12/8)] for i in range(8)]
            l=align(loop,a)
            link([l[round(i*8/12)%8] for i in range(12)],new,'ear','earB'+side)
        else:link(loop,new,'ear',lambda i:'ear'+('B' if 3<=i<9 else 'F')+side)
        loop=new
    fan(loop,point(s*478,-32,974,W[loop[0]],0,7),'ear','earB'+side)
def horn(s,loop):
    side=lr(s)
    for k,(h,r) in enumerate([(0,59),(15,53),(25,78),(35,89),(48,93),(62,89),(72,80),(76,73),(104,70),(126,54),(143,31),(149,27),(159,46),(178,58),(192,62),(211,55),(225,37)]):
        def vert(a,i):
            u=sin(a);v=cos(a)
            rad=r*(1+(.045*sin(i*4.5+k*2.8) if k>=12 else .024*cos(i*3)))
            return point(s*(149+h*.35+u*rad*.94),-9+h*.06-v*rad,1173+h*.94-u*rad*.34,'head',0,h)
        n=circle(12 if k<2 else 16,vert)
        if k==0:loop=align(loop,n)
        if k==2:loop=[loop[round(i*12/16)%12] for i in range(16)]
        tag='horn' if k<=2 else ('pom' if k>11 else 'hat')
        link(loop,n,tag,('hat' if k<=11 else 'pom')+side,seam=len(n)//2)
        loop=n
    fan(loop,point(s*235,4,1400,'head',0,232),'pom','pom'+side)
def sculpt():
    head(scarf(torso()))
    # Remove temporary construction points and choose short diagonals
    used=sorted(set(v for f in F for v in f)); index={v:i for i,v in enumerate(used)}
    tris=[];tags=[];charts=[]
    for f,t,g in zip(F,T,G):
        if len(f)==4 and np.linalg.norm(V[f[0]]-V[f[2]])>np.linalg.norm(V[f[1]]-V[f[3]]):f=f[1:]+f[:1]
        for i in range(1,len(f)-1):
            tris.append([index[k] for k in [f[0],f[i],f[i+1]]])
            tags.append(t);charts.append(g)
    edges=defaultdict(list)
    for i,tri in enumerate(tris):
        for a,b in zip(tri,tri[1:]+tri[:1]):edges[edge(a,b)].append((i,a<b))
    print(' VERTS',len(used),'TRI',len(tris),Counter(tags),'edges',Counter(map(len,edges.values())))
    adj=defaultdict(list)
    for e,pair in edges.items():
        if len(pair)!=2: print('bad',e,pair);continue
        (a,x),(b,y)=pair
        adj[a].append((b,x==y)); adj[b].append((a,x==y))
    flip={0:False};queue=[0]
    for i in queue:
        for b,c in adj[i]:
            if b in flip:assert flip[b]==(flip[i]^c)
            else:flip[b]=flip[i]^c;queue.append(b)
    print('connected',len(queue))
    return np.array(V)[used],np.array([f[::-1] if flip[i] else f for i,f in enumerate(tris)]),np.array(tags),np.array(charts),{edge(index[a],index[b]) for a,b in cuts},np.array(A)[used],[W[i] for i in used]
if __name__=='__main__':sculpt()
