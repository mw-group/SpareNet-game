import bmesh,collections,struct,json,importlib
from math import exp,sqrt,atan2,cos,sin,pi
rig,old=load('refs/man2.glb')
ref_height=1000*(max(v.co.z for v in old.data.vertices)-min(v.co.z for v in old.data.vertices))
mat=old.data.materials[0]
bpy.data.objects.remove(old,do_unlink=True)
P=[]; W=[]; F=[]; UV=[]; tag=[]
def smooth(x,a,b):
    r=min(1,max(0,(x-a)/(b-a)))
    return r*r*(3-2*r)
def g(r): return exp(-r*r)
def point(x,y,z,weights):
    w={a:b for a,b in weights.items() if b>0.0001}
    assert len(w)<=4 and abs(sum(w.values())-1)<.001,w
    P.append(np.array([x,y,z],float))
    W.append({a:b/sum(w.values()) for a,b in w.items()})
    return len(P)-1
def poly(v,uv,kind):
    def tri(i,j,k):
        F.append([v[i],v[j],v[k]])
        UV.append([uv[i],uv[j],uv[k]])
        tag.append(kind)
    if len(v)==3:tri(0,1,2)
    elif np.linalg.norm(P[v[0]]-P[v[2]])<=np.linalg.norm(P[v[1]]-P[v[3]]):
        tri(0,1,2);tri(2,3,0)
    else:tri(0,1,3);tri(1,2,3)
# Each strip has a known arc and height interval in its atlas panel.
charts={}
def chart(name,x,y,w,h,lo,hi):
    charts[name]=(x,y,w,h,lo,hi)
def strip(kind,A,B,v,t,seam=0,skip=(),ubias=0):
    m,n=len(A),len(B)
    i=j=0
    def pick(row,i):return row[(round(len(row)*seam)+i)%len(row)]
    while i<m or j<n:
        l=(i+1)*n; r=(j+1)*m
        vs=[pick(A,i)]; uv=[(i/m,v)]
        if l<=r:
            i+=1; vs.append(pick(A,i)); uv.append((i/m,v))
        if r<=l:
            vs.append(pick(B,j+1)); uv.append(((j+1)/n,t))
        vs.append(pick(B,j));uv.append((j/n,t))
        if r<=l:j+=1
        if (round(m*seam)+i-1)%m not in skip: poly(vs,uv,kind)
def end(kind,row,v,t,center,seam=0):
    n=len(row)
    for i in range(n):
        j=i+round(n*seam)
        poly([row[j%n],row[(j+1)%n],center],[(i/n,v),((i+1)/n,v),((i+.5)/n,t)],kind)
def boxhole(rows,i0,i1,j0,j1):
    return ([rows[j0][i%len(rows[j0])] for i in range(i0,i1)] +
            [rows[j][i1%len(rows[j])] for j in range(j0,j1)] +
            [rows[j1][i%len(rows[j1])] for i in range(i1,i0,-1)] +
            [rows[j][i0%len(rows[j])] for j in range(j1,j0,-1)])
def spin(A,i):return A[i:]+A[:i]
def transition(a,b,t):return {a:1-t,b:t}
def sname(s):return 'L' if s<0 else 'R'
def power(x,p):return math.copysign(abs(x)**p,x)
# head: rows follow hairline, orbital ridge, alae, cheeks, smile, jaw and nape
chart('face',6,6,1012,370,28,346)
rows=[
# design y, z, halfwidth, front, back
(40,1383,95,-101,123),(58,1353,152,-150,172),(76,1321,182,-172,197),
(84,1305,189,-180,201),(90,1296,201,-197,212),(108,1265,207,-203,218),
(116,1252,204,-203,218),(121,1244,195,-187,209),
(135,1220,194,-191,211),(153,1190,195,-189,211),
(171,1159,199,-184,210),(178,1147,202,-188,208),
(185,1135,205,-192,206),(195,1118,207,-195,202),
(205,1101,208,-197,196),(211,1091,210,-201,191),
(219,1078,211,-204,186),(234,1052,213,-197,172),
(251,1024,211,-205,148),(265,1000,205,-223,121),
(281,974,192,-232,105),(299,945,163,-224,95),
(313,926,123,-194,87),(324,909,69,-153,83),(333,928,69,-99,81)]
hr=[]; n=40
for j,(t,z,rx,fy,by) in enumerate(rows):
    ring=[]
    for i in range(n):
        k=i if i<=20 else i-40
        s=1 if k>=0 else -1
        a=abs(k)
        q=[0,.085,.17,.265,.37,.478,.585,.69,.784,.87,.943,.985,1][min(a,12)]
        theta=(math.asin(q) if a<=12 else pi/2+(a-12)*pi/16)
        x=rx*sin(theta)*s
        y=(fy if a<=12 else -by)*cos(theta)
        zz=z
        # front to nape, lift the back of the mandible
        if t>=219:
            nape=[1078,1058,1040,1025,1006,990,981,973,965][j-16]
            zz+=(nape-z)*smooth(theta,0,2.45)
        if t>=251:
            rear=smooth(t,245,324)
            y-=rear*(64*sin(theta)**2)
            zz+=rear*9*sin(theta)**2-12*g((t-299)/22)*sin(theta)**2
        ab=abs(x)
        if 119<t<=219 and a<12:
            # cheek mounds, eye wells and a proud scowl
            y+=(-15*g((ab-113)/45)*g((t-193)/18)
                +3*g((ab-68)/33)*g((t-170)/12)
                -10*g((ab-71)/55)*g((t-137+12*sin((ab-58)/35))/10)
                -10*g((ab-85)/72)*g((t-134)/16))
            # bridge, round tip and undercut
            nose={153:6,171:10,178:18,185:39,195:48,205:36,211:12,219:0}.get(t,0)
            y-=nose*exp(-((x/40)**2)**1.72)
            if a==2 and t in (185,195,205):y-=4
            y-=4*g((ab-32)/18)*g((t-185)/25)
        if t>=195 and a<=12:
            y-=g((ab-55)/52)*g((t-208)/9)*17
            y+=g(ab/61)*g((t-236)/19)*10
            y-=g((ab-104)/51)*g((t-247)/39)*36
            y-=g((ab-162)/36)*g((t-244)/35)*14
            zz+=smooth(t,235,304)*g((a-5)/2)*6
            d=4.8*math.cos(3*theta*pi+.2+sin(t/31))*g((t-260)/44)
            x+=s*d*sin(theta);y-=d*cos(theta)
        # swept flutes on crown, thick locks on sides
        if t<=84 or (a>=10 and t>=121):
            amp=(7 if t<=84 else 4.7*smooth(a,9,13)*smooth(t,290,248))
            if t<=84:
                d=amp*cos(theta*s*8+(t-60)*.049+.5)
                zz+=d*1.19+g((x-45)/52)*5
            else:d=amp*cos(theta*s*8+sin(t*.036)*1.7)
            x+=d*sin(theta)*s;y-=d*cos(theta)
        if 76<=t<=121:
            zz+=-9*sin(theta)**2+4*sin(theta)*s
        if 10<=a<=14 and t>=171 and t<=234:
            x-=s*g((t-208)/48)*14
        if t<=76:
            x+=(76-t)*.36
            a1=theta*s*7.3+(t-58)*.029+1.1
            zz+=(-6+5*cos(a1)+4*sin(theta*3.3))*(1-smooth(t,53,84))
            y-=smooth(-y,55,152)*(7+7*sin(a1-.5))
            if t==40:
                zz+=5*g((x-21)/32)-10*g((x+78)/38)-8*g((x-76)/27)
                zz=min(1394,zz-6*g(y/66))
                x+=9*sin(theta*1.2)*s
        if 125<t<240 and a>=11:
            x+=s*3*g((t-158)/30)
        if t>=234:
            # round the jaw and pull the line of the beard up to meet ear
            x*=1-.035*g((t-253)/21)+.006*g((t-275)/16)-.14*g((t-300)/16)*smooth(a,1,12)
            if 245<t<318:
                zz+=10*g((t-301)/17)*smooth(a,1,11)-4*g((t-285)/10)
                y+=14*g((t-302)/13)*g(a/6)
            if a>=11:
                zz+=10*smooth(a,11,16)*g((t-261)/32)
        if t>=300:
            zz+=smooth(t,300,330)*(1-smooth(a,0,11))*14
            if t==333: zz+=13*(1-smooth(a,1,11))
            if t>=313:
                b=a*pi/20
                y=y*(1-smooth(t,313,333))+( -87*cos(b))*smooth(t,313,333)
                x=x*(1-smooth(t,313,333))+s*82*sin(b)*smooth(t,313,333)
                zz=zz*(1-smooth(t,313,333))+(966-7*cos(b))*smooth(t,313,333)
        if t>=281 and a>=12:
            y-=g((t-281)/12)*10
        ring.append(point(x,y,zz,{'head':1}))
    hr.append(ring)
    if j:
        skip=[]
        if 11<j<=16:skip+=[11,12,27,28]
        if 3<j<=7:skip+=[12,13]
        strip('face',hr[-2],ring,rows[j-1][0],t,.5,skip)
end('face',hr[0],40,28,point(24,9,1399.994,{'head':1}),.5)
for s in [-1,1]:
    key='ear'+sname(s)
    chart(key,752+(s>0)*86,712,74,96,0,4.7)
    e=boxhole(hr,11 if s>0 else 27,13 if s>0 else 29,11,16)
    if s<0:e=[e[(2-i)%len(e)] for i in range(len(e))]
    e=spin(e,1)
    # nested ear helix to bowl
    for j,(xc,yc,w,h) in enumerate([(216,6,16,45),(224,-2,26,55),(226,-23,25,49),(225,-32,15,33)]):
        ring=[]
        for i in range(14):
            a=i*2*pi/14
            ring.append(point(s*(xc+w*sin(a)*(1+.18*cos(a))+8*cos(a)),yc+sin(a)*22+7*cos(a),1111+h*cos(a),{'head':1}))
        strip(key,e,ring,j,j+1)
        e=ring
    end(key,e,4,4.7,point(230*s,-13,1110,{'head':1}))
# headband side knot and split tails
def knot():
    key='knot'
    chart(key,926,712,92,85,0,3)
    e=spin(boxhole(hr,12,14,3,7),1)
    wt={'head':1}
    for j,(xc,yc,w,h) in enumerate([(208,67,41,47),(229,65,39,44),(239,66,30,36)]):
        ring=[]
        for i in range(12):
            a=i*pi/6
            ring.append(point(xc+sin(a)*6,yc+w*sin(a),1267+h*cos(a)-7*sin(a),wt))
        strip(key,e,ring,j,j+1)
        e=ring
    for d in range(2):
        k='tie'+str(d)
        chart(k,930,811+d*103,88,91,0,4.5)
        base=[e[i%12] for i in range(-3+d*6,4+d*6)]
        if d: base=base[::-1]
        base+=[mid]
        for j,(x,y,z,w,h) in enumerate(([(261,83,1280,29,14),(288,103,1272,32,17),(309,122,1254,32,17),(316,129,1247,26,13)],
            [(257,60,1242,28,12),(275,64,1208,33,17),(292,71,1175,34,17),(296,75,1166,29,12)])[d]):
            ring=[]
            for i in range(8):
                a=i*pi/4
                u=-power(cos(a),.73)*w; v=power(sin(a),.68)*h
                ring.append(point(x-(.42 if not d else .14)*u+(.26 if not d else -.81)*v,y+.89*u,z+(.96 if not d else -.58)*v-.14*u,wt))
            strip(k,base,ring,j,j+1)
            base=ring
        end(k,base,4,4.5,point(x+4,y+4,z-3,wt))
mid=point(241,66,1267,{'head':1})
knot()
print('head',len(P),len(F))
# Bath robe; leave openings for sleeve caps and split into trouser legs
chart('body',6,388,1012,310,0,620)
tr=[];tv=[]
for j,(v,z,rx,fy,by) in enumerate([
(0,947,87,88,94),(20,931,94,96,102),(34,938,108,114,117),(75,917,143,150,151),
(108,900,182,172,166),(150,864,199,186,179),(203,808,207,202,183),
(261,750,213,218,186),(291,715,216,225,187),(322,679,222,233,195),
(344,655,229,240,201),(366,635,221,229,197),
(376,634,226,242,207),(388,623,231,251,216),
(414,596,231,251,216),(426,584,225,243,208),
(439,582,220,231,198),(470,544,230,236,204),
(523,478,247,235,213),(553,440,254,227,215),
(565,426,250,221,211),(587,426,224,185,185),
(620,404,211,138,150)]):
    ring=[]
    for i in range(24):
        a=(i if i<=12 else i-24)*pi/12
        q=abs(a)*12/pi
        x=rx*sin(a);y=-(fy if cos(a)>0 else by)*cos(a)
        zz=z
        if j<5:
            zz-=g(q/3)*[22,23,23,21,13][j]
            zz-=smooth(j,1,4)*g(q/2.35)*9
            zz+=g((j-2)/2)*smooth(q,5,11)*10
        if j in range(4,9):
            k=j-4
            if 4<=q<=8:
                x=math.copysign([168,165,156,154,155][k]-3*(q-6)**2,x)
                y=50*(q-6)
                zz=[905,871,822,782,754][k] - [8,0,0,0,-4][k]*abs(q-6)
            if abs(q-3)<.01 or abs(q-9)<.01:
                x*=.93
        if j in [9,10,11]:
            zz+=sin(3*a+j*.97)*8+sin(7*a)*4
            x*=1-[.182,.098,.038][j-9]*g((q-6)/1.66)
            y+=sin(4*a)*4
        if 12<=j<=16:
            zz+=4*sin(a-.6)+4*sin(2*a+.5)
        if j>=17:
            zz+=5*sin(a+.5)-7*g(q/2)
            f=(4*cos(a*8+.35*j)+3*sin(a*11+.9))*g((j-19)/2)
            if i==22:f+=7
            x+=sin(a)*f; y-=cos(a)*f
        ch=np.interp(z,[402,517,574,621,671,760,807],[0,.30,.467,.587,.635,.925,1])
        hd=smooth(z,789,992)*.98 if j<=6 else 0
        arm=0
        if 4<=j<=8:arm=smooth(q,2.7,5.9)*smooth(q,9.3,6.1)*[.24,.305,.41,.355,.185][j-4]
        if j==9:arm=.05*g((q-6)/1.35)
        w={'hips':(1-ch)*(1-arm),'chest':(ch-hd)*(1-arm),'head':hd*(1-arm),'arm'+sname(x):arm}
        if j>=17:
            leg=[.04,.11,.168,.20,.317,.558][j-17]*smooth(abs(x),0,128)
            w={'hips':(1-ch)*(1-leg),'chest':ch*(1-leg),'leg'+sname(x):leg}
        ring.append(point(x,y,zz,w))
    tr.append(ring);tv.append(v)
    if j:
        strip('body',tr[-2],ring,tv[-2],v,.5,[4,5,6,7,16,17,18,19] if 4<j<=8 else [])
    else:strip('face',hr[-1],ring,333,346,.5)
# four edges down the inseam, same boundary on both legs
crotch=[point(0,y,z,{'hips':1}) for y,z in [(82,382),(0,371),(-81,382)]]
print('torso',len(P),len(F))
def leg(s):
    sd=sname(s); key='leg'+sd
    chart(key,6+(s>0)*206,712,194,306,0,603)
    e=[tr[-1][s*i] for i in range(13)]+crotch
    v0=0
    for j,(v,z,xc,yc,rx,ry) in enumerate([
    (58,366,108,2,104,124),(105,310,112,3,103,114),
    (148,261,115,4,104,113),(165,241,115,4,100,110),
    (176,234,115,4,92,102),(195,237,115,4,68,76),
    (217,213,115,3,66,69),(252,180,116,6,64,63),
    (294,128,117,7,51,52),(318,104,118,2,50,53),
    (347,87,119,-20,59,78),(387,70,120,-39,68,104),
    (414,54,120,-43,74,112),(427,39,120,-42,73,111),
    (435,34,120,-41,68,108),(447,33,120,-41,76,115),
    (454,27,120,-41,79,117),(471,7,120,-41,79,117),
    (486,0,120,-41,72,110),]):
        ring=[]
        for i in range(16):
            a=(i-2)*pi/8
            x=rx*power(sin(a),.86 if j<=5 else .88 if j>=10 else 1)
            y=yc-ry*power(cos(a),.89 if j<=5 else .71 if j>=10 else 1)
            zz=z
            if j<6:
                zz+=6*sin(a*2+.4*s)+4*sin(3*a+s*.4)
                x*=1+.024*sin(5*a+j*.5)
            elif j>=9:
                x*=1+.096*cos(a)
                if j in (10,11,12,13):
                    zz-=[21,22,8,1][j-10]*smooth(cos(a),0,1)
                    if j==11:zz+=9
                    if j==12:zz+=6
                x-=.052*(y+20)
            q=smooth(zz,337,181)
            hp=.35*smooth(zz,306,389)
            ring.append(point((xc+x)*s,y,zz,{'hips':hp,'leg'+sd:1-hp-q,'shin'+sd:q}))
        strip(key,e,ring,v0,v,.875)
        e=ring;v0=v
    end(key,e,v0,603,point(120*s,-41,0,{'shin'+sd:1}),.875)
for s in [-1,1]: leg(s)
print('legs',len(P),len(F))
def arm(s):
    sd=sname(s); key='arm'+sd
    chart(key,418+(s>0)*167,712,155,306,0,514)
    e=spin(boxhole(tr,4 if s>0 else 16,8 if s>0 else 20,4,8),2)
    if s<0:e=[e[0]]+e[1:][::-1]
    v0=0
    for j,(v,x,z,rx,ry,tilt) in enumerate([
    (42,219,821,81,112,.56),(89,253,794,89,119,.52),
    (133,277,754,93,123,.47),(181,298,709,96,125,.42),
    (202,305,690,98,127,.41),(215,307,680,95,122,.40),
    (229,306,677,86,114,.39),(260,299,682,65,75,.36),
    (281,302,657,64,70,.32),(313,308,625,59,65,.29),
    (372,313,568,53,56,.265),(425,317,518,44,46,.21),
    (465,322,492,40,40,.095)]):
        r=[]
        for i in range(16):
            a=i*pi/8
            w=cos(a)*rx
            y=sin(a)*ry
            X=x+w*cos(tilt);zz=z+w*sin(tilt)
            if j<6:
                X+=max(0,-cos(a))**2*[20,19,14,15,14,12][j]
                zz+=max(0,cos(a))*[33,30,22,12,8,8][j]
            if j==6: X+=19*max(0,-cos(a))**2
            if j==7: X+=18*max(0,-cos(a))**2
            if j==8: X+=15*max(0,-cos(a))**2
            if j in (4,5,6): zz-=[0,0,0,0,6,10,8][j]*max(0,-cos(a))**2
            if j<=8:
                # short, softer sleeve cap, consistent undercut around cuff
                X-=smooth(j,0,4)*smooth(j,9,6)*(8+9*cos(a))
                zz+=smooth(j,1,4)*smooth(j,9,6)*(10-6*cos(a))
                y*=1-.09*smooth(j,0,4)
            if j<=6:
                zz+=5*sin(a*3+.3)
                X+=3.4*sin(a*4+j*.6)
                y*=1+.027*sin(5*a-.6*j)
            ch=[.43,.19,.064,.01,0,0,0,0,0,0,0,0,0][j]
            fo=[.018,.114,.251,.385,.432,.45,.464,.5,.584,.697,.873,.966,1][j]
            if 1<=j<=8:
                # sweep back of the bell cuff out past the side seam
                s1=g((a-2.46)/.79)*g((j-3.65)/3.9)
                X+=25*s1
                y-=13*s1
                if j in (7,8,9):
                    y+=7*g((a-3.88)/.67)
            if 2<=j<=5:
                zz+=6*g((a-3.9)/.73)
            if j<=3:
                zz+=max(0,cos(a))**2*[-12,-33,-21,-4][j]
                X-=max(0,cos(a))**2*[5,2,0,0][j]
            hand=smooth(z,516,438)
            r.append(point(s*X,y,zz,{'chest':ch,'arm'+sd:1-fo-ch,'fore'+sd:fo-hand,'hand'+sd:hand}))
        strip(key,e,r,v0,v,.5)
        v0=v;e=r
    return e
wrists={s:arm(s) for s in [-1,1]}
print('sleeves',len(P),len(F))
# fist: circumferential loops face the racket handle, the knuckles arc
# around its lower edge, a non-planar wrist boundary joins the forearm.
def fist(s):
    sd=sname(s);key='grip'+sd
    chart(key,752,820+(s>0)*105,166,93,0,188)
    rs=[];wt={'hand'+sd:1}
    for j,(v,y,rx,rz) in enumerate([(0,-46,15,15),(13,-55,27,27),(26,-53,39,39),
        (37,-47,49,48),(51,-35,56,54),(63,-24,58,54),(76,-12,55,50),(89,0,59,54),
        (102,12,55,51),(114,24,57,53),(125,34,52,48),(138,45,52,49),
        (149,53,41,38),(162,56,27,25),(176,46,15,15)]):
        r=[]
        number=12 if j in (0,14) else 16
        for i in range(number):
            a=i*2*pi/number
            X=325+rx*power(sin(a),.91)
            z=422+rz*power(cos(a),.86)
            Y=y
            if s>0 and j in [0,14]:
                Y=56 if j==14 else -56
                z-=4
            if 4<=j<=10 and (i<=2 or i>=14):
                z=461+7*cos(a)-abs(y)*.04
                Y=y
                X=325+54*sin(a)
            else:
                X-=g((a-4.84)/.68)*g((y+28)/27)*15*smooth(j,0,2)
                if 2<=j<=12:
                    Y-=g((a-4.95)/.6)*g((y+48)/28)*7
                    z+=7*g((a-4.95)/.6)*g((y+37)/27)
                    X-=5*g((a-3.68)/.35)*g(y/46)
                z+=g((a-4.84)/.86)*g((y+22)/30)*6*smooth(j,0,2)
                z+=smooth(-cos(a),-.8,.7)*smooth(y,0,50)*7*smooth(j,14,11)
            h=smooth(z,435,491)*.45
            r.append(point(s*X,Y,z,{'fore'+sd:h,'hand'+sd:1-h}))
        rs.append(r)
        if j:
            skip=[14,15,0,1] if 4<j<=10 else []
            strip(key,rs[-2],r,v0,v,0,skip)
        v0=v
    if s<0:
        strip(key,rs[-1],rs[0],176,188)
    else:
        end(key,rs[-1],176,188,point(s*325,56,418,wt))
        # thumb indentation
        end(key,rs[0],0,-10,point(s*325,-55,418,wt))
    opening=spin(boxhole(rs,-2,2,4,10),5)
    strip('arm'+sd,wrists[s],opening,465,514,.5)
for s in [-1,1]:fist(s)
charts['gripR']=(*charts['gripR'][:4],-10,188)
print('hands',len(P),len(F))
# Compact, orient through the shared edges, check manifoldness
used=sorted(set(k for f in F for k in f))
renum={x:i for i,x in enumerate(used)}
F=[[renum[k] for k in f] for f in F]
P=np.array([P[i] for i in used]); W=[W[i] for i in used]
print('mesh',len(P),len(F),P.min(0),P.max(0))
def soften():
    adj=[set() for i in P]
    for f in F:
        for a in f: adj[a].update(f)
    for i in range(5):
        Q=P.copy()
        for j,(x,y,z) in enumerate(P):
            a=abs(x)
            t=0
            if 660<z<937 and a>62:
                t=.63*smooth(a,62,130)*smooth(z,660,757)*smooth(z,947,860)*smooth(a,348,260)
            if 945<z<1002 and y>-105:t=.35
            if 435<z<522 and a>262:t=.18
            if 1025<z<1185 and a>182 and abs(y)<63:t=.27
            if 958<z<1054 and a>92:t=.33
            if z>962 and z<1050 and y<-140:t=.34*smooth(z,1027,980)
            if 425>z>377 and a>265:t=.075
            if 1370<z<1395 and a<118:t=.14
            if 1250<z<1352 and a<183 and y>-167:t=.079
            if 1127<z<1210 and y<-114 and a>43:t=.17
            if 928<z<965 and a<125 and y<-130:t=.19
            if 1210<z<1310 and x>187 and y>18: t=.12
            if t:Q[j]+=t*(P[list(adj[j])].mean(0)-P[j])
        P[:]=Q
soften()
for i,(x,y,z) in enumerate(P):
    if 'head' in W[i] and W[i]['head']>.9999:
        fall=smooth(z,949,1040)
        P[i,0]*=1-.036*fall
        P[i,1]=y*(1-.041*fall)+9*fall
        P[i,2]-=12*math.exp(-((z-1030)/133)**2)*smooth(-y,-52,115)
    if 795<z<909 and 155<abs(x)<341:
        u=g((abs(x)-258)/52)*g((z-854)/70)
        P[i,2]+=7*u
        P[i,0]-=math.copysign(12*u,x)
    if z>1182 and abs(x)>173 and y>37 and z<1332:
        if x>199:
            P[i,1]+=5*math.sin((z-1255)*.066)*smooth(x,199,260)
    if 363<z<489 and abs(x)>263:
        P[i,2]-=4*g((abs(x)-329)/66)*g((z-400)/58)
    if z>1254 and z<1398 and y<-45:
        P[i,2]+=4*math.cos(x*.063+.012*y)*smooth(z,1254,1332)
    if 341<z<475 and abs(x)>260:
        P[i,0]+=math.copysign(2*math.exp(-((z-427)/35)**2),x)
# Distribute weight gradients over the shoulder and the body of the coat.
def soften_bind():
    allbones=[b.name for b in rig.data.bones]
    amounts=np.array([[w.get(bone,0.) for bone in allbones] for w in W])
    adj=[set() for _ in P]
    for tri in F:
        for k in tri:adj[k].update(tri)
    for _ in range(13):
        old=amounts.copy()
        for i,(x,y,z) in enumerate(P):
            a=abs(x)
            if a<55 or z<535 or z>931:continue
            if 'head' in W[i] and W[i]['head']>.93:continue
            t=.8*smooth(z,674,768)*smooth(z,945,883)*smooth(a,45,118)*smooth(a,369,273)
            t+=.14*smooth(z,530,598)*smooth(z,702,645)*smooth(a,260,214)
            if t>.01:
                ids=list(adj[i]-{i})
                dd=np.linalg.norm(P[ids]-P[i],axis=1)
                amounts[i]+=t*(np.average(old[ids],weights=1/np.maximum(dd,12)**1.58,axis=0)-old[i])
    for i,row in enumerate(amounts):
        inds=np.argsort(-row)[:4]
        w={allbones[j]:row[j] for j in inds if row[j]>.003}
        W[i]={b:v/sum(w.values()) for b,v in w.items()}
soften_bind()
exec(open("lift.py").read())
# Preserve the measured distance between the lowest and highest reference
# vertices while planting the soles on z=0. Keep limb and grip levels.
height_offset=P[:,2].max()-ref_height
for i,(x,y,z) in enumerate(P):
    P[i,2]-=height_offset*smooth(z,975,1310)
    if 380<z<548 and 195<abs(x) and "hips" in W[i]:
        P[i,0]-=math.copysign(8.3*g((z-442)/80)*smooth(abs(x),195,246),x)

# equalise the shortest edges while retaining the silhouette
edges=np.unique(np.sort(np.vstack([np.array(F)[:,[0,1]],np.array(F)[:,[1,2]],np.array(F)[:,[2,0]]]),axis=1),axis=0)
for _ in range(32):
    a,b=edges.T
    d=P[b]-P[a];length=np.linalg.norm(d,axis=1)
    wi=length<8.28
    push=d[wi]*(.37*(8.28/length[wi]-1))[:,None]
    np.add.at(P,a[wi],-push);np.add.at(P,b[wi],push)
    P[:,2]=np.maximum(P[:,2],0)
mesh=bpy.data.meshes.new('guest')
mesh.from_pydata((P*.001).tolist(),[],F)
bm=bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
print('bad edges',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True))
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(mesh);bm.free()
mesh.update()
UV=np.array(UV)
face=np.array([f.vertices[:] for f in mesh.polygons])
for j,v in enumerate(face):
    if F[j]!=list(v):
        UV[j]=UV[j,[F[j].index(k) for k in v]]
F=face
layer=mesh.uv_layers.new(name="Paint")
texuv=UV.copy()
tag=np.array(tag)
for k,(x,y,w,h,v0,v1) in charts.items():
    idx=tag==k
    texuv[idx,:,0]=x+UV[idx,:,0]*w
    texuv[idx,:,1]=y+(UV[idx,:,1]-v0)/(v1-v0)*h
layer.data.foreach_set('uv',(texuv/1024*[1,-1]+[0,1]).astype('f').ravel())
obj=bpy.data.objects.new('soft',mesh)
scene.collection.objects.link(obj)
mesh.materials.append(mat)
obj.parent=rig
mod=obj.modifiers.new('man2','ARMATURE'); mod.object=rig
for b in rig.data.bones:
    gr=obj.vertex_groups.new(name=b.name)
    for i,w in enumerate(W):
        if b.name in w:gr.add([i],w[b.name],'REPLACE')
for f in mesh.polygons:f.use_smooth=True
N=np.array([v.normal[:] for v in mesh.vertices])
exec(open("check.py").read())
if 'clay' in argv:
    mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear()
    geom=nodes.new("ShaderNodeNewGeometry")
    dot=nodes.new("ShaderNodeVectorMath");dot.operation="DOT_PRODUCT"
    dot.inputs[1].default_value=(.21,-.34,.41)
    add=nodes.new("ShaderNodeMath");add.operation='ADD';add.inputs[1].default_value=.39
    em=nodes.new('ShaderNodeEmission')
    links=mat.node_tree.links
    links.new(geom.outputs['Normal'],dot.inputs[0]);links.new(dot.outputs[1],add.inputs[0])
    links.new(add.outputs[0],em.inputs[0]);links.new(em.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs[0])
    show(obj,[0,90,180,-45],.86)
    render('clay',1980,880,3.5,(0,0,.70),5)
else:exec(open('paint.py').read())
