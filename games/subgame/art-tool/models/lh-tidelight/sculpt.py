# Coordinates in mm. A ring is a list of shared control vertices.
import bpy, numpy as np, math
from math import pi,sin,cos,sqrt,exp
from mathutils import Vector
P=[];W=[];F={k:[] for k in ['body','face','frame']};tiles={}
def v(p,w):
    if isinstance(w,str):w={w:1}
    assert sum(x>0 for x in w.values())<=4 and min(w.values())>=-1e-6 and abs(sum(w.values())-1)<1e-5
    W.append({k:x for k,x in w.items() if x>1e-6}); P.append(Vector(p));return len(P)-1
def blend(a,b,t):
    return {a:1-t,b:t}
def smooth(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def mix(a,b,t):return a+(b-a)*t
def norm(a):return Vector(a).normalized()
def tile(n,x,y,w,h,R,rot=False):
    tiles[n]=(x+5,y+5,w-10,h-10,R,rot)
    return n
def poly(tag,indices,uv):
    F[obj].append((tag,list(indices),list(uv)))
def loft(tag,A,B,i,j=None,omit=(),offset=0,closed=True,us=None):
    # match the two loops, allowing reductions
    if j==None:j=i+1
    a=len(A)-int(not closed);b=len(B)-int(not closed)
    l=r=0
    def point(arr,n,k,y):
        u=us[k] if us is not None else k/n
        return (arr[(k+offset)%len(arr)],(u,y))
    while l<a or r<b:
        t=(l+1)*b-(r+1)*a
        q=[point(A,a,l,i)]
        if t<=0:q.append(point(A,a,l+1,i))
        if t>=0:q.append(point(B,b,r+1,j))
        q.append(point(B,b,r,j))
        if l not in omit:poly(tag,*zip(*q))
        if t<=0:l+=1
        if t>=0:r+=1
def cap(tag,A,pt,i,j,weight=None):
    k=pt if type(pt)==int else v(pt,weight)
    for l in range(len(A)):poly(tag,[A[l],A[(l+1)%len(A)],k],[(l/len(A),i),((l+1)/len(A),i),(.5,j)])
def cut(grid,i,j,lo,hi):
    n=len(grid[0])
    return ([grid[i][k%n] for k in range(lo,hi)]+[grid[h][hi%n] for h in range(i,j)]+[grid[j][k%n] for k in range(hi,lo,-1)]+[grid[h][lo%n] for h in range(j,i,-1)])
def circle(n):
    return [2*pi*k/n for k in range(n)]
def total():
    print('Tri count', {k:sum(len(f)-2 for t,f,u in fs) for k,fs in F.items()},len(P))
def signed(x,e):return math.copysign(abs(x)**e,x)
def ga(x):return exp(-x*x)
def fullhead():
    global obj
    obj='face'
    tile('skin',0,0,314,254,14)
    tile('hair',314,0,560,254,14)
    # shared neck into chin, cheeks, orbital plane, brows, fringe, side and nape
    specs=[(1298,157,154,140),(1323,184,218,224),(1354,224,261,272),(1400,269,295,296),
    (1453,288,309,324),(1482,297,318,334),(1507,301,322,341),(1536,304,323,350),
    (1585,305,320,359),(1644,305,313,360),(1700,309,312,354),
    (1752,312,309,346),(1777,340,345,346),(1824,352,355,328),(1860,350,340,304)]
    rings=[]
    angs=[0,.090,.201,.346,.506,.666,.818,.956,1.092]
    # rear lock profile, 8 locks split in quarters
    length=[-1,31,8,-19,16,-8,15,40]
    for row,(z0,rx,rf,rb) in enumerate(specs):
        ring=[]
        for i in range(-8,8):
            a=math.copysign(angs[abs(i)],i);t=i/8
            x=rx*sin(a); y=-rf*cos(a)-10;z=z0
            # sculpt, not decals, around the nose and cheeks
            nose=[0,0,0,0,5,26,29,15,2,0,0,0,0,0,0][row]
            y-=nose*ga(x/(51 if row<7 else 37))
            y+=7*ga((abs(x)-125)/75)*ga((z-1586)/46)-11*ga((abs(x)-175)/87)*ga((z-1490)/55)
            z+=19*(abs(t)**2)*ga((row-2)/2)
            if row>=9:
                # side swept asymmetric pointed locks
                fringe=[-2,-41,-70,-55,-32,-15,-25,-20,-38,-18,6,38,28,10,-18,-35,-24][i+8]
                d=[.03,.29,.90,1,.74,.56][row-9]
                z+=fringe*d+17*t
                if row>=11:
                    x+=([0,0,9,32,58][row-10])*(1-t*t)
                    y-=([0,0,5,22,13][row-10])*(1-t*t)
                    y+=19*(.5+.5*cos(1.9*i))*ga((row-13)/1.2)
            # Shape the opening around the temples
            bend=ga((row-6.7)/2.4)-.78*ga((row-10.9)/1.8)-.71*ga((row-2.7)/1.2)
            x+=t**5*bend*11
            y+=abs(t)**5*bend*50
            if row==14:
                y+=21
                z=1862+24*cos(a)+14*t
            if row==13:
                y-=12
                z+=16
            ring.append(v((x,y,z),'head'))
        for k in range(32):
            a=1.092+(2*pi-2*1.092)*k/32
            j=k//4;u=k%4;f=min(k,32-k)
            # build swept scalloped sections with an undercut, moving the high points
            rid=[-.65,.55,1,.57][u];flow=sin((j+.5)*pi/4-.5)
            twist=([0,.02,.093,.126,.095,.056,.03,.01,0,-.02,-.046,-.063,-.072,-.064,-.06][row])*flow
            twist+=.065*sin(row*.55+j*.7)
            b=a+twist*min(1,f/3)
            r=[0,5,31,53,63,72,78,80,77,62,46,32,24,13,6][row]
            depth=[0,1,12,24,30,25,17,4,-4,-3,-2,-4,-4,-7,-7][row]
            rr=[0,14,26,38,34,27,24,22,21,22,24,22,20,16,7][row]*rid
            z=[1298,1321,1336,1358,1388,1422,1461,1502,1559,1622,1680,1740,1788,1822,1860][row]
            z+=([0,.39,.96,1,1,.75,.5,.38,.33,.32,.26,.22,.2,.12,0][row])*(length[j]+(1-rid)*28)
            # overlap the visual beats of locks along the side silhouette
            curl=ga((row-5)/2.5)*(32 if j in (1,6) else 0)
            x=(rx+r+rr+curl)*sin(b)
            y=-((rf if cos(b)>0 else rb)+depth+rr*.69)*cos(b)
            # temples and sideburns are part of the head
            if f<=3:
                sg=1 if k<16 else -1
                X,Y,Z=[
                 (140,-80,1298),(181,-111,1337),(216,-129,1377),(240,-143,1410),
                 (252,-155,1438),(259,-161,1465),(264,-163,1498),(270,-165,1535),
                 (273,-163,1583),(273,-163,1638),(274,-170,1685),(282,-181,1730),
                 (305,-202,1755),(325,-202,1805),(314,-177,1858)][row]
                if f==0:x=sg*X;y=Y;z=Z
                else:
                    w=sin(pi*row/15)**.6
                    x=sg*mix(X,abs(x),f/4)+sg*[0,12,17,3][f]*w
                    y=mix(Y,y,f/4)-[0,43,48,12][f]*w
                    z=mix(Z,z,f/4)-[0,29,47,16][f]*ga((row-3)/2.3)
            if row==0:x=157*sin(a);y=-146*cos(a)
            if row>=1:
                y*=1-.15*max(0,-cos(a))**2*ga((row-4)/3.3)
                x+=sin(a)*(28*ga((row-9)/3)+28*rid*ga((row-7)/3))*min(f/4,1)
                z-=max(0,sin(a)*-1)**6*43*ga((row-14)/2.55)
                z+=14*ga((row-1)/1.3)
                if row>=10:z-=max(0,-cos(a))*[5,22,46,73,98][row-10]+24*ga((a-4.3)/.6)*ga((row-14)/2)
                if j in (1,6):
                    x+=sin(a)*rid*(48*ga((row-(8.3-.42*j/6))/1.3)+34*ga((row-4)/1.34))
                    z+=rid*22*ga((row-8)/1.2)
            if f<4:
                x+=sg*(bend*11*(1-f/4)+ga((row-7)/2)*10*f/3)
                y+=bend*(50-32*min(1,f))*max(0,1-f/4)
                if f==1:y-=28*ga((row-9)/2.2)
                if f==2:x+=sg*18*ga((row-7)/2.5)
            if j in (1,6):
                y+=56*ga((row-9)/1.72)*rid
                z-=28*ga((row-3)/1.85)*rid
                x-=sin(a)*24*ga((row-2)/2.75)
            x+=32*ga((row-7.5)/1.9)*ga((f-5.5)/3)
            y-=17*ga((row-4)/2.1)*max(0,-cos(a))
            wp=.84*smooth((y-70)/220)*smooth((1850-z)/365)
            ring.append(v((x,y,z),blend('head','pack',wp)))
        if row:
            for name,indices in [('skin',list(range(17))),('hair',list(range(16,48))+[0])]:
                loft(name,[rings[-1][k] for k in indices],[ring[k] for k in indices],row-1,closed=False,omit=[2,3,28,29] if name=="hair" and 5<=row<=7 else ())
        rings.append(ring)
    # Cupped ears rising out of the temple edge
    for sign in [1,-1]:
        tag=tile('ear'+str(sign),95 if sign==1 else 375,593,58,48,3)
        rim=cut(rings,4,7,18,20) if sign==1 else cut(rings,4,7,44,46)
        if sign<0:rim=[rim[(2-i)%10] for i in range(10)]
        for k,a in zip(rim[1:]+rim[:1],circle(10)):
            P[k]=Vector((sign*(354+24*sin(a)), -81+73*sin(a),1488-81*cos(a)+8*sin(a)))
        for j,(xx,ww,hh) in enumerate([(372,54,63),(385,42,53)]):
            B=[v((sign*(xx+19*sin(a)),-81+ww*sin(a),1488-hh*cos(a)+8*sin(a)),'head') for a in circle(10)]
            loft(tag,rim[1:]+rim[:1] if j==0 else rim,B,j)
            rim=B
        cap(tag,rim,(sign*373,-94,1488),2,3,'head')
    # peak of cap behind the brow
    tile('hat',0,254,660,176,13)
    rr=rings[-1]
    rr=rr[32:]+rr[:32]
    for i,(z,rx,ry,c) in enumerate([(1840,375,381,5),(1852,404,401,6),(1883,410,402,9),(1908,398,388,12),
                      (1914,374,371,14),(1927,398,385,16),(1954,395,378,20),(1965,378,359,23),
                      (2024,351,327,27),(2098,300,273,33),(2154,224,204,45),(2188,128,123,56),(2196,78,78,62)]):
        ring=[]
        for a in circle(24):
            t=a-pi
            warp=(.95-.077*i)
            h=z+warp*(61*cos(t)+26*sin(t)-9*cos(2*t))
            ring.append(v((rx*sin(t)-.13*(z-1840),c-ry*cos(t),h),blend('head','bob',smooth((z-2080)/185)*.51)))
        loft('hat',rr,ring,i)
        rr=ring
    tile('pom',874,0,150,136,8)
    for i,(z,r) in enumerate([(2213,99),(2229,130),(2270,140),(2311,130),(2343,101),(2360,62)]):
        ring=[]
        for k,a in enumerate(circle(16 if i>0 else 24)):
            a+=pi+.10*sin(i)
            f=1+.07*cos(a*7+.16*i)+.025*sin(a*3)
            ring.append(v((-47-i*3+r*sin(a)*f,72+i*4-r*cos(a)*f,z+6*sin(a*5+i)),blend('head','bob',smooth((z-2115)/140))))
        loft('pom',rr,ring,i)
        rr=ring
    cap('pom',rr,(-63,94,2370.7752898),6,8,'bob')
    total()
    return rings[0]
def trunk(neck):
    global obj
    obj='body'
    tile('coat',0,430,568,240,12)
    tile('wrap',660,254,364,176,7)
    G=[]
    for i,(z,rx,ry) in enumerate([(513,264,155),(565,291,179),(597,302,193),(608,358,222),(623,377,233),(651,371,231),
                                  (745,335,211),(888,283,189),(971,269,202),(1042,291,212),(1111,309,205),(1152,265,188),
                                  (1152,213,198),(1154,233,222),(1175,271,251),(1215,297,280),(1267,306,288),(1315,275,254),(1316,210,196)]):
        ring=[]
        for k,a in enumerate(circle(20)):
            x=sin(a);y=-cos(a)
            av=abs(x)
            z1=z+(13*cos(3*a+.6)+7*sin(6*a))*ga((i-4)/3)
            if i==0:z1+=39*av
            if 3<=i<=11:
                z1+=ga((i-10)/2)*16*(1-av)
            if i>=12:
                z1+=(-23*cos(a+.35)+14*sin(3*a+i*.6)-13)*ga((i-15)/1.7)
                z1-=32*ga((i-18)/1.3)
            s=.018*sin(6*a+i*.2)+.024*cos(7*a+i*.26)
            d=1+s*ga((i-5)/3.4)
            Y=ry*signed(y,.85 if i<7 else .93)*d
            X=rx*signed(x,.92)*d
            if i<=2:Y*=1-.26*(abs(y)**10)*(2-i)/2
            if i>=12:
                Y-=22+[40,40,40,48,56,44,22][i-12]*max(y,0)
                if i<=15:
                    z1+=av**4*[24,34,26,18][i-12]-(1-av)*[0,0,8,9][i-12]
            if i in (10,11):z1-=av**3*(-17 if i==11 else 6)+24*(1-av**4)
            if 8<=i<=11 and k in [3,7,13,17]:
                X*=.95;Y*=1.01
            if i==8 and k in (4,6,14,16,5,15):X*=.90
            if 6<=i<=12 and y>0:Y+=30*y**4*ga((i-10)/1.7)
            if 7<=i<=11 and y>0:Y+=29*ga((i-10)/1.3)*ga((y-.76)/.19)
            if i>=12 and i<=15 and y>.85:Y-=14
            if 4<=i<=8:Y*=1-.04*max(0,y)
            if 0<=i<=7 and k in (0,10):
                z1-=max(0,1-i*.15)*16
            lbone='legR' if X>0 else 'legL'
            arm='armR' if X>0 else 'armL'
            lw=([.83,.68,.49,.39,.35,.24,.085][i] if i<7 else 0)*smooth(av*1.96)
            aw=([0,0,0,0,0,0,0,0,.024,.032,.052,.064,.014][i] if i<13 else 0)*smooth((av-.67)*3.4)
            if i==8 and k in [5,15]:z1-=29
            ch=smooth((z-616)/345)
            hw=0 if i<13 else [.06,.10,.17,.29,.55,.83][i-13]
            w={'hips':(1-ch)*(1-lw),'chest':ch*(1-lw)-aw-hw,arm:aw,lbone:lw,'head':hw}
            ring.append(v((X,Y,z1),w))
        if i:
            omit=[]
            if 9<=i<=11:omit=[3,4,5,6,13,14,15,16]
            if 16<=i<=17:omit=[6,7]
            if i==10:omit+=[8,11]
            loft('coat' if i<=12 else 'wrap',G[-1],ring,i-1 if i<=12 else i-13,omit=omit,offset=0)
        G.append(ring)
    loft('wrap',G[-1],neck[8:]+neck[:8],6)
    # short leather suspension loops bridge the yoke and lantern
    for s in [1,-1]:
        R=cut(G,9,10,8,9) if s==1 else cut(G,9,10,11,12)
        if s==-1:R=[R[1],R[0],R[3],R[2]]
        tag=tile("lug"+str(s),153 if s==1 else 433,593,43,48,2)
        A=[v((s*(174+13*x),256,1116+14*z),"pack") for x,z in [(1,-1),(-1,-1),(-1,1),(1,1)]]
        loft(tag,R,A,0)
        cap(tag,A,(s*174,257,1116),1,2,'pack')
    # The inside edge continues into the trouser fork.
    core=v((0,0,479),'hips')
    for s in [1,-1]:
        R=[G[0][s*k] for k in range(11)]+[core]
        leg(s,R[10:]+R[:10])
        A=cut(G,8,11,3,7) if s==1 else cut(G,8,11,13,17)
        if s==-1:A=[A[(4-k)%len(A)] for k in range(len(A))]
        # hole goes from lower front across armpit, up back and around shoulder
        sleeve(s,A)
    tails([cut(G,15,17,6,8)[(1-k)%8] for k in range(8)])
    total()
def leg(s,R):
    tag=tile('leg'+str(s),0 if s==1 else 220,670,220,354,19)
    side='R' if s==1 else 'L'
    # ring starts near inside seam. Foot footprint broadens at toe.
    for i,(z,x,rx,f,b,yc,power) in enumerate([
         (438,155,117,133,119,-4,.99),(377,160,108,116,108,-7,1),(339,162,113,120,108,-10,1),
         (302,164,115,109,115,-9,1),(270,165,103,102,105,-5,1),(263,165,121,124,118,-5,1),
         (246,166,130,130,125,-4,1),(215,166,124,121,119,-4,1),(212,166,111,113,109,-4,1),
         (160,168,105,128,109,-3,1),(138,168,111,166,110,-3,.95),(126,168,116,211,116,-3,.9),
         (109,168,119,248,121,-2,.87),(80,168,121,264,121,-1,.82),(55,168,119,264,119,0,.80),
         (44,168,123,270,124,0,.79),(13,168,122,270,124,0,.79),(0,168,113,256,116,0,.79)]):
        B=[]
        for k,a in enumerate(circle(12)):
            a-=2*pi/3
            c=cos(a);t=sin(a)
            # map the hip fork to a round upper trouser, no twist
            if i<2:
                a+=([-.15,-.22,0,.22,.15,0,0,0,0,0,0,0][k])*(1-i*.5)
                c=cos(a);t=sin(a)
            puff=1+.052*sin(4*a+i*1.4)*ga((i-2.6)/2)
            Y=yc-(f if c>0 else b)*signed(c,power)*puff
            X=x+rx*signed(t,power)*puff-Y*.085
            Z=z+10*sin(a*2+i*1.8)*ga((i-2.4)/1.6)
            if i>=10 and i<15:Z-=max(0,-c)*14*ga((i-11)/1.7)
            if i>15:Z+=max(0,c-.55)*10
            if i==17:Z=max(0,Z) if c>.55 else 0
            sh=smooth((467-z)/239)
            h=.19*ga((X-32)/77) if i==0 else 0
            B.append(v((s*X,Y,Z),{'hips':h,'leg'+side:1-h-sh,'shin'+side:sh}))
        loft(tag,R,B,i)
        R=B
    cap(tag,R,(s*171,-47,0),18,19,'shin'+side)
def sleeve(s,A):
    tag=tile('arm'+str(s),568 if s==1 else 796,430,228,240,13)
    side='R' if s==1 else 'L'
    # eliminate two loops once beyond the shoulder
    R=A[2:]+A[:2]
    for i,(x,y,z,rx,ry) in enumerate([(289,0,1090,150,157),(386,0,1067,141,145),(437,-2,983,115,117),
        (459,-5,939,116,108),(485,-10,903,115,112),(502,-14,870,116,110),(507,-15,861,106,103),
        (542,-23,795,105,101),(563,-28,756,104,99),(568,-29,748,116,111),(581,-32,725,120,111),
        (591,-34,707,107,102),(588,-35,704,76,79)]):
        B=[]
        for k,a in enumerate(circle(10)):
            r=1+.052*ga((i-3)/1.8)*sin(a*3+1.5*i)
            X=x-.851*rx*r*cos(a);Z=z-.526*rx*r*cos(a)
            if i<2:
                X-=[89,64][i]*max(0,-cos(a))
                Z+=max(0,-cos(a))*[42,49][i]
                X+=max(0,cos(a))*[107,60][i]
                if i==0:Z-=63*max(0,cos(a))
                if i==1:
                    Z-=10*max(0,cos(a))
                    X+=14*max(0,cos(a))
            B.append(v((s*X,y+ry*sin(a)*r,Z),
                       {'arm'+side:1-smooth((1073-z)/278)-([.907,.094][i] if i<2 else 0),'chest':[.907,.094][i] if i<2 else 0,'fore'+side:smooth((1073-z)/278)}))
        if i==0:loft(tag,R[-2:]+R[:-2],B[-2:]+B[:-2],i)
        elif i==1:
            A=R[-2:]+R[:-2]
            for k in range(10):
                l=(k+1)%10
                if k in [4,5,6,7,8,9]:
                    poly(tag,[A[k],A[l],B[l]],[(k/10,i),((k+1)/10,i),((k+1)/10,i+1)])
                    poly(tag,[A[k],B[l],B[k]],[(k/10,i),((k+1)/10,i+1),(k/10,i+1)])
                else:
                    poly(tag,[A[k],A[l],B[k]],[(k/10,i),((k+1)/10,i),(k/10,i+1)])
                    poly(tag,[A[l],B[l],B[k]],[((k+1)/10,i),((k+1)/10,i+1),(k/10,i+1)])
        else:loft(tag,R,B,i)
        R=B
    hand(s,R,'fore'+side)
def hand(s,R,bone):
    name='hand'+str(s)
    ox=440 if s==1 else 587
    tag=tile(name,ox,670,147,75,3)
    def at(x,y,z):
        x,y=x*.94-.49*y,.49*x+.94*y
        return v((s*(587+.90*x+.436*z),-35+y-.135*z,706+.436*x-.90*z),bone)
    rows=[R]
    for i,(z,rx,ry,x) in enumerate([(21,50,59,-1),(64,52,74,-3),(99,40,71,-8)]):
        B=[]
        for k,a in enumerate(circle(10)):
            B.append(at(x-rx*signed(cos(a),.8),ry*signed(sin(a),.86),z+6*sin(a)))
        loft(tag,rows[-1],B,i,omit=[6,7,8] if i==2 else [])
        rows.append(B)
    # thumb
    def digit(n,R,params):
        tag=tile(name+'d'+str(n),ox+n*29,745,29,66,3,True)
        for j,(x,y,t,r,ph) in enumerate(params):
            B=[at(x+r*cos(a),y+.88*r*sin(a),t) for a in [a+ph for a in circle(len(R))]]
            loft(tag,R,B,j)
            R=B
        cap(tag,R,at(x-4,y,t+10),2,3)
    # thumb grows from edge of palm
    thumb=cut(rows,2,3,6,9)
    tag=tile(name+'d4',ox+116,745,31,66,3,True)
    for h,(x,y,t,r) in enumerate([(-12,-96,89,26),(-27,-121,117,20)]):
        B=[at(x+r*cos(a+.39),y-.74*r*sin(a+.39),t-.79*r*sin(a+.39)) for a in circle(8)]
        loft(tag,thumb,B,h);thumb=B
    cap(tag,thumb,at(-32,-124,132),2,3)
    # four fingers share webs with the palm along its last ring
    A=rows[-1]
    # boundary order around knuckles, across back of hand then across palm
    # back 7 6 5 4 3; inner 8 9 0 1 2
    webs=[[A[8],A[7]]]+[[A[j],at(-10,y,109),A[k]] for j,k,y in [(9,6,-35),(0,5,0),(1,4,35)]]+[[A[2],A[3]]]
    for j,(end,y) in enumerate([(159,-62),(166,-21),(158,20),(144,59)]):
        R=webs[j]+webs[j+1][::-1]
        digit(j,R,[(-11,y*.95,126 if j!=3 else 119,21 if j<3 else 18,-2.44),(-22,y,end,16 if j<3 else 14,-2.44)])
def tails(A):
    # scarf splits behind the shoulder
    tag=tile('knot',874,136,150,118,3)
    R=A
    for i,(x,y,z,w,h) in enumerate([(278,156,1246,48,62),(306,224,1242,57,66),(336,279,1221,53,72)]):
        B=[v((x+.92*w*sin(a),y-.42*w*sin(a),z-h*cos(a)),blend('chest','tail1',.47+i*.245)) for a in circle(8)]
        loft(tag,R,B,i);R=B
    mid=[v((336+o,279-.45*o,1222),'tail1') for o in [-17,17]]
    for j,R in enumerate([[B[6],B[7],B[0],B[1],B[2],mid[1],mid[0]],[B[2],B[3],B[4],B[5],B[6],mid[0],mid[1]]]):
        tag=tile('tail'+str(j),734+145*j,670,145,141,8)
        for i,(x,y,z,w,h) in enumerate([(367,347,1203,53,37),(409,434,1182,54,35),(454,528,1160,60,32),
                     (492,631,1152,69,35),(527,737,1157,74,35),(551,812,1140,72,34),(559,857,1117,62,29),(562,878,1098,45,23)]):
            B=[]
            for k,a in enumerate(circle(7)):
                a=a-pi/2+(pi if j else 0)+.2*i
                x1=x-j*(i*8+10)+i*19;y1=y-j*(i*13+3)-i*4
                z1=z+(j-.5)*(97+12*i)-13-5*i
                B.append(v((x1+w*.82*sin(a),y1-w*sin(a)*.29,z1-h*1.19*cos(a)+(31+3*i)*sin(a)),blend('tail1','tail2',smooth((y1-389)/253))))
            loft(tag,R,B,i);R=B
        cap(tag,R,tuple(sum((P[t] for t in R),Vector())/7+Vector((9,14,-11))),8,8.5,'tail2')
        tiles[tag]=(*tiles[tag][:4],8.5,False)
def geometry():
    trunk(fullhead())
    frame()
    total()
def frame():
    global obj
    obj='frame'
    def plan(x,y,z,c=0):
        u=x-42;w=y-42
        return [v((a,420+b,z),'pack') for a,b in [(-x+c,-y),(-u,-y),(u,-y),(x-c,-y),(x,-y+c),(x,-w),(x,w),(x,y-c),(x-c,y),(u,y),(-u,y),(-x+c,y),(-x,y-c),(-x,w),(-x,-w),(-x,-y+c)]]
    decks=[]
    for top in range(2):
        z=1185 if top else 695
        G=[[v((x,y,z),'pack') for x in [-201,-159,159,201]] for y in [259,301,539,581]]
        xs=[0,.18,.82,1.]
        tag=tile('panel'+str(top),808+top*108,811,108,73,1)
        for j in range(3):
            for i in range(3):
                if i==1 or j==1:
                    poly(tag,[G[m][n] for m,n in [(j,i),(j+1,i),(j+1,i+1),(j,i+1)]],[(xs[n],xs[m]) for m,n in [(j,i),(j+1,i),(j+1,i+1),(j,i+1)]])
        R=cut(G,0,3,0,3)
        tag=tile('edge'+str(top),440,811+top*46,368,46,4)
        for j,(x,y,d,c) in enumerate([(209,169,0,6),(220,180,10,11),(220,180,54,11),(213,173,67 if top else 70,8)]):
            B=plan(x,y,z+(d if top else -d),c)
            loft(tag,R,B,j);R=B
        if not top:
            tag=tile('bottom',920,884,104,63,1)
            poly(tag,R,[((P[k].x+213)/426,(P[k].y-247)/346) for k in R])
        decks.append([cut(G,j,j+1,i,i+1) for j in [0,2] for i in [0,2]])
    for j,(A,B) in enumerate(zip(*decks)):
        tag=tile('post'+str(j),808+j*28,884,28,140,3)
        x,y=((-180 if j%2==0 else 180),(280 if j<2 else 560))
        for i,(z,d) in enumerate([(734,20),(1146,20)]):
            C=[v((x+dx*d,y+dy*d,z),'pack') for dx,dy in [(-.71,-1),(.71,-1),(1,-.71),(1,.71),(.71,1),(-.71,1),(-1,.71),(-1,-.71)]]
            loft(tag,A,C,i);A=C
        loft(tag,A,B,2)
    tag=tile('canopy',440,903,368,121,7)
    for j,(z,t,rounding) in enumerate([(1255,1.,.46),(1272,1,.55),(1280,.94,.57),(1324,.66,.69),(1392,.32,.87),(1401,.16,1)]):
        B=[]
        for a in circle(16):
            a-=pi/4
            B.append(v((190*t*signed(sin(a),rounding),420-200*t*signed(cos(a),rounding),z),'pack'))
        loft(tag,R,B,j);R=B
    roof=R
    # cast bail with rolled brass cross-section
    tag=tile('loop',920,947,104,77,14)
    rings=[];B=None
    for j,a in enumerate(circle(14)+[0]):
        if j==14:C=start
        else:
            C=[v(((48+13*cos(t))*sin(a),419+13*sin(t),1472-(48+13*cos(t))*cos(a)),'pack') for t in circle(6)]
        if j==0:start=C
        else:loft(tag,B,C,j-1,omit=[5,0] if j in (1,14) else [])
        rings.append(C)
        B=C
    hole=cut([rings[13],rings[0],rings[1]],0,2,5,7)
    loft('canopy',roof,[hole[(6-i)%8] for i in range(8)],6)
    total()
def relax():
    # relax the shoulder panels across the transition to the sleeve
    adj={};touch={}
    for key in F:
        for t,vs,uv in F[key]:
            for (u,r),a,b in zip(uv,vs,vs[1:]+vs[:1]):
                adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
                if t.startswith('arm') and r<=3:
                    touch[a]=[.24,.37,.31,.16][r]
                if t=='hair' and 1.2<r<13:
                    touch[a]=.13 if r!=7 else .09
                if t.startswith('tail') or t=='knot':touch[a]=.105
    for j in range(2):
        tmp=[v.copy() for v in P]
        for a,w in touch.items():
            mean=sum((tmp[b] for b in adj[a]),Vector())/len(adj[a])
            P[a]=tmp[a].lerp(mean,w)
    # minimum silhouette edge length
    for i in adj:
        for j in adj[i]:
            if i<j and (P[i]-P[j]).length<8.25:
                d=P[i]-P[j];d=.5*(d.normalized()*8.4-d)
                P[i]+=d;P[j]-=d
