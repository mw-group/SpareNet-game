# All pattern dimensions are in millimetres. A chart is a strip or a shaped patch.
from collections import defaultdict,Counter
V,W,F,C,UV=[],[],[],[],[]
charts={}
def pt(co,w):
    V.append(tuple(co));W.append({w:1.} if type(w)==str else {k:v for k,v in w.items() if v>1e-6})
    return len(V)-1
def sat(v):return max(0,min(1,v))
def mixw(a,b,x):
    x=sat(x);return {a:1-x,b:x}
def chart(name,w,h):
    global key
    key=name;charts[name]=(w,h)
def tri(a,b,c,t):
    if len({a,b,c})!=3:raise ValueError(key,a,b,c)
    F.append([a,b,c]);C.append(key);UV.append(list(t))
def quad(a,b,c,d,t,flip=False):
    if flip:
        tri(a,b,d,(t[0],t[1],t[3]));tri(b,c,d,t[1:])
    else:
        tri(a,b,c,t[:3]);tri(c,d,a,(t[2],t[3],t[0]))
def bridge(a,b,v,w,skip=(),us=None,vs=None):
    # monotone triangulation across loops, accepting changes of valence
    na,nb=len(a)-1,len(b)-1
    A=us if us is not None else np.linspace(0,1,na+1)
    B=vs if vs is not None else np.linspace(0,1,nb+1)
    i=j=0
    while i<na or j<nb:
        s=(A[i],v);t=(B[j],w)
        if i==na or (j<nb and B[j+1]<A[i+1]-.00001):
            tri(a[i],b[j+1],b[j],[s,(B[j+1],w),t]);j+=1
        elif j==nb or A[i+1]<B[j+1]-.00001:
            tri(a[i],a[i+1],b[j],[s,(A[i+1],v),t]);i+=1
        else:
            if i not in skip:
                p,q,r,h=map(lambda x:Vector(V[x]),(a[i],a[i+1],b[j+1],b[j]))
                quad(a[i],a[i+1],b[j+1],b[j],[s,(A[i+1],v),(B[j+1],w),t],(p-r).length>(q-h).length)
            i+=1;j+=1
def circ(a,i=0):return a[i:]+a[:i+1]
def cap(r,coords=None,cen=None):
    n=len(r)
    if coords is None:coords=[(.5+.49*sin(i*2*pi/n),.5-.49*cos(i*2*pi/n)) for i in range(n)]
    if cen is not None:
        for i in range(n):tri(r[i-1],r[i],cen,(coords[i-1],coords[i],(.5,.5)))
    else:
        for i in range(1,n-1):tri(r[0],r[i],r[i+1],(coords[0],coords[i],coords[i+1]))
def sp(a,n):return math.copysign(abs(a)**n,a)
def mark(s):print(s,len(V),'v',len(F),'t')
def trunkweight(z):
    if z>995:return mixw('chest','neck',(z-995)/65)
    if z>710:return mixw('spine','chest',(z-710)/122)
    return mixw('hips','spine',(z-605)/105)
# Front midline, side seams at 4 & 12. Armholes between loops.
tr=[]
chart('bodice',478,226)
trows=[(550,184,112,10),(604,174,115,5),(635,154,105,1),(643,160,110,0),(679,155,107,0),(687,147,99,0),(706,161,111,1),(749,151,112,1),(814,159,123,-3),(855,167,128,-5),(900,171,122,-5),(961,186,102,0),(1004,166,82,5),(1020,104,77,4),(1042,80,70,0),(1045,60,54,-2),(1096,59,56,-6)]
tv=[0,.108,.176,.204,.284,.31,.365,.45,.569,.65,.745,.85,.92,1]
for j,(z,rx,ry,y) in enumerate(trows):
    ring=[]
    for i in range(16):
        a=i*pi/8;k=min(i,16-i);sn=sin(a);cs=cos(a)
        x=rx*sp(sn,.88);d=y-ry*sp(cs,.86);h=z
        if j in (10,11) and k==4:ring.append(None);continue
        if j in (9,10,11,12) and 3<=k<=5:
            h+=[-3,0,0,-4][j-9] if k==4 else [15,-2,-5,-13][j-9]
            d=(0 if k==4 else (-1 if k==3 else 1)*[57,76,83,57][j-9])
            x=math.copysign(([163,159,164,166] if k!=4 else [167,0,0,175])[j-9],sn)
        if j in (6,7,8,9):
            h+=(6*sin(3*a+j)+5*sin(6*a-j*.8))*abs(sn)
            d+=sin(6*a+1.3*j)*(5 if j<8 else 2)
            x+=3*sin(5*a+j)
        if j>=13 and j<=15:h-=max(cs,0)**4*[11,19,19][j-13]
        if j==13 and k==0:d-=7
        if j==14 and k==1:h-=3
        if j==13:h+=6
        wt=trunkweight(h)
        if j==0:wt=mixw('hips','leg'+('R' if x>0 else 'L'),.44*sat(abs(x)/85))
        if j==1:wt=mixw('hips','leg'+('R' if x>0 else 'L'),.15*sat(abs(x)/85))
        if 9<=j<=12 and 3<=k<=5:wt=mixw('chest','arm'+('R' if x>0 else 'L'),[.19,.26,.39,.43][j-9])
        if j==16:wt=mixw('neck','head',.52)
        ring.append(pt((x,d,h),wt))
    tr.append(ring)
    if j==13:chart('collar',313,78)
    if j:
        a,b=(tv[j-1],tv[j]) if j<13 else ([0,.26,.51,.67][j-13],[.26,.51,.67,1][j-13])
        bridge(circ(tr[-2],8),circ(ring,8),a,b,[3,4,11,12] if 10<=j<=12 else [])
# Crotch saddle
saddle=[pt((0,y,z),'hips') for y,z in [(79,507),(5,493),(-60,508)]]
mark('shirt')
def leg(s,S):
    last=[tr[0][s*i] for i in range(9)]+saddle
    rows=[
        # z, x, radius x, yFront, yBack, superellipse, UV height
        (473,96,90,-102,104,.9,.113),(393,96,80,-97,81,.93,.23),
        (353,97,81,-100,69,.98,.302),(327,97,76,-91,63,.94,.35),
        (295,98,86,-88,79,.93,.415),(262,98,78,-73,74,.94,.48),
        (250,98,66,-67,68,.95,.50),(241,98,84,-82,77,.96,.53),
        (213,98,86,-88,82,.92,.58),(189,98,84,-82,78,.9,.63),
        (182,98,67,-68,65,.96,.65),(122,98,65,-74,66,.95,.735),
        (103,98,70,-116,73,.86,.78),(91,98,75,-164,78,.77,.82),
        (70,98,81,-190,81,.72,.865),(43,98,83,-194,81,.72,.91),
        (36,98,82,-191,80,.73,.93),(29,98,85,-193,83,.72,.95),
        (7,98,83,-192,82,.72,.985),(0,98,77,-186,76,.72,1)]
    chart('leg'+S,246,308)
    v=0
    for j,(z,x0,rx,y0,y1,n,t) in enumerate(rows):
        loop=[]
        if j in (8,16):continue
        for i in range(12):
            a=(i-1)*pi/6
            x=x0+rx*sp(sin(a),n)
            y=(y0+y1)/2-sp(cos(a),n)*(y1-y0)/2
            h=z
            if j<6:
                h+=((6 if j>0 else 9)*sin(2*a+1.6*j+s*.32)+2*cos(3*a+j))
                if 1<=j<=4:y+=5*cos(3*a-j)
            if j>=10:
                f=sat((182-z)/92)
                x+=max(0,-y-33)*.057*f
                if j>=12:
                    x+=6*cos(a)*sin(a)*f
                    h+=max(0,-cos(a))*[6,2,0,0,0,0,0,0][j-12]
            wt=mixw('hips','leg'+S,.94) if j==0 else mixw('leg'+S,'shin'+S,(401-z)/125) if j<9 else mixw('shin'+S,'foot'+S,(160-z)/90)
            loop.append(pt((s*x,y,h),wt))
        bridge(circ(last,10),circ(loop,10),v,t)
        v=t;last=loop
    chart('tread'+S,89,135)
    cap(last,[((s*V[i][0]-24)/168,(V[i][1]+187)/265) for i in last])
for s,S in [(1,'R'),(-1,'L')]:leg(s,S)
mark('legs')
# The hand is built right into the arm. The last palm loop separates into four tips.
def arm(s,S):
    socket=[tr[j][s*i] for j,i in [(10,3),(11,3),(12,3),(12,4),(12,5),(11,5),(10,5),(9,5),(9,4),(9,3)]]
    def wrist(a,b,t):return mixw(a+S,b+S,t)
    def ap(l,u,v,wt):
        # u is dorsal, v towards little finger
        x=185.5+.620*l+.785*u
        z=958.8-.785*l+.62*u
        return pt((s*x,v-.082*max(0,l-204),z),wt)
    rows=[(48,88,85,.083),(96,78,75,.19),(135,69,72,.279),(158,75,75,.33),(185,69,69,.394),
          (192,81,80,.426),(207,84,83,.474),(240,80,78,.55),(251,60,60,.594),(285,56,56,.677),(344,40,40,.835),(387,34,35,.942)]
    chart('sleeve'+S,222,205)
    last=socket;h=0
    for j,(l,ru,rv,k) in enumerate(rows):
        ring=[]
        if j==3:continue
        for i in range(10):
            a=(i-.5)*pi/5
            d=l
            if j==0:d-=7*sin(a)+min(0,sin(a))*22
            if j in (1,2,3,4): d+=7*sin(a*2+j*1.4)
            r=1+.025*cos(a*3+j) if j<6 else 1
            u=ru*r*sin(a)
            v=-rv*r*cos(a)
            if j==0:u+=-4+18*min(0,sin(a))**2
            if j<2:wt=mixw('chest','arm'+S,.72 if j==0 else .97)
            elif j>9:wt=wrist('fore','hand',(l-339)/101)
            else:wt=wrist('arm','fore',(l-143)/117)
            ring.append(ap(d,u,v,wt))
        bridge(circ(last,8),circ(ring,8),h,k)
        h=k;last=ring
    # Flatten the palm, turn thumb towards the body
    def hand(l,u,v):
        a=.19
        return ap(l,u*cos(a)-v*sin(a)-.00095*(l-395)**2,v*cos(a)+u*sin(a),wrist('fore','hand',(l-339)/101))
    base=[hand(424,u,v) for u,v in [(-20,-38),(11,-47),(27,-27),(31,1),(24,30),(8,44),(-15,40),(-29,24),(-30,5),(-30,-23)]]
    bridge(circ(last,8),circ(base,8),h,1)
    chart('palm'+S,129,35)
    fingers=[hand(466-2*(i-2)**2,20-2*(i-2)**2,-46+23*i) for i in range(5)]
    inside=[hand(464-2*(i-2)**2,-21+1.6*(i-2)**2,-46+23*i) for i in range(5)]
    knuckle=fingers+inside[::-1]
    bridge(circ(base),circ(knuckle),0,1,[9,0])
    def digit(r,j):
        th=j==4
        if th:y=-59
        else:y=-34.5+23*j
        l=[520,526,520,504,480][j]
        prev=r
        chart('digit'+str(j)+S,50,42)
        for it in [0,1]:
            rr=[]
            for k in range(4):
                u,v=[(1,-1),(1,1),(-1,1),(-1,-1)][k]
                if th:
                    idx=hand((442 if not it else 474)+v*3,(-33 if not it else -39)+u*(16 if not it else 11),(-64 if not it else -68)+v*(15 if not it else 11))
                else:
                    idx=hand(l-(18 if not it else 4)+u*(3 if not it else 1),(-3 if not it else -9)+u*(15 if not it else 9),y+(j-1.8)*(2.35+it*.65)+v*(9.15 if not it else 8.4))
                rr.append(idx)
            bridge(circ(prev),circ(rr),[0,.48][it],[.48,.82][it]);prev=rr
        quad(*prev,[(0,.82),(.25,.82),(.25,1),(0,1)])
    for j in range(4): digit([fingers[j],fingers[j+1],inside[j+1],inside[j]],j)
    # Six sided thumb web. Remove the two redundant corners into the smooth crease.
    chart('web'+S,38,29)
    tri(base[1],knuckle[1],knuckle[0],[(0,0),(1,0),(0,1)])
    chart('webOther'+S,22,19)
    tri(base[9],base[0],base[1],[(0,0),(0,1),(1,1)])
    digit([base[1],knuckle[0],knuckle[9],base[9]],4)
for s,S in [(1,'R'),(-1,'L')]:arm(s,S)
mark('arms')
# Face meridians build a soft chin, high cheeks, sockets and button nose.
# p is a landmark in the portrait painting. Two parallel loops turn the hair under.
fr=[];hr=[];allhead=[]
params=[
# z, cheek width, centre depth, edge depth, cheek swell, nose, p
 (1095,74,125,64,0,0,953),
 (1111,107,151,82,0,0,909),
 (1135,130,173,96,4,0,856),
 (1155,140,182,102,5,0,812),
 (1174,145,180,108,12,0,768),
 (1184,146,182,111,13,10,745),
 (1196,145,186,114,13,29,718),
 (1210,144,185,117,12,33,686),
 (1223,143,181,115,8,19,657),
 (1249,144,181,111,1,6,598),
 (1275,142,185,110,1,0,540),
 (1301,137,188,112,3,0,480),
 (1333,135,184,112,2,0,407),
 (1368,132,172,116,1,0,330),
 (1404,130,162,117,0,0,256)]
for j,(z,rx,ry,edge,ch,nose,p) in enumerate(params):
    row=[]
    for i in range(-7,8):
        k=abs(i)
        q=[0,.115,.227,.357,.530,.712,.875,1][k]
        x=q*rx*(1 if i>0 else -1)
        y=-(ry-(ry-edge)*q**2.65)-ch*exp(-((q-.644)/.286)**2)-nose*[1,.94,.41,.045,0,0,0,0][k]
        if j in (8,9,10):y+=[4,9,5][j-8]*exp(-((q-.5)/.26)**2)
        if j in (3,4):y-= [4,1][j-3]*exp(-(q/.4)**2)
        if j in (1,2,3):y+= [2,5,8][j-1]*exp(-((q-.49)/.145)**2)
        if j==5 and k==0:y+=3
        h=z
        if j>=11:
            h-=[0,6,32,47][j-11]*q**2
            if j>=12:h+=4*sin(x*.022)
            # lift the curl away from the brow
            y-=(22 if j==13 else 11 if j==14 else 13)*exp(-((x+(85 if j==12 else 44))/47)**2)
        if j<3:h+=[9,6,4][j]*q*q
        row.append(pt((x,y,h),'head'))
    fr.append(row)
    chart('face',355,349)
    if j:bridge(fr[j-1],row,(953-params[j-1][6])/697,(953-p)/697)
# curly bob, with the ear in the notch between locks
# from the temple to the middle of the nape
hairrows=[0,1,2,4,7,9,10,11,13,14]
hb=[]
for tick,j in enumerate(hairrows):
    l=tick+int(tick>=8)
    def half(s):
        r=[]
        for k in range(1,12):
            x,y=[(152,-124),(178,-141),(204,-109),(198,-73),(226,-50),(251,5),(238,86),(183,114),(163,173),(83,205),(0,190)][k-1]
            f=[.67,.91,1,1.01,1,.943,1,.987,.89,.86,.83][l]
            h=[1080,1052,1069,1111,1159,1203,1238,1261,1280,1297,1316][l]
            if l<3:
                h+=([22,6,3,3,6,12,19,15,3,0,9][k-1]*(1-l*.26))
                if k==1 and l==0:h=1090
            if k<=4:
                w=[0,2,3,-10,-5,6,-3,-8,-12,-7,2][l]
                x+=w
                if l==0:y+=25
                if k==1:
                    h=V[fr[j][-1]][2]-[14,44,54,36,32,24,17,16,10,10,4][l]
                    if l==0:x=141
                if k==2:h=h*.4+.6*V[fr[j][-1]][2]-[3,24,26,23,16,12,7,3,3,14,4][l]
                if k in (3,4):h=.75*h+.25*V[fr[j][-1]][2]
            if k in (4,5,6) and 4<=l<=6:
                x,y=[[(181,-69),(199,-47),(242,2)],[(183,-81),(225,-55),(238,2)],[(190,-85),(225,-61),(244,7)]][l-4][k-4]
            if l==10:
                x,y=[(146,-118),(162,-107),(180,-91),(192,-65),(204,-37),(208,8),(192,71),(159,117),(115,155),(61,178),(0,182)][k-1]
                f=1
            elif l==9:
                x,y=[(146,-116),(173,-107),(197,-98),(208,-72),(220,-32),(220,12),(205,77),(166,118),(123,161),(69,185),(0,185)][k-1]
                f=1
            if k>=7:
                h-=sat((l-1)/8)*[16,23,31,42,48][k-7]
                if k==11:y+=12*cos(.86*l)
                if k==10 and l<9:y-=13
                if k==8 and l<9:x-=11
            if l==0 and k>=3:f*=.71
            if k==1 and l>=4:x=max(x,157/f)
            if 3<=k<=10 and l<=7:
                a=.095*sin(k*.72+l*1.37+s*.8)
                x,y=x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
                h+=9*cos(.81*k+1.27*l+s*.5)
            if l==7 and k>=4:f*=.947
            if l==1 and k>=3:f*=.92
            if l==2 and k>=3:f*=.946
            if k>2 and k<11 and l<9:x+=7*sin(l*1.35+k*.46+s*.44)
            r.append((x*f*s,y*f,h+3*sin(k*.8+s+l*.43)))
        return r
    row=[fr[j][-1]]+[pt(a,'head') for a in half(1)+half(-1)[-2::-1]]+[fr[j][0]]
    hr.append(row)
    if l:
        chart('locks',565,218)
        for k in range(22):
            left=[fr[m][-1] for m in range(hairrows[tick-1],j+1)] if k==0 else [hr[-2][k],row[k]]
            right=[fr[m][0] for m in range(hairrows[tick-1],j+1)] if k==21 else [hr[-2][k+1],row[k+1]]
            a,b=k/22,(k+1)/22
            lo,hi=(tick-1)/9,tick/9
            if len(left)==2 and len(right)==2:
                quad(left[0],right[0],right[-1],left[-1],[(a,lo),(b,lo),(b,hi),(a,hi)],(Vector(V[left[0]])-Vector(V[right[-1]])).length>(Vector(V[right[0]])-Vector(V[left[-1]])).length)
            elif k==0:
                tri(left[0],right[0],right[-1],[(a,lo),(b,lo),(b,hi)])
                for m in range(len(left)-1):
                    tri(left[m],right[-1],left[m+1],[(a,lo+1/9*m/(len(left)-1)),(b,hi),(a,lo+1/9*(m+1)/(len(left)-1))])
            else:
                tri(left[0],right[0],left[-1],[(a,lo),(b,lo),(a,hi)])
                for m in range(len(right)-1):
                    tri(left[-1],right[m],right[m+1],[(a,hi),(b,lo+1/9*m/(len(right)-1)),(b,lo+1/9*(m+1)/(len(right)-1))])
def headloop(i):return fr[i][7:]+hr[i][1:-1]+fr[i][:7]
chart('jaw',267,55)
bridge(circ(tr[-1],8),circ(headloop(0),18),0,1)
mark('face')
# fold over the kerchief, gather to the rear
last=headloop(-1)
chart('wrap',676,154)
for l,(rx,ry,h,tilt,t) in enumerate([(227,208,1347,72,.104),(231,208,1368,65,.243),(220,202,1380,60,.32),(229,208,1411,45,.5),(183,168,1464,19,.775),(101,98,1502,5,.93)]):
    ring=[]
    n=[36,36,26,22,16,10][l]
    for i in range(n):
        a=2*pi*i/n
        if l<3:
            q=V[headloop(-1)[round(i*36/n)%36]]
            a+=.80*((atan2(q[0],-q[1])-a+pi)%(2*pi)-pi)
        f=1+(.013*sin(6*a+1.3*l)+.023*cos(11*a+.35*l))*(1-cos(a))*.58
        x=rx*sin(a)*f
        y=11-ry*cos(a)*f
        z=h+tilt*cos(a)+3*sin(a*4+.5*l)
        if l==0:
            x=q[0]*1.051;y=q[1]*1.066;z=q[2]+5
        if l==1:z=.52*(q[2]+29)+.48*z
        if l==2:z=.41*(q[2]+46)+.59*z
        ring.append(pt((x,y,z),'head'))
    bridge(circ(last,len(last)//2),circ(ring,n//2),[0,.104,.243,.32,.5,.775][l],t)
    last=ring
pole=pt((0,9,1515.9642),'head')
for i in range(n):
    tri(last[(i+5)%n],last[(i+6)%n],pole,[(i/n,t),((i+1)/n,t),((i+.5)/n,1)])
mark('bonnet')
# Separate garments. Model the apron skirt as a pair of lined panels.
def sew_strip(tag,loops,w,h,times,widths=None):
    chart(tag,w,h)
    for i in range(1,len(loops)):bridge(circ(loops[i-1]),circ(loops[i]),times[i-1],times[i],us=widths,vs=widths)
    for i in (0,-1):
        chart(tag+'end'+str(i),max(w*.3,18),18)
        n=len(loops[i])
        if n==8:bridge(loops[i][:4],loops[i][7:3:-1],0,1)
        else:cap(loops[i])
for s,S in [(1,'R'),(-1,'L')]:
    loops=[]
    for j,(z,x0,x1,d,bow,wt) in enumerate([(658,2.5,142,131,44,0),(580,4,155,154,38,.10),(510,7,160,161,28,.38),(437,12,166,154,24,.78),(374,15,165,151,18,.96)]):
        loop=[]
        for i in [0,1,2,3,3,2,1,0]:
            u=i/3
            x=x0+(x1-x0)*u
            y=-d+bow*u*u+(14 if len(loop)>=4 else 0)+[0,-3,3,0][i]*j*.65
            h=z+u*u*(8 if j==4 else 1)-sin(u*pi)*3
            loop.append(pt((x*s,y,h),mixw('hips','leg'+S,wt)))
        loops.append(loop)
    sew_strip('apron'+S,loops,227,194,[0,.26,.51,.78,1],[0,.205,.41,.615,.66,.76,.86,.96,1])
# Marigold-pink wild rose, six broad cupped lobes. Set along the tangent of the brow.
N=Vector((.61,-.685,.398)).normalized()
U=Vector((-N.y,N.x,0)).normalized()
T=N.cross(U)
O=Vector((137,-149,1402))
def petal(i,n,rise,dist):
    a=pi/2+2*pi*i/n+.09
    rr=dist
    return pt(O+U*(rr*cos(a))+T*(rr*sin(a))+N*(rise+29-(rr*rr)/515),'head')
def petuv(i):
    d=Vector(V[i])-O
    return (.5+d.dot(U)/196,.5+d.dot(T)/196)
def disc(name,w,loops,peak):
    chart(name,w,w)
    a=loops[0]
    for i in range(len(a)):tri(a[i-1],a[i],peak,[petuv(k) for k in (a[i-1],a[i],peak)])
    for a,b in zip(loops,loops[1:]):
        m=len(b)//len(a)
        for i in range(len(a)):
            for j in range(m):
                u=[a[i if j<m//2 else (i+1)%len(a)],b[i*m+j],b[(i*m+j+1)%len(b)]]
                tri(*u,[petuv(k) for k in u])
            u=[a[i],a[(i+1)%len(a)],b[i*m+m//2]]
            tri(*u,[petuv(k) for k in u])
edge=[petal(i,36,[30,27,18,10,18,27][i%6],[94,90,77,51,77,90][i%6]) for i in range(36)]
inner=[petal(i,12,42 if i%2==0 else 28,27) for i in range(12)]
mid=[petal(i,12,44 if i%2==0 else 19,62 if i%2==0 else 38) for i in range(12)]
# equal-size inner annulus
chart('bloom',182,182)
p=petal(0,1,61,0)
for i in range(12):
    a=[inner[i-1],inner[i],p]
    tri(*a,[petuv(k) for k in a])
    a=[inner[i-1],inner[i],mid[i],mid[i-1]]
    quad(*a,[petuv(k) for k in a])
for i in range(12):
    a,b=mid[i],mid[(i+1)%12]
    for idx in [(a,edge[i*3],edge[i*3+1]),(a,edge[3*i+1],b),(b,edge[3*i+1],edge[3*i+2]),(b,edge[3*i+2],edge[(3*i+3)%36])]:
        tri(*idx,[petuv(k) for k in idx])
back=[petal(i,12,8 if i%2==0 else 1,58 if i%2==0 else 35) for i in range(12)]
disc('underbloom',89,[back,edge],petal(0,1,-2,0))
# Back ties and knot
for s,S in [(1,'R'),(-1,'L')]:
    loops=[]
    for j,(x,y,h,w,d) in enumerate([(18,226,1264,12,11),(35,223,1226,34,19),(56,233,1168,27,14),(68,230,1134,9,8)]):
        loops.append([pt((s*(x+w*cos(a)),y+sin(a)*d,h+w*cos(a)*.34),'head') for a in np.arange(5)*2*pi/5])
    sew_strip('tie'+S,loops,96,98,[0,.32,.78,1])
loops=[]
for h,r in [(1273,22),(1293,31),(1316,23)]:
    loops.append([pt((r*cos(a),242+(h-1293)*.4+r*.85*sin(a),h),'head') for a in np.arange(6)*pi/3])
sew_strip('knot',loops,87,40,[0,.48,1])
loops=[]
for x,h,y,w,d in [(-105,629,122,34,13),(-85,637,134,47,24),(-26,644,143,19,18),(-17,643,149,30,25),(17,643,149,30,25),(26,644,143,19,18),(85,637,134,47,24),(105,629,122,34,13)]:
    loops.append([pt((x,y-4+cos(a)*d,h+sin(a)*w),'hips') for a in (np.arange(6)-3)*pi/3])
sew_strip('bow',loops,134,124,[0,.09,.37,.42,.58,.63,.91,1])
for s,S in [(1,'R'),(-1,'L')]:
    loops=[]
    for x,y,h,w in [(21,132,609,16),(32,143,556,22),(48,131,470,30)]:
        loops.append([pt((s*(x+u*w),y+v*6,h+u*5),'hips') for u,v in [(-1,1),(1,1),(1,-1),(-1,-1)]])
    sew_strip('ribbon'+S,loops,71,79,[0,.42,1],[0,.48,.55,.94,1])
mark('finished')
