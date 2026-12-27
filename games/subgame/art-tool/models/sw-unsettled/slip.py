"""Projection guides in pixel coordinates of the old river painting."""
import numpy as np
from elder import local
from pigment import interp,ramp,mix,bounds,span,sample
def portrait(img,x,y,z,wave,grain):
    X,Y,Z=local(x,y,z)
    # Anchor both lids to the same level on the recessed section, the mouth
    # to the muzzle, and the nose to its projecting tip.
    fy=interp(Z,[(1490,483),(1512,447),(1536,402),(1554,365),(1574,329),(1586,305),(1606,270),(1631,226),(1651,188),(1676,140),(1705,90),(1730,44),(1750,21)])
    # Soften the fall at the corners of the small opening.
    fy+=ramp(1540,1554,Z)*ramp(1577,1557,Z)*ramp(7,24,abs(X))*5.0
    fx=324-8*ramp(1609,1735,Z)+1.87*X
    front=bounds(img,fy,fx,[(20,299,347),(43,253,381),(91,210,419),(158,188,450),(219,204,438),(276,202,441),(313,221,423),(378,229,414),(402,257,391),(435,298,360),(478,272,376)])
    # At this scale hold a few pixels of unbroken shadow between the lips.
    opening=((fy-364.5-.0055*(fx-325)**2)/6.25)**2+((fx-325)/33)**2
    front=mix(front,16+1.4*wave,ramp(1.26,.52,opening)*.84)
    # Sweep around both temples, carrying the shadow of the cheekbone onto the ears
    py=interp(Z,[(1495,484),(1510,457),(1555,371),(1586,310),(1631,230),(1655,185),(1706,87),(1734,40),(1752,21)])
    px=interp(Y,[(-232,709),(-204,761),(-163,837),(-134,896),(-100,962),(-66,1019),(-27,1081),(4,1136)])
    near=bounds(img,py,px,[(21,930,989),(48,859,1034),(96,805,1095),(156,765,1123),(211,804,1138),(275,745,1129),(310,718,1104),(346,774,1080),(394,802,1041),(445,796,987),(510,924,1057)])
    far=bounds(img,py+600,1247-px,[(620,274,301),(662,187,395),(745,134,466),(810,108,446),(865,122,488),(917,151,519),(956,177,460),(997,212,435),(1031,245,438),(1055,258,433),(1110,191,334)])
    side=mix(far,near,ramp(-11,9,X))
    ry=np.clip(1079-(Z-1496)*1.81,616,1105)
    back=bounds(img,ry,941-1.90*X,[(616,929,961),(650,862,1029),(710,812,1080),(773,794,1095),(849,800,1084),(899,812,1070),(942,842,1044),(1010,865,1012),(1105,869,1010)])
    value=mix(side,back,ramp(-48,-9,Y+.8*wave))
    value=mix(value,front,ramp(-134,-176,Y-5*ramp(1623,1670,Z)))
    value=mix(value,front,ramp(-158,-185,Y)*ramp(1600,1550,Z))
    # Paint lifted plates at the receding hairline; a restrained break across the temple
    temple=abs(X)-interp(Z,[(1570,82),(1630,65),(1650,64),(1677,56),(1690,50),(1708,27),(1738,0)])
    d=temple+3.7*wave+.88*grain
    value+=(-17*ramp(-1,2,d)+26*ramp(0,3,d)*ramp(17,5,d))*ramp(1655,1694,Z)*ramp(-116,-160,Y)
    value-=24*ramp(-145,-89,Y)*ramp(1585,1530,Z)
    # Let the occipital wash stop in shadow at the ramus of the jaw
    ramus=interp(Y,[(-187,1512),(-168,1522),(-142,1534),(-121,1547),(-108,1559),(-91,1564),(-49,1545),(0,1540)])
    deep=ramp(ramus+8,ramus-6,Z+wave)*ramp(-184,-129,Y)*ramp(-32,-87,Y)
    value=mix(value,49-9*np.sign(X)+8*wave,deep*.82)
    value+=ramp(1650,1720,Z)*3
    # Allow the thin forehead clay to split into the plates over the temple
    from fissure import split
    cracks=split(value.copy(),Z,X,[(.77,[(1655,58),(1663,55),(1670,57),(1679,49),(1687,46),(1698,49),(1706,36),(1714,35),(1726,28)]),
           (-.68,[(1679,49),(1683,34),(1690,32),(1695,21)]),
           (-.50,[(1662,-58),(1673,-56),(1685,-43),(1694,-41),(1704,-33)])],wave*.62,grain*.46)
    value=mix(value,cracks,ramp(-112,-167,Y)*.47)
    crown=sample(img,320+1.8*X,74+1.02*(Y+100)+.31*X)
    value=mix(value,177+.38*(crown-158)+5*wave,ramp(1708,1735,Z))
    value-=23*ramp(15,56,abs(X))*ramp(1627,1655,Z)*ramp(1721,1681,Z)*ramp(-135,-56,Y)
    value-=11*ramp(-30,59,X)

    return value

def throat(img,x,y,z):
    X=x+2+.12*(z-1500)
    depth=ramp(-26,-96,y)
    scale=interp(z,[(1450,.54),(1472,.82),(1497,1.46),(1517,1.68),(1558,1.48)])
    q=X*scale
    row=interp(z,[(1450,555),(1475,534),(1510,487),(1544,443),(1562,412)])
    f=bounds(img,row,324+q,[(408,268,383),(451,247,404),(492,239,403),(534,205,436),(564,186,456)])
    b=bounds(img,612+row,942-q,[(1000,874,1012),(1060,858,1032),(1100,851,1040),(1150,812,1074),(1171,798,1079)])
    flank=ramp(23,48,abs(x))*(1-ramp(1555,1586,z))*ramp(1463,1508,z)
    # Diagonal cord running back from the clavicle to the ear
    d=y+101-.49*(z-1481)
    sinew=83+54*ramp(24,2,abs(d+5))-27*ramp(22,2,abs(d-20))+32*ramp(23,3,abs(d-47))
    return mix(mix(b,f,depth),sinew,.86*flank)-13-24*depth*ramp(1482,1522,z)

def shoulder(img,s,t,u,h,wave):
    # Crown, second lip, elbow crease, stain
    d=interp(t,[(0,177),(35,202),(83,231),(139,266),(214,309),(266,344),(306,369),(344,393),(404,434)])
    if s>0:
        f=[(177,383,398),(206,384,416),(247,392,427),(277,400,435),(304,406,437),(334,414,438),(365,422,451),(398,431,465),(432,446,482)]
        b=[(177,1126,1144),(212,1111,1143),(247,1097,1137),(282,1086,1122),(311,1082,1115),(335,1077,1109),(371,1066,1098),(402,1052,1086),(431,1045,1076)]
    else:
        f=[(177,203,232),(216,188,224),(245,181,218),(280,176,213),(311,172,202),(344,167,198),(371,156,187),(400,143,178),(431,133,164)]
        b=[(177,1294,1317),(208,1300,1336),(249,1305,1347),(283,1314,1350),(318,1324,1357),(340,1328,1360),(369,1337,1368),(400,1346,1382),(431,1362,1394)]
    return mix(span(img,d,s*u,f),span(img,d,-s*u,b),ramp(.46,-.42,h+.024*wave))

def greaves(img,s,z,u,h,wave):
    d=interp(z,[(0,998),(87,950),(150,911),(223,870),(300,828),(365,792),(420,755),(471,728),(511,698),(555,670),(628,626),(701,584),(770,543),(850,503)])
    if s>0:
        f=[(500,310,404),(561,317,398),(589,321,397),(619,328,391),(666,338,389),(704,351,394),(740,352,397),(784,348,405),(813,356,399),(864,364,392),(914,367,390),(949,364,391),(970,360,410),(990,365,433),(999,392,424)]
        b=[(501,1126,1210),(559,1121,1208),(597,1113,1195),(629,1121,1189),(671,1127,1179),(715,1123,1167),(744,1118,1165),(780,1113,1170),(812,1115,1166),(871,1124,1153),(940,1123,1150),(964,1120,1151),(996,1105,1146)]
    else:
        f=[(503,213,304),(550,210,304),(587,219,296),(620,221,285),(656,225,274),(701,216,270),(738,213,260),(770,206,262),(808,211,261),(864,219,247),(923,215,240),(965,213,244),(990,194,237),(998,197,237)]
        b=[(501,1225,1300),(557,1224,1306),(610,1228,1302),(673,1243,1296),(714,1250,1303),(750,1258,1311),(779,1259,1314),(824,1267,1308),(865,1273,1301),(911,1276,1301),(950,1276,1304),(988,1275,1320)]
    return mix(span(img,d,s*u,f),span(img,d,-s*u,b),ramp(.4,-.51,h+.037*wave))

def mantle(img,x,y,z,wave,grain):
    # The clavicle and the shoulder head share this continuous wrap.
    a=abs(x);s=np.sign(x)
    row=np.clip(181+(1436-z)*.55+6*s-2.3*wave,159,279)
    v=a-14*s
    left=interp(row,[(159,230),(180,209),(196,196),(245,181),(279,172)])
    right=interp(row,[(159,366),(180,396),(204,412),(243,427),(279,435)])
    q=np.clip((v-87)/155,0,1)
    p=sample(img,np.where(x>0,mix(350,right,q),mix(248,left,q)),row)
    b=sample(img,np.where(x>0,mix(1171,1131-.35*(row-200),q),mix(1269,1329+.28*(row-200),q)),row)
    src=mix(p,b,ramp(-16,26,y+3*wave))
    wet=ramp(170,224,a+13*wave+13*np.cos(.042*z+.026*y))
    # An oblique fault continues from the socket over the top of the upper arm.
    # Select dry brush from the broad facing plate over the scapula.
    clay=sample(img,1144+.38*(a-132)-y*.14,211-(z-1410)*.53+.23*(a-146))
    return mix(mix(src,clay,.38),37+.11*src+4*wave,wet*.78)-68*ramp(1377,1300,z)+6*wave+2*grain
