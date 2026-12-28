"""Bake the painted studies on the individual UV charts. All colours are in display space."""
import numpy as np
from numpy import sin,cos,pi,exp,abs
from form import zones
def sat(a):return np.clip(a,0,1)
def L(x,x0,x1):return sat((x-x0)/(x1-x0))
def curve(x,*pv):return np.interp(x,pv[::2],pv[1::2])
def blend(a,b,t):return a+(b-a)*sat(t)[...,None]
def mul(a,t):return a*np.asarray(t)[...,None]
def light(dist,width):return exp(-(dist/width)**2)
def val(A,x,y):
    x,y=np.broadcast_arrays(x,y)
    i=np.clip(x.astype(int),0,A.shape[1]-2);j=np.clip(y.astype(int),0,A.shape[0]-2)
    return blend(blend(A[j,i],A[j,i+1],x-i),blend(A[j+1,i],A[j+1,i+1],x-i),y-j)
def coat(u,v):
    y=curve(v,0,89,.055,135,.18,248,.332,370,.394,435,.405,444,.452,491,.466,506,.503,553,.581,683,.663,772,.776,897,.904,1038,.989,1120,1,1138)
    d=abs(u-.5)*4
    t=np.minimum(d,2-d)
    front=d<1
    side=L(t,.8,1.)
    # follow the split seam and bias the outer folds towards the sides
    ix=np.maximum(0,y-675)*.275
    rs=curve(y,89,64,135,113,214,150,300,131,390,104,437,97,480,109,520,119,680,177,805,210,970,250,1138,285)
    s=np.sign(u-.5)
    q=.49*t+.51*sin(t*pi*.5)
    xf=314+s*(ix+(rs-ix)*q)+L(y,525,676)*(1-L(y,690,765))*6*(1-t)
    xb=938-s*rs*(.57*t+.43*sin(t*pi*.5))
    # preserve the scalloped brass piping around the lower edge
    def hem(x,back):
        if not back:return curve(abs(x-314),0,1141,127,1141,144,1118,167,1098,181,1094,194,1100,221,1108,258,1118,281,1116,298,1113)
        return curve(abs(x-940),0,1110,50,1132,81,1145,96,1148,117,1138,166,1102,184,1099,206,1109,256,1123,282,1121,295,1119)
    def sample(x,b):
        yy=y+(hem(x,b)-1130)*L(y,972,1138)
        return val(C,x,yy)
    face=sample(xf,False);back=sample(xb,True)
    col=blend(face,back,L(d,.91,1.09))
    # contact shadows beneath scarf, satchel and lapel
    sh=1-.44*light(v-.02,.10)*light(t,.78)-.14*light(v-.45,.038)
    sh-=.34*light(d-1.86,.42)*light(v-.413,.119)+.22*light(u-.572,.038)*light(v-.14,.136)
    sh-=.3*side*light(v-.2,.169)
    sh+=.04*cos(36*u*pi+.6)*L(v,.5,1)
    # blend the armhole into the sleeve cap
    border=val(D,307-44*cos(6*pi*u),657+843*v)
    col=blend(col,border,L(t,.407,.63)*L(v,.272,.15))
    # stitched finish along the shoulder
    col=mul(col,1-.11*light(t-.6,.027)*L(v,.23,.17))
    return mul(col,sh)
def face(u,v):
    y=305+v*470
    w=(u-.5)*1068;d=abs(w);s=np.sign(w)
    # taper jaw texture along the cheek profile
    shrink=curve(y,305,1,470,1,565,.95,620,.85,655,.743,692,.54,729,.23,775,.22)
    x=453+w*(1-(1-shrink)*L(d,24,195))
    x=blend1(x,453+s*(d-28),L(d,201,282))
    front=val(P,x,np.minimum(y,726))
    # face frame and side locks
    flow=curve(d,180,0,214,35,255,135,311,256,380,424,475,589,534,602)
    hair=val(D,flow,curve(y,305,24,445,182,593,373,719,573,775,608))
    hair=mul(hair,.72+.19*light(y-485,161)-.21*light(d-224,38))
    rear=val(A,1230-s*58*sin((534-d)*pi/331),curve(y,305,104,410,121,568,145,710,165,775,171))
    hair=blend(hair,rear,L(d,387,490))
    # tuck jaw into underchin
    front=blend(front,val(P,453+w*.35,736+L(y,728,775)*16),L(y,716-L(d,32,151)*65,735-L(d,32,151)*65))
    front=blend(front,hair,L(d,181,223)*L(y,334,407))
    front=blend(front,hair,L(d,112,194)*L(y,505,697))
    col=blend(front,hair,L(d,170,213)*L(y,405,325)+L(d,195,218))
    return mul(col,1-.23*L(y,685,775)-.12*L(y,367,305))
def blend1(a,b,t):return a+(b-a)*t
def cap(u,v):
    d=abs(u-.5)*4;f=np.minimum(d,2-d)
    t=sin(f*pi*.5);s=np.sign(u-.5)
    band=curve(v,0,34,.221,61,.36,93,.498,181,.601,220,.736,270,.813,297,.929,314,1,337)
    x=448+s*t*curve(v,0,149,.22,186,.36,220,.498,300,.601,264,.733,219,1,182)
    y=band+t*t*curve(v,0,21,.22,60,.36,70,.498,79,.601,78,.736,38,.813,6,.93,-14,1,-9)
    main=val(P,x,y)
    side=val(P,1406-s*(1-f)*256,curve(v,0,84,.22,142,.36,185,.498,266,.601,317,.736,336,.814,344,1,365)-s*(1-f)*74)
    back=val(A,1231-s*62*t,curve(v,0,46,.22,63,.36,77,.498,88,.601,94,.736,99,1,105)-t*6)
    visor=val(P,449+192*s*t,curve(v,.55,226,.6,231,.734,274,.798,300,.823,306,.946,308,1,310))
    col=blend(main,side,L(d,.51,.875))
    col=blend(col,back,L(d,1.05,1.61))
    col=blend(col,visor,L(v,.59,.68)*L(d,.796,.59))
    leather=val(D,942+268*sin(2*pi*u),291-225*cos(2*pi*u)+19*v)
    col=blend(col,leather,.7*L(v,.12,.0))
    col=blend(col,leather,.74*L(v,.88,.955)*L(d,.65,1))
    return mul(col,1-.40*L(v,.818,.93))
def collar(u,v):
    # cable-knit wraps around rolled scarf
    a=abs(u-.5)*2
    f=(u*6.5+.14*sin(v*12))%2
    x=453+176*(1-abs(f-1))*2-176
    y=curve(v,.12,775,.305,791,.393,817,.525,854,.602,787,.725,813,.835,841,1,862)-.00114*(x-453)**2
    yarn=val(P,x,y)
    skin=val(P,450+160*(u-.5),739+v*83)
    col=blend(skin,yarn,L(v,.094,.129))
    return mul(col,curve(v,0,.76,.141,.59,.211,.63,.325,1.08,.471,.9,.52,.64,.595,.84,.74,1.13,.927,.65,1,.54)*(.9+.14*cos(a*pi*2)-.23*light(u-.588,.068)))
def sleeve(u,v,R):
    t=(u-.2)*2*pi
    y=curve(v,0,641,.109,684,.228,746,.41,839,.506,923,.61,997,.78,1111,.8,1129,.901,1198,.923,1212,.957,1230,1,1235)
    x=curve(y,641,310,715,311,817,308,922,303,1024,305,1134,306,1234,304)
    r=curve(y,641,15,680,55,720,69,819,61,914,61,981,56,1122,55,1153,71,1212,65,1235,42)
    q=-r*sin(t)
    col=val(D,x+q,y+sin(2*t)*5)
    col=mul(col,.97+.076*cos(t))
    skin=val(P,571+sin(t)*26,552+v*8)*.20+np.array([226,143,91])*.8
    col=blend(col,skin,L(v,.941,.968))
    sh=.98+.063*sin(t)-.26*light(v,.102)*L(sin(t),1,-1)-.16*light(v-.78,.022)-.27*light(v-.945,.024)
    if R:sh+=.105*L(v,.38,1)
    col=mul(col,1-.23*light(v-.017,.006)+.22*light(v-.029,.007))
    return mul(col,sh)
def leg(u,v):
    t=(u-.2)*2*pi
    y=curve(v,0,566,.13,606,.207,652,.302,695,.354,714,.447,748,.468,765,.493,774,.596,811,.625,826,.776,874,.831,897,.9,920,1,938)
    xx=curve(y,566,354,652,353,730,352,782,357,860,358,936,357)
    bw=curve(y,581,12,640,26,750,27,770,31,811,31,819,25,875,21,900,23,930,20)
    s=sin(t);c=cos(t)
    front=val(A,xx+s*bw,y)
    xx2=curve(y,607,1186,748,1184,779,1178,900,1177,939,1176)
    back=val(A,xx2-s*bw,y)
    side=val(A,curve(y,740,755,816,747,893,748,939,744)-c*bw,y)
    trouser=val(A,352+15*sin(t+.7*v*17),685+v*137)
    col=blend(front,back,L(c,.27,-.35))
    col=blend(col,side,L(abs(s),.44,.96)*L(y,720,783)*(.62+.38*L(s,-.5,.5)))
    col=blend(trouser,col,L(v,.224,.31))
    y2=curve(v,.468,638,.493,651,.596,743,.625,783,.703,846,.776,914,.831,965,.90,1023,1,1067)
    r=curve(y2,638,81,710,100,740,95,790,77,920,67,964,64,1023,75,1067,71)
    side=val(D,991-c*r,y2)
    col=blend(col,side,L(v,.465,.49)*L(s,-.6,.61))
    plain=val(D,991-c*64,np.minimum(960,y2))
    plain=blend(plain,val(D,937-c*15,y2),L(y2,950,967))
    col=blend(col,plain,L(v,.465,.49)*L(s,.38,-.6))
    col=blend(col,side,L(v,.465,.49)*L(s,.05,.58))
    # brass buckle wraps around the outside front quarter
    az=np.arctan2(s,c)
    offset=np.clip(103*(az-1.032),-71,70)
    belt=val(D,994+offset,np.minimum(1027,np.maximum(964,y2)))
    strap=blend(val(D,935+6*sin(az*17),y2),belt,L(abs(az-1.032),.765,.556))
    col=blend(col,strap,L(v,.803,.827)*L(v,.93,.90))
    return mul(col,(.97+.099*s-.19*light(v-.463,.024)-.17*light(v-.63,.018))*curve(v,0,.34,.21,.54,.297,.95,.5,1.07,.79,1,1,.9))
def boot(u,v):
    t=(u-.2)*2*pi;s=sin(t);c=cos(t)
    y=curve(v,0,1058,.244,1119,.43,1147,.6,1173,.69,1183,.757,1191,.904,1209,1,1219)
    x=curve(v,0,986,.24,924,.41,899,1,899)-c*curve(v,0,68,.24,124,.43,153,.6,168,.74,176,1,166)
    y=np.maximum(y,curve(x,711,1186,734,1147,768,1129,838,1112,891,1088,935,1058,1056,1051,1082,1128))
    y=np.minimum(y,curve(x,752,1211,833,1218,913,1212,956,1191,990,1185,1019,1215,1086,1212))
    col=val(D,x,y)
    return mul(col,.92+.09*s+.12*light(v-.32,.17)+.12*light(c-.85,.35))
def palm(u,v,r):
    # knuckles, creases, nail beds and natural flush
    skin=val(P,551+18*sin(28*u),558+25*v)
    skin=skin*.17+np.array([226,143,91])*.83
    k=(u*4%1)*1.25
    crest=sin(k*4*pi)**2
    nail=light((k-.627)/.084,1)*light((v-.786)/.028,1)
    crease=(light(v-.649,.011)+light(v-.705,.011))*(.49+.43*cos((k-.125)*2*pi))
    finger=mul(skin,.92+.113*crest-.194*crease+.09*light(v-.697,.022))
    finger=blend(finger,np.array([255.,195,147]),nail*.84)
    palm=mul(skin,1-.12*light(v-.437,.049)*light(sin(u*31+.6),.33)-.082*light(v-.11,.061)+.038*sin(u*21)*sin(v*6))
    palm=blend(palm,mul(skin,1.+.08*sin(23*u)-.059*light(v-.258,.014)),L(u,.68,.73))
    palm=mul(palm,1-.16*light(v-.286,.015)*L(u,.714,.824)+.06*light(v-.371,.023)*L(u,.714,.824))
    palm=blend(palm,np.array([249,186,133]),.72*light(v-.317,.038)*light(u-.884,.032))
    return blend(palm,finger,L(v,.5,.585))
def other(key,u,v):
    if key=="bagbase":return mul(val(D,941+161*sin(6*pi*u),360+93*v),.48+.21*v)
    if key=='pouch':
        face=val(A,1199+np.minimum(u,.6)*166,340+145*v)
        leather=val(D,708+u*484,113+341*v)
        edge=mul(leather,.78-.26*light(v-.822,.042)-.11*cos(16*pi*u))
        bevel=light(v-.766,.012)+light(v-.963,.012)
        glint=light(v-.731,.008)+light(v-.99,.009)
        edge=mul(edge,1-.55*bevel+.28*glint)
        seam=light(v-.746,.009)*L(cos(u*2*pi*32),-.6,.1)
        edge=blend(edge,np.array([231,149,74]),seam*.85)
        edge=blend(edge,np.array([58,30,25]),.40*light(v-.882,.081))
        return blend(face,edge,L(v,.606,.664))
    if key=='tail':
        y=223+116*u
        x=344+17*u+(1-abs(v-.29)*3)*25-12
        return mul(val(A,x,y+(v-.28)*9),(.66+.37*light(v-.32,.235))*(1-.28*light(u,.14)-.27*light(u-1,.052)))
    if key=='pony':
        wave=val(D,53+508*v,310+211*sin(2*pi*u+1.15*cos(v*pi)))
        hair=mul(val(A,1231-22*sin(2*pi*u),163+v*53),.93-.18*cos(2*pi*u))
        return blend(hair,mul(wave,.78),.79*L(abs(sin(2*pi*u)),.05,.84)*L(v,.08,.27))
    if key=='crown':
        return mul(val(D,944+231*v*sin(2*pi*u),305+v*232*cos(u*2*pi)),.87+.21*v)
    if key=='inside':return mul(val(C,294+12*cos(u*27),905+v*201),.65+.21*v)
    if key.startswith('sole'):return mul(val(D,756+132*v,1199+9*u),.63)
    if key=='loop':return mul(np.array([128,79,43]),.51+.63*light(u-.25,.05)+1.39*light(u-.612,.039)+.12*sin(v*4*pi)+.54*light(v-.4,.05))
    if key=='lamp':
        y=curve(v,0,538,.1,550,.275,571,.31,576,.36,582,.405,586,.45,590,.552,642,.60,646,.65,651,.7,656,.743,658,.80,669,.91,677,1,686)
        x=545+sin(6*pi*(u-1/12))*curve(v,0,3,.1,6,.275,17,.36,23,.45,18,.55,18,.7,24,.85,15,1,2)
        col=val(A,x,y)
        col=blend(col,mul(np.array([83,47,31]),.82+.56*sin(24*pi*u)+1.8*light((u*12)%1-.39,.08)),L(v,.422,.445)*L(v,.58,.558))
        return mul(col,1+.15*cos(u*12*pi))
    if key=='glass':
        # flame in the center of each pane
        x=((u*3)%1-.5)*2;y=(v*2)%1
        col=val(A,545+9*x,591+50*y)
        # painted fire within amber glass and thin reflected bands
        radial=light(x,.77)*light(y-.59,.45)
        col=blend(np.array([218.,97,26]),np.array([255.,222,97]),.16+.88*radial)
        col+=light(x-.68,.057)[...,None]*np.array([36,31,17])
        col+=light(x+.67,.09)[...,None]*np.array([27,21,16])
        wick=.118*sin(11*y+.32)
        width=curve(y,0,0,.184,.001,.37,.124,.53,.316,.636,.348,.713,.28,.79,0,1,0)
        flame=L(abs(x-wick),width+.105,width-.018)*L(y,.163,.314)*L(y,.802,.728)
        return blend(col,np.array([255.,255,217]),flame)
    raise KeyError(key)
def bake(load):
    global A,C,P,D
    A,C,P,D=[load(n+'.png') for n in ('concept','coat','portrait','fabrics')]
    out=np.zeros((1024,1024,3))+[75,36,23]
    for key,(x,y,w,h) in zones.items():
        v,u=np.mgrid[.5:h,.5:w]
        v/=h;u/=w
        if key=='coat':col=coat(u,v)
        elif key=='head':col=face(u,v)
        elif key=='cap':col=cap(u,v)
        elif key=='scarf':col=collar(u,v)
        elif key.startswith('sleeve'):col=sleeve(u,v,key.endswith('R'))
        elif key.startswith('hand'):col=palm(u,v,key.endswith('R'))
        elif key.startswith('leg'):col=leg(u,v)
        elif key.startswith('boot'):col=boot(u,v)
        else:col=other(key,u,v)
        if key in ['head','coat','sleeveL','sleeveR','pouch','cap','lamp']:
            valid=~((col.min(axis=-1)>62)&(col.ptp(axis=-1)<34)) if hasattr(col,'ptp') else ~((col.min(axis=-1)>62)&(np.ptp(col,axis=-1)<34))
            for _ in range(48):
                if valid.all():break
                for i,j in [(1,0),(-1,0),(0,-1),(0,1)]:
                    sel=(~valid)&np.roll(valid,(i,j),(0,1))
                    col[sel]=np.roll(col,(i,j),(0,1))[sel]
                    valid[sel]=True
        out[y-5:y+h+5,x-5:x+w+5]=np.pad(col,((5,5),(5,5),(0,0)),mode='edge')
    return np.clip(out,0,255)
if __name__=='__main__':
    from PIL import Image
    Image.fromarray(bake(lambda n:np.array(Image.open(n).convert('RGB'),dtype=float)).astype('uint8')).save('tmp/atlas.png')
