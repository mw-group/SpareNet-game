"""Build the closed surfaces from hand-drawn contours and their shared edge loops.
Coordinates follow the turnaround drawing, in pixels, with +Y toward the back
and the last axis pointing down. The last step converts to Blender metres.
"""
import numpy as np, math, collections
from math import pi,sin,cos,sqrt,exp,atan2
P=[]; W=[]; F=[]
H='head'; B='chest'; L='hips'
def pt(x,y,z,w=H):
    P.append((float(x),float(y),float(z)))
    W.append({w:1.} if type(w)==str else {k:v for k,v in w.items() if v>0.00001})
    return len(P)-1
def mix(a,b,q):
    return {a:1-q,b:q}
def face(k,vs,uv):
    assert len(set(vs))==len(vs)
    if len(vs)==4:
        # Choose the shorter diagonal in the sculpt
        a,b,c,d=[P[i] for i in vs]
        if math.dist(b,d)<math.dist(a,c):
            vs=vs[1:]+vs[:1];uv=uv[1:]+uv[:1]
        face(k,vs[:3],uv[:3]);face(k,[vs[i] for i in (0,2,3)],[uv[i] for i in (0,2,3)])
    else: F.append((k,vs,uv))
def link(k,a,b,va,vb,start=0,end=1,skip=(),ua=None,ub=None):
    if ua is None: ua=np.linspace(start,end,len(a))
    if ub is None: ub=np.linspace(start,end,len(b))
    i=j=0; na=len(a)-1;nb=len(b)-1
    while i<na or j<nb:
        t=(i+0.5)/na if i<na else 2
        s=(j+0.5)/nb if j<nb else 2
        ni=i+int(t<=s+.32/max(na,nb))
        nj=j+int(s<=t+.32/max(na,nb))
        if i not in skip:
            vs=[a[i]];uv=[(ua[i],va)]
            if ni!=i: vs.append(a[ni]);uv.append((ua[ni],va))
            if nj!=j: vs.append(b[nj]);uv.append((ub[nj],vb))
            vs.append(b[j]);uv.append((ub[j],vb))
            face(k,vs,uv)
        i,j=ni,nj
def loop(r,offset=0):
    return [r[(i+offset)%len(r)] for i in range(len(r)+1)]
def band(k,a,b,va,vb,offset=0,**kw):
    link(k,loop(a,offset),loop(b,offset),va,vb,**kw)
def fan(k,a,c,va,vb,offset=0,start=0,end=1):
    r=loop(a,offset);n=len(a)
    for i in range(n):
        u=start+(end-start)*i/n;d=(end-start)/n
        face(k,[r[i],r[i+1],c],[(u,va),(u+d,va),(u+.5*d,vb)])
def symrow(pts,w=H):
    return [pt(*p,w) for p in pts+[(-x,y,v) for x,y,v in pts[1:-1][::-1]]]
def split(r,s):return [r[s*i] for i in range(len(r)//2+1)]
def mark(s): print(s,len(P),len(F))
def hole(rows,a,b,i,j,s=1):
    return [rows[a][k*s] for k in range(i,j)]+[rows[k][j*s] for k in range(a,b)]+[rows[b][k*s] for k in range(j,i,-1)]+[rows[k][i*s] for k in range(b,a,-1)]
# Face. Under the sweeping hairline the edges are drawn closer together for the nose,
# the helix of the ear and the onset of the long temple ringlets.
rows=[]
def skull(xyz,xr,yr,vr,bulge=0):
    x0,y0,v0=xyz[-1]
    rr=[]
    for i in range(1,9):
        t=i*pi/16
        x=(xr+(x0-xr)*max(0,1-i/2))*cos(t)
        y=y0+(yr-y0)*sin(t)
        v=vr+(v0-vr)*cos(t)**2
        q=1+bulge*(.6*cos(t*10+v*.018)+.4*cos(t*16+v*.012))
        rr.append((x*q,y*q,v))
    rows.append(symrow(xyz+rr))
for v,rx,front,side,vs,xr,yr,vr in [
    (280,58,-61,1,276,67,66,278),(275,80,-85,0,265,97,91,273),
    (264,99,-104,-3,250,118,104,266),(245,113,-120,-6,235,136,120,255),
    (226,121,-130,-9,221,146,137,240),(210,125,-134,-11,209,150,149,225),
    (204,126,-136,-12,202,152,154,216),(198,127,-136,-13,196,154,158,207),
    (190,127,-135,-14,189,155,161,198),(176,128,-134,-15,177,157,164,182),
    (154,129,-134,-16,171,158,166,165)]:
    xyz=[]
    for i,t in enumerate([0,.074,.175,.31,.47,.646,.813,1,1.205,1.404,pi/2]):
        x=rx*sin(t)**.962
        y=side+(front-side)*cos(t)**.81
        z=v+(vs-v)*sin(t)**3
        if v==154:z+=max(0,i-7)*1.2
        if v==176:z+=max(0,i-7)*1.2
        y-=exp(-((x-53)/28)**2-((v-180)/22)**2)*3
        if i<2:
            y-={210:1,204:10,198:13,190:5,176:1}.get(v,0)*[1,.67][i]
            if i==1 and v in (198,204): x*=1.15
        xyz.append((x,y,z))
    skull(xyz,xr,yr,vr,.012)
# rows to temples, undercut and raised rolled fringe
def brow(X,Y,Z,*r):
    skull(list(zip(X,Y,Z)),*r)
brow([0,12,28,46,65,83,98,111,120,126,130],[-130,-130,-128,-124,-117,-108,-96,-81,-61,-40,-15],[121,122,123,128,136,144,151,159,165,168,170],159,165,151,.013)
brow([0,12,28,46,65,83,98,111,120,126,131],[-121,-121,-119,-116,-112,-105,-95,-82,-62,-40,-15],[85,83,88,104,119,132,142,148,154,158,163],159,162,139,.014)
brow([0,13,29,47,67,87,105,121,134,143,145],[-133,-133,-132,-130,-126,-120,-111,-97,-77,-51,-15],[84,81,87,107,127,142,153,158,161,161,158],159,158,127,.013)
brow([0,14,31,51,71,93,113,130,145,154,157],[-144,-145,-145,-144,-140,-134,-125,-111,-89,-60,-17],[78,73,79,101,124,143,156,162,162,156,149],158,151,113,.013)
brow([0,16,34,55,76,97,118,136,151,160,161],[-147,-151,-154,-154,-148,-141,-131,-115,-93,-58,-13],[67,58,64,84,107,126,139,144,144,139,132],156,144,98,.014)
brow([0,17,36,56,78,99,118,134,149,156,155],[-137,-145,-149,-148,-140,-132,-119,-105,-85,-51,-10],[58,45,48,62,86,106,118,125,125,119,111],149,130,80,.014)
brow([0,18,36,56,77,96,114,129,141,146,148],[-119,-129,-132,-130,-125,-115,-103,-87,-67,-40,-6],[49,37,37,47,63,85,99,107,106,98,90],142,116,64,.014)
brow([0,17,35,55,72,91,106,118,127,134,137],[-102,-107,-111,-110,-104,-96,-83,-69,-52,-28,-4],[40,29,30,39,51,66,76,82,81,76,71],131,98,49,.014)
brow([0,16,33,48,65,80,92,102,111,116,118],[-77,-80,-84,-84,-78,-70,-61,-50,-37,-20,0],[34,25,24,29,36,45,55,60,61,58,55],113,79,37,.014)
for rx,ry,z in [(89,57,35),(51,31,27)]:
    skull([(rx*sin(t*pi/20),7-ry*cos(t*pi/20),z+(-7 if rx>60 else -4)*cos(t*pi/20)+max(0,1-t)*4) for t in range(11)],rx,ry+7,z-3)
# Bring forward the hair shadow at the temples
for j in range(11):
    for s in [-1,1]:
        for m in (6,7,8):
            if j<7: continue
            idx=rows[j][s*m]
            x,y,v=P[idx]
            d={7:1,8:4,9:6,10:7,11:6}[j]
            P[idx]=(x-s*d*.61,y+d*.77,v)
neck=[pt(30*sin(t*pi/10),-29*cos(t*pi/10),285,mix(B,H,.59)) for t in range(20)]
band('neck',neck,rows[0],.6,0)
vface=[1,.947,.87,.767,.685,.619,.586,.55,.512,.445,.347,.185,0]
vfr=[1,.91,.79,.61,.44,.29,.16,.065,0]
vrear=[1,.982,.955,.918,.87,.829,.8,.769,.734,.691,.651,.612,.578,.545,.501,.456,.396,.338,.268,.194,.107,.038]
for j in range(len(rows)-1):
    for s in (-1,1):
        a=split(rows[j],s); b=split(rows[j+1],s)
        if j<12:
            link('face',a[:11],b[:11],vface[j],vface[j+1],.5,.5+.5*s,skip=[9] if 4<=j<9 else [])
        elif j<20:
            link('bang',a[:11],b[:11],vfr[j-12],vfr[j-11],.5,.5+.5*s,skip=[6,7] if 12<=j<14 else [])
        else:
            link('crown',a[:11],b[:11],(22-j)/2,(21-j)/2,.5,.5+.5*s)
        link('mane',a[10:],b[10:],vrear[j],vrear[j+1],.5+.5*s,.5,skip=([0] if 4<=j<9 else [])+([6,7] if 2<=j<6 else []))
c=pt(0,7,25)
for s in [-1,1]:
    for a,k,v in [(split(rows[-1],s)[:11],'crown',.5),(split(rows[-1],s)[10:],'mane',.038)]:
        for i in range(len(a)-1):
            u=lambda t:.5+s*.5*(t/10 if k=='crown' else 1-t/8)
            face(k,[a[i],a[i+1],c],[(u(i),v),(u(i+1),v),(u(i+.5),0)])
mark('head')
for s in [-1,1]:
    label=str(s)
    a=hole(rows,4,9,9,11,s)
    # Rim runs bottom to top around back, through 14 steps
    for rn,(cx,ry,rz,frac) in enumerate([(142,19,22,.34),(148,16,19,.68)]):
        b=[]
        for i in range(14):
            t=(i-1)*pi/7
            y=-18+sin(t)*ry-3*cos(t)
            b.append(pt(s*(cx+.32*(y+18)-2*cos(t)),y,200+cos(t)*rz))
        band('ear'+label,a,b,[0,.34,.68][rn],frac)
        a=b
    fan('ear'+label,b,pt(s*140,-17,199),.68,1)
    a=hole(rows,12,14,6,8,s)
    t0=0
    for x,y,v,rx,ry,turn,q in [
        (126,-101,174,17,15,.02,.105),(128,-101,198,19,18,.09,.23),
        (131,-99,223,21,20,.0,.36),(129,-94,244,21,19,-.25,.46),
        (121,-95,267,19,18,-.40,.57),(112,-99,289,16,15,-.26,.68),
        (111,-106,305,14,13,.18,.76),(116,-111,317,12,11,.81,.83),
        (127,-114,324,10,9,1.42,.89),(139,-115,322,8,7,2.08,.938),
        (144,-114,314,7,6,2.92,.966),(143,-113,308,5.4,5.3,3.56,.989)]:
        b=[]
        for i in range(8):
            t=pi-i*pi/4
            u=cos(t)*rx;d=sin(t)*ry
            b.append(pt(s*(x+cos(turn)*u-14*q**3),y+d+16*q**4,v-sin(turn)*u-11*q**4))
        band('curl'+label,a,b,t0,q,2)
        a=b;t0=q
    fan('curl'+label,a,pt(s*125,-97,294),q,1,2)
mark('ears/locks')
# Hair tie and gathered tail. The tail arcs back and flicks to one side.
t0=.0
for x,y,v,rx,ry,turn,tilt,q in [
    (0,140,253,27,21,0,.77,.07),(0,146,270,34,27,0,.37,.132),
    (1,146,287,46,37,0,.17,.222),(2,147,310,61,49,.12,.03,.333),
    (6,147,341,70,56,.05,0,.458),(6,149,371,69,56,-.1,.073,.58),
    (-1,151,398,60,51,-.35,.03,.695),(-13,148,422,47,41,-.61,-.17,.79),
    (-32,141,439,31,30,-1.16,-.27,.874),(-49,134,440,18,18,-1.85,-.24,.929),
    (-58,132,430,10,11,-2.57,-.11,.967)]:
    b=[]
    for i in range(16):
        t=i*pi/8
        rad=1+.031*cos(6*t+q*5)
        u=rx*sin(t)*rad;d=-ry*cos(t)*rad
        b.append(pt(x+cos(turn)*u,y+cos(tilt)*d,v-sin(turn)*u-sin(tilt)*d,mix(H,B,.68*max(0,min(1,(v-279)/130)))))
    if t0: band('tail',a,b,t0,q)
    else:
        rim=hole(rows,2,6,16,20)
        band('tail',[rim[2-i] for i in range(16)],b,0,q)
    a=b;t0=q
fan('tail',a,pt(-55,132,419,mix(H,B,.68)),q,1)
# gathered double bow with rolled outer ends
for i,(x,y,z,dy,dz) in enumerate([
    (-54,155,272,9,14),(-49,161,269,16,20),(-36,164,266,14,18),(-13,168,264,9,10),
    (-9,165,263,14,11),(9,165,263,14,11),(13,168,264,9,10),(36,164,266,14,18),(49,161,269,16,20),(54,155,272,9,14)]):
    b=[]
    for j in range(8):
        t=pi*j/4
        b.append(pt(x+sin(t)*(-x/7),y+21.5-cos(t)*dy+sin(t)*dz*.46,z-11+sin(t)*dz+cos(t)*dy*.4))
    q=(x+61)/122
    if i: band('bow',a,b,t0,q)
    else: fan('bow',b,pt(-58,175.5,262),q,0)
    a=b;t0=q
fan('bow',a,pt(58,175.5,262),q,1)
mark('ribbon')
tor=[]
for i,(v,rx,ry,q) in enumerate([
    (298,31,30,0),(302,41,38,.09),(312,61,47,.21),
    (322,83,54,.315),(342,85,60,.475),(364,79,62,.61),(383,74,60,.735),
    (391,74,61,.825),(400,75,60,.91),(404,74,59,1)]):
    b=[]
    for j in range(24):
        t=j*pi/12
        d=abs(sin(t))
        z=v+[1,2,2,1,0,-1,0,0,0,0][i]*cos(t)
        if i in (2,3):z-=d**3*(i-1)*2
        x=rx*sin(t)
        if i==6:
            x-=math.copysign(11*d**9,x)
            z-=16*d**9
        if i==7:
            x-=math.copysign(3*d**8,x)
        y=-ry*cos(t)
        if i in (3,4,5) and abs(cos(t))>.6:y-=2
        fac=max(0,min(.75,(abs(x)-48)/185)) if 3<=i<=5 else 0
        b.append(pt(x,y,z,{B:1-fac,('armR' if x>0 else 'armL'):fac}))
    if i==0:band('neck',neck,b,.6,1)
    else:
        band('top',a,b,t0,q,12,skip=list(range(4,8))+list(range(16,20)) if 3<i<=6 else [])
    tor.append(b);a=b;t0=q
mark('bodice')
for s in [-1,1]:
    arm='armR' if s>0 else 'armL'
    key='sleeve'+str(s)
    a=hole(tor,3,6,4,8,s); t0=0
    for i,(x,y,z,r,d,g,wt,q) in enumerate([
        (89,0,349,30,33,1.06,.275,.13),(107,-1,358,31,32,.92,.51,.22),
        (126,-5,391,33,32,.664,.798,.456),
        (143,-7,410,36,34,.71,1,.59),(153,-9,424,38,36,.66,1,.69),
        (158,-10,433,36,34,.63,1,.747),(159,-10,436,33,31,.63,1,.77),
        (163,-11,441,36,34,.63,1,.81),(171,-12,452,36,34,.63,1,.905),
        (173,-13,456,33,31,.63,1,.946),(173,-13,456,24,23,.63,1,1)]):
        b=[]
        for j in range(14):
            t=(j-2)*pi/7
            h=cos(t)*r*(1+.02*cos(5*t+i*.7));u=sin(t)*d
            b.append(pt(s*(x+cos(g)*h),y+u,z-sin(g)*h,mix(B,arm,wt)))
        band(key,a,b,t0,q,9)
        a=b;t0=q
    # Palm runs from base of thumb to metacarpals
    def point(h,d,l):
        return pt(s*(173+.571*l+.821*h),-13+d-.11*l,456+.821*l-.571*h,arm)
    key='palm'+str(s)
    palm=[a];t0=0
    for i,(l,r,d,h,q) in enumerate([(8,20,23,0,.10),(21,21,28,0,.24),(34,20,30,-2,.41),(43,17,29,-5,.51)]):
        b=[]
        for j in range(12):
            t=(j-2)*pi/6
            b.append(point(h+r*cos(t),sin(t)*d,l-(2 if i>1 else 0)*sin(t)**2))
        band(key,a,b,t0,q,0,skip=[9,10] if i in (1,2) else [])
        a=b;t0=q;palm.append(b)
    a=hole(palm,1,3,9,11)
    key='thumb'+str(s)
    for i,(l,h,d,r,q) in enumerate([(23,-20,-29,10,.38),(34,-25,-33,10,.7),(43,-26,-33,8,.87)]):
        b=[]
        for j in range(8):
            t=(j-1)*pi/4
            b.append(point(h+.76*r*sin(t)-[.35,.55,.72][i]*r*cos(t),d-.72*r*sin(t)-[.35,.55,.72][i]*r*cos(t),l-[.89,.57,.27][i]*r*cos(t)))
        band(key,a,b,0 if i==0 else t0,q)
        a=b;t0=q
    fan(key,a,point(-24,-32,48),q,1)
    a=palm[-1]
    # cross edges between digits are shared
    # indices 11(front), 0,1,2,3,4,5(back),6,7,8,9,10
    for j,inds in enumerate([[10,11,0,1,9],[9,1,2,8],[8,2,3,7],[7,3,4,5,6]]):
        d=[-20,-7,7,20][j];l=[23,27,24,17][j]
        aa=[a[m] for m in inds];t0=.51
        for i,q in enumerate([.56,.83,.947]):
            b=[]
            for k in range(len(aa)):
                t=2*pi*k/len(aa)+[3.80,3.93,3.93,4.0][j]
                dh=cos(t)*[13,10,7.4][i]
                dd=sin(t)*[7.8,7.4,7][i]
                b.append(point([-6,-11,-16][i]+dh,d*[1.035,1.13,1.15][i]+dd,43+[.14,.60,.9][i]*l+dh*[.1,.4,.6][i]))
            link('finger'+str(j)+'_'+str(s),loop(aa),loop(b),(t0-.51)/.49,(q-.51)/.49)
            aa=b;t0=q
        fan('finger'+str(j)+'_'+str(s),aa,point(-19,d*1.15,43+l),(q-.51)/.49,1)
for i,(key,tr,uv) in enumerate(F):
    if key.startswith('palm'):
        F[i]=key,tr,[(u,v/.51) for u,v in uv]
mark('hands')
# Cotton skirt. Front of hem lifts with the thigh, back stays nearer the seat
# in the sitting animation. Cross-blend the fabric over the centre line.
def skirtw(x,y,p,r,chest):
    f=.5+.5*math.tanh(x/53)
    return {B:chest,L:1-chest-p,'legR':p*f,'legL':p*(1-f)}
a=tor[-1];t0=0
for v,rx,ry,fold,arc,leg,chest,q in [
    (413,82,66,3,0,0,.83,.05),(454,99,86,6,1,.04,.52,.26),
    (518,125,105,9,2,.24,.17,.6),(576,141,117,10,3,.44,.01,.9),
    (594,143,119,10,4,.54,0,.979),(597,141,117,10,4,.56,0,1)]:
    b=[]
    for j in range(40):
        t=j*pi/20
        flute=cos(10*t)
        r=fold*(.8*flute-.26*cos(20*t)+.08*sin(4*t))
        x=(rx+r)*sin(t);y=-(ry+r)*cos(t)
        front={413:0,454:.385,518:.616,576:.695,594:.754,597:.767}[v]
        weight=leg*.55+(front-leg*.55)*(.5+.5*cos(t))
        b.append(pt(x,y,v+arc*flute,skirtw(x,y,weight,0,chest)))
    link('skirt',loop(a,len(a)//2),loop(b,20),t0,q)
    t0=q;a=b
b=[pt(119*sin(t*pi/12),-86*cos(t*pi/12),586,skirtw(0 if t%12==0 else 119*sin(t*pi/12),0,.62+.155*cos(t*pi/12),0,0)) for t in range(24)]
link('lining',loop(a),loop(b),0,.40)
hull=[]
for j in range(24):
    t=j*pi/12
    x=98*sin(t);y=-49*cos(t)*(1+.65*abs(sin(t)))
    hull.append(pt(x,y,560,skirtw(x,y,.85+.08*cos(t),0,0)))
band('lining',b,hull,.40,.8)
bridge=[pt(0,d,560,{'legL':.45,'legR':.45,L:.1}) for d in [24,0,-24]]
mark('skirt')
for s in [-1,1]:
    leg='legR' if s>0 else 'legL'
    key='leg'+str(s)
    a=[hull[i*s] for i in range(13)]+bridge
    a=a[2:]+a[:2];t0=0
    for i,(v,rx,ry,y0,sx,q) in enumerate([
        (578,37,39,0,52,.117),(620,33,34,0,54,.33),
        (638,31,32,0,54,.437),(641,36,39,-3,54,.485),
        (648,40,53,-11,54,.562),(657,43,64,-17,54,.674),
        (671,45,68,-20,54,.766),(680,44,67,-20,54,.807),
        (684,45,68,-20,54,.865),(690,43,66,-20,54,.929),(694,41,62,-20,54,1)]):
        b=[]
        for j in range(16):
            t=pi*j/8
            def power(x,p):return math.copysign(abs(x)**p,x)
            r=0 if i<4 else (i-3)/3 if i<6 else 1
            y=y0-ry*power(cos(t),1-.18*r)
            x=sx+rx*power(sin(t),1-.16*r)*(1+.057*r*cos(t))-.054*y
            z=v+max(0,cos(t))*[0,1,3,5,4,1,0,0,0,0,0][i]
            b.append(pt(s*x,y,z,leg))
        band(key,a,b,t0,q,8)
        a=b;t0=q
    c=pt(s*54,-20,694,leg)
    for j in range(16):
        def suv(n):return (.5+.49*sin(n*pi/8),.5+.49*cos(n*pi/8))
        face('sole'+str(s),[a[j],a[(j+1)%16],c],[suv(j),suv(j+1),(.5,.5)])
mark('shoe')
# The relaxed arm bows away from the skirt, then turns in toward the palm.
for i,(x,y,v) in enumerate(P):
    k='armR' if x>0 else 'armL'
    if k not in W[i] or W[i][k]<.27: continue
    w=W[i][k]
    w=min(.889,w)
    W[i]=mix(B,k,w)
    f=max(0,min(1,(v-365)/91*.5+(abs(x)-96)/77*.5))
    P[i]=(x-2*f*np.sign(x),y,v+13*f)
# Orient each component by edge adjacency and signed volume
edges=collections.defaultdict(list)
for j,(k,f,uv) in enumerate(F):
    for x,y in zip(f,f[1:]+f[:1]):
        edges[min(x,y),max(x,y)].append((j,x<y))
bad=[(key,val) for key,val in edges.items() if len(val)!=2]
print('open edges',len(bad),bad[:10])
used={i for k,f,uv in F for i in f}
assert not bad
# Discard the interior points of the cutouts for the sleeves, ears and hair.
new={o:i for i,o in enumerate(sorted(used))}
rev={};shells=[]
for j in range(len(F)):
    if j in rev:continue
    rev[j]=False; queue=[j]
    for l in queue:
        f=F[l][1]
        for x,y in zip(f,f[1:]+f[:1]):
            for r,sign in edges[min(x,y),max(x,y)]:
                if l==r:continue
                val=rev[l]^(sign==(x<y))
                if r in rev:assert rev[r]==val
                else:rev[r]=val;queue.append(r)
    shells.append(queue)
    ar=np.array([[P[i] for i in F[t][1]] for t in queue])
    vol=sum(np.linalg.det(ar)*np.array([1-2*rev[t] for t in queue]))
    print('shell',len(queue),round(abs(vol)/6))
    for t in queue:
        k,f,uv=F[t]
        # y down the sheet is -Z
        if rev[t]^(vol>0):f.reverse();uv.reverse()
        F[t]=k,[new[m] for m in f],uv
P=np.array([P[o] for o in sorted(used)])
W=[W[o] for o in sorted(used)]
V=(P-[0,0,694])*np.array([1,1,-1])*(1.5625/(694-P[:,2].min()))
