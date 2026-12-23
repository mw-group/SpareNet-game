"""Hand lofted cage. Each ring shares its edge with the next garment."""
import math as m
import numpy as np
from math import cos,sin,pi,exp,sqrt
P=[]; W=[]; F=[]; UV=[]; parts=[]
rects={'coat':(6,6,609,612),'head':(622,6,1017,316),
       'sleeveR':(6,625,300,1017),'sleeveL':(313,625,609,1017),
       'legR':(622,329,813,704),'legL':(826,329,1017,704),
       'paper':(622,717,1017,1017)}
def add(point,w):
    i=len(P)
    P.append(np.array(point));W.append({k:v for k,v in w.items() if v>1.e-6})
    return i
def blend(a,b,q):
    return {a:1-q,b:q}
def face(part,*corners):
    x0,y0,x1,y1=rects[part]
    F.append(tuple(c[0] for c in corners));parts.append(part)
    UV.append([(x0+c[1]*(x1-x0),y0+c[2]*(y1-y0)) for c in corners])
def loft(part,a,b,va,vb,skip=()):
    n=len(a); l=len(b)
    i=k=0
    while i<n or k<l:
        f=[(a[i%n],i/n,va),(b[k%l],k/l,vb)]
        test=(i+1)*l-(k+1)*n
        if test>=0:
            k+=1; f.append((b[k%l],k/l,vb))
        if test<=0:
            i+=1; f.append((a[i%n],i/n,va))
        if i-1 not in skip:face(part,*f)
def cap(part,a,c,va,vb):
    for i,p in enumerate(a):
        face(part,(p,i/len(a),va),(c,(i+.5)/len(a),vb),(a[(i+1)%len(a)],(i+1)/len(a),va))
def interp(t,keys):
    return np.interp(t,[k[0] for k in keys],[k[1] for k in keys])
def sq(x):return x*x
def ga(x,c,w):return exp(-sq((x-c)/w))
# Index along front, increasing toward the guest's left. Each row gives the
# height, width, front and back depth, and painted height in the tailoring.
coatrows=[
 (.448,.252,.202,.189,1.),(.461,.260,.208,.194,.986),
 (.590,.240,.189,.177,.872),(.737,.217,.175,.164,.74),
 (.891,.198,.157,.151,.603), (1.022,.179,.149,.14,.485),
 (1.1,.162,.142,.132,.414),(1.156,.160,.137,.129,.365),
 (1.229,.168,.146,.131,.299),(1.31,.185,.161,.136,.226),
 (1.396,.201,.165,.133,.152),(1.451,.211,.146,.12,.105),
 (1.493,.209,.121,.109,.068),(1.514,.138,.113,.101,.044),
 (1.532,.098,.111,.091,.025),(1.548,.082,.105,.077,.011),
 (1.542,.062,.093,.039,.0)]
coat=[]
def trunk_weights(z,x,y):
    amount=max(0.,min(1.,(1.015-z)/.59))**1.5
    left=.5+.5*m.tanh(x/.075)
    if z<1.04:
        return {'hips':1-amount,'hem.L':amount*left,'hem.R':amount*(1-left)}
    spine=interp(z,[(1.04,0),(1.165,1),(1.29,.68),(1.425,0)])
    return {'hips':max(0,1-(z-1.04)/.125),'spine':spine,'chest':max(0,1-spine) if z>1.165 else 0}
for i,(h,rx,ry,by,v) in enumerate(coatrows):
    ring=[]
    for j in range(-7,21):
        k=abs((j+14)%28-14);b=k>7; q=min(k,14-k)
        sgn=1 if sin(pi*j/14)>=0 else -1
        side=interp(i,[(0,0),(7,.3),(8,1),(12,1),(14,0)])
        a=(1-side)*[0,.213,.423,.654,.88,1.096,1.339,pi/2][q]+side*[0,.15,.307,.47,.623,.793,.988,pi/2][q]
        sx=sin(a)**.94
        sy=cos(a)**(.85 if i<13 else .98)
        x=sgn*sx*rx;y=(by if b else -ry)*sy
        if q==7:y=.002
        z=h
        # Fluting below the half belt, with deeper fullness at the back.
        flow=interp(i,[(0,1),(3,.77),(5,.53),(6,.38),(7,0)])
        d=([4,-1,12,-8,13,-7,9,-3] if b else [2,3,-2,9,-8,10,-5,2])[q]*flow*.00132
        if j==-1 and not b:d+=.007*flow
        if b and i in (6,8,9,10,11):
            d+=[0,3,-4,6,-6,1,-3,0][q]*.0012
        if not b:
            d+=ga(i,10,.98)*[0,-4,5,14,18,10,-1,0][q]*.001
            d+=ga(i,9,1.1)*[5,15,17,10,2,1,0,0][q]*.001
            d+=ga(i,11.7,1.08)*[-3,-2,-1,3,10,18,9,0][q]*.001
        if i<13:
            y+=d*sy*(1 if b else -1);x+=d*sx*sgn
        if i<6:z+=flow*(.009*sx**2+.005*sin(j*2.48)+(.005 if b else 0))
        if i>=11:
            z-=[.009,.028,.015,0,0,0][i-11]*sx**2
            z+=(1 if b else -1)*[0,.004,.018,.032,.043,.044][i-11]*sy
            if i>=14:y-=.016*(1-sy)*(i-13)/3
        if i>=13 and b:z-=[.004,.009,.018,.029][i-13]*sy
        w=trunk_weights(z,x,y)
        if i==16:w=blend("chest","neck",.59)
        if 8<=i<=12 and q>=6:
            sidebone='.L' if sgn>0 else '.R'
            r=[.14,.22,.27,.25,.21][i-8]
            w={'chest':1-r-.20,'clavicle'+sidebone:.20,'arm'+sidebone:r}
        if 8<i<12 and q==7:ring.append(None)
        else:ring.append(add((x,y,z),w))
    coat.append(ring)
    if i>0:loft('coat',coat[-2],ring,coatrows[i-1][-1],v,[0,13,14,27] if 9<=i<=12 else ())
def C(row,j):return coat[row][(j+7)%28]
# Portrait landmarks in two perpendicular planes. The grid around the
# brow, cheek, nose, moustache and jaw shares vertices with the hair mass.
# front pixel y, x offsets, sagittal coordinates, drop at the back
portrait=[
(745,[32,65,93,118,135,143,140,125,98,70,35],[778,782,793,811,840,878,919,960,996,1022,1042,1055,1060],-102),
(678,[38,72,108,132,144,151,149,140,124,94,48],[622,631,672,729,790,850,915,974,1014,1041,1066,1084,1090],-56),
(660,[38,81,112,138,150,155,162,162,149,107,58],[591,595,619,663,715,789,866,945,1000,1054,1096,1110,1121],-60),
(610,[39,76,119,143,157,164,175,183,171,136,68],[596,598,610,645,702,786,873,962,1035,1087,1117,1149,1159],-45),
(559,[38,74,111,138,157,171,191,193,181,145,72],[616,617,632,667,724,781,877,953,1030,1097,1156,1174,1189],-27),
(535,[36,68,102,134,158,176,206,205,183,150,76],[613,607,612,644,706,795,891,971,1037,1106,1170,1190,1205],-17),
(510,[33,65,98,131,159,177,209,220,186,157,83],[589,579,587,621,676,775,878,969,1047,1116,1178,1202,1216],-7),
(478,[30,58,94,132,160,180,204,230,190,164,91],[559,573,628,651,687,759,875,970,1049,1129,1192,1213,1227],0),
(449,[32,57,94,129,161,181,199,236,195,177,98],[565,592,652,659,685,755,863,969,1047,1131,1193,1218,1229],0),
(408,[28,55,90,127,162,179,193,234,207,180,97],[590,633,653,657,680,748,859,966,1040,1130,1190,1219,1224],0),
(356,[29,57,91,126,157,174,205,248,236,194,106],[620,663,685,690,707,763,854,939,1027,1113,1171,1205,1216],0),
(319,[27,57,91,127,157,173,211,255,248,207,104],[651,668,685,691,706,768,850,940,1029,1110,1177,1213,1224],0),
(277,[32,61,93,129,160,174,205,248,248,209,112],[665,658,664,675,702,772,855,944,1030,1119,1187,1216,1225],0),
(237,[35,63,92,124,153,172,202,239,239,202,103],[691,693,700,711,744,795,867,949,1038,1115,1171,1197,1206],0),
(184,[32,59,91,122,146,165,202,225,217,185,98],[733,734,741,756,781,831,889,968,1040,1102,1143,1165,1178],0),
(148,[27,56,86,114,136,162,195,204,197,166,87],[785,782,786,797,816,856,905,965,1026,1081,1114,1143,1150],0),
(113,[27,57,84,111,137,151,163,170,165,142,74],[742,744,752,774,810,857,902,953,1012,1050,1084,1103,1116],5),
(77,[24,44,69,88,106,119,123,125,121,97,51],[750,753,766,791,834,870,899,942,978,1004,1043,1068,1076],12),
(50,[15,31,43,56,62,67,69,68,65,54,27],[783,784,790,804,817,837,861,886,906,927,939,950,957],15)]
head=[]
def headV(t):return (t-36)/770
for i,(v,xs,ys,fall) in enumerate(portrait):
    ring=[]
    for j in range(-12,12):
        k=abs(j);s=-1 if j<0 else 1
        x=([0]+xs+[0])[k]*s;y=ys[k];h=v+fall*min(1,(k/7)**1.65)
        if i==0:h+=8*cos(j*pi/12)+8
        if i==4:h+=10*ga(k,7,2)
        if i<=3:
            h+=(4-i)*ga(k,4,2)*5
        if i==0 and k<=4:y-=ga(k,0,3)*26
        if 1<=i<=3:h-=ga(k,7,2)*[0,8,11,14][i]
        if i>=10:
            # Profile of the off-centre wave, one temple swept out
            x-=ga(i,14.6,1.45)*ga(j,-6,1.7)*33
            x-=ga(i,16,1.5)*ga(j,0,5)*12+ga(i,18,1.2)*22
            y-=ga(i,15,1.6)*ga(j,-4,2.8)*47
            h+=ga(i,15.1,1.55)*ga(j,-4,2.2)*25+ga(i,16.2,1.45)*ga(j,6,2.3)*27
            h+=ga(i,18,1.3)*j*1.0
        if i==6 and k in (3,4):h+=5
        if i==7 and k==1:h+=7
        if i==7 and k==0:h+=13
        point=(x*.000411,(y-996)*.000386,1.82-(h-36)*.000393)
        w={'head':1}
        if i==0:
            w=blend("neck","head",.29)
            if k>=6:point=point[:2]+(point[2]-.004,)
        if i==1:w=blend('neck','head',.95 if k<4 else .6)
        ring.append(add(point,w))
    head.append(ring)
    if i:loft('head',head[-2],ring,headV(portrait[i-1][0]),headV(v))
cap('head',head[-1],add((-.011,-.051,1.82),{'head':1}),headV(50),0)
neck=[C(16,j) for j in range(-14,14)]
loft('head',neck,head[0],1,headV(745))
# The forearm turns inward around the paper. The shoulder edge is cut
# directly out of the trunk, the wrist and palm grow out of the cuff.
rH=[(.219,.001,1.346,.062,.09,.107,0,0,.105),
    (.239,.000,1.328,.062,.084,.068,0,0,.17),
    (.246,.008,1.281,.063,.078,.029,-6,0,.244),
    (.252,.017,1.216,.057,.068,.008,-5,0,.317),
    (.256,.023,1.159,.062,.069,.000,0,0,.385),
    (.258,.014,1.124,.052,.060,0,9,0,.435),
    (.256,.006,1.086,.061,.066,0,11,.03,.484),
    (.253,-.006,1.022,.054,.059,0,10,.06,.56),
    (.25,-.022,.942,.053,.057,0,8,.015,.66),
    (.251,-.027,.906,.056,.061,0,7,.012,.704),
    (.251,-.029,.895,.053,.059,0,6,.02,.722)]
lH=[(.231,.001,1.348,.062,.091,.108,0,0,.105),
    (.260,.002,1.328,.062,.085,.071,-5,0,.17),
    (.272,.011,1.283,.063,.079,.029,2,0,.244),
    (.282,.008,1.222,.061,.080,.015,21,.03,.322),
    (.284,-.012,1.189,.065,.084,.006,46,.08,.38),
    (.281,-.049,1.167,.060,.082,.002,68,.17,.43),
    (.269,-.086,1.157,.069,.073,0,78,.31,.484),
    (.246,-.135,1.151,.063,.065,0,80,.48,.56),
    (.204,-.203,1.14,.055,.06,0,84,.60,.66),
    (.187,-.227,1.138,.057,.065,0,86,.625,.704),
    (.18,-.236,1.137,.054,.062,0,86,.68,.722)]
def frame(s,ang,lean):
    a=m.radians(ang)
    return np.array([-s*cos(lean),sin(lean)*sin(a),sin(lean)*cos(a)]),np.array([0,-cos(a),sin(a)])
def sleeve(s):
    side='L' if s==1 else 'R'
    part='sleeve'+side;arm='arm.'+side;elbow='forearm.'+side;hand='hand.'+side
    prev=[C(i,j*s) for i,j in [(8,7),(8,6),(9,6),(10,6),(11,6),(12,6),(12,7),(12,8),(11,8),(10,8),(9,8),(8,8)]]
    pv=0
    for i,(x,y,h,rx,ry,d,a,l,v) in enumerate(lH if s==1 else rH):
        B,T=frame(s,a,l);ring=[]
        for j in range(12):
            t=pi*j/6
            e=[0,0,0,.11,.41,.72,.93,1,1,1,1][i]
            if s==1:e=[0,0,.05,.19,.47,.81,.98,1,1,1,1][i]
            w=blend(arm,elbow,e)
            if i<2:w=blend(arm,'clavicle.'+side,.18-.12*i)
            if i>=9:w=blend(elbow,hand,.16 if i==10 else .08)
            crease=sin(t*2+.3)*[1,2,3,6,5,4,5,3,2,1,1][i]*.001
            corr=cos(t-.45)*[0,0,.004,.014,-.009,-.008,.014,.003,0,0,0][i]
            p=np.array([s*x,y,h-d*cos(t)])+B*cos(t)*(rx+crease)+T*sin(t)*(ry+crease)
            p[1]+=corr*sin(m.radians(a));p[2]+=corr*cos(m.radians(a))
            if i<=2:
                p[2]+=([.0,-.003,-.005][i]+(.023-.007*i)*(-max(0,-cos(t))**3+.43*max(0,-cos(t))))
                p[0]-=s*[.006,.006,.004][i]*max(0,-cos(t))
            if i<4 and j in (0,1,11):
                p[0]+=s*(.013 if s==1 else .007)
            if s<0 and i>=7:p[0]-=.006
            if i==0 and j==0 and s<0:p[0]-=.012
            if s>0 and i==6 and j==2:p[2]-=.008;p[1]-=.006
            if s>0 and 4<=i<=8:p[0]+=[.003,.01,.018,.023,.008][i-4]
            ring.append(add(p,w))
        loft(part,prev,ring,pv,v)
        prev=ring;pv=v
    # hand rings and an integral thumb along the inner palm
    if s==-1:
        glove=[(.251,-.028,.902,.036,.04,0,.01,.741),(.251,-.031,.878,.032,.038,1,0,.77),
               (.25,-.038,.843,.034,.048,7,.09,.815),(.249,-.042,.811,.032,.046,6,.20,.86),
               (.25,-.039,.784,.028,.042,-7,.32,.899),(.246,-.034,.757,.022,.036,-10,.46,.942),
               (.238,-.027,.738,.012,.027,-18,.61,.979)]
        tip=(-.234,-.024,.729)
    else:
        glove=[(.185,-.229,1.137,.038,.045,85,.65,.741),(.165,-.248,1.134,.033,.044,86,.79,.77),
               (.139,-.262,1.132,.034,.053,87,1.13,.815),(.106,-.261,1.134,.034,.055,94,1.65,.86),
               (.086,-.251,1.135,.026,.052,94,2.13,.899),(.074,-.232,1.135,.021,.046,94,2.53,.942),
               (.071,-.21,1.132,.014,.037,94,2.76,.979)]
        tip=(.075,-.198,1.134)
    G=[]
    for i,(x,y,h,rx,ry,a,l,v) in enumerate(glove):
        B,T=frame(s,a,l);ring=[]
        for j in range(8):
            t=j*pi/4
            p=np.array([x*s,y,h])+B*cos(t)*rx+T*sin(t)*ry
            if i>=4 and j in (5,6,7):
                if s==1:p[0]+=(i-3)*.004
                else:p[2]+=(i-3)*.004
            w=blend(elbow,hand,[.45,.72,.95,1,1,1,1][i])
            ring.append(add(p,w))
        loft(part,prev,ring,pv,v,[0,1] if i in (2,3) else ())
        G.append(ring)
        prev=ring;pv=v
    cap(part,prev,add(tip,{hand:1}),pv,1)
    # Replace a 2x2 opening in each palm with the thumb.
    hole=[G[1][0],G[1][1],G[1][2],G[2][2],G[3][2],G[3][1],G[3][0],G[2][0]]
    for layer in (0,2):
        ring=[]
        for j in range(len(hole)):
            if s<0:
                B=np.array([-.012,-.013,.0]);T=np.array([-.005,.006,-.017])
                mid=np.array([-.216,-.085,.84])+np.array([-.001,-.007,-.025])*layer
            else:
                B=np.array([.002,-.014,.007]);T=np.array([-.004,-.005,-.014])
                mid=np.array([.122,-.248,1.206])+np.array([-.019,-.002,.0005])*layer
            t=(j-1)*pi/4
            p=mid+(B*sin(t)-T*cos(t))*[1,1,.65][layer]
            if s>0 and j==7:p[0]-=.004
            ring.append(add(p,{hand:1}))
        if layer==0:first=ring
        else:last=ring
    # Keep a dedicated UV strip for both thumbs.
    part='thumb'+side
    loft(part,hole,first,0,.35);loft(part,first,last,.35,.9)
    tip=np.mean([P[k] for k in last],axis=0)+([-.001,-.002,-.012] if s<0 else [-.009,0,-.002])
    cap(part,last,add(tip,{hand:1}),.9,1)
rects.update(thumbL=(622,973,813,1017),thumbR=(826,973,1017,1017),paper=(622,717,1017,960))
sleeve(-1);sleeve(1)
# Trouser cuffs break over the shoe vamp. Join legs to the rolled-in
# underside of the coat via one shared saddle edge.
saddle=add((0,-.027,.506),{'thigh.L':.5,'thigh.R':.5})
for s in (-1,1):
    side='L' if s==1 else 'R'
    part='leg'+side;thigh='thigh.'+side;shin='shin.'+side;foot='foot.'+side
    prev=[C(0,s*j) for j in range(15)]+[saddle];pv=0
    rows=[(.45,.065,.073, .002,.065),(.395,.067,.073,.006,.145),
          (.322,.061,.072,.011,.239),(.252,.056,.064,.011,.325),
          (.222,.053,.060,.004,.36),(.191,.060,.064,.004,.403),
          (.16,.056,.064,-.004,.444),(.124,.053,.063,-.008,.498),
          (.109,.052,.065,-.009,.525),(.108,.045,.056,-.009,.549)]
    for i,(z,rx,ry,cy,v) in enumerate(rows):
        ring=[]
        for j in range(10):
            a=j*2*pi/10
            dr=sin(2*a+.4*i)*[.002,.002,.001,.001,.004,.006,.005,.002,0,0][i]
            dh=sin(2*a-1)*[0,0,.002,.004,.012,.014,-.012,-.003,-.002,0][i]
            if j==0:dr+=.008
            if i>=7:dh+=.025*max(cos(a),0)**2-.007*max(-cos(a),0)
            x=.077+.006*i/9+(rx+dr)*sin(a);y=cy-(ry+dr)*cos(a)
            if i==5 and j==0:z+=.011
            if i==8 and j in (1,2):z+=.005 if j==1 else .004
            if i<2:w=blend(thigh,shin,[.59,.92][i])
            else:w=blend(shin,foot,[0,0,0,0,0,.13,.39,.78,.91,.98][i])
            ring.append(add((s*x,y,z+dh),w))
        if i==0:
            # Walk the half ellipse with tighter spacing near the inseam
            links=[0,2,4,8,11,13,14,15,16,16,16]
            for j in range(10):
                a=links[j];b=links[j+1]
                mid=(a+b)//2
                for k in range(a,mid):
                    face(part,(prev[k],k/16,0),(prev[k+1],(k+1)/16,0),(ring[j],j/10,v))
                face(part,(prev[mid%16],mid/16,0),(ring[j],j/10,v),(ring[(j+1)%10],(j+1)/10,v))
                for k in range(mid,b):
                    face(part,(prev[k],k/16,0),(prev[(k+1)%16],(k+1)/16,0),(ring[(j+1)%10],(j+1)/10,v))
        else:loft(part,prev,ring,pv,v)
        prev=ring;pv=v
    # Half outline from toe to heel, ordered medial / lateral
    for i,(v,scale,z,high) in enumerate([(.618,.33,.084,.045),(.692,.78,.066,.027),(.78,.96,.046,.012),(.855,1.04,.024,.005),(.908,1.03,.006,.009),(.932,.96,0,.002)]):
        if i>=3:i+=1
        ring=[]
        X=[0,.039,.057,.057,.048,.049,.037,0,.035,.046,.041,.057,.056,.037]
        Y=[-.206,-.198,-.160,-.085,-.030,.036,.069,.079,.07,.038,-.026,-.092,-.166,-.198]
        for j in range(14):
            a=j*pi/7
            t=Y[j];k=min(j,14-j)
            if i==0:t=[-.119,-.10,-.063,-.026,.009,.038,.061,.068][k]
            if i==1:t=[-.185,-.16,-.113,-.052,-.015,.033,.066,.077][k]
            width=X[j]*[.82,.96,.992,1,1.04,1.04,.99][i]*(1 if j<7 else -1)
            tz=z+high*([.1,.24,.45,.65,.43,.24,.11,.08][k] if i<2 else [.7,.24,.03,.08,.54,.04,0,0][k])
            if i==0:tz=[.097,.097,.095,.091,.087,.084,.081,.080][k]
            if i==1:tz=[.066,.067,.069,.072,.072,.069,.069,.068][k]
            # lift the waist of the sole, angle and bevel the toe
            tz+=.012*ga(t,-.038,.041)*min(1,i/3)
            tz+=.011*ga(t,-.21,.033)*min(1,i/4)
            if i==2:t+=.011*ga(t,-.20,.03)
            if i==6: t=t*.969
            width*=[.97,.965,.965,.95,.98,.98,.914][i]
            x=.085+width*.979-t*.203;y=t*.979+width*.203
            ring.append(add((s*x,y,tz),{foot:1}))
        loft(part,prev,ring,pv,v)
        prev=ring;pv=v
    cap(part,prev,add((s*.094,-.055,.014),{foot:1}),pv,1)
# Newspaper. A rounded spine, two broad slightly bowed faces, crushed page edge.
paper=[]
for k,(v,height) in enumerate([(0,0),(.08,.012),(.92,.247),(1,.261)]):
    ring=[]
    for j,(u,d) in enumerate([(0,0),(.057,-.016),(.45,-.019),(.924,-.015),(1,-.010),(1,.011),(.93,.016),(.45,.024),(.078,.017),(.004,.014)]):
        y=-.203+.114*u-(.055+.112*u)*height-.39*d-.009*(1-u)
        x=.101+.073*u+.56*d+(.01+.154*u)*height-.012*(1-u)*height
        z=1.047+height+.029*u+.004*sin(pi*u)
        if k==0 or k==3:
            x-=.002*m.copysign(1,d)
            z+=.003*cos(pi*j/5)
        ring.append(add((x,y,z),{'chest':1}))
    paper.append(ring)
    if k:
        for j in range(10):
            u=[0,.028,.222,.448,.47,.506,.53,.77,.97,.989,1]
            face('paper',(paper[k-1][j],u[j],.12+.76*pv),(ring[j],u[j],.12+.76*v),
                 (ring[(j+1)%10],u[j+1],.12+.76*v),(paper[k-1][(j+1)%10],u[j+1],.12+.76*pv))
    pv=v
for k,base in [(0,0),(3,.92)]:
    coords=[(0,.045),(.035,0),(.45,0),(.965,.005),(1,.017),(1,.065),(.975,.073),(.45,.08),(.036,.08),(.006,.067)]
    for strip in [(0,1,8,9),(1,2,7,8),(2,3,6,7),(3,4,5,6)]:
        face('paper',*[(paper[k][j],coords[j][0],coords[j][1]+base) for j in strip])
def compact():
    # Drop unreferenced points in the thumb openings.
    used=sorted(set(i for f in F for i in f));idx={x:i for i,x in enumerate(used)}
    P[:]=[P[i] for i in used];W[:]=[W[i] for i in used];F[:]=[tuple(idx[k] for k in f) for f in F]
compact()
def relax():
    # Local length constraints keep the smallest bevels from pinching.
    edges=set(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
    short=[(a,b) for a,b in sorted(edges) if np.linalg.norm(P[b]-P[a])<.014]
    for step in range(18):
        for a,b in short:
            d=P[a]-P[b];n=np.linalg.norm(d)
            if n<.00815:
                offset=d*((.00815-n)*.5/n)
                P[a]+=offset;P[b]-=offset
    for p in P:p[2]=max(p[2],0.)
relax()
if __name__=='__main__':
    import collections
    edge=collections.Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
    print(len(P),sum(len(f)-2 for f in F),collections.Counter(edge.values()),np.min(P,axis=0),np.max(P,axis=0))
