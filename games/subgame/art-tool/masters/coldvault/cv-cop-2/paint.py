import numpy as np, os
try:import bpy
except ImportError:bpy=None
from form import parts
from math import pi
def plate(path):
    if not bpy:
        from PIL import Image
        return np.array(Image.open(path).convert('RGB'),dtype='f')
    im=bpy.data.images.load(os.path.abspath(path))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    data=np.empty(w*h*4,'f');im.pixels.foreach_get(data)
    return data.reshape((h,w,4))[::-1,:,:3]*255
def sample(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.01);y=np.clip(y,0,img.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    a=(x-i)[...,None];b=(y-j)[...,None]
    return (img[j,i]*(1-a)+img[j,i+1]*a)*(1-b)+(img[j+1,i]*(1-a)+img[j+1,i+1]*a)*b
def I(x,*v):return np.interp(x,v[::2],v[1::2])
def L(x,a,b):return np.clip((x-a)/(b-a),0,1)
def mix(a,b,t):
    t=np.asarray(t)[...,None];return a*(1-t)+b*t
def mod(c,t):return c*t[...,None]
def band(x,a,b,f=1):return L(x,a-f,a)*L(x,b+f,b)
def bump(x,c,r):return np.exp(-((x-c)/r)**2)
def layer(c,a,t):return mix(c,a,t)
def art(u,v):
    return sample(A,u,v)
def headart(u,v):
    return sample(H,u,v)
def face(u,v):
    j=abs(u);s=np.sign(u)
    # drop of helmet rim mapped independently to the three drawings
    p=I(j,0,0,1,.01,2,.022,3,.054,4,.102,5,.33,6,.74,7,1,10,1,16,.92)
    z=I(v,0,14,7,18,20,32,42,64,77,113,117,162,144,185,162,194,184,215,198,229,208,237,216,239,253,264,284,292,303,310,322,331,344,352,365,377,386,398,409,420,427,439,442,454,467,478,485,497,501,511,523,534,557,568,600,612,639,654,673,682,716,697,800,713)
    f=I(v,0,49,7,75,20,103,42,158,77,212,117,242,144,251,162,259,184,266,198,261,208,209)
    h=z+I(v,0,0,20,4,42,10,77,24,117,49,144,96,162,150,184,169,198,173,208,176)*p
    xf=370+s*f*np.sin(j*pi/16)
    xb=1814+s*f*np.sin((16-j)*pi/16)
    xs=1113-np.cos(j*pi/16)*(f*1.14)
    # preserve plate, ear fasteners and wrapped rolled edge
    hfr=z+p*I(v,0,0,144,46,162,112,184,123,198,136,208,145)
    top=headart(xf,hfr)
    rear=headart(xb,z+I(v,0,0,20,3,42,15,77,37,117,77,144,111,162,130,184,153,198,151,208,160))
    sd=headart(xs,h+I(v,0,9,42,13,117,7,165,1,198,-12,208,-4))
    dome=mix(mix(top,rear,L(j,7,9)),sd,L(j,2.8,5)*L(j,13.7,11.3))
    dome=mix(dome,headart(410+np.sin(u*3.7)*26,224+np.sin(v*.8)*3),L(v,181,202)*L(j,6.5,4.5))
    dome=mod(dome,I(v,0,.98,185,1,197,.78,204,.57,212,.51))
    # eyes and nose are spread over many rings in the centre
    x=I(j,0,0,1,27,2,51,3,84,4,123,5,159,6,191,7,207,8,218)
    x*=I(v,216,.92,275,1,539,1,601,.91,640,.79,674,.61,716,.49)
    h=z+I(v,216,39,284,18,322,7,386,0,523,0,600,-26,673,-65,716,-46)*L(j,4,6)
    fr=headart(371+s*x,np.minimum(h,693))
    xf=I(j,0,0,1,27,2,51,3,84,4,123,5,159,6,191)*I(v,212,.96,300,1,538,1,627,.91,685,.76)
    yf=I(v,212,67,251,121,282,203,300,246,322,297,347,366,388,489,410,553,426,589,442,623,467,713,485,760,502,802,522,859,557,943,600,1066,639,1189,674,1251)
    new=sample(zoom,633+s*xf*2.68,yf-3.8*s)
    fr=mix(fr,new,L(j,6.08,5.04)*L(v,688,618)*L(v,208,230))
    xs=I(j,0,864,4,926,5,959,6,1002,7,1065,8,1128,9,1189,10,1234,11,1276,12,1305,13,1322)
    xs+=I(v,216,0,380,-17,490,2,600,44,673,75,716,81)*L(j,11,6)
    xs-=I(v,390,0,490,4,557,15,673,112,716,66)*L(j,7,4)
    hs=I(v,216,410,253,421,284,430,303,436,322,443,344,450,365,456,386,461,409,466,427,471,442,476,467,485,485,495,501,506,523,529,557,559,600,591,639,615,673,635,716,665,800,671)
    hs-=I(v,216,75,405,45,485,4,650,-24,716,-4)*L(j,7.8,5)
    sd=headart(xs,hs)
    xb=1814-s*I(j,8,198,10,173,12,139,14,75,16,0)*I(v,216,1,500,.96,650,.83,800,.76)
    rr=headart(xb,I(v,216,399,442,512,560,584,673,625,716,662,800,677))
    face=mix(mix(fr,rr,L(j,8,9)),sd,L(j,5.05,6.49)*L(j,13.1,10.1))
    face=mod(face,1-.52*L(j,4,6)*L(j,8,7)*L(v,378,245))
    face=mix(face,headart(1217+28*np.sin(u),646+18*np.cos(v*.15)),L(v,680,735))
    face=mod(face,I(v,208,.35,216,.63,270,1.01,390,1.03,640,1,673,.82,716,.60,764,.52,800,.36))
    return mix(dome,face,L(v,205,213))
def coat(u,v):
    a=np.where(u>12,u-24,u);j=abs(a);s=np.sign(a);m=np.minimum(j,12-j)
    x=I(m,0,0,1,.285,2,.565,3,.763,4,.886,5,.95,6,.982)
    width=I(v,117,46,143,55,150,56,181,57,188,72,201,101,230,125,300,127,341,124,359,114,424,115,435,110,437,131,472,138,490,139,493,124,540,129,580,132,608,137)
    xt=259+s*x*width
    xb=1063-s*x*width
    vt=v-(L(m,1.8,3.4)*I(v,437,0,448,2,479,-10,489,-18,493,0))
    above=I(m,0,180,2,174,4,154,6,149)
    front=art(xt,np.where(v<188,above+(v-188)*.66,vt))
    rr=art(xb,np.maximum(224,vt))
    sd=art(I(j,0,548,3,561,4,577,5,601,6,645,7,711,8,753,9,763,12,769),np.maximum(239,vt))
    # clear the arms and pack from the underarm cloth
    side=art(574+9*np.cos(a*3.8),np.clip(vt,335,422))
    side=mix(side,art(581+22*np.cos(a*3),np.clip(vt,446,497)),L(v,427,441))
    side=mix(side,art(587+13*np.cos(a*4.),np.maximum(489,vt)),L(v,489,496))
    side=mix(side,art(310+22*np.sin(u),vt),L(v,356,320))
    body=mix(mix(front,rr,L(j,5.5,6.5)),side,L(m,4.14,5.34))
    # work around the panel shadow under the roll
    backshadow=L(j,6,8)*L(v,255,216)
    body=mix(body,art(1064+np.sin(a)*80,224+(v-180)*.43),backshadow)
    body=mod(body,1-.46*backshadow)
    # collar top and lining
    collar=art(259+52*np.sin(a*pi/12),I(v,117,184,132,172,143,153,150,160,169,185,181,211,188,221)+6*np.cos(a*pi/6))
    collar=mix(collar,art(647+48*np.sin(a),I(v,117,161,142,144,155,155,188,173)),L(j,3,6))
    # sample only cloth under beard, add piping
    collar=mix(collar,art(259+40*np.sin(a*pi/12),190+6*np.sin(v*.32)+np.cos(a)*3),L(v,171,155)*L(j,4,2))
    collar=mod(collar,I(v,117,.45,132,.51,139,.75,142,1.68,146,1.23,153,1,177,.91,185,.64,191,.62))
    body=mix(body,art(329+25*np.cos(a*3.5),vt),L(v,487,512)*L(m,3.1,4.5))
    body=mix(body,collar,L(v,191,185))
    # webbing hardware across the actual top of the shoulder
    top=L(v,205,194)*L(v,183,190)
    body=mix(body,art(334+11*np.sin(u*4),239+v-190),top*.82)
    # Straps pass over the yoke. The left strap carries a ribbed field mic.
    sec=(j-I(v,185,3.05,227,2.60,263,2.79,323,3.24,373,3.78))*32
    t=band(v,190,354,6)*L(j,4.15,3.90)
    r=abs(sec)
    base=art(276+np.cos(u*5)*36,np.maximum(v,230))
    body=mix(body,mod(base,.61+.27*L(j,2.9,2.35)),L(j,2.24,2.53)*t)
    leather=art(I(v,190,180,242,164,320,144,355,141)-sec*.62,np.clip(v,190,326))
    body=mod(body,1-t*.46*L(r,23,12))
    body=mix(body,mod(leather,.93+.21*bump(sec,-11,1.9)-.36*bump(sec,12,2.)),L(r,14.5,12)*t)
    # coil
    csec=sec+9-(v-268)*.08
    ct=band(v,236,343,5)*L(a,1.3,1.8)
    body=mod(body,1-.66*bump(csec,1,6)*ct)
    g=(.45+.55*np.cos(v*1.62+csec*.26))*bump(csec,-1.,2.7)
    body=mix(body,(np.array([22,20,21])+np.array([83,78,72])*g[...,None]),ct*L(abs(csec),4.6,3.2))
    # speaker inset on the curved carrier
    px=(a-2.54)*37-(v-220)*.10;py=v-223+px*.15
    def sdrect(x,y,w,h,r):return np.hypot(np.maximum(abs(x)-w+r,0),np.maximum(abs(y)-h+r,0))-r
    edge=sdrect(px,py,19,25,7)
    body=mod(body,1-.68*L(edge,12,1))
    housing=(.52+.32*L(px,16,-16)+.4*bump(edge,-2,1.45)+.33*bump(py,-24,3))
    shell=mod(np.array([61,59,63]),housing)
    body=mix(body,shell,L(edge,1,-.6))
    grill=sdrect(px,py+4,15,17,4)
    metal=1.1+.41*L(py,12,-20)-.46*bump(grill,-2.,1.3)
    metal-=.95*(np.maximum(np.cos((py+4)*1.20),0)**.7)*band(py,-17,8,1.6)*L(abs(px),13,11)
    body=mix(body,mod(np.array([90,86,82]),metal),L(grill,.1,-.9))
    # dark side seams, rim across hem
    return mod(body,1-.19*L(m,4,5.9)-.31*bump(v,435,3)-.27*bump(v,491,5)+.08*bump(v,425,3))
def leg(u,v):
    j=np.where(u>8,u-16,u);m=abs(j);s=np.sign(j)
    y=v
    fore=I(v,579,592,612,614,638,649,674,680,709,708,737,733,749,745,758,759,782,783,814,815,844,847,869,871,881,884,993,992,1002,1000,1068,1067,1096,1093,1120,1118,1145,1143,1163,1156,1172,1161)
    fx=I(v,579,331,720,341,785,348,867,353,925,358,993,362,1068,365,1120,379,1172,389)
    fw=I(v,579,63,646,68,690,69,720,55,751,49,782,51,843,44,870,40,886,49,926,59,949,49,979,50,994,42,1002,29,1048,25,1081,27,1120,33,1145,36,1172,37)
    wr=I(v,579,64,674,65,719,54,747,59,772,47,809,43,845,51,911,56,953,51,966,48,983,53,997,39,1002,29,1068,23,1138,29,1172,30)
    # knee cap spans five facets
    cx=I(m,0,0,1,.353,2,.666,3,.88,4,.96)
    front=art(fx+cx*s*fw,fore)
    rear=art(I(v,579,996,710,980,849,970,941,965,1001,962,1172,955)-s*I(m,4,.98,5,.875,6,.67,7,.355,8,0)*wr,
        I(v,579,598,674,683,720,732,749,755,782,779,844,851,943,950,998,997,1002,1004,1138,1137,1172,1161))
    sx=I(v,579,648,700,655,753,655,808,648,878,669,941,657,996,670,1038,672,1081,670,1096,646,1110,633,1120,627,1172,627)
    sw=I(v,579,89,695,81,724,65,750,65,799,60,835,54,873,49,897,54,937,50,981,48,996,42,1006,32,1060,33,1084,38,1098,59,1111,83,1120,92,1172,94)
    side=art(sx+sw*I(m,0,-1,1,-.93,2,-.73,3,-.407,4,0,5,.385,6,.706,7,.925,8,1),
        I(v,579,589,638,644,696,698,720,720,750,741,782,773,814,812,844,847,869,878,942,943,979,976,998,999,1002,1005,1096,1096,1110,1114,1120,1121,1145,1144,1163,1156,1172,1161))
    inner=art(274+11*np.cos(m*3),np.minimum(v,644))
    inner=mix(inner,art(316+10*np.sin(m*2),np.clip(v,665,711)),L(v,629,683))
    inner=mix(inner,side,L(v,736,763))
    side=mix(inner,side,L(j,-.2,.2))
    pad=art(I(m,0,587,1,616,2,642,3,654,4,675,5,692,6,702,8,709),
        I(v,739,741,782,777,814,812,844,849,869,874))
    side=mix(side,pad,band(v,754,866,12))
    side=mix(side,art(645+50*np.sin(j),615+v-579),L(v,652,617)*L(j,1,3)*L(j,7,5))
    k=L(v,1095,1114)
    edge=I(v,579,2.2,650,1.6,738,2,751,2.04,874,2.03,884,1.5,993,1.95,1070,1.32,1095,1.32,1118,.91)
    tr=L(m,edge-.45,edge+.77)
    c=mix(mix(front,rear,L(m,3,4)),side,tr*L(m,6.8+.65*k,5.18+.65*k))
    c=mix(c,art(332+23*np.sin(j*1.6),630+(v-600)*.67),L(v,660,623)*L(m,1.5,3)*L(m,6,5))
    t=1-.28*L(j,-1.8,-3.5)*L(v,734,587)-.21*bump(v,999,5)-.16*bump(v,749,5)-.2*bump(v,1173,6)
    return mod(c,t)
def arm(u,v):
    j=np.where(u>6,u-12,u);m=abs(j)
    x=I(v,188,378,226,391,248,402,272,404,297,410,337,421,351,423,366,425,383,426,397,436,429,448,449,454,468,468,480,475,498,477,524,483,534,485)
    w=I(v,188,26,226,30,248,34,272,33,297,36,337,36,366,34,383,41,397,34,429,39,449,37,468,33,493,24,507,20,530,20)
    z=v-9*np.sin(j*pi/6)*L(v,410,260)+4*np.sin(j*pi/6)*L(v,406,468)
    front=art(x+w*I(j,-3,-.88,-2,-.746,-1,-.38,0,0,1,.435,2,.73,3,.83),np.maximum(z,226))
    rr=art(I(v,188,962,263,921,360,891,427,872,482,853,534,846)-w*I(m,3,.78,4,.66,5,.42,6,0)*np.sign(j),np.clip(z+5,240,532))
    side=art(I(v,188,685,226,684,266,677,310,674,350,668,375,662,405,652,439,641,481,639,520,632)+
            I(v,188,28,226,54,274,58,334,46,371,39,399,46,431,42,479,38,521,27)*I(m,0,-.98,1,-.84,2,-.55,3,0,4,.52,5,.86,6,.97),np.clip(v,209,531))
    c=mix(mix(front,rr,L(m,2.4,3.6)),side,L(m,1.05,2.26)*L(m,5.24,4.05)*L(j,0,1))
    cap=art(677+np.sin((j-3)*.7)*37,221+L(v,188,242)*26+3*np.cos(j*.92))
    c=mix(c,cap,L(v,260,216))
    c=mod(c,1-.3*bump(v,196,9)+.12*bump(v,211,5))
    return mod(c,1-.33*L(j,-1,-3)*L(v,429,244)-.31*bump(v,496,4)-.28*bump(v,530,4))
def roll(u,v):
    j=abs(u)
    x=1066+137*v
    c=art(x,171-37*np.sin(u*pi/8))
    pole=art(1064+137*v,170+29*np.sin(u*pi/8+pi/3))
    c=mix(c,pole,L(j,4,5.3))
    c=mod(c,I(u,-8,.48,-5,.51,-3,.7,-2,.88,0,1,3,1.1,4,1.15,6,.83,8,.48))
    # leather straps
    f=abs(v)
    k=band(f,.483,.609,.01)
    belt=art(1143+120*(f-.54),171-36*np.sin(u*pi/8))
    c=mix(c,mod(belt,1-.43*L(j,3,7)),k)
    return mod(c,1-.30*bump(f,.465,.018)-.31*bump(f,.626,.022)-.32*L(f,.92,1))
def hand(u,v):
    j=np.where(u>8,u-16,u)
    c=art(I(v,508,626,553,619,618,610)+33*np.sin((j-4)*pi/8),I(v,508,534,535,542,555,561,596,597,618,609))
    t=I(j,-4,.64,-1,.73,1,.88,3,1,5,1,8,.75)
    return mod(c,t)
def fing(u,v):
    k=np.floor(u/6);a=(u%6)/6
    c=art(585+k*12+a*9,602+36*v-k*1.2)
    c=mix(c,art(611+15*np.sin(u),593+v*37),L(c.max(-1),85,167))
    return mod(c,(.73+.29*np.sin(pi*a))*(.76+.42*bump(a,.45,.26))*(1-.3*bump(v,.24,.032)-.29*bump(v,.49,.032)))
def thumb(u,v):return mod(art(601+10*np.sin((u-3)*pi/6),563+62*v),(.59+.38*np.sin(u*pi/6))*(1-.30*bump(v,.42,.026)))
def disk(u,v):
    return mod(art(765+29*u,184-34*v),1-.32*L(u*u+v*v,.83,1.02))
def sole(u,v):
    tread=(np.sin((u+.14*abs(v))*30)>-.45)&(abs(v)>.1)
    return mod(art(686+24*u,1115+30*v),.36+.41*tread)
def crown(u,v):return headart(1113+51*u,32+12*v)
def crotch(u,v):return art(304+32*u,577+10*v)
def write(path,tex,jpg=False):
    if not bpy:
        from PIL import Image
        Image.fromarray(np.clip(tex,0,255).astype('uint8')).save(path,quality=95,subsampling=0)
        return
    h,w=tex.shape[:2];im=bpy.data.images.new('develop',w,h,alpha=False)
    im.colorspace_settings.name='Non-Color'
    a=np.ones((h,w,4),'f');a[:,:,:3]=np.clip(tex[::-1]/255,0,1)
    im.pixels.foreach_set(a.ravel());im.update()
    im.filepath_raw=os.path.abspath(path)
    im.file_format='JPEG' if jpg else 'PNG'
    im.save(quality=95)
    bpy.data.images.remove(im)
