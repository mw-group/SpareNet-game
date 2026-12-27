"""Bake the turnaround paintings into a surface atlas. All coordinates are rest-space."""
import numpy as np
from math import pi
def interp(x,table,col=1):
    a=np.array(table)
    return np.interp(x,a[:,0],a[:,col])
def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def mix(a,b,x):return a+(b-a)*x
def sample(img,x,y):
    x=np.clip(x,0,img.shape[1]-2);y=np.clip(y,0,img.shape[0]-2);u=x.astype(int);v=y.astype(int)
    return mix(mix(img[v,u],img[v,u+1],x-u),mix(img[v+1,u],img[v+1,u+1],x-u),y-v)
def bounds(img,y,x,table):
    l=interp(y,table);r=interp(y,table,2)
    return sample(img,np.clip(x,l,r),y)
def span(img,y,u,table):
    l=interp(y,table);r=interp(y,table,2)
    return sample(img,mix(l,r,.5+.5*np.clip(u,-1,1)),y)
def tone(img,name,pos,nor,fields,river,faces):
    import slip,fissure
    x,y,z=pos.T*1000
    nx,ny,nz=nor.T
    u,t,h,i=fields.T
    a=abs(x)
    s=1 if name[-1]=='L' else -1
    # dry, broken edges. the scale of these is physical and does not change across seams
    wave=np.sin(.075*z+.045*x-.015*y)+.63*np.sin(.153*z+.071*y+.049*x)+.46*np.cos(.266*z-.096*x-.07*y)
    grain=np.sin(z*.79+.27*x+.56*y)+.46*np.sin(z*.92-.72*y+.16*x)
    # Large pigment drag, with a quieter tooth in the upper arm and shoulder.
    envelope=ramp(560,484,t) if name.startswith('arm') else (0 if name=='head' else 1)
    grain=mix(grain,np.sin(.227*z+.113*x-.071*y+.84*wave)+.51*np.sin(.32*z-.11*x+.1*y),envelope)
    wave=mix(wave,.66*wave+.32*np.sin(.067*x+.081*y-.053*z)+.16*np.sin(.156*x+.191*y+.076*z),envelope)
    scratch=wave+.22*grain
    light=0;rim=0
    d=1004-z/1.7605
    def band(edge):
        return ramp(.32,-.31,edge+.19*wave+.085*grain)
    if name=='under':return np.column_stack([37+5*wave,32+5*wave,30+5*wave])
    if name=='grass':
        # The long central fold in a grass blade catches dry pigment. Stain the
        # stem with the same dark earth as the shoulder, varying the three tips.
        g=ramp(-.3,.35,ny*.31-nx*.38+nz*.78+.049*wave)
        rib=ramp(.1,.57,h)*ramp(.59,.05,abs(i+.12*wave))
        edge=ramp(.33,.74,abs(h+.18*wave))
        l=76+54*g+71*rib-21*edge+12*wave+9*grain+10*u+25*ramp(4,5.5,t)
        l+=ramp(.18,.77,nz)*ramp(-.15,.44,wave+.17*grain)*24
        root=slip.mantle(river,x,y,z,wave,grain)
        root=mix(root,53+14*wave,ramp(0,.38,t+.08*wave))
        l=mix(root,l,ramp(.32,1.21,t+.11*wave))
        dye=ramp(.33,1.5,t)
        return np.stack((l+4-dye,l+5*dye,l-2-11*dye),1)
    if name=='head':
        l=slip.portrait(img,x,y,z,wave,grain)
        rim=band((1737-z+.071*x)/20)*ramp(-1.1,.56,wave+.25)
        rim=np.maximum(rim,band((.89-abs(nx))/.37)*ramp(1640,1710,z)*ramp(-.4,1,wave+.18))
        light=6*ny+12*nz-7*nx+12
    elif name=='trunk':
        W=interp(d,[(140,55),(160,108),(185,164),(225,166),(265,155),(320,134),(359,125),(400,144),(452,158),(500,173),(535,169)])
        q=(x-interp(z,[(852,-1),(993,5),(1120,9),(1332,-4),(1480,0)]))/W
        d=np.clip(d,142,562)
        front=span(img,d,q,[(142,302,330),(154,275,362),(173,236,389),(206,238,391),(237,237,385),(268,239,381),(323,248,374),(349,243,376),(375,242,377),(410,235,386),(445,225,394),(490,216,398),(520,213,402),(561,210,403)])
        back=span(img,d,-q,[(142,1178,1233),(154,1162,1251),(183,1129,1283),(235,1132,1297),(270,1135,1292),(334,1137,1285),(380,1141,1282),(431,1130,1302),(475,1121,1300),(554,1118,1318)])
        wrap=ramp(-37,44,y+4*wave)
        l=mix(front,back,wrap)
        cloth=span(img,np.clip(d+(.11*y),202,564),.67*np.sin(.017*y+.005*z),[(202,1148,1258),(250,1148,1280),(400,1140,1278),(564,1123,1300)])
        l=mix(l,cloth,np.sin(pi*wrap)*.68)-13*np.sin(pi*wrap)
        # carry the clavicles into the narrow neck 
        row=np.clip(193-(z-1440)*.48,141,233)
        chest=span(river,row,q,[(141,284,306),(156,264,350),(166,238,359),(178,214,372),(202,207,381),(233,219,390)])
        l=mix(l,chest,ramp(1362,1441,z+6*wave)*ramp(0,-74,y)*.94)
        l=fissure.body(l,x,y,z,wave,grain)
        # wet pockets between the slipping bark and the shoulder
        wet=ramp(.58,1.05,abs(q)+.08*scratch+.15*np.sin(.018*z-.004*x))*ramp(73,149,a)
        l-=(.69*l-13)*wet
        l-=14*ramp(.18,.86,nx*np.sign(x))*ramp(1228,1425,z)
        light=13*nz-8*nx-7*abs(nx)-14*ramp(1467,1512,z)
        rim=band((abs(y-18-11*np.sin(.022*z))-10)/10)*ramp(.35,.83,nx*np.sign(x))*ramp(.03,1.05,.72*np.sin(.023*z+.47*x/32)+.18*wave)*ramp(0,.55,nz+.52)
        rim=np.maximum(rim,band((1450+.075*x-z)/14)*ramp(.23,.57,nz)*ramp(-.78,.31,wave)*ramp(39,95,a))

    elif name.startswith('leg'):
        d=np.clip(d,517,1000)
        u=np.clip(u,-1,1)
        wrap=ramp(.42,-.50,h+.039*scratch)
        l=slip.greaves(river,s,z,u,h,wave)
        l=fissure.limb(l,z,u,h,True,s,wave,grain)
        edge=ramp(.45,.95,abs(u)+.13*scratch+.19*np.sin(.029*z+2*u+.6*s))
        pocket=ramp(.48,.96,np.cos(z*.020+s+.37*wave+1.4*h+u*1.9))*ramp(.17,.82,abs(u))
        wet=np.maximum(edge,.88*pocket)
        l=mix(l,47+.16*l+6*wave,wet*ramp(25,141,z)*.90)
        side=span(img,d,-h,[(520,701,804),(657,711,797),(696,735,797),(736,750,803),(777,755,808),(819,762,805),(883,768,797),(937,762,796),(963,747,803),(980,704,810),(990,674,808),(998,687,750)])
        l=mix(l,side,ramp(135,27,z)*ramp(.0,.82,abs(nx)))
        light=-19*np.sin(pi*wrap)-23*ramp(-.25,-.90,u)+13*nz-6*nx
        light-=ramp(30,2,z)*36
        rim=band((abs(h-.11-.22*np.sin(.019*z+s))-.177)*7)*ramp(.5,.91,u)*ramp(-.05,.82,np.sin(z*.025+s*2)+.27*wave)*ramp(40,99,z)

        rim=np.maximum(rim,ramp(.36,.8,nz)*ramp(0,.85,wave)*ramp(88,40,z))
    elif name.startswith('arm'):
        # registration points at the armpit, elbow, wrist and edge
        d=np.clip(interp(t,[(0,177),(35,211),(83,234),(139,265),(214,315),(306,373),(404,416),(483,453),(544,476),(577,488),(619,509),(683,538),(768,584),(818,613),(873,643),(917,666),(933,673)]),177,673)
        if s==1:
            f=[(177,368,402),(193,373,412),(214,390,422),(248,391,430),(260,393,434),(278,397,435),(314,407,437),(343,419,449),(370,428,462),(391,435,473),(420,447,480),(446,455,485),(472,461,492),(491,462,501),(510,452,509),(540,435,521),(580,425,532),(614,420,528),(642,420,514),(666,427,483),(673,438,464)]
            b=[(177,1122,1161),(200,1113,1140),(230,1104,1138),(253,1095,1136),(281,1085,1125),(306,1091,1119),(332,1082,1110),(360,1063,1097),(390,1051,1088),(425,1044,1078),(460,1039,1067),(486,1023,1067),(515,1013,1079),(551,995,1095),(585,986,1098),(610,988,1100),(640,1004,1101),(664,1033,1094),(673,1053,1082)]
        else:
            f=[(177,224,248),(200,211,242),(221,205,233),(250,200,231),(281,193,223),(317,183,214),(338,176,206),(366,163,196),(401,149,185),(431,140,171),(465,133,160),(491,118,159),(514,108,173),(542,97,182),(578,85,192),(601,81,195),(632,92,191),(658,115,186),(673,143,172)]
            b=[(177,1288,1303),(210,1295,1326),(247,1300,1331),(271,1303,1335),(309,1311,1342),(339,1320,1354),(383,1340,1374),(422,1353,1384),(464,1368,1393),(493,1365,1402),(515,1356,1412),(545,1341,1430),(592,1332,1443),(616,1334,1439),(640,1336,1427),(664,1344,1398),(673,1349,1379)]
        front=span(img,d,u*s,f);back=span(img,d,-u*s,b)
        wrap=ramp(.42,-.42,h)
        l=mix(front,back,wrap)
        light=14*nz-5*nx-12*np.sin(pi*wrap)-18*ramp(-.06,-1,u)*ramp(354,207,t)
        skin=slip.shoulder(river,s,t,u,h,wave)
        skin=fissure.limb(skin,z,u,h,False,s,wave,grain)
        wet=ramp(.42,1.05,abs(u)+.19*scratch+.18*np.sin(z*.023+s+h))
        skin=mix(skin,37+.18*skin+7*wave,wet*.86)
        l=mix(l,skin,ramp(399,314,t))
        # dark wet facets along the fused finger ridges
        flutes=np.cos(14*u+.37*np.sin(t*.019)+.148*wave)
        light+=ramp(650,845,t)*(4*flutes+9*ramp(.87,1,flutes)*ramp(-1,.7,wave))
        rim=band((abs(h+.054+.16*np.sin(.022*z))-.206)*6)*ramp(.41,.85,u)*ramp(-.48,.61,np.sin(.022*z+1.42*s)+.29*wave)*ramp(855,699,t)
        rim=np.maximum(rim,band((.97-abs(u))*20)*ramp(-.1,1.1,np.sin(.027*t+3*u+1.2*s)+.32*wave)*ramp(610,761,t))
        rim=np.maximum(rim,band((1410-z+.08*x)/19)*ramp(.18,.62,nz)*ramp(-.8,.16,wave))
        l-=ramp(0,-.82,u)*ramp(390,50,t)*24
        l+=ramp(640,780,t)*(3*flutes+2*wave)
        l+=ramp(665,787,t)*np.maximum(0,np.cos(14*u+.004*t+.26*wave))**4*12
        # two broad dry strokes along the outside of the cutting blade
        run=np.sin(.029*t+1.45*s+.32*h)+.12*wave
        rim=np.maximum(rim,band((.865-u)*8)*ramp(-.72,.26,run)*ramp(940,866,t))
        rim=np.maximum(rim,.72*band((u+.917)*12)*ramp(-.26,.52,-run)*ramp(705,770,t))
        rim=np.maximum(rim,.61*band((919-t)/9)*ramp(-.1,.9,.18*wave-u*s))
        l+=ramp(.31,.88,nz)*ramp(980,880,z)*11
    elif name=='sole':l=96+6*wave
    else:l=39+6*wave
    # unify shading through the neck, underarms and hip creases
    if name in ('head','trunk'):
        neck=ramp(1460,1500,z)*ramp(1553,1523,z)*ramp(-162,-118,y)
        clay=slip.throat(faces,x,y,z)+5*wave-12*nx
        l=mix(l+light,clay,neck);light=0
        rim=rim*(1-neck)
    if name.startswith('arm') or name=='trunk':
        seam=ramp(85,129,a)*ramp(234,176,a)*ramp(1258,1308,z)*ramp(1512,1473,z)*ramp(103,51,abs(y))
        shade=slip.mantle(river,x,y,z,wave,grain)+19*nz-5*nx
        l=mix(l+light,shade,seam);light=0
        rim=mix(rim,band((1448+.076*x-z)/14)*ramp(.27,.69,nz)*ramp(-.36,.59,wave),seam)
        wet=ramp(85,163,a)*ramp(1496,1417,z)*ramp(1301,1366,z)*ramp(.28,.92,.33+ny**2*.43+.13*wave+.27*np.sin(.023*x+.032*z+.28*grain))
        l=mix(l,42+.14*l,wet*.73)
        around=ramp(179,235,a)*ramp(1265,1322,z)*ramp(1460,1418,z)
        # One long flaky undercut on the side of the shoulder.
        groove=fissure.split(l.copy(),z,y,[(1.9,[(1307,31),(1340,21),(1348,8),(1363,11),(1390,-14),(1408,-12),(1428,-24)])],wave,grain)
        l=mix(l,groove,around)
        # Break the socket wash with a stroke of lighter dried silt.
        sweep=span(faces,np.clip(148+(1390-z)*.65+.17*x+.51*y+.9*wave,82,208),np.clip(y/80,-1,1),[(80,941,1050),(140,923,1102),(215,916,1117)])
        l=mix(l,sweep,(.16+.2*around)*ramp(100,189,a)*ramp(1242,1310,z)*ramp(1490,1454,z))
        rim=np.maximum(rim,ramp(1390,1410,z)*ramp(.08,.69,nz)*ramp(140,206,a)*ramp(-.45,.77,.27*wave+.8*np.sin(.039*a+.026*y+.22*grain)))
        fault=fissure.split(l.copy(),z,a,[
            (2.15,[(1342,224),(1361,201),(1383,194),(1388,184),(1401,187),(1416,166),(1421,165),(1434,147),(1444,124)])],wave,grain)
        l=mix(l,fault,ramp(14,48,-y)*.79*ramp(-46,12,x))
        # Brush flecks on the deltoid are lifted from a quiet panel of the
        # trunk wash. Reduce the continuous value change at the plate edge.
        pigment=sample(img,263+(a-162)*.21+.47*y,216+(1442-z)*.62)
        l+=ramp(115,174,a)*ramp(1220,1335,z)*ramp(1508,1445,z)*np.clip(.32*(pigment-133),-24,20)
    if name.startswith('leg') or name=='trunk':
        line=ramp(751,816,z)*ramp(927,853,z)
        wash=span(img,np.clip(d,443,613),np.sign(x)*np.minimum(1,a/185),[(445,225,394),(490,216,398),(520,213,402),(561,210,403),(613,224,400)])
        rear=span(img,np.clip(d,443,613),-np.sign(x)*np.minimum(1,a/185),[(443,1130,1302),(475,1121,1300),(554,1118,1318),(613,1120,1310)])
        l=mix(l+light,mix(wash,rear,ramp(-64,59,y))-15+9*wave,line*.88);light=0
    if name=='trunk':
        rim*=.61+.14*ramp(1288,1454,z)
        # Short irregular strokes remain visible against the ink ground.
        crease=band((abs(y+5+19*np.sin(z*.018)+6*wave)-10)/10)
        rim=np.maximum(rim,.74*crease*ramp(.13,.85,np.sin(z*.031+np.sign(x)*2)+.27*wave)*ramp(.61,.85,abs(nx))*ramp(1417,1344,z))
        l-=ramp(1260,1070,z)*ramp(82,153,a)*(4+.13*l)
    if name.startswith('leg'):
        rim*=.47
        ledge=band((abs(h-.21*np.cos(z*.025+s)+.057*wave)-.217+.12*ramp(476,695,z))*5)*ramp(.59,.92,u)
        rim=np.maximum(rim,ledge*ramp(-.14,.98,np.sin(z*.04+.86*s)+.34*wave)*.86*ramp(48,102,z))
        l-=ramp(.45,.91,abs(u))*ramp(47,112,z)*ramp(890,806,z)*13
        wet=ramp(145,69,z+18*wave)*ramp(.01,.78,abs(u)+.24*wave+.13*np.sin(y*.06))
        l=mix(l,38+.33*l,.84*wet)
        light-=25*ramp(111,51,z)
    if name.startswith('arm'):
        rim*=mix(.39*ramp(-.66,.31,np.cos(.036*z+.6*s+.45*h)+.25*wave),1,ramp(519,569,t))
        ledge=band((abs(h+.24*np.sin(z*.028+s)+.058*wave)-.218)*5)*ramp(.65,.9,u)
        rim=np.maximum(rim,ledge*ramp(-.19,.86,np.sin(.034*z+s)+.29*wave)*.84*ramp(564,518,t))
        rim=np.maximum(rim,ramp(.24,.78,nz)*ramp(1395,1448,z)*ramp(-.19,.78,wave)*ramp(140,213,a))
    # Use the painted tooth around the temples to carry short, directional
    # strokes across the low-frequency washes of neck, socket and calves.
    if name in ('head','trunk','armL','armR','legL','legR'):
        amount=ramp(1215,1347,z)*ramp(1552,1513,z)*(.28+.45*ramp(77,193,a))
        if name.startswith('leg'):amount=.46*ramp(880,672,z)*ramp(36,125,z)
        px=960+.23*y+.31*(z-1360)+.39*(a-133)+.92*wave
        py=121-.59*(z-1400)+.32*y+.23*(a-133)+1.34*wave
        if name.startswith("leg"):
            px=942+.38*y+.16*x
            py=124+51*np.sin(z*.009+.019*x-.006*y)+2*wave
        tooth=sample(faces,px,py)-.25*sum(sample(faces,px+i,py+j) for i,j in [(5,4),(-5,-4),(-3,5),(3,-5)])
        l+=amount*np.clip(.62*tooth,-12,12)
    # compress chroma towards the oil-black and unbleached chalk of the reference
    l=np.interp(l,[0,30,50,78,106,138,172,211,255],[6,13,26,53,92,135,179,219,239])+light
    l=np.clip(l+1.35*grain,12,234)
    l=mix(l,248+2*wave,np.clip(rim,0,1)*.85)
    earth=ramp(103,28,l) if name.startswith('arm') else 0
    return np.stack([l+4+5*earth,l+1,l-3-2*earth],1)
