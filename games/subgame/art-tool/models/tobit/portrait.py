"""Paint in local portrait space. Blend a pair of side projections into
the front beyond the eyes. Keep the curls continuous under the jaw."""
import numpy as np
from numpy import exp, interp, sin, cos
def sat(x):return np.clip(x,0,1)
def ramp(x,a,b):
    f=sat((x-a)/(b-a))
    return f*f*(3-2*f)
def blend(a,b,f):return a+(b-a)*f[:,None]
def spot(x,z,a,b,r,h):return exp(-((x-a)/r)**2-((z-b)/h)**2)

def face(key,x,y,z,u,v,port,back):
    X=x*1000;Z=z*1000;Y=y*1000
    A=abs(X);S=np.sign(X)
    if key=='chin':
        sy=interp(Z,[1180,1210,1240,1270,1340],[926,886,792,738,563])
        side=port(885+(Y+272)*1.89,sy-80*ramp(Y,-220,0))
        return blend(port(383+1.5*X,893-v*7),side,ramp(A,42,105))*(.81+.14*v[:,None])
    if key=='hair':
        # Match the crests of the two rows to the nape and temples.
        t=interp(v,[0,.14,.30,.52,.72,.86,1],[933,860,655,475,279,171,32])
        col=back(13+u*1647,t+40*sin(u*17+v*6))
        col=col*[.78,.72,.74]+[13,6,4]
        return col*(1-.30*ramp(v,.91,1))[:,None]
    # Eye plane, nose bridge, bow of the lips and four descending waves.
    center=interp(Z,[1200,1300,1360,1435,1464,1510],[383,391,411,414,407,405])
    scale=interp(Z,[1200,1270,1330,1375,1420,1445,1467,1520,1545,1590],
                   [1.52,1.62,1.69,1.76,1.8,1.82,1.53,1.53,1.56,1.49])
    fx=center+X*scale
    fy=interp(Z,[1195,1240,1280,1330,1354,1363,1376,1395,1414,1436,1459,1467,1494,1526,1550,1578,1614],
                [936,863,774,655,596,571,544,501,461,410,364,356,315,266,216,154,122])
    # Slide the moustache tips up onto the cheek, curl the smile into them.
    fy+=ramp(A,7,53)*ramp(Z,1340,1370)*ramp(Z,1428,1390)*18
    fy-=ramp(A,80,210)*ramp(Z,1360,1260)*93
    fy+=ramp(Z,1516,1546)*(7+3*S-9*ramp(A,26,108))
    fy=np.maximum(fy,122+.0013*(fx-400)**2)
    # Let both irises follow the same upward line of sight.
    eye=ramp(Z,1459,1484)*ramp(Z,1538,1513)*ramp(A,18,42)*ramp(A,99,74)
    fx-=S*7*eye
    # Keep the smile open under the two rolls.
    fy-=4*spot(A,Z,0,1377,25,18)
    G=port(fx,fy)
    dx=fx-np.where(X<0,319,494)
    dy=fy-314
    iris=ramp(np.hypot(dx,dy),19,12)
    G=blend(G,np.array([48,23,16]),iris*.98)
    G=blend(G,np.array([255,252,221]),ramp(np.hypot(dx+11,dy+12),9,5))
    G=blend(G,np.array([255,218,152]),ramp(np.hypot(dx-13,dy-11),4,1)*.80)
    G=blend(G,np.array([252,139,103]),.33*spot(A,Z,0,1441,45,25))
    # Soft reflected light and two crescent nostrils under the tip.
    G=blend(G,np.array([87,30,19]),.83*spot(A,Z,31,1426+.14*(A-29),10.4,5.2))
    G=blend(G,np.array([255,136,98]),.45*spot(A,Z,0,1366+(.004*A*A),33,3.5))
    # Register the profile separately at the jaw, the upturned end of the
    # moustache, cheekbone and ear. Both sides use their own model depth.
    sx=interp(Y,[-370,-320,-275,-229,-182,-139,-105,-65,-26,0],
                [812,885,981,1067,1150,1210,1269,1343,1413,1457])
    sy=interp(Z,[1198,1232,1262,1308,1340,1359,1374,1395,1420,1450,1466,1490,1535,1570,1610],
                [916,874,802,702,631,581,548,504,452,391,352,298,210,151,134])
    # A shallow change of projection through the cheekbone, before
    # rounding the sideburn and into the curl in front of the ear.
    cheek=ramp(Z,1414,1460)
    sx1=1105+1.12*(A-140)+.93*(Y+250)+65*cheek
    sx1+=8*ramp(Z,1508,1555)
    # The locks turn from the hairline above the cheek to behind the ear.
    part=sx+cheek*interp(Y,[-220,-175,-130,-65,-25],[71,58,49,34,4])
    part+=interp(Y,[-160,-112,-76,-28,0],[0,11,23,8,0])*ramp(Z,1480,1455)
    s2=sx1+(part-sx1)*ramp(Y,-217,-143)
    sx+=(s2-sx)*ramp(Z,1349,1388)
    sy+=(10-17*ramp(Y,-160,-50))*ramp(Z,1460,1487)
    sy+=14*ramp(Z,1422,1444)*ramp(Z,1482,1462)*ramp(Y,-120,-171)
    sy-=5*spot(Y,Z,-127,1420,36,42)
    sy-=31*spot(Y,Z,-178,1414,22,43)
    sy-=8*ramp(Z,1395,1435)*ramp(Z,1468,1444)*ramp(Y,-169,-200)
    sy-=ramp(Y,-298,-30)*ramp(Z,1374,1240)*132
    sy+=10*ramp(Y,-260,-210)*spot(A,Z,156,1410,41,32)
    # Tuck the lock under the band on both sides.
    root=interp(sx,[1100,1195,1270,1340,1380,1420,1475],[139,151,184,213,205,181,249])
    # Compress only the root of the curl where the cap slopes over it.
    t=ramp(v,.68,1)
    lock=root+(349-root)*(1-t)
    sy+=(lock-sy)*ramp(Z,1460,1507)*ramp(sx,1160,1230)
    sy=np.maximum(sy,root)
    sx=np.maximum(sx,interp(sy,[155,264,365,420,480,548,600,676,825,921],
                               [1094,1118,1128,1087,931,948,939,865,835,931]))
    P=port(sx,sy)
    # Lift the beard's side waves from a deeper chestnut underpainting.
    P*=1-.105*spot(Y,Z,-149,1341,23,48)[:,None]
    # Bleed the curls on the nape right across to the back of the pinna.
    w=ramp(Y,-45,-12)*ramp(Z,1380,1345)
    w=np.maximum(w,ramp(Y,-50,0)*ramp(Z,1460,1495))
    C=back(np.where(X<0,47,1614)+32*sin(Y*.03),np.clip((1550-Z)*3.22,45,894))*[.79,.73,.74]+[9,6,4]
    P=blend(P,C,w)
    seam=117+9*ramp(Z,1480,1550)
    side=ramp(A+.36*(Y+225),seam-16,seam+5)
    moustache=ramp(A+.23*(Y+273),80,112)
    side+=(moustache-side)*ramp(Z,1350,1385)*ramp(Z,1450,1410)
    side=np.maximum(side,ramp(Y,-200,-157))
    beard=ramp(A+.45*(Y+233),113,175)
    side+=(beard-side)*ramp(Z,1370,1330)
    col=blend(G,P,side)
    # Faint creases at the corners of his eyes and the tops of his cheeks.
    for i in (0,1):
        crease=Z-1482-i*5+(A-105)*(.32-.29*i)
        t=spot(A,crease,109,0,11,1.65)
        col=blend(col,np.array([170,73,38]),.46*t)
    under=Z-1460-.0046*(A-61)**2
    col=blend(col,np.array([161,73,30]),.33*spot(A,under,81,0,16,1.85))
    col=blend(col,np.array([255,215,163]),.30*spot(A,under,81,-3,16,1.65))
    rosy=spot(A,Z,122,1445,39,24)*ramp(Y,-165,-224)
    col=blend(col,np.array([252,82,55]),.53*rosy)
    for a,b,r in [(99,1452,2.9),(111,1449,2.4),(115,1457,2.7),(124,1450,2.2),(131,1455,1.9),(88,1454,1.7)]:
        col=blend(col,np.array([171,69,27]),.71*spot(A,Z,a+S*2,b+1.2*S,r,r))
    # A few pale flour-dusted hairs catching the light at the temples.
    for a in [0,5,16]:
        curve=Z-1440-a+.0022*(Y+148)**2+.107*(Y+150)
        glint=spot(Y,curve,-148,0,27,1.65)
        col=blend(col,np.array([255,211,171]),.30*glint)
    # Curl continuously from the last row of the jaw into the underside.
    underside=port(885+(Y+272)*1.89,interp(Z,[1180,1210,1240,1270,1340],[926,886,792,738,563])-80*ramp(Y,-220,0))
    underside=blend(port(383+1.5*X,886+v*126),underside,ramp(A,42,105))
    col=blend(col,underside,ramp(v,.09,0))
    col*=1-.21*ramp(v,.947,1)[:,None]
    return col
