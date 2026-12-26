from rig import *
from portrait import point

def collar_edge(i):
    # Concentrate the 24 segments on the curving front overlap.
    j=abs(i-12)
    theta=radians([0,8,17,28,41,55,70,86,103,121,140,160,180][j])
    facing=[1464,1475,1482,1487.8,1492,1495,1497,1499,1501.3,1504,1506.4,1508.3,1509]
    under=[1464,1471,1475,1478.4,1481,1484.2,1488.4,1493.8,1499.2,1503.4,1506.4,1508.3,1509]
    return (-theta,facing[j]) if i<12 else (theta,under[j])

def throat(m,end,temple):
    m.tag='skin'
    # Front jaw becomes the underside of the chin and flows into the sternomastoid
    jaw=end['R'][::-1]+end['L'][1:]
    prev=remap(jaw,561,117,136,False)
    m.ears={}
    for h in [0,1,2]:
        row=[]
        count=24 if h==2 else 20
        for i in range(count):
            if h==2:
                t,z=collar_edge(i)
                z-=3
            else:
                t=(2*i/count-1)*pi
                z=1528-23*cos(t) if h==0 else 1499-14*cos(t)
            a=cos(t);b=sin(t)
            p=v([37,37,44][h]*b,-a*[47,43,49][h]+[4,3,1][h],z)
            w=pair('neck','head',[.76,.36,0][h])
            row.append(m.add(p,w))
        q=remap(row,523,[132,149,171][h],212)
        if not h:
            m.band(prev,q[4:17])
        else:m.band(prev,q)
        if h==0:throatTop=row
        prev=q
    collar=row
    # Low relief auricle. Its helix rolls out from the hair at the temples.
    for k,s in sides.items():
        outer=[];m.ears[k]=outer
        for x,d,h in [(207,1114,353),(218,1130,329),(239,1164,318),(251,1197,328),(252,1222,355),(244,1228,397),(222,1205,441),(198,1168,468),(182,1135,472),(181,1118,440),(199,1115,389)]:
            outer.append(m.add(point(x*s,d,h),'head',(668+(d-1114)*.54,7+(h-317)*.609)))
        inside=[]
        for a in outer:
            p=mix(m.pos(a),point(210*s,1166,388),.4)+s*X*1.9
            inside.append(m.add(p,'head',(mix(a[1],698,.4),mix(a[2],52,.4))))
        m.band(outer,inside,True)
        m.fan(inside,m.add(point(205*s,1160,388),'head',(695,53)))
        edge=temple[k]
        # close the jaw to the lobe
        bridge=[uv(a,263,737+3.1*i) for i,a in enumerate(edge[13:])]
        m.band(bridge,[uv(outer[-2],286,737),uv(outer[-3],300,743)])
        m.band([uv(a,529+48*i,101) for i,a in enumerate([outer[0],outer[-1],outer[-2]])],
               [uv(a,529+100*t/5,88) for t,a in enumerate(edge[8:14])])
    # Continue the visible skin below the earlobe around the back of the neck.
    # The upper margin lies inside the nape, above the rear fall of hair.
    for k,s in sides.items():
        ear=m.ears[k][8:3:-1]
        neck=[throatTop[(10+s*i)%20] for i in [6,7,8,9,10]]
        arc=[temple[k][-1]]+ear
        for j,(x,y,z) in enumerate([(58,49,1584),(42,66,1573),(22,72,1570),(0,74,1567)]):
            if j==3 and s<0:a=mid
            else:a=m.add(v(s*x,y,z),'head')
            if j==3:mid=a
            arc.append(a)
        y=710 if s<0 else 742
        m.band(remap(arc,783,y,45,False),remap(neck,783,y+19,45,False))
    return collar
def bodice(m,neck):
    m.tag='robe'
    rings=[]
    # collar top, hollow at the neck, shoulder slope, chest, waist, hemp
    for i,(z,x,f,b,y) in enumerate([(1495,50,56,54,528),(1445,54,59,60,571),(1431,94,71,73,578),(1410,131,80,82,587),(1375,144,97,88,599),(1327,146,119,94,621),(1276,134,112,88,641),(1205,119,101,84,664),(1117,111,91,83,701),(1081,116,90,86,717),(1075,125,99,95,0),(1061,125,99,95,0),(1054,117,91,87,0)]):
        row=[]
        count=24 if i==0 else 20
        for j in range(count):
            t,zz=collar_edge(j) if i==0 else ((2*j/count-1)*pi,z)
            u=sin(t);a=cos(t)
            if i==1:zz-=10*max(a,0)**6
            if i==2:zz-=9*u*u
            if i==3:zz-=19*u*u
            if i==6:zz+=13*abs(a)
            r=1+(.011*sin(7*t+z/80)+.014*cos(9*t))*(i in (5,6,7,8))
            p=v(x*u*r,-(f if a>=0 else b)*a*r,zz)
            if i in (4,5,6) and a>0:p[1]-=12*(sin(2*t)**2-.35*a**10)
            w=pair('spine','chest',smooth((z-1150)/156))
            if i>=8:w=pair('hips','spine',smooth((z-1050)/137))
            if i<2:w=pair('neck','chest',[.2,.89][i])
            if i in [2,3,4,5,6]:
                w=lerpw(w,'shoulder'+('L' if u>0 else 'R'),[.56,.82,.84,.55,.21][i-2]*smooth((abs(p[0])-50)/88))
            row.append(m.add(p,w))
        q=remap(row,10,y,306)
        if i==0:m.band(remap(neck,10,524,306),q)
        elif i>=10:
            m.band(remap(rings[-1],526,656+(i-10)*12,487),remap(row,526,668+(i-10)*12,487))
        else:m.band(prev,q,skip=([3,4,5,6,13,14,15,16] if 4<=i<=6 else ()))
        rings.append(row);prev=q
    m.bodice=rings
    return rings

def unpose(frame,w,p):
    w=weights(w)
    A=sum(a*frame.d[n][1] for n,a in w.items())
    return np.linalg.solve(A,p-sum(a*frame.delta(n) for n,a in w.items()))

def skirt(m,start):
    m.tag='skirt'
    frame=pose('lamp')
    prev=remap(start,10,792,652)
    # Sweep a scalloped edge. The rear dips, the right edge peels outward
    # and the cloth returns toward the ankles just under each crest.
    edge=[(-67,305,149),(-159,358,127),(-248,353,157),(-322,259,191),
          (-435,206,202),(-525,188,315),(-628,116,342),(-694,33,285),
          (-614,-8,397),(-523,-61,443),(-441,-97,397),(-413,-177,228),
          (-366,-248,177),(-312,-260,150),(-251,-208,176),(-208,-195,213),
          (-130,-236,210),(-45,-288,226),(22,-287,243),(88,-233,331),
          (145,-170,366),(227,-140,393),(297,-95,361),(343,-22,324),
          (345,56,337),(291,137,320),(222,162,271),(180,216,212),
          (153,282,181),(96,304,206),(53,261,217),(-8,263,171)]
    m.skirt=[]
    for j,(z,w,d,offset,g,n,t) in enumerate([
            (980,133,107,-2,5,24,.09),(882,156,127,-10,8,28,.21),
            (752,169,145,-23,11,32,.355),(621,210,172,-53,14,32,.5),
            (502,277,212,-86,22,36,.64),(414,327,247,-106,27,40,.74),
            (347,369,278,-120,31,48,.82),(289,397,295,-143,35,56,.894),
            (244,413,307,-151,35,64,.958),(226,396,286,-152,34,64,1.)]):
        row=[]
        for i in range(n):
            a=(2*i/n-1)*pi
            u=a+.46*(1-t)*t*3-.19*t**3
            r=g*(.69*cos(7*a+.52*t)+.42*sin(5*a-1.8*t)+.46*sin(9*a+1.4))
            x=(w+r)*sin(u)+offset
            y=-(d+r)*cos(u)+47*t*t
            startP=v(x,y,z)
            target=spline(edge,i*32/n,True)
            # Torsion in the warp. Ease out of the low flare and
            # fold a small return at each lobe of the hem.
            f=smooth((t-.612)/.388)
            P=mix(startP,target,f)
            P[2]=z+f*(target[2]-226)
            turn=smooth((t-.68)/.29)*(1-smooth((t-.916)/.084))
            P+=turn*v(sin(a)*24-53*cos(a),-29*cos(a)-28*sin(a),40)
            P[2]+=gauss((t-.77)/.141)*smooth((-sin(a)-.50)/.5)*68
            a1=smooth((1054-z)/214);a2=smooth((742-z)/357)
            bonew={'hips':1-a1,'skirt1':a1*(1-a2)}
            for k,ax in skirtbase.items():
                bonew['skirt'+k+'2']=max(0,ax@v(sin(a),-cos(a),0))**2*a2
            p=unpose(frame,bonew,P)
            p[2]=max(123,p[2])
            row.append(m.add(p,bonew))
        q=remap(row,10,792+222*t,652)
        m.band(prev,q);prev=q
        m.skirt.append(q[:-1])

def sleeves(m,T,k,s):
    m.tag='sleeve'
    def pt(h,i):return T[h][(10+s*i)%20]
    opening=[pt(3,j) for j in [5,4,3]]+[pt(i,3) for i in [4,5,6]]+[pt(6,j) for j in [4,5,6,7]]+[pt(i,7) for i in [5,4,3]]+[pt(3,6)]
    # Seam along underside
    def maprow(row,y):
        a=len(row)//2
        return remap(row[a:]+row[:a],332,y,174)
    prev=maprow(opening,527)
    D=hand_frame(s)[:,0];up=v(.766044*s,0,.642788)
    (par,A,E)=bones['arm'+k]

    if k=='L':m.sleeves={};m.wrist={};m.hands={};m.feet={}
    m.sleeves[k]=[]
    frame=pose('lamp')
    # Cross-sections at the armhole, bend of the elbow and through the
    # floating cuff. The cloth weight moves from the arm to the two
    # suspended pivots along the depth of the fold.
    stations=[(54,68,79,64,14),(121,65,86,70,14),(204,63,103,71,14),
              (253,65,152,78,16),(296,71,246,84,18),(336,74,377,90,18),
              (379,73,463,90,18),(420,69,506,89,20),(458,62,509,81,20),
              (489,57,476,74,20),(511,49,427,64,20)]
    for j,(d,r,deep,width,N) in enumerate(stations):
        row=[]
        for i in range(N):
            t=2*pi*i/N;a=cos(t);b=sin(t)
            fold=1+.046*sin(5*t+j*.73)+.036*sin(3*t-j*.47)
            h=(r if a>0 else deep)*a*fold
            z=smooth((-a+.17)/1.04)
            u=smooth((d-220)/132)*smooth((-a+.24)/.78)
            P=A+d*D+h*up-b*width*fold*Y
            if j==0:P=mix(P,m.pos(opening[i]),.44)+6*max(0,a)*Z
            if j<4:
                P[0]=s*max(abs(P[0]),[137,144,150,145][j]-8*abs(b))
                if j<2:P[2]+=(-3-18*j)*max(-a,0)
            if j>=3:
                anchor=bones['sleeve'+k+'1'][1]
                p=anchor+s*(d-426)*1.28*X-b*width*Y+Z*(h+9*sin(4*t+j*.68))
                P=mix(P,p,u)
            w=pair('arm'+k,'fore'+k,smooth((d-205)/123))
            w=lerpw(w,pair('sleeve'+k+'1','sleeve'+k+'2',smooth((-h-100)/196)),u)
            if d<105:w=lerpw(w,'shoulder'+k,.27)
            if d>475:w=lerpw(w,'hand'+k,.36*(1-z))
            if j>=4:
                # Shape the hanging portion in the principal pose, then
                # solve the weighted affine transform for its bind position.
                drop=max(0,-a)
                rise=max(0,a)*r
                center=180-(d-285)*.286
                curve=(185 if s<0 else 96)*smooth((deep*drop+18)/398)
                curve-=(76 if s<0 else 51)*smooth((deep*drop-327)/161)
                X1=center-b*width*(1+.54*drop)*fold+curve+10*sin(t*3+j*.5)
                Y1=-137-(d-296)*.817+b*width*.23+drop*(35+10*cos(4*t))-.1*rise
                Z1=1151+.062*(d-296)+rise-deep*drop**.94+sin(4*t+j*.59)*8
                aim=v(s*X1,Y1,Z1)
                if d>=480:
                    aim[0]+=s*(max(0,b)*21-5)*smooth((d-480)/31)
                P=mix(P,unpose(frame,w,aim),smooth((d-282)/90)*(.62+.38*z))
            row.append(m.add(P,w))
        q=maprow(row,528+d*.293)
        m.band(prev,q);prev=q
        m.sleeves[k].append(row)
    inner=[]
    for i in range(14):
        t=i*pi/7
        p=A+490*D+up*cos(t)*25-Y*sin(t)*30
        inner.append(m.add(p,pair('fore'+k,'hand'+k,.11)))
    m.band(prev,maprow(inner,774))
    m.wrist[k]=inner
    return inner

def ribbons(m):
    m.tag='sash'
    m.sash={}
    frame=pose('lamp')
    for k in 'AB':
        path=[(113,54,1068),(194,87,1117),(285,81,1172),(384,98,1183),
              (457,130,1215),(501,222,1302),(532,319,1398),(579,366,1461),
              (671,327,1481),(755,212,1488)] if k=='A' else [
              (102,69,1062),(210,117,1094),(319,130,1119),(424,139,1107),
              (526,203,1116),(596,304,1188),(635,406,1262),(709,462,1304),
              (802,441,1331),(876,366,1377)]
        m.sash[k]=[]
        for j in range(31):
            t=j/30
            P=spline(path,9*t)
            a=pi*(3.1*t+(.27 if k=='A' else .9))
            width=(23 if k=='A' else 15)*(.93+.16*sin(t*14+.8))*(1-.8*smooth((t-.73)/.27))
            tangent=unit(spline(path,9*t+.015)-spline(path,9*t-.015))
            across=unit(np.cross(tangent,Y))
            forward=unit(np.cross(across,tangent))
            span=width*(across*(.79+.42*cos(a))+forward*sin(a))
            if k=='B':span=.94*span+4*(1-smooth((t-.74)/.21))*across
            f=np.interp(t,[0,.18,.5,.80,1],[1,1,2,3,3])
            i=min(2,int(f))
            wt=pair('sash1' if i==1 else 'sash'+k+'2','sash'+k+str(i+1),f-i)
            span*=.22+.78*smooth(t/.175)
            row=[m.add(unpose(frame,wt,P+d*span),wt,(688+323*t,986+d*20)) for d in [-1,1]]
            if j:m.band(prev,row)
            prev=row
            m.sash[k].append(row)
