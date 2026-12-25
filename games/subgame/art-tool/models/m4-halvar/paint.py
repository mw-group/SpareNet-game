"""Bake the painted turnaround onto the control cage. The chart coordinates are
also a set of landmarks for the side and back paint, so features can run right
round the forms without using the front view at a grazing angle."""
import os,bpy,numpy as np
from numpy import pi,sin,cos,abs,exp,sqrt
from form import hu,hv,av,cv,lv
import bake
def ramp(x,a,b):
    f=np.clip((x-a)/(b-a),0,1)
    return f*f*(3-2*f)
def interp(x,ys):return np.interp(x,np.arange(len(ys)),ys)
def inv(x,ys):return np.interp(x,ys,np.arange(len(ys)))
def mix(a,b,r):
    f=np.asarray(r)[...,None]
    return a*(1-f)+b*f
def shade(a,r):return a*np.asarray(r)[...,None]
def loadfile(file):
    im=bpy.data.images.load(os.path.abspath(file),check_existing=False)
    w,h=im.size
    p=np.empty(w*h*4,'f');im.pixels.foreach_get(p)
    p=p.reshape(h,w,4)[::-1,:,:3].copy()*255
    bpy.data.images.remove(im)
    return p
def sample(x,y):
    x,y=np.broadcast_arrays(np.clip(x-.5,0,1534.99),np.clip(y-.5,0,1022.99))
    i=x.astype(int);j=y.astype(int)
    return mix(mix(pic[j,i],pic[j,i+1],x-i),mix(pic[j+1,i],pic[j+1,i+1],x-i),y-j)

def face(u,v,x,y,t):
    i=inv(abs(u-457),hu);j=inv(v,hv);s=np.sign(u-457);h=abs(x)
    # small lift at the roots of the eyebrows
    lift=4.0*exp(-((h-17)/21)**2-((t-120)/13)**2)
    fx=284+x*(1-.054*ramp(i,4,7))
    fy=t+lift
    # hold the outer edges of the cap and beard on the painted silhouette
    caprad=np.interp(t,[10,16,24,40,60,85,105,135,154],[7,37,55,75,89,96,97,100,104])
    beardrad=np.interp(t,[195,218,237,255,273,291,306,317,324],[106,110,112,110,99,72,33,12,3])
    fx=np.minimum(abs(fx-284),np.where(t<155,caprad,beardrad))*s+284
    fx=np.where((t>125)&(t<158),284+np.minimum(abs(fx-284),94)*s,fx)
    # Keep the dark orbital line out of the sides of the nose.
    fy+=4*ramp(y,653,630)*ramp(h,9,21)*ramp(t,149,156)*ramp(t,165,161)
    fx-=s*2.25*exp(-((t-149)/14)**4-((h-28)/12)**4)
    front=sample(fx,np.maximum(13,fy))
    # Turn the nose colour into a soft reflected red as the ala rolls back.
    alar=mix([203,99,69],[245,142,113],ramp(t,182,156))
    alar=mix(alar,[254,160,124],ramp(y,635,653)*.68)
    front=mix(front,alar,ramp(h,8,17)*ramp(h,33,24)*ramp(y,618,629)*ramp(t,154,164)*ramp(t,185,177))
    
    skin=ramp(h,77,56)*ramp(t,105,116)*ramp(t,190,179)
    front+=skin[:,None]*[-4,4,17]
    nostril=exp(-((t-179+.14*(y-634))/1.94)**2-((y-634)/5.4)**2)*ramp(h,13,20)*ramp(h,28,23)
    front=mix(front,[112,43,32],.73*nostril)
    # A restrained smile between the wings of the moustache
    lip=t-(211.7-1.8*(h/18)**2-1.1*x/20)
    span=ramp(h,21,12)
    front=mix(front,[212,115,88],exp(-((lip-1.9)/3.5)**2)*span*.62)
    front=mix(front,[255,176,127],exp(-((lip-3)/1.2)**2)*span*.84)
    front=mix(front,[84,34,26],exp(-(lip/1.6)**2)*span)
    # rolled white tips
    sidecurl=sample(np.clip(705-(t-181)*.42-(i-5)*15,656,705),np.clip(t-3,174,221))
    front=mix(front,sidecurl,ramp(i,4.8,5.63)*ramp(t,169,183)*ramp(t,221,203))
    
    sx=np.interp(i,[3,4,5,6,7,8,9,10,11,12,13,14],[671,690,710,728,743,760,789,823,845,856,860,860])
    sx=sx+8*ramp(j,6,3)-10*ramp(j,4,6)*ramp(j,10,8)
    sx=np.minimum(sx,np.interp(t,[15,29,47,74,100,115],[774,808,823,848,853,855]))
    sx=np.maximum(sx,np.interp(t,[15,29,47,74,100,115],[752,726,702,687,682,681]))
    # profile of the cap welt follows the folded ear leathers
    bh=sample(1255-s*np.minimum(h,caprad),np.maximum(13,t))
    top=sample(1255-s*abs(x)*.77,18+3*j+.10*(y-725))
    side=sample(sx,np.maximum(t,17))
    hat=mix(front,side,ramp(i,4.3,6.6))
    hat=mix(hat,bh,ramp(i,8,10.8))
    hat=mix(hat,top,.94*ramp(j,1.94,.25))
    hat=mix(hat,sample(764+np.clip((i-6)*22,-17,60),45+18*sin(j)),ramp(i,5.15,5.86)*ramp(i,7.1,6.0)*ramp(j,4.9,3.95)*.67)
    # dark leather tab with one brass stud
    flapx=np.interp(i,[6,7,8,9,10,11,12],[716,738,760,793,844,872,882])
    flapy=np.interp(j,[4,5,6,7,8,9,10,11,12,13],[86,100,110,117,128,140,151,162,173,181])+(i-9)*10
    flapy=np.minimum(flapy,182)
    flap=sample(flapx,flapy)
    flapback=sample(1255-s*np.interp(i,[8,9,10,11,12],[147,142,123,100,91]),np.interp(j,[7,8,9,10,11,12],[102,119,145,160,177,192]))
    flap=mix(flap,flapback,ramp(i,9.7,11)*ramp(j,6,9))
    # feathered temple locks
    tx=705+np.minimum(37,(i-4.55)*19)
    ty=np.minimum(188,103+(.95*(t-105))-(i-5)*5)
    temple=sample(tx,ty)
    fw=mix(front,temple,ramp(i,4.88,5.78))
    hairx=np.interp(i,[4,5,6,7,8,9,10,11,12,13,14],[696,708,726,739,756,793,817,842,857,860,860])
    hairy=182+(t-182)*.59
    sidebeard=sample(hairx,hairy)
    # nape curls and sideburns
    backx=np.interp(i,[7,8,9,10,11,12,13,14],[113,112,109,99,82,61,34,0])
    backy=np.interp(j,[10,11,12,13,14,15,16,17,18,19],[166,174,179,183,190,202,213,223,229,232])
    backy-=np.maximum(backx-47,0)*.12
    back=sample(1254-s*backx,backy)
    sidebeard=mix(sidebeard,back,ramp(i,7.4,9.3))
    beardside=sample(np.interp(i,[2,3,4,5,6,7,8],[600,615,638,670,693,718,740]),
                     np.minimum(np.interp(i,[2,3,4,5,6,7,8],[311,294,285,268,250,238,229]),t-3))
    beard=mix(front,beardside,ramp(i,3.4,6.2))
    beard=mix(beard,sidebeard,ramp(i,6,8))
    f=mix(fw,beard,ramp(j,12.8,14.8))
    f=mix(f,back,ramp(i,7,8.4))
    # band of rear leather above hair
    bcap=sample(1255-s*np.minimum(h,98),np.minimum(t,180))
    hat=mix(hat,bcap,ramp(i,10,11.2)*ramp(j,7,9))
    f=mix(f,hat,np.maximum(ramp(j,6.1,5.2),ramp(i,6.4,7.4)*ramp(j,12.2,11)))
    f=mix(f,flap,ramp(i,5.75,6.55)*ramp(i,11.6,10.45)*ramp(j,4,5.3)*ramp(j,13.1,11.65))
    # Recessed side locks, continuous into the nape.
    lockx=np.interp(i,[4,5,6,7,8,9,10,11,12,13],[662,679,700,725,742,772,805,826,842,851])
    locky=np.interp(j,[11,12,13,14,15,16,17,18,19],[181,189,197,205,211,219,227,235,242])
    locky+=np.interp(i,[4,5,6,7,8,9,10,11,12,13],[19,9,0,-5,-8,-15,-19,-22,-23,-23])
    locky=np.minimum(locky,np.interp(lockx,[660,685,710,740,765,790,825,848],[272,255,244,232,221,214,209,210]))
    locks=sample(lockx,locky)
    locks=mix(locks,sample(1254-s*np.clip(105-(i-8)*20,0,104),np.interp(j,[11,13,15,17,19],[183,187,200,215,222])),ramp(i,7.25,8.15))
    f=mix(f,locks,ramp(i,4.35,5.8)*ramp(i,12.3,10.4)*ramp(j,12.15,13.8))
    # Continuous leather flap with rolled edge. A single metal rivet.
    xu=np.interp(i,[5,6,7,8,9,10,11,12],[720,742,755,770,799,826,850,858])
    yt=np.interp(xu,[720,745,773,796,831,852,858],[75,94,110,119,133,140,144])
    yl=np.interp(xu,[720,745,773,796,831,852,858],[112,127,143,158,173,177,181])
    yy=yt+(yl-yt)*ramp(j,4.5,12.65)
    leather=sample(759+(xu-776)*.39,53+17*sin(j*.64+i*.15))
    welt=sample(xu,np.maximum(yy,yt+3))
    leather=mix(leather,welt,ramp(j,4.3,5.65))
    leather=mix(leather,sample(1254-s*(97-22*(i-10)),np.interp(j,[5,7,9,11,13],[127,141,156,169,178])),ramp(i,9.45,10.85))
    f=mix(f,leather,ramp(i,5.4,6.4)*ramp(i,11.45,10.32)*ramp(j,3.4,4.55)*ramp(j,13.58,12.45))
    f=mix(f,shade(locks,.78),ramp(i,7.8,8.0)*ramp(i,10.5,10)*ramp(j,12.6,13.1)*ramp(j,14.9,13.1))
    f=mix(f,shade(temple,.9),ramp(i,5.49,6)*ramp(i,7.5,6)*ramp(j,6,7)*ramp(j,10,8))
    f=mix(f,front,ramp(t,166,182)*ramp(t,223,203)*ramp(i,5.9,5.2))
    # Burnished circular cap hinge, with a stitched rolled edge.
    hd=np.hypot(y-795,t-142)
    al=sample(756+17*sin(v*.04)+13*cos(u*.033),50+12*sin(u*.051+v*.035))
    al=shade(al,.88+.14*cos(i*3+j*.92))
    f=mix(f,al,ramp(i,7.4,8.21)*ramp(i,10.46,9.97)*ramp(j,4.4,6.2)*ramp(j,11.31,10.55))
    sidepatch=ramp(i,6,7.38)*ramp(i,11.39,10)*ramp(j,2.8,4.2)*ramp(j,8.38,6.8)
    warm=sample(772+29*cos(.051*u+sin(.032*v)),54+17*sin(.059*v+cos(.023*u)))
    f=mix(f,warm,sidepatch)
    # Hand-tooled line along the hinge and its stitch holes
    seam=t-(96+(y-735)*.375)
    line=ramp(i,5.6,7.34)*ramp(i,11.32,10.1)*ramp(t,74,102)
    f=shade(f,1-.48*line*exp(-(seam/3.1)**2)+.22*line*exp(-((seam-4)/3.6)**2))
    f=mix(f,[240,157,91],ramp(abs(seam-6.2),1.42,.37)*line*ramp(sin(.62*y+.27*t),-.6,.05)*.74)
    f=shade(f,1-.52*exp(-((hd-12)/3.1)**2)*ramp(i,7,8.2))
    f=mix(f,sample(792+(y-795)*.86,130+(t-142)*.86),ramp(hd,12,9.5)*ramp(i,7,8))
    # replace the grazing part of the front projection at the rear welt
    f=mix(f,sample(1254-s*(92-(i-11)*22),np.minimum(175,t)),ramp(i,10.4,11.06)*ramp(i,12.81,12)*ramp(j,2,4)*ramp(j,10,6))
    f=mix(f,al,.81*ramp(i,4.7,5.62)*ramp(i,7.9,6.5)*ramp(j,.75,1.42)*ramp(j,4,2.96))
    # Soft dark accent in the recess around the ear.
    r=np.hypot((y-737)/31,(t-182)/33)
    mask=ramp(i,5.1,6)*ramp(i,9,8.1)*ramp(r,1.29,.91)
    f=mix(f,[106,60,41],mask)
    return f

def ear(u,v,s):
    dx=(u-970);dy=v-(54 if s>0 else 158)
    r=np.hypot(dx,dy)
    colour=sample(766+dx*.56,182+dy*.67)
    return mix(shade(colour,1-.14*ramp(r,33,43)),[106,60,41],ramp(r,36,45))
def shearling(u,v):
    # mirror and offset two different samples of the curly pile
    tri=lambda a:abs((a%2)-1)
    a=sample(225+219*tri((u+4*sin(v*.38))/142),716+22*tri((v+2*sin(u*.67))/19))
    b=sample(118+132*tri((u+v*.4)/92),811+28*tri((v-u*.14)/22))
    c=mix(a,b,.4)
    return (c-[216,172,125])*1.23+[220,181,130]
def braid(col,delta,side):
    dark=exp(-((delta-3.2)/4)**2)
    col=shade(col,1-.55*dark*side)
    brass=mix([203,125,43],[255,220,111],exp(-((delta+1.36)/1.39)**2))
    return mix(col,brass,ramp(abs(delta),3.35,2.23)*side)
def coat(u,v,x,y,t):
    s=np.sign(u-313);i=abs(u-313)/30.7
    d=np.minimum(i,10-i);j=inv(v,cv)
    skirt=ramp(j,11,13.4)
    # Offset opening, piping, chain and the two tools stay in the front arc.
    xf=interp(d,[0,48,90,129,147,151])*(1-skirt)+interp(d,[0,61,116,154,171,181])*skirt
    # widen the front sector and keep the watch round on the belly
    xf+=ramp(j,11.7,12.7)*ramp(j,14,13.1)*ramp(d,1,2.3)*ramp(d,4.2,3.1)*7
    yf=interp(j,[321,331,342,351,358,378,405,437,465,490,497,528,536,599,694,708,732,745])
    xf*=1-.12*ramp(d,2,5)*ramp(j,8,5)
    yf-=np.minimum(d,4)*np.interp(j,[0,4,6,11,14,17],[18,9,0,0,2,2])
    front=sample(281+s*xf,yf)
    xb=interp(d,[0,50,93,127,144,149])*(1-skirt)+interp(d,[0,59,115,151,175,178])*skirt
    yb=interp(j,[237,245,263,279,300,326,370,418,458,485,494,528,536,598,682,703,730,744])
    back=sample(1253-s*xb,yb)
    # pile on the high collar
    furx=np.interp(i,[0,1,2,3,4,5,6,7,8,9,10],[605,630,667,707,750,792,830,855,833,787,742])
    edge=np.interp(furx,[605,630,670,715,761,800,835,855],[333,312,288,255,235,224,219,223])
    fury=edge+interp(j,[5,13,26,41,51])
    fur=sample(furx,fury)
    front=mix(front,fur,ramp(d,1.1,2.6)*ramp(j,4.5,2.8))
    back=mix(back,fur,ramp(d,2,3.75)*ramp(j,4.3,2.8))
    colour=mix(front,back,ramp(i,4.6,5.4))
    # underarm shadows and belt extension
    navy=sample(1211+24*sin(i*2+v*.024),403+50*sin(j*.62))
    belt=sample(1198+(i-5)*41,interp(j,[380,390,411,424,430,436,456,464,475,485,494,528,536,599,679,700,730,741]))
    fill=mix(navy,belt,ramp(j,8,9)*ramp(j,13,12))
    fill=mix(fill,fur,ramp(j,4.6,3.3))
    side=ramp(d,3.15,4.4)*ramp(j,14.1,12.6)
    colour=mix(colour,fill,side)
    # Only uninterrupted wool between front tools and rear seam.
    clean=sample(1212+25*sin(v*.021+i),561+103*ramp(j,12,14))
    colour=mix(colour,clean,ramp(d,3.05,3.51)*ramp(j,11.7,12.3)*ramp(j,14.15,13.91))
    watchx=281-np.interp(i,[0,1,1.86,2.5,3.0,3.45,4,5],[0,64,117,143,163,179,186,190])
    watchy=yf
    watch=sample(watchx,watchy)
    watch=mix(watch,clean,ramp(watchx,119,107)*ramp(watchy,581,559))
    watch=mix(watch,clean,ramp(watchx,110,100)*ramp(watchy,605,575))
    watch=mix(watch,clean,ramp(watchx,112,103)*ramp(watchy,619,669))
    colour=mix(colour,watch,ramp(i,.7,1.37)*ramp(i,3.85,3.5)*ramp(j,11.25,11.95)*ramp(j,14.17,13.83)*(s<0))
    # Carry all three turns continuously underneath the right armpit.
    centre=np.interp(u,[398,410,432,449,467,493,516,532],[508,516,539,549,555,558,554,549])
    dx=283+((u+v*.12)%57)
    dy=v-centre
    cable=sample(dx,368+.401*(dx-282)+dy*1.31)
    band=ramp(u,400,416)*ramp(u,535,517)
    colour=shade(colour,1-.55*exp(-((dy-18)/6.6)**2)*band)
    colour=mix(colour,cable,ramp(abs(dy),18,15.5)*band)
    colr=shearling(u*1.5,v*.91)
    colr=shade(colr,1+.033*sin(u*.45+v*.13)+.048*cos(u*.29-v*.081))
    colr=shade(colr,.67+.39*ramp(v,365,406)-.19*ramp(v,415,438))
    colour=mix(colour,colr,ramp(j+.046*cos(u*.32),3.87,3.52))
    # no fragments from the underside of the reference sleeves
    colour=mix(colour,shade(navy,.92),ramp(d,2.9,3.69)*ramp(j,7.8,8.23)*ramp(j,9.19,8.99))
    colour=mix(colour,shade(navy,.90),ramp(d,2.91,3.92)*ramp(j,3.87,4.1)*ramp(j,5.31,4.25))
    armhole=np.maximum((4-d)*30.7,np.maximum(444-v,v-530))
    colour=mix(colour,[36,36,73],ramp(armhole,18,-7)*.79)
    colour=mix(colour,shade(shearling(u,v),.74),ramp(v,787,794))
    return shade(colour,1-.18*ramp(j,16,17))
def sleeve(u,v,s):
    a=(u-(632 if s<0 else 830))/187*2*pi-pi
    j=inv(v,av)
    # lateral view laid about the arm, cuff and mitten down the grain
    h=sin(a);d=cos(a)
    sleeve=sample(777+32*h,354+48*ramp(v,371,530)+5*sin(3*a+j))
    sleeve=shade(sleeve,1.08+.09*sin(a*4+j*1.7)+.07*cos(j*3.5+a*2))
    crease=j-(3.1+.43*sin(a*2+.4))
    sleeve=shade(sleeve,1-.19*exp(-(crease/.21)**2)+.14*exp(-((crease-.27)/.31)**2))
    line=abs(d-.12)
    sleeve=shade(sleeve,1-.18*ramp(line,.098,.012)+.10*ramp(abs(line-.126),.05,.015))
    # The shoulder is faced with darker wool and a single curved gold edge.
    navy=sample(1197+36*sin(u*.029),595+50*sin(v*.033+.61*a))
    sleeve=mix(sleeve,navy,.49+.21*ramp(j,2,0))
    sleeve=shade(sleeve,.98+.12*d+.071*cos(v*.16+cos(a*2)))
    delta=v-(403+7*cos(2*a)-8*sin(a*.73)**2)
    delta+=18*ramp(abs(a),.72,1.36)
    region=ramp(d,.08,.48)
    sleeve=braid(sleeve,delta,region)
    sleeve=mix(sleeve,[254,185,100],ramp(abs(delta+6.5),1.05,.28)*ramp(sin(a*28),-.5,.5)*.87*region)
    sleeve=mix(sleeve,[36,36,73],ramp(v,390,367)*.92)
    sleeve=shade(sleeve,1-.23*ramp(d,.12,-.82)*ramp(v,453,396))
    sleeve=shade(sleeve,1-.29*exp(-((v-378)/4.)**2)+.072*exp(-((v-385)/3.)**2))
    fleece=shearling(u*1.4,v)
    fleece=shade(fleece,.91+.22*sin((j-6)*1.16)-.095*cos(7*a))
    sleeve=mix(sleeve,fleece,ramp(j,5.62,5.95)*ramp(j,9.19,8.95))
    # turned leather cuff
    glovey=interp(j,[400,400,400,410,420,428,442,453,462,479,488,502,517,555,603,636,648])
    glove=sample(753+31*h,np.minimum(glovey+3*h,630-12*h*h))
    glove=mix(glove,sample(750+26*h,554+19*cos(j*1.5)+6*h),ramp(j,11.8,11.45))
    cuff=(j-11.46+.15*cos(a*2))
    glove=shade(glove,1-.53*exp(-(cuff/.153)**2)+.35*exp(-((cuff+.22)/.13)**2))
    glove=mix(glove,[249,183,112],ramp(abs(cuff+.36),.097,.036)*ramp(cos(a*21),-.58,-.27))
    glove=mix(glove,sample(728+17*cos(a*2),534+12*(j-12)+12*sin(a)),ramp(j,11.8,12.6)*ramp(d,-.02,-.46))
    seam=abs(d+.02+sin(j*1.2)*.095)
    stitch=ramp(seam,.052,.01)*ramp(j,12.4,12.9)*ramp(j,16.05,15.6)
    glove=shade(glove,1-.38*stitch)
    glove=mix(glove,[242,176,98],ramp(abs(seam-.095),.037,.007)*ramp(sin(v*.92),-.5,.36)*ramp(j,12.5,13.1)*ramp(j,15.8,15.2)*.83)
    glove=mix(glove,sample(750+23*h,583+sin(a*3)*15),ramp(j,15,15.6))
    # stitched patch down the back of each gauntlet
    edge=np.hypot(a/.90,(v-711)/33)
    glove=shade(glove,1-.29*exp(-((edge-1)/.067)**2)+.165*exp(-((edge-.899)/.072)**2))
    glove=mix(glove,[255,184,96],.69*ramp(abs(edge-.79),.055,.014)*ramp(sin(21*np.arctan2(v-711,a*30)),0,.34))
    glove=shade(glove,1.02-.16*exp(-((j-9.29)/.46)**2))
    return shade(mix(sleeve,glove,ramp(j,8.82,9.13)),.95+.14*d-.08*h-.13*ramp(v,409,371))
def boot(u,v,s):
    a=((u-(6 if s<0 else 402))/384*12-2)*pi/6
    j=inv(v,lv)
    h=sin(a);d=cos(a)
    t=interp(j,[742,750,776,790,798,806,829,847,857,882,899,912,935,955,968,978,1000])
    x=interp(j,[55,58,56,57,55,66,68,67,56,55,57,59,62,66,70,76,79])
    xf=interp(j,[190,190,190,190,190,190,190,190,190,190,190,183,176,173,173,173,173])
    front=sample(xf-h*x,t+np.where((j>8)&(j<13),-6*d,0))
    back=sample(1168-h*x,t)
    side=sample(747-d*65-(j>10)*33,t)
    base=mix(front,back,ramp(d,.2,-.3))
    base=mix(base,side,ramp(abs(d),.83,.22))
    base=mix(base,sample(180+37*h,762+v%13),ramp(v,829,818))
    return shade(base,1-.39*ramp(j,2,0)-.22*ramp(j,8.7,8)*ramp(j,7.2,8))
def texture(ob):
    global pic
    pic=loadfile('concept.png')
    attr=bake.surface_bake(ob,ob.data,96)
    msk=attr[:,:,7]>.5
    vv,uu=np.where(msk);u=uu+.5;v=vv+.5
    p=attr[msk]
    x,y,t=(p[:,:3]*[994/1.81,994/1.81,-994/1.81]+[0,760,1004]).T
    n=p[:,3:6];ao=p[:,6]
    f=np.zeros((len(u),3))
    def zone(sel,fun,*args):f[sel]=fun(*(a[sel] for a in args))
    zone((u<918)&(v<367),face,u,v,x,y,t)
    zone((u<626)&(v>367)&(v<800),coat,u,v,x,y,t)
    # The crown and mitten tips occupy the negative space at the sleeve roots.
    z=(abs(u-159.5)<30)&(v>445)&(v<530)
    f[z]=sample(1255-x[z]*.77,18+.1*(y[z]-725))
    z=(abs(u-466.5)<30)&(v>445)&(v<530)
    f[z]=sample(750+(u[z]-466),570+12*sin(.07*v[z]))
    for s in (-1,1):
        ud=u>824 if s>0 else u<824
        z=(u>918)&(v<211)&((v<105)==(s>0))
        f[z]=ear(u[z],v[z],s)
        z=ud&(u>626)&(v>367)&(v<804)
        f[z]=sleeve(u[z],v[z],s)
        z=(v>=804)&(u<793)&((u>396)==(s>0))
        f[z]=boot(u[z],v[z],s)
    z=(u>793)&(v>804)
    f[z]=shade(sample(135+30*cos(u[z]*.04),985+4*sin(u[z]*.05)),.62+.17*sin(v[z]*.24))
    # Use a common patch of full-grain leather in object space across each
    # thumb web. Its shadow crosses the UV cut but follows the actual join.
    for s in [-1,1]:
        mask=(u>918)&(v>=211)&(v<367)&((v<291)==(s>0))
        palm=np.maximum(abs(u-(669.4 if s<0 else 867.4))-18.7,abs(v-701.5)-36.5)
        z=mask|(palm<17)
        a=abs(x[z]);h=t[z];d=y[z]
        grain=sample(751+26*sin((a-330)*.042+(d-708)*.03),554+28*sin((h-617)*.033-(d-711)*.026))
        depth=np.hypot((a-336)/23,(h-612)/29)
        outset=ramp(d,708,676)
        grain=shade(grain,1.05-.4*exp(-((depth-.88)/.46)**2)*(1-outset))
        edge=(a-329)+.62*(h-632)
        grain=shade(grain,1-.23*exp(-((edge-3)/2.1)**2)*outset)
        grain=mix(grain,[252,164,96],ramp(abs(edge),1.7,.28)*ramp(cos(h*.75+d*.35),-.36,.13)*outset*.83)
        f[z]=mix(f[z],grain,np.where(mask[z],1,ramp(palm[z],16,0)))
    assert np.all(f.max(1)>0)
    # Painted warm bounce, directional and occlusion pass. Preserve the source's
    # local highlights. Keep shadow colour rich even at low mip levels.
    light=n@np.array([-.535,-.41,.74])
    strength=.99+.158*light-.72*ao
    strength+=.074*ramp(n[:,1],-.05,.29)
    f=shade(f,strength)+np.maximum(light,0)[:,None]*[4.2,2.8,1.2]
    grain=np.random.default_rng(72).normal(0,1.05,len(f))
    f=(f-f.mean(1,keepdims=True))*1.075+f.mean(1,keepdims=True)+grain[:,None]
    out=np.zeros((1024,1024,3),'f');out[msk]=f
    return bake.expand(out,msk,17)

def write(a,name):
    h,w=a.shape[:2];im=bpy.data.images.new(name,width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    p=np.ones((h,w,4),'f');p[:,:,:3]=np.clip(a[:,:,:3],0,1)
    im.pixels.foreach_set(p.ravel());im.filepath_raw=os.path.abspath(name)
    im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def material(ob):
    arr=texture(ob)
    write(arr[::-1]/255,'tmp/paint.png')
    im=bpy.data.images.load(os.path.abspath('tmp/paint.png'),check_existing=False)
    ma=bpy.data.materials.new('body');ma.use_nodes=True
    bs=ma.node_tree.nodes.get('Principled BSDF')
    tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    ma.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    ma.node_tree.nodes.active=tex
    ob.data.materials.append(ma)
    return ma
