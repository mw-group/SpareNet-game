"""Paperboats • garden snail. Control cage units are mm, angles in turns except where specified."""
import numpy as np, math
from math import sin,cos,pi,exp,log,sqrt
T=2*pi
V=[];W=[];F=[];parts={}
def add(p,w):
    if isinstance(w,str): w={w:1}
    W.append({k:v for k,v in w.items() if v>0})
    V.append(np.array(p,dtype=float))
    return len(V)-1
def mix(a,b,t):
    return {a:1-t,b:t}
def face(f,uv):
    # split according to the shorter diagonal
    if len(f)==4:
        i,j,k,l=f
        if np.linalg.norm(V[i]-V[k])>np.linalg.norm(V[j]-V[l]):
            f=f[1:]+f[:1];uv=uv[1:]+uv[:1]
        face(f[:3],uv[:3]);face([f[0],f[2],f[3]],[uv[0],uv[2],uv[3]])
    else:
        F.append((f,part,np.array(uv)))
def section(name):
    global part
    part=name;parts[name]=len(V)
def join(a,b,ua,ub,skip=()):
    # stitch arbitrary two loops carrying texture coordinates across the wrap
    i=j=0;m=len(a);n=len(b)
    while i<m or j<n:
        e=(i+.5)/m if i<m else 10; f=(j+.5)/n if j<n else 10
        im=i;jn=j
        if e<=f+1e-6:i+=1
        if f<=e+1e-6:j+=1
        if m==n and im in skip:continue
        vs=[a[im%m]];ps=[ua[im]]
        if i>im:vs.append(a[i%m]);ps.append(ua[i])
        if j>jn:vs.append(b[j%n]);ps.append(ub[j])
        vs.append(b[jn%n]);ps.append(ub[jn])
        face(vs,ps)
def line(r,t,offset=0):
    return [(offset+i/len(r),t) for i in range(len(r)+1)]
def bridge(a,b,t,u,skip=()):
    join(a,b,line(a,t),line(b,u),skip)
def cap(r,p,t,u):
    for i,v in enumerate(r):
        face([v,r[(i+1)%len(r)],p],[(i/len(r),t),((i+1)/len(r),t),((i+.5)/len(r),u)])
def window(rows,a,b,c,d):
    return [rows[a][j] for j in range(c,d)]+[rows[i][d] for i in range(a,b)]+[rows[b][j] for j in range(d,c,-1)]+[rows[i][c] for i in range(b,a,-1)]
def aligned(ring,target):
    # choose the most direct winding and phase at a junction
    return min([q[k:]+q[:k] for k in range(len(ring)) for q in [ring,ring[::-1]]],key=lambda r:sum(np.linalg.norm(V[r[round(i*len(r)/len(target))%len(r)]]-V[v]) for i,v in enumerate(target)))
section('foot')
# Cross-sections follow the sole, turn up the chest and divide into the two arms
# width, belly YZ, back YZ, body, head, longitudinal
trunk=[
 (57,-33,119,-48,222,.08,0,.044),
 (95,-110,107,-129,257,.10,0,.124),
 (124,-187,106,-188,287,.12,0,.222),
 (138,-282,106,-276,312,.18,0,.333),
 (145,-375,107,-361,321,.31,0,.439),
 (145,-475,108,-411,319,.32,0,.546),
 (146,-567,114,-450,312,.46,0,.643),
 (142,-658,143,-495,325,.61,0,.742),
 (128,-724,195,-522,335,.66,.12,.832),
 (108,-762,253,-548,348,.50,.31,.921),
 (96,-774,310,-567,366,.33,.53,1)]
rows=[]
for i,(rx,y,z,Y,Z,w,h,t) in enumerate(trunk):
    ring=[]
    for j in range(12):
        a=j*T/12;d=(1-cos(a))*.5
        x=rx*sin(a)*(1-.032*cos(a))
        yy=y+(Y-y)*d;zz=z+(Z-z)*d
        if i<7:
            zz+=(-9 if i<5 else -8)*sin(a)**2
            if i==0: yy+=8+5*cos(a)
        if i>=7:
            yy-=9*sin(a)**2*exp(-((i-8)/1.8)**2)
            zz+=4*sin(a)**2
        if 1<=i<=6 and 4<=j<=8:
            # rounded saddle opening
            if i in [1,6]:
                yy+=(-1 if i==1 else 1)*22*(abs(j-6)/2)**2
                x*=.77
            zz+=15*(j!=6)
        if 6<=i<=8 and j in [4,8]:
            yy-=8
        ring.append(add((x,yy,zz),{'low':1-w-h,'body':w,'head':h}))
    if i:
        skip=[]
        if 2<=i<=6:skip+=list(range(4,8))
        if 7<=i<=8:skip+=[3,4,7,8]
        bridge(rows[-1],ring,trunk[i-1][-1],t,skip)
    rows.append(ring)
cap(rows[0],add((0,-3,171),mix('low','body',.08)),trunk[0][-1],0)
saddle=window(rows,1,6,4,8)
arms=[window(rows,6,8,7,9),window(rows,6,8,3,5)]
# Face rings: flattened cheeks and a small muzzle with raised eye volumes, loop into feelers
section('head')
hr=[rows[-1][6:]+rows[-1][:6]]
head=[
# rx ry cy z slant count weight UV
 (114,120,-688,366,14,16,.72,.102),
 (137,130,-697,386,8,20,.91,.194),
 (152,138,-700,407,4,24,1,.290),
 (158,141,-700,432,0,24,1,.380),
 (156,141,-700,460,0,24,1,.470),
 (146,135,-700,490,0,24,1,.567),
 (133,126,-699,520,0,24,1,.662),
 (114,110,-699,547,0,20,1,.756),
 (85,85,-700,568,0,16,1,.850),
 (46,46,-701,583,0,16,1,.940)]
def hu(n,t):
    # emphasise facial painting
    return [(.5+.5*((2*i/n-1)+.23*sin((2*i/n-1)*pi)+.049*sin((2*i/n-1)*T)),t) for i in range(n+1)]
for i,(rx,ry,cy,z,s,n,h,t) in enumerate(head):
    ring=[]
    for j in range(n):
        a=(j/n-.5)*T
        x=rx*sin(a);y=cy-ry*cos(a);zz=z-s*cos(a)
        if cos(a)>0:
            eye=exp(-((abs(x)-67)/40)**2-((z-467)/42)**2)
            cheek=exp(-((abs(x)-96)/34)**2-((z-419)/31)**2)
            muzzle=exp(-(x/33)**2-((z-427)/19)**2)
            mouth=exp(-(x/36)**2-((z-400)/12)**2)
            y-=24*eye+12*cheek+14*muzzle-4*mouth+9*exp(-(x/84)**2-((z-387)/30)**2)
            x*=1+.028*eye
        ring.append(add((x,y,zz),mix('body','head',h)))
    last=hr[-1]
    join(last,ring,hu(len(last),head[i-1][-1] if i else 0),hu(n,t),[4,5,10,11] if i==9 else [])
    hr.append(ring)
apex=add((0,-701,589),'head')
for i in range(16):
    u=hu(16,.94)
    face([hr[-1][i],hr[-1][(i+1)%16],apex],[u[i],u[i+1],((u[i][0]+u[i+1][0])/2,1)])
for side in [-1,1]:
    section('feel'+str(side))
    root=window(hr,9,10,4,6) if side<0 else window(hr,9,10,10,12)
    # sculpt the opening
    for k,idx in enumerate(root):
        a=(k-1+side*.935)*T/6
        
        V[idx]=np.array([side*52+sin(a)*26,-729-25*cos(a),580-side*5*sin(a)-4*cos(a)])
    last=root;t=0
    # x y z radius lean tilt n v
    for x,y,z,r,alpha,beta,n,u in [
        (56,-733,596,18,10,10,6,.09),(66,-742,631,15,20,15,6,.225),
        (81,-753,662,14.5,33,15,6,.365),(105,-765,691,16,43,15,6,.51),
        (113,-769,698,28,43,15,8,.589),(125,-774,711,42,43,15,9,.70),
        (142,-782,729,47,43,15,10,.808),(161,-789,748,39,43,15,9,.90),
        (171,-793,758,25,43,15,8,.96)]:
        al=math.radians(alpha);be=math.radians(beta)
        ring=[]
        for k in range(n):
            a=T*k/n+pi
            point=(side*(x+r*(cos(al)*sin(a)+sin(al)*sin(be)*cos(a))),y+r*cos(be)*cos(a),z+r*(-sin(al)*sin(a)+cos(al)*sin(be)*cos(a)))
            ring.append(add(point,'head'))
        if t==0:last=aligned(last,ring)
        bridge(last,ring,t,u)
        last=ring;t=u
    cap(ring,add((side*176,-795,764),'head'),t,1)
for side in [-1,1]:
    ii=[v for v in V if v[2]>676 and v[0]*side>0]
    dz=779.296875-max(v[2] for v in ii)
    for v in ii:v[2]+=dz*min(1,(v[2]-676)/50)
# A true spiral height field, with loops that follow the growing whorls
section('coil')
A=np.array([0,.682,.73135]);D=np.array([0,-.73135,.682]);X=np.array([-1,0,0]);C=np.array([0,-266,478])
N=24
def shellv(a,r,h):
    return add(C+A*h+X*cos(a)*r+D*sin(a)*r*.957,'shell')
def spiral(a,r):
    return log((r+14)/138)/.66-a/T
def shellh(a,r):
    phase=spiral(a,r)
    hf=np.interp(phase%1,[0,.08,.19,.39,.68,.85,1],[-.366,-.143,.022,.14,.143,-.007,-.366])
    return 190-.00206*r*r-.000000009*r**4 + hf*min(80,(r+14)*.66)*min(1,max(0,(218-r)/42))*min(1,r/16)
def suv(a,r):
    return (.5+.498*r/248*cos(a),.5+.498*r/248*sin(a))
def spoke(i,small):
    vs=[];uv=[];ts=[]
    a=i*T/N
    for k in range(-5,3):
        for frac in ([0,.34,.71] if small else [0,.152,.414,.745]):
            t=k+i/N+frac
            r=138*exp(.66*t)-14
            if not (26<r<67 if small else 75<r<208):continue
            vs.append(shellv(a,r,shellh(a,r)))
            uv.append(suv(a,r));ts.append(t)
    return vs,uv,ts
pole=add(C+A*190,'shell')
def connect_spokes(cols):
    for i,(aa,ua,ta) in enumerate(cols):
        bb,ub,tb=cols[(i+1)%len(cols)]
        j=k=0
        while j+1<len(aa) or k+1<len(bb):
            x=ta[j+1] if j+1<len(aa) else 1e3;y=tb[k+1] if k+1<len(bb) else 1e3
            if abs(x-y)<.112:
                face([aa[j],bb[k],bb[k+1],aa[j+1]],[ua[j],ub[k],ub[k+1],ua[j+1]])
                k+=1;j+=1
            elif x<y:
                face([aa[j],bb[k],aa[j+1]],[ua[j],ub[k],ua[j+1]]);j+=1
            else:
                face([aa[j],bb[k],bb[k+1]],[ua[j],ub[k],ub[k+1]]);k+=1
def boundary(cols,j):
    return [v[0][j] for v in cols],[v[1][j] for v in cols]+[cols[0][1][j]]
small=[spoke(i,True) for i in range(0,N,2)]
large=[spoke(i,False) for i in range(N)]
connect_spokes(small);connect_spokes(large)
vc,uc=boundary(small,0)
for i,x in enumerate(vc):
    face([pole,x,vc[(i+1)%len(vc)]],[(.5,.5),uc[i],uc[i+1]])
v0,u0=boundary(small,-1);v1,u1=boundary(large,0)
join(v0,v1,u0,u1)
v0,u0=boundary(large,-1)
for r,h,rad in [(218,75,213),(241,40,231),(248,-1,248)]:
    v1=[shellv(i*T/N,r,h) for i in range(N)]
    u1=[suv(i*T/N,rad) for i in range(N+1)]
    join(v0,v1,u0,u1)
    v0,u0=v1,u1
section("base")
t=1
for r,h,u in [(230,-66,.683),(177,-129,.454)]:
    ring=[]
    for k in range(N):
        a=k*T/N
        dh=max(0,-sin(a))**3*(4 if h==-66 else 40)
        ring.append(shellv(a,r,h+dh))
    bridge(v0,ring,t,u)
    v0=ring;t=u
saddle=aligned(saddle,v0)
mid=[]
for q,p in enumerate(saddle):
    x,y,z=V[p]
    end=V[v0[round(q*len(v0)/len(saddle))%len(v0)]]
    pp=V[p]*.72+end*.28
    pp[0]=x*.87
    pp[1]=y*.70-86
    pp[2]=min(z+32,.5*z+.5*end[2])
    if q in range(10,18) or q==0:
        r=min((q-14)%18,(14-q)%18)
        pp[1]=[-184,-191,-206,-241,-295][r]
        pp[2]=[269,266,259,266,281][r]
        pp[0]=np.sign(x)*[0,37,66,89,102][r]
    mid.append(add(pp,{'body':.10,'shell':.62,'low':.28}))
# Incurved lip of the shell opening
rim=[]
for k,p in enumerate(mid):
    x,y,z=V[p]
    amt=max(0,min(1,(-y-210)/180))
    last=V[v0[round(k*N/18)%N]]
    front=max(0,min(1,(-y-358)/43))
    yy=y+(-13*front+9*(1-front))
    zz=z+13+front*(34-13*(1-(abs(x)/110)**2))
    xx=x*(1.19-.18*front)
    if k in range(10,18) or k==0:
        r=min((k-14)%18,(14-k)%18)
        yy=[-199,-204,-220,-250,-294][r]
        zz=[284,283,281,288,303][r]
        xx=np.sign(x)*[0,39,77,104,119][r]
    rim.append(add((xx,yy,zz),{'shell':.89,'low':.11}))
bridge(v0,rim,t,.257)
bridge(rim,mid,.257,.13)
bridge(mid,saddle,.13,0)
for side in [-1,1]:
    section("arm"+str(side))
    name='oarR' if side==1 else 'oarL'
    prev=arms[int(side>0)];t=0
    # hand follows the original blade socket, 300,-460,460
    for x,y,z,ry,rz,ang,n,fw,u in [
        (151,-503,324,49,45,30,8,.21,.12),
        (193,-487,357,44,41,44,8,.42,.252),
        (235,-472,407,38,36,39,8,.65,.38),
        (258,-470,443,40,41,21,8,.79,.459),
        (279,-464,458,51,50,7,10,.885,.56),
        (302,-462,463,58,58,-9,10,.964,.663),
        (325,-460,456,54,51,-23,10,1,.78),
        (341,-459,446,42,41,-28,10,1,.895),
        (345,-458.5,436,22,22,-28,8,1,1)]:
        an=math.radians(ang)
        ring=[]
        for i in range(n):
            a=i*T/n+pi
            thumb=max(0,1-abs(u-.66)/.21)*max(0,-sin(a))**2
            dr=1+thumb*.22
            px=x-rz*sin(an)*cos(a)*dr
            py=y+ry*sin(a)*dr
            pz=z+rz*cos(an)*cos(a)*dr
            if .45<u<.91:
                # round the knuckles and bring the thumb under the first finger
                flute=.94 if u in (.56,.78) else 1.03
                if u==.56:flute=1.035
                fat=(flute-1)*max(0,min(1,1.1+cos(a)))
                py+=fat*ry*sin(a);pz+=fat*rz*cos(a)
                if u==.663 and i==2:py-=6;pz-=5
            if u==1:py-=.3
            w={name:fw,'body':(1-fw)*.39,'low':(1-fw)*.61}
            ring.append(add((px*side,py,pz),w))
        if t==0:prev=aligned(prev,ring)
        bridge(prev,ring,t,u)
        prev=ring;t=u
    section("wood"+str(side))
    B=np.array([side*300,-460,460]);U=np.array([side*.882,.028,-.47043]);H=np.array([side*.47043,0,.882]);L=np.cross(U,H)*-side
    t=0
    for dist,r,n,u in [(87,22,8,.073),(682,23,8,.93),(718,23,8,1)]:
        ring=[add(B+dist*U+r*(H*cos(i*T/n+pi)+L*sin(i*T/n+pi)),name) for i in range(n)]
        bridge(prev,ring,t,u);t=u;prev=ring
    # leaf cross sections: midrib, shoulders, turned edge, underside
    section('leaf'+str(side))
    def leafuv(n,v):
        return [(i/n,v) for i in range(n+1)]
    t=0
    for dist,width,thick,cupping,arch,u in [
        (754,60,19,6,4,.09),(818,97,17,14,11,.24),
        (907,119,16,17,17,.443),(993,111,15,17,15,.64),
        (1076,78,13,13,8,.82),(1120,41,12,7,12,.933)]:
        ring=[]
        for i in range(8):
            a=i*T/8+pi
            xx=sin(a);yy=cos(a)
            z=thick*yy+cupping*abs(xx)**1.25+arch
            ring.append(add(B+dist*U+(width*xx+5*sin(u*T))*L+z*H,name))
        bridge(prev,ring,t,u);t=u;prev=ring
    cap(ring,add(B+1144*U+((1144*.47043-530.3125)/.882)*H,name),t,1)
def compact():
    # remove all unused interior control points
    used=sorted({i for f,name,uv in F for i in f})
    lut={i:j for j,i in enumerate(used)}
    V[:]=[V[i] for i in used];W[:]=[W[i] for i in used]
    F[:]=[([lut[i] for i in f],n,uv) for f,n,uv in F]
compact()
for i,(p,w) in enumerate(zip(V,W)):
    x,y,z=p
    if "head" in w:
        p[1]-=20*w["head"]
if __name__=='__main__':
    from collections import Counter
    print(len(V),len(F),Counter(n for f,n,uv in F))
    print(np.min(V,0),np.max(V,0))
    edges=Counter(tuple(sorted([f[i],f[i-1]])) for f,n,u in F for i in range(3))
    print(Counter(edges.values()))
    print("small",[(i,j,round(np.linalg.norm(V[i]-V[j]),2)) for i,j in edges if np.linalg.norm(V[i]-V[j])<8][:40])
    for name in parts:
        print(name, len([1 for f,n,uv in F if name==n and np.linalg.det(uv[1:]-uv[0])<0]),len([1 for f,n,uv in F if name==n and np.linalg.det(uv[1:]-uv[0])>=0]))
for p,w in zip(V,W):
    h=w.get('head',0)
    if h>0:
        w['head']=.76*h;w['low']=w.get('low',0)+.24*h
