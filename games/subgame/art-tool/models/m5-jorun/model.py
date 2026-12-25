"""Lofted sculpture. Stations are in millimetres. Each contour is welded to the
preceding one, with shared boundaries for the branching parts of the body."""
import numpy as np
from math import sin,cos,pi,exp,sqrt,atan2
V=[]; W=[]; F=[]; U=[]; T=[]
def sm(a,b,x):
    t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def mix(a,b,t):
    return {k:(1-t)*a.get(k,0)+t*b.get(k,0) for k in set(a)|set(b)}
def pt(pos,w):
    V.append(np.array(pos,dtype=float))
    W.append({w:1} if isinstance(w,str) else w)
    return len(V)-1
def face(tag,p,uv):
    if len(p)==4:
        # choose the shorter diagonal unless it would invert a UV triangle
        a,b,c,d=[V[i] for i in p]
        if np.linalg.norm(c-a)>np.linalg.norm(d-b):
            p=p[1:]+p[:1];uv=uv[1:]+uv[:1]
        face(tag,p[:3],uv[:3]);face(tag,[p[0],p[2],p[3]],[uv[0],uv[2],uv[3]])
    elif len(set(p))==3:
        T.append(tag);F.append(p);U.append(uv)
def join(tag,a,b,y,z,loop=True,ua=None,ub=None,skip=()):
    # Join two contours, allowing a change in loop density.
    if loop:a=a+[a[0]];b=b+[b[0]]
    if ua is None:ua=np.linspace(0,1,len(a))
    if ub is None:ub=np.linspace(0,1,len(b))
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        s=ua[i+1] if i<len(a)-1 else 3;t=ub[j+1] if j<len(b)-1 else 3
        di=s<=t+1.e-5;dj=t<=s+1.e-5
        if i not in skip:
            p=[a[i]];uv=[(ua[i],y)]
            if di:p+=[a[i+1]];uv+=[(s,y)]
            if dj:p+=[b[j+1]];uv+=[(t,z)]
            p+=[b[j]];uv+=[(ub[j],z)]
            face(tag,p,uv)
        i+=di;j+=dj
def loft(tag,rows,heights,loop=True,us=None):
    for k in range(len(rows)-1):
        join(tag,rows[k],rows[k+1],heights[k],heights[k+1],loop,*([] if us is None else [us,us]))
def disk(tag,row,cen,r=.5):
    for i in range(len(row)):
        pts=[cen,row[i],row[(i+1)%len(row)]]
        face(tag,pts,[(.5,.5)]+[(.5+r*sin(j*2*pi/len(row)),.5-r*cos(j*2*pi/len(row))) for j in (i,i+1)])
headtop=1686.986
def skull(x,d,t):
    return pt([.648*x,-22-.613*d,headtop-.623*t],'head')
def head():
    # Forehead, orbital shelves, malar ridge, bridge, alae, lips, chin, jaw and submental plane
    # t, half-widths, profile depths, t at the ear
    prof=[
    (176,[32,65,97,126,148,169,191],[262,261,253,239,216,180,130,72],319),
    (246,[31,64,100,133,155,175,187],[265,264,258,246,223,185,128,64],352),
    (307,[30,60,97,132,155,174,187],[265,261,254,243,222,186,126,62],374),
    (350,[28,57,95,130,155,174,186],[259,247,241,235,216,181,125,60],392),
    (389,[25,54,94,132,156,174,184],[268,245,243,239,223,190,134,59],418),
    (431,[23,51,91,129,153,170,181],[289,256,250,245,227,194,135,56],444),
    (467,[26,45,86,121,148,163,177],[317,280,256,242,223,191,131,54],468),
    (490,[24,43,81,117,142,158,170],[325,304,260,241,219,187,127,52],492),
    (509,[22,42,78,113,137,152,164],[291,273,255,241,216,182,120,51],512),
    (538,[24,49,76,109,132,147,159],[287,282,268,251,222,183,117,50],527),
    (562,[24,48,75,104,126,140,151],[278,274,264,250,221,181,114,48],543),
    (601,[22,44,67,90,109,125,136],[261,258,250,233,206,164,102,47],555),
    (635,[19,38,57,76,94,107,119],[239,236,225,201,173,139,94,42],567),
    (628,[16,32,47,62,78,92,104],[171,168,161,148,130,104,74,38],579)]
    f=[];h=[]
    for k,(t,widths,depth,side) in enumerate(prof):
        row=[]
        for i in range(-7,8):
            j=abs(i);x=([0]+widths)[j]*np.sign(i)
            q=(j/7)**(3.6 if k<10 else 1.8)
            if k==0:q=[0,.005,.04,.11,.28,.52,.81,1][j]
            tt=t+(side-t)*q
            if k==0:tt=[321,291,265,239,207,173,153,156,160,169,172,194,220,270,314][i+7]
            if k==7 and j==2:tt-=5
            row.append(skull(x,depth[j],tt))
        f.append(row)
    us=np.array([0,35,71,96,133,165,195,220,245,275,307,344,369,405,440])/440
    loft('face',f,np.array([0,80,140,185,223,265,300,324,343,373,398,440,483,542])/542,False,us)
    # Round pinnae: scapha and outer helix turn into the roll of hair behind.
    ears={}
    for s in [-1,1]:
        a=[r[0 if s<0 else -1] for r in f]
        e=[a[1:10]]
        for xyz in [
         [(202,40,362),(209,46,375),(211,58,387),(210,65,414),(207,66,443),(202,65,471),(193,64,499),(183,52,516),(176,32,538)],
         [(216,18,357),(224,27,383),(229,38,396),(230,49,416),(227,51,446),(219,49,474),(206,43,500),(189,33,516),(178,14,540)],
         [(220,-12,362),(236,-6,390),(241,3,406),(243,8,427),(238,9,453),(226,9,480),(209,9,503),(191,6,520),(179,-5,540)],
         [(210,-41,371),(222,-44,391),(225,-47,408),(225,-50,429),(220,-49,454),(210,-46,479),(196,-42,501),(185,-39,514),(170,-26,530)]]:
            e.append([skull(s*x,d,t) for x,d,t in xyz])
        loft('ear'+str(s),e,[0,.29,.55,.77,1],False,[0,.1,.2,.34,.5,.66,.79,.9,1])
        ears[s]=[a[0]]+[c[0] for c in e]+e[-1][1:]+[c[-1] for c in e[-2::-1]]+a[10:]
    # Rings fan out of the hairline, turn closely behind the ears and
    # converge under the occiput. Keep the plait window on the wearer's right.
    rim=ears[-1][::-1]+f[0][1:-1]+ears[1]
    hair=[rim]
    # Cross sections in the same x, depth and drop coordinates as the face.
    profiles=[
    [(0,274,134),(59,266,151),(114,252,160),(162,222,202),(192,177,243),(206,126,275),(218,79,301),(228,26,325),(235,-59,362),(232,-81,435),(207,-81,545),(177,-33,574),(148,7,583),(116,11,596)],
    [(0,269,91),(62,259,105),(123,248,122),(172,231,154),(211,182,203),(235,119,244),(249,60,274),(257,-12,312),(257,-85,365),(241,-114,437),(217,-111,494),(189,-80,539),(154,-45,576),(115,-10,610)],
    [(0,243,56),(69,230,68),(131,216,82),(192,195,124),(233,145,167),(265,89,209),(281,24,255),(281,-48,303),(274,-110,360),(253,-143,416),(221,-146,479),(183,-120,523),(152,-91,561),(111,-42,611)],
    [(0,182,18),(70,165,35),(137,149,56),(196,131,89),(248,88,135),(281,39,178),(301,-18,234),(306,-83,292),(291,-145,343),(264,-185,407),(224,-186,465),(187,-166,520),(148,-128,565),(106,-70,607)],
    [(0,85,0),(71,83,13),(138,75,32),(201,53,70),(246,16,105),(289,-33,164),(312,-83,214),(312,-142,276),(295,-194,335),(258,-228,395),(213,-230,455),(168,-198,513),(125,-145,560),(96,-89,600)],
    [(0,-17,7),(72,-21,13),(141,-33,36),(196,-55,63),(241,-91,105),(277,-132,163),(291,-181,228),(289,-213,285),(268,-251,344),(233,-266,405),(197,-261,464),(158,-228,522),(111,-177,564),(79,-105,590)],
    [(0,-134,40),(69,-141,48),(125,-151,66),(179,-172,98),(215,-199,136),(245,-231,186),(257,-266,237),(246,-291,303),(229,-306,364),(199,-308,425),(159,-289,476),(124,-246,523),(88,-186,564),(59,-114,584)],
    [(0,-234,102),(61,-241,116),(117,-248,141),(158,-270,183),(183,-293,238),(185,-318,298),(167,-338,360),(139,-330,429),(107,-300,487),(77,-251,533),(54,-191,565),(37,-122,580)],
    [(0,-313,199),(53,-320,221),(89,-334,268),(96,-350,322),(82,-353,392),(65,-313,480),(39,-226,548),(18,-125,578)]]
    for k,profile in enumerate(profiles,1):
        row=[]
        n=len(profile)-1
        for j in range(-n,n+1):
            x,d,t=profile[abs(j)]
            x*=1 if j>=0 else -1
            # A low, curving groove at the part and a fuller front wave on
            # the silver side. A slight offset through the nape leads into the plait.
            if j<0 and k<=5:
                h=sm(0,3,-j)*sm(8,4,-j)*sm(6,3,k)
                d+=h*9;t-=h*9
                if j==-1 and k<5:d+=8;t-=6
            if j==1 and k<=5:
                t+=7*sm(5,2,k)
            tuck=sm(295,580,t)
            x-=tuck*(13+20*sm(2,5,k))*sm(1,4,k)*sm(610,570,t)
            if j<0 and k<=6:
                x-=sm(0,5,-j)*sm(6,4,k)*sm(13,11,-j)*6
            if j>0 and k<=6:
                x-=sm(0,5,j)*sm(6,3,k)*sm(12,9,j)*6
            if j>8 and 1<k<6:
                t-=sm(8,12,j)*sm(6,3,k)*17
                x-=sm(8,12,j)*sm(6,3,k)*8
            width=sm(0,6,abs(j))*sm(1,4,k)*sm(13,10,abs(j))
            x+=np.sign(j)*width*(11+14*sm(262,410,t))
            if j<0 and k>=4 and t>245:
                d-=28*sm(245,491,t)*sm(3,6,k)*sm(8,6,k)*sm(13,10,-j)
            if k>2:
                t+=sm(332,480,t)*sm(618,515,t)*sm(2,5,k)*18
                x*=1-.055*sm(0,6,abs(j))*sm(318,530,t)
                d+=sm(4,7,k)*sm(310,523,t)*sm(606,540,t)*24
            # Tuck the heavier side into the base of the braid.
            if k>=3:
                arc=sm(3,6,k)*sm(310,520,t)*sm(595,519,t)
                t+=arc*(16-6*sm(0,118,x))
                x-=arc*19
                d-=arc*(6+8*sm(6,4,k))
            if j<0 and k in [3,4,5]:
                d-=sm(485,565,t)*sm(620,565,t)*[0,0,0,24,22,8][k]
            if 1<k<4 and j>=11:
                t-=sm(10,12,j)*sm(4,2,k)*11
            if j<0:
                d-=sm(363,538,t)*sm(611,563,t)*sm(3,4,k)*sm(9,5,k)*41
            if k==1 and j==10:x,d,t=180,-68,530
            if k==1 and j>=11:
                x,d,t=[(154,-33,550),(141,11,553),(115,9,565)][j-11]
            if abs(j)==1 and k in (5,6):t-=6 if k==5 else 3
            row.append(skull(x,d,t))
        hair.append(row)
    # The throat of the braid is oval and swept forward from the nape.
    for ring,index,xyz in [(1,2,(-134,-6,1333)),(2,2,(-147,29,1349)),
            (3,2,(-142,71,1346)),(4,1,(-118,98,1312)),
            (4,2,(-151,119,1344)),(5,1,(-98,100,1321)),
            (5,2,(-144,141,1348)),(6,1,(-87,101,1323)),
            (6,2,(-128,157,1349)),(7,2,(-109,149,1340))]:
        V[hair[ring][index]]=np.array(xyz,float)
    # Roll the short side in behind the lobe. Keep the lower hairline
    # travelling on a single curve towards the tie instead of a shelf.
    for ring in range(1,7):
        position=V[hair[ring][-1]]
        position[2]=[0,1337,1335,1330,1327,1325,1323][ring]
        position[0]=[0,72,72,70,65,59,52][ring]
    arc=np.interp(np.arange(29),[0,1,2,3,4,5,6,7,8,12,16,20,22,24,28],[0,.51,1.12,1.89,2.62,3.47,4.55,5.68,6.22,7.95,9,11.05,11.38,11.81,13])
    rimuv=.5+np.r_[-arc[:0:-1],arc]/26
    join('hair',rim,hair[1],0,.09,False,rimuv)
    loft('hair',hair[1:],[.09,.18,.278,.386,.495,.606,.728,.851,1],False)
    mid=[skull(x,d,t) for x,d,t in [(0,-354,298),(-21,-353,406),(-49,-304,515),(-42,-226,565),(-29,-126,577)]]
    ends=hair[-1]
    # close occipital crown
    for half in [ends[7:],ends[:8][::-1]]:
        join('occ'+str(half[-1]),half,mid,0,1,False,
             [0,.118,.24,.355,.51,.71,.89,1],[0,.28,.56,.8,1])
    # Jawline and back hair share the neck opening
    aperture=f[-1]+[h[-1] for h in hair[1:]]+[mid[-1]]+[h[0] for h in hair[:0:-1]]
    # sorted from central chin at the front
    return aperture[7:]+aperture[:7]
def trunk(z):
    if z>1140:return mix({'chest':1},{'neck':1},.68*sm(1140,1225,z))
    if z>800:return mix({'chest':1},{'spine':1},sm(994,834,z))
    return mix({'hips':1},{'spine':1},sm(694,820,z))
def mantle(s,x,z):
    return mix(trunk(z),{'arm'+s:1},sm(106,248,x)*sm(910,1035,z)*sm(1182,1090,z))
def skirt(s,x,z):
    return mix(trunk(z),mix({'leg'+s:1},{'shin'+s:1},sm(454,328,z)),sm(734,405,z)*sm(-55,82,x))
def body(neck):
    rings=[neck]
    for z,w,dep,yo,amt in [(1290,62,63,-19,.91),(1243,53,56,-12,.43),(1221,65,68,-7,.03)]:
        row=[]
        for i in range(12):
            a=i*pi/6
            zz=z+(max(0,1270-z)*-.41*max(0,cos(a))**3 if z==1221 else 0)
            if z==1290:zz-=10*cos(a)
            row.append(pt([w*sin(a),yo-dep*cos(a),zz],mix({'neck':1},{'head':1},amt)))
        rings.append(row)
    loft('neck',rings,[0,.23,.59,1])
    tunic=[rings[-1]]
    # width, depth, sagittal offset, z, subdivisions
    specs=[(85,81,-5,1232,16),(163,117,-5,1177,20),(267,142,-3,1075,20),
        (214,121,0,1061,20),(155,111,-6,1009,20),(127,92,-2,916,20),
        (128,97,-3,904,20),(127,96,-2,855,20),(165,116,3,795,24),
        (205,145,12,667,28),(254,187,28,508,32),(273,204,34,420,32),
        (253,188,33,423,32)]
    for k,(w,dep,yo,zz,n) in enumerate(specs,1):
        row=[]
        for i in range(n):
            a=i*2*pi/n;sa=sin(a);ca=cos(a);f=max(0,ca);c=abs(sa)
            z=zz;x=w*sa;y=yo-dep*ca
            if k==1:z-=35*f**5
            if k==2:z-=12*c*c+27*f**8
            if k==3 or k==4:
                z+=17*f**4+21*exp(-((c-.31)/.26)**2)*f**2-13*max(0,-ca)**2
                y-=10*f**2
            if k==3:
                z-=11*sa**6
            if k==4:
                z-=12
                x*=1-.17*ca**2
            if k==5:
                y-=12*f*f
                x-=9*sa**3
                z-=16*sa**4
            if k==6:x*=1+.028*sin(7*a)
            if k in [6,7,8]:z-=8*ca+4*sa
            if k>=9:
                strength=sm(846,408,zz)
                a+=.052*strength+.013*sin(a*4)
                fluting=(cos(a*9.0+.07)+.36*sin(a*13+.5)+.27*cos(a*6))*(4+strength*16)
                x=(w+fluting)*sin(a)+5*strength
                y=yo-(dep+fluting)*cos(a)
                z+=strength*(11*sin(5*a-.8)-16*ca*ca+10*ca+6*sin(a))
            s='L' if x<0 else 'R'
            weight=mantle(s,abs(x),z) if k<=5 else skirt(s,abs(x),z)
            if k==5:weight=mix({'chest':1},{'arm'+s:1},.347*c**5)
            if k==4:weight=mix({'chest':1},{'arm'+s:1},.67*c**4)
            row.append(pt((x,y,z),weight))
        tunic.append(row)
    ys=[0,31,101,191,214,268,353,366,422,489,640,847,965,1000]
    for i in range(len(tunic)-1):
        join('coat',tunic[i],tunic[i+1],ys[i]/1000,ys[i+1]/1000,skip=[3,4,5,6,13,14,15,16] if i in [3,4] else [])
    for s in [-1,1]:
        def idx(k,i):return tunic[k][s*i%20]
        shoulder=[idx(3,i) for i in range(3,8)]+[idx(4,7)]+[idx(5,i) for i in range(7,2,-1)]+[idx(4,3)]
        sleeve(s,shoulder)
    # transition to recessed lining and twin stocking openings
    bridge=[pt((0,y,501),trunk(630)) for y in (-53,47,130)]
    hem=tunic[-1]
    for s in [-1,1]:
        arc=[hem[s*i%32] for i in range(17)]+bridge[::-1]
        boot(s,arc)
    plait()
    bag()
def sleeve(s,shoulder):
    key='L' if s<0 else 'R'
    def arm(t):
        if t<150:return mix({'chest':1},{'arm'+key:1},sm(-35,140,t))
        if t<326:return mix({'arm'+key:1},{'fore'+key:1},sm(156,286,t))
        return mix({'fore'+key:1},{'hand'+key:1},sm(367,456,t))
    # shoulder starts with the outer crest at index 2
    rows=[shoulder[2:]+shoulder[:2]]
    for t,w,d,n in [(118,61,62,10),(179,59,58,9),(218,56,55,9),(258,63,60,9),(301,59,57,9),(315,72,68,10),(395,69,65,10),(408,40,41,8)]:
        row=[]
        for i in range(n):
            a=i*2*pi/n
            b=w*cos(a);c=d*sin(a)
            if t<300:b+=2*sin(a*3+.019*t)
            if t==118:b+=1; c*=1+.05*sin(a*2)
            dx=.536*t+.843*b+18*sm(180,378,t)+(5-9*cos(a))*sm(45,118,t)*sm(247,116,t)
            h=.844*t-.536*b+16*sm(-.14,-1,cos(a))*sm(185,114,t)
            pos=[s*(171.5+dx+23*sm(199,412,t)),c-17*sm(231,391,t),1101.6-h]
            weight=arm(t)
            if t==179:weight=mix(weight,{"chest":1},.07)
            if t==118:
                weight=mix({'chest':1},{'arm'+key:1},.81+.09*cos(a))
            row.append(pt(pos,weight))
        rows.append(row)
    loft('arm'+key,rows,[0,.173,.328,.43,.53,.64,.687,.915,1])
    palm(s,rows[-1],arm)
def palm(s,wrist,arm):
    key='L' if s<0 else 'R'
    # slightly cupped palm, web and thumb on leading edge
    def p(t,b,c):
        x=433+.42*(t-414)-.0011*max(0,t-470)**2
        y=-18-.12*(t-420)
        return pt((s*(x+.87*b+.21*c),y+c-.16*b,750-.88*(t-414)+.44*b),arm(t))
    ring=[wrist]
    for t,w,d in [(438,34,43),(478,32,57),(513,26,54)]:
        ring.append([p(t,w*cos(a*pi/4),d*sin(a*pi/4)) for a in range(8)])
    for i in range(3):
        join('hand'+key,ring[i],ring[i+1],[0,.28,.64][i],[.28,.64,1][i],skip=[5,6] if i==1 else [])
    arc=ring[1][5:8]+ring[2][5:8][::-1]
    thumb=[arc]
    for t,r,c,b in [(483,19,-74,-13),(511,16,-84,-20),(530,13,-84,-27)]:
        thumb.append([p(t+cos(a)*r*.7,b+r*sin(a),c+r*.5*cos(a)) for a in [4.19-i*pi/3 for i in range(6)]])
    loft('thumb'+key,thumb,[0,.48,.75,.91])
    join('thumb'+key,thumb[-1],[p(545,-31,-79)],.91,1)
    # Split knuckles into four separate finger loops with shared webs
    end=ring[-1]
    # end[2] pinky side, end[6] index side
    # 3 interior web vertices and front / back edge form four 4-edge roots
    centers=[p(518,-1,c) for c in (-26,0,26)]
    outer=[end[6],end[7],end[0],end[1],end[2]]
    inner=[end[6],end[5],end[4],end[3],end[2]]
    roots=[[end[6],outer[1],centers[0],inner[1]],
      [centers[0],outer[1],outer[2],centers[1],inner[2],inner[1]],
      [centers[1],outer[2],outer[3],centers[2],inner[3],inner[2]],
      [centers[2],outer[3],end[2],inner[3]]]
    for i,(c,length) in enumerate([(-41,75),(-13,85),(15,78),(41,62)]):
        seg=[roots[i]]
        for j,(t,r) in enumerate([(length*.52,13),(length*.90,11)]):
            seg.append([p(513+t,sin(a)*r*1.12-2-7*j,-cos(a)*r+c*(1.05+j*.025)) for a in [q*pi/2 for q in range(4)]])
        seg.append([p(513+length,-10,c*1.075)])
        loft(key+str(i),seg,[0,.5,.86,1])
def boot(s,arc):
    key='L' if s<0 else 'R'
    def wt(z):
        if z>=220:return mix({'leg'+key:1},{'shin'+key:1},sm(470,312,z))
        return mix({'shin'+key:1},{'foot'+key:1},sm(161,78,z))
    rows=[]
    for k,(z,w,front,heel,n) in enumerate([(477,56,66,42,10),(398,53,66,45,10),(331,62,64,65,10),(280,52,53,62,10),
        (275,73,76,79,10),(251,67,71,74,10),(182,59,70,66,10),(151,65,97,73,10),
        (134,77,187,79,12),(109,83,227,81,12),(57,86,239,85,12),(44,91,246,91,12),(8,91,246,91,12)]):
        row=[]
        for i in range(n):
            a=i*2*pi/n;ca=cos(a);sa=sin(a)
            if k>=8:sa=np.sign(sa)*abs(sa)**.78;ca=np.sign(ca)*abs(ca)**.82
            y=(heel-front)*.5-ca*(heel+front)*.5
            x=w*sa*(1+.085*ca)
            zz=z
            if k==4:zz+=9*ca-5*sa
            if k==6:zz+=5*sa-10*ca
            if k==7:zz+=10*ca
            if k==8:zz+=9*ca
            if k in (10,11):zz+=6*ca+3*sa
            if k==12:zz=16*exp(-((y+17)/49)**2)
            anchor=90+11*sm(259,30,z)
            angle=.125*sm(369,81,z)
            row.append(pt((s*(anchor+x*cos(angle)-y*sin(angle)),y*cos(angle)+x*sin(angle),zz),wt(z)))
        rows.append(row)
    join('lining'+key,arc,rows[0],0,1)
    loft('boots'+key,rows,[0,.135,.247,.335,.39,.44,.563,.645,.746,.817,.892,.928,1])
    disk('sole'+key,rows[-1],pt((s*110,-84,0),'foot'+key))
def plait():
    # Grow the gathered plait from a window in the underside of the coiffure
    rim=[282,283,284,311,338,365,364,363,336,309]
    cut=set(rim+[310,337])
    for i in range(len(F)-1,-1,-1):
        if set(F[i])<=cut:
            for data in (F,T,U):data.pop(i)
    global nape
    nape=rim[6:]+rim[:6]
    rows=[nape]
    levels=[0]
    for i,(x,y,z,w,d,ang,lev) in enumerate([
        (-136,-53,1266,52,47,57,35),(-145,-106,1230,60,50,49,73),
        (-132,-156,1180,67,50,29,104),(-149,-179,1142,61,53,14,132),
        (-152,-184,1114,56,49,1,156),(-137,-183,1083,65,51,-4,181),
        (-135,-178,1056,55,44,-9,207),(-146,-171,1023,58,46,-11,229),
        (-138,-165,994,51,41,-7,249),(-124,-155,964,52,42,-6,276),
        (-122,-149,935,43,35,-5,298),(-132,-144,911,34,31,0,312),
        (-134,-146,900,29,26,0,322),(-133,-146,874,26,24,3,343),
        (-123,-154,839,41,33,4,366),(-128,-158,796,45,31,8,399),
        (-151,-158,764,28,22,-5,421),(-174,-151,748,17,17,-14,440)]):
        row=[]
        for j in range(10):
            a=pi+j*2*pi/10
            h=w*sin(a);c=d*cos(a)
            b=ang*pi/180
            shift=0 if i>=11 or i<2 else sin(1.67*i+1.2)*h*.26
            pos=(x+h,y+c*cos(b),z-c*sin(b)+shift)
            pos=(pos[0]+22*sm(1208,1030,z)+3*sm(1190,1100,z)*sm(915,1024,z),pos[1]+12*sm(1180,994,z)-17*exp(-((z-1092)/80)**2),pos[2])
            wgt=mix(trunk(z),{'head':1},sm(1137,1306,z))
            row.append(pt(pos,wgt))
        rows.append(row[5:]+row[:5])
        levels.append(lev/450)
    rows.append([pt((-154,-140,734),trunk(760))]);levels.append(1)
    loft('braid',rows,levels)
def bag():
    # Bellows sides, curved flap and two stepped envelope tops.
    def p(x,y,z):
        a=.39
        return pt((91+x*.89*cos(a)-y*sin(a),-184+x*sin(a)+y*cos(a)+.215*(z-685),z+.132*x),
                  mix({'hips':1},{'spine':1},sm(638,847,z)))
    rows=[]
    for z,w,depth,bow in [(565,78,39,0),(578,91,49,0),(642,95,51,0),
                           (659,96,58,1),(682,95,57,.8),(742,89,52,0),(765,82,37,0)]:
        row=[]
        for j in range(14):
            a=j*2*pi/14
            xx=np.sign(sin(a))*abs(sin(a))**.62
            y=-np.sign(cos(a))*abs(cos(a))**.48*depth
            row.append(p(w*xx,y,z+28*bow*abs(xx)**3))
        rows.append(row)
    loft('bag',rows,[1,.916,.64,.55,.445,.176,.109])
    disk('base',rows[0],p(0,0,561))
    # tucked letters emerging together as one folded top contour
    left=[(-69,777),(-68,829),(-4,838),(2,802),(16,819),(67,804),(67,770)]
    front=[p(x,-12,z) for x,z in left]
    back=[p(x,11,z) for x,z in left]
    top=rows[-1]
    join('mail',[top[i] for i in range(-3,4)],front,1,0,False)
    join('paper',[top[i] for i in range(10,3,-1)],back,1,0,False)
    for j in range(6):
        face('fold',[front[j],front[j+1],back[j+1],back[j]],[(j/6,0),((j+1)/6,0),((j+1)/6,1),(j/6,1)])
    for q,j,k in [(0,11,10),(6,3,4)]:
        rings=[[top[j],front[q],back[q],top[k]]]
        points=([[(7,-172,813),(27,-176,815),(24,-158,815),(4,-154,813)],
                 [(12,-117,861),(44,-112,861),(43,-99,853),(11,-104,854)]] if not q else
                [[(164,-109,794),(149,-114,794),(142,-98,792),(157,-91,792)],
                 [(163,-63,795),(146,-67,795),(150,-57,775),(166,-56,774)]])
        for row in points:
            rings.append([pt(vec,trunk(vec[2])) for vec in row])
        loft('rim'+str(q),rings,[0,.5,.86])
        r=rings[-1]
        face('tab'+str(q),r,[(0,0),(1,0),(1,1),(0,1)])
def prune():
    global nape
    live=sorted(set(sum(F,[])));ids={v:i for i,v in enumerate(live)}
    nape=[ids[i] for i in nape]
    V[:]=[V[i] for i in live];W[:]=[W[i] for i in live]
    for i,f in enumerate(F):F[i]=[ids[k] for k in f]
def polish():
    # Relax the contour on the silhouette, and ease the cloth into the armhole.
    tags=[set() for v in V];neighbors=[set() for v in V]
    for f,t in zip(F,T):
        for i in f:
            tags[i].add(t);neighbors[i].update(f)
    old=np.array(V)
    for i,S in enumerate(tags):
        x,y,z=V[i]
        if S=={'hair'} and z<1676:
            amt=(.22+.42*sm(1490,1380,z)*sm(32,126,y))*sm(1290,1350,z)*sm(-197,-136,y)
        elif 'hair' in S and 'neck' in S and x>20 and y>0:
            amt=.35
        elif 'armL' in S or 'armR' in S:
            amt=.37*sm(870,969,z)*sm(1090,1040,z)
        elif S=={'face'} and z<1332:
            amt=.23
        else:continue
        V[i]=V[i]*(1-amt)+amt*old[list(neighbors[i]-{i})].mean(0)
    # Tangent relaxation around the lower skull removes local facets.
    old=np.array(V)
    for i,S in enumerate(tags):
        if not all(k=='hair' or k.startswith('occ') for k in S):continue
        x,y,z=V[i]
        w=sm(14,115,y)*sm(1580,1390,z)*sm(-162,-84,x)
        adj=old[list(neighbors[i]-{i})]
        V[i]+=w*.58*(adj.mean(0)-old[i])
    edges=[(j,i) for i,ns in enumerate(neighbors) for j in ns if i<j]
    for _ in range(9):
        for i,j in edges:
            d=V[j]-V[i];l=np.linalg.norm(d)
            if l<10.16:
                delta=d*(10.2/l-1)*.5;V[i]-=delta;V[j]+=delta
