"""UV-space painting. Transfer the drawing via individually registered projections.
Baked incident light, ambient shadows and ink work are evaluated in rest space."""
import numpy as np,os,bpy
from bake import surface_bake,expand
from sculpt import boxes,K
from numpy import sin,cos,pi,exp,sqrt,abs
def sat(x):return np.clip(x,0,1)
def fade(x,a,b):
    f=sat((x-a)/(b-a));return f*f*(3-2*f)
def mix(a,b,t):
    t=np.asarray(t)[...,None];return a*(1-t)+b*t
def readpic(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    a=np.empty((h,w,4),'f');im.pixels.foreach_get(a.ravel());bpy.data.images.remove(im)
    return a[::-1,:,:3]*255
def source():
    global src,ref
    ref=readpic('head-study.png')
    src=readpic('concept.png')
    # Carry colour into the paper margin, so tangent projection stays clean.
    r,g,b=src.transpose(2,0,1)
    mask=(g<221)|(b<197)|(r<225)
    for i in range(44):
        for a,d in [(0,1),(1,1),(0,-1),(1,-1)]:
            hit=np.roll(mask,d,a)&~mask
            j,k=np.where(hit)
            if a==0:src[j,k]=src[(j-d)%1024,k]
            else:src[j,k]=src[j,(k-d)%1536]
            mask|=hit
def paint(x,y):
    x=np.clip(np.asarray(x)-.5,0,1534.99);y=np.clip(np.asarray(y)-.5,0,1022.99)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(src[j,i],src[j,i+1],x-i),mix(src[j+1,i],src[j+1,i+1],x-i),y-j)
def setup(data,name):
    global u,v,x,y,t,nx,ny,nz,ao,light,noise,theta
    i,j,w,h=boxes[name]
    ii,jj=np.nonzero(data[j:j+h,i:i+w,7])
    u=(jj+.5)/w;v=(ii+.5)/h
    if name in ('knot','pen','bridge','arm1','arm-1'):u,v=v,u
    theta=2*pi*(u-.5)
    x,y,t,nx,ny,nz,ao=data[ii+j,jj+i,:7].T.astype(float)
    x=x/K;y=y/K;t=1020-t/K
    light=-.48*nx-.46*ny+.738*nz
    noise=rng.normal(0,1,len(x))
    return ii+j,jj+i
def hair(c):
    r,g,b=c.T
    silver=fade(g,99,170)*fade(r-g,62,33)
    return mix(c,c*[.955,1.045,1.14]+[2,2,7],silver*.91)
def study(a,b):
    # Pixel centres in the paired front and profile studies.
    a=np.clip(a-.5,0,1918.99);b=np.clip(b-.5,0,817.99)
    i=a.astype(int);j=b.astype(int)
    return mix(mix(ref[j,i],ref[j,i+1],a-i),mix(ref[j+1,i],ref[j+1,i+1],a-i),b-j)
def skin_portrait(q):
    # Map level eye sockets from the same local coordinates on both sides.
    X=abs(x);side=np.sign(x)
    fy=np.interp(t,[90,117,139,153,169,183,198,219,233,252,277,298],
                    [227,306,352,380,419,458,493,537,570,604,659,703])
    fx=343.5+x*2.075
    fx+=1.8*fade(t,155,212)
    # Keep the irises centred in their respective lid openings with equal
    # heights, even though the brow and smile are intentionally asymmetric.
    eye=fade(t,157,171)*fade(t,202,191)
    cx=np.where(x<0,261.4,422.4)
    shift=fade(abs(X-42),23,12)*eye
    fx=mix1(fx,cx+(X-42.3)*side*2.06,shift)
    fy+=eye*(np.where(x<0,.8,-.7)-7.3*stroke(t-172,7.4))*fade(X,16,28)
    fy+=2.6*fade(x,14,48)*stroke(t-249,13)
    front=study(fx,fy)
    # Lift the black lash line into soft umber, clear the last long tips.
    tips=fade(X,64.6,69)*fade(t,164,177)*fade(t,190,182)
    front=mix(front,study(344+side*(161+.27*(X-70)),424+(t-178)*1.12),tips)
    lids=fade(abs(X-41),29,18)*fade(t,161,170)*fade(t,183,176)
    front=mix(front,np.array([135,66,39]),.38*lids*fade(front[:,0],95,25))
    pupil=stroke((abs(x)-42.3),10.5)*stroke(t-184,8)
    front=mix(front,np.array([29,98,103]),.28*pupil*fade(t,185,191))
    # Tiny warm reflection beneath a crisp window highlight.
    glint=stroke(abs(x-3.35)-42.3,2.02)*stroke(t-179.2,1.98)
    glint+=.6*stroke(abs(x+5.1)-42.3,1.06)*stroke(t-188,1.08)
    front=mix(front,np.array([255,253,242]),sat(glint*1.15))
    # Use the second registration for the curved, receding side of the nose.
    nose=fade(t,197,207)*fade(t,239,228)*fade(X,10,21)*fade(X,38,28)
    sn=650+1.93*(y+155)+.55*(X-10)
    tn=533+(t-218)*2.36
    profile=study(np.maximum(660,sn),tn)
    front=mix(front,profile,.52*nose)
    # Roll the cheek onto its own projection before it turns away. Anchor
    # the ear and side curl on meridians as the jaw narrows toward the neck.
    xp=np.interp(y,[-126,-109,-92,-69,-49,-29,-5,18,62,99,139],
                   [808,828,847,896,963,1015,1068,1111,1190,1230,1255])
    xp=mix1(xp,np.interp(q,[5,6,7,8,9,10,11,12,13],[834,875,916,963,1010,1072,1120,1182,1220]),fade(q,5.3,7.6)*.76)
    yp=np.interp(t,[120,156,181,194,216,240,251,270,298],[299,383,443,472,525,584,607,651,702])
    # Register the hairline separately from the cheek below it.
    xp+=fade(t,184,148)*fade(q,8,6)*53
    # The rear lip of the helix turns away at a three-quarter view.
    # Register that contour before the turn and give the stud a local
    # projection on the forward slope of the lobe.
    ear=fade(q,7.1,8.65)*fade(q,11.4,10.3)*fade(t,159,181)*fade(t,252,228)
    xp=mix1(xp,1039+(y+23)*2.13,ear)
    # The round upper helix rolls under the waved hair behind the frame.
    xp+=12*stroke(q-9.18,.72)*stroke(t-191,14)
    yp-=3.5*stroke(q-9.18,.82)*stroke(t-186,10)
    lobe=fade(q,7.0,7.72)*fade(q,9.6,8.73)*fade(t,216,231)*fade(t,254,246)
    xp=mix1(xp,982.2+(X+y-76)*1.85,lobe)
    yp=mix1(yp,586.3+(t-238)*2.58,lobe)
    flank=study(xp,yp)
    # Separate the plane under the jaw, following the rounded underside
    # in depth. Stop the face projection before it reaches the front curl.
    jaw=study(756+(y+125)*.96,630+(t-257)*1.45)
    flank=mix(flank,jaw,fade(t,254,272)*fade(q,7,5))
    a=fade(q,4.48,5.91)
    a=mix1(a,fade(X,64,80),fade(t,169,153)*fade(q,8,6))
    a=mix1(a,fade(X,53,73),fade(t,192,218)*fade(q,7,6))
    a=np.maximum(a,fade(X,46,68)*fade(t,252,269))
    a=np.maximum(a,fade(X,24,40)*fade(t,272,287))
    col=mix(front,flank,a)
    under=study(340+x*.85,661+np.clip((t-279)*.78,-12,26))
    col=mix(col,under,fade(t,277,296)*fade(q,1.5,4.5)*fade(q,9,6))
    neck=paint(296+x*.42,np.clip(t+9,303,314))
    col=mix(col,neck,np.maximum(fade(t,259,283)*fade(y,-86,-16),fade(v,.924,.983)))
    col*= (1-.12*fade(t,260,289)*fade(y,0,-74)*fade(q,2,5))[:,None]
    # Soft displaced contact shadows, without painting a frame on the skin.
    penumbra=stroke(t-242+((abs(x-3)-46)/6.5)**2,4.6)*fade(abs(abs(x-3)-46),24,12)*fade(y,-74,-103)
    col*= (1-.135*penumbra)[:,None]
    armShadow=stroke(t-204+.42*(y+91),4.1)*fade(q,4.7,6.25)*fade(q,9,8)
    col*=(1-.13*armShadow-.28*stroke(t-183,6)*stroke(y+43,9)*fade(q,6,7))[:,None]
    # Warm reflection and a dusting of small freckles on the cheek.
    cheek=stroke(t-219,22)*stroke(X-70,25)*fade(q,7,5)
    col=mix(col,np.array([247,90,66]),.26*cheek)
    for sx,sy,r in [(-71,219,1.45),(-65,224,1.2),(-73,228,1.08),(71,223,1.65),(66,220,1.12),(75,217,1.22)]:
        col=mix(col,np.array([149,58,34]),.42*stroke((x-sx),r)*stroke(t-sy,r)*fade(q,6.7,5))
    return col

def portrait():
    q=abs(u-.5)*30
    xf=x+300-4*fade(t,170,91)
    front=paint(xf,np.minimum(t,180))
    xp=np.interp(q,[0,5,6,7,8,9,10,11,12,13,15],[652,690,703,720,741,759,777,801,836,868,896])
    xp+=fade(t,185,155)*fade(q,9,6)*27+fade(t,210,180)*fade(q,8,6)*11
    side=paint(xp,np.minimum(t,181))
    back=paint(1261-x*.90,np.maximum(t,142+26*fade(abs(x),87,0)))
    col=mix(front,side,fade(q,6,8.8))
    col=mix(col,back,fade(q,11.46,13.8))
    # Pin the entire crown as a fan of locks instead of duplicating
    # the outer contours of the front and side views.
    X=788+y*.635+fade(t,104,139)*9
    Y=77+(t-68)*.88+fade(X,762,844)*42*fade(t,171,69)
    X=np.maximum(X,710+fade(Y,99,151)*25)
    sweep=paint(X,Y)
    sweep=mix(sweep,paint(1171+(X-812)*.71,177+(t-110)*.68),fade(X,803,844))
    crown=paint(271+x*.56,79+(t-76)*.68+6*cos(q*.76)+fade(x,45,82)*12)
    crown=mix(crown,paint(290+x*.56,78+(t-76)*.4),fade(t,82,57))
    top=mix(crown,sweep,fade(q,5.1,7.55))

    col=mix(col,top,fade(t,109+fade(q,5,8)*60,81+fade(q,5,8)*55))
    col=mix(col,sweep,fade(q,7,9)*fade(q,13.5,11.4)*fade(t,178,149))
    # Keep warm skin reflection out of the pale silver locks
    r,g,b=col.T
    warm=fade(r-b,55,85)*fade(q,5,7)*fade(t,162,147)
    col=mix(col,paint(764+y*.19,98+(.65*(t-98))),warm)
    # Move the outer hairline onto the front of the temple, where the
    # curving brow joins it. Use the continuing sweep across the hair.
    curl=paint(296+x*1.105,t-.3)
    col=mix(col,curl,fade(q,4.1,5.45)*fade(q,7.1,5.9)*fade(t,117,135)*fade(t,176,164))
    fresh=skin_portrait(q)
    transition=fade(q,4.55,5.9)*45+fade(q,6.6,8)*5
    mask=fade(t,113+transition,130+transition)*fade(q,12.63,10.73)
    col=mix(col,fresh,mask)
    # Continuous strokes over the temple: in this narrow sector the front
    # study has an unbroken sweep from skin through to silver at the roots.
    X=abs(x)
    xh=343.5+np.sign(x)*(2.075*X+.71*(y+99)*fade(X,68,91)+fade(X,66,87)*8)
    yh=306+2.12*(t-117)
    locks=study(xh,yh)
    band=fade(q,3.5,4.8)*fade(q,7.35,6.14)*fade(t,107,130)*fade(t,179,164)
    col=mix(col,locks,band)
    # Recessed nape of the hair below the coiled locks.
    nape=paint(1261+x*.65,220+(t-255)*.49)
    col=mix(col,nape,fade(q,9.6,11)*fade(t,226,263)*fade(v,.956,.898))
    neck=paint(296+x*.42,np.clip(t+9,303,314))
    col=mix(col,neck,fade(v,.843,.934)*fade(q,8,11))
    # contrast for unlit display
    col=hair(col)
    col=col*[1.04,1.02,1.0]+[0,-1,-1]
    return col*(1+.085*light-.49*ao)[:,None]
def knotpaint(v):
    a=paint(1268-x*.80,np.maximum(73+(t-70)*.88,53*fade(x,29,64)))
    b=paint(845+(y-100)*.67,72+(t-71)*.74)
    c=paint(291+x*.57,np.clip(t*.44+6,10,48))
    col=mix(c,b,fade(v,.13,.32)*fade(t,45,67))
    col*= (1-.17*stroke(v-.04,.095))[:,None]
    col=mix(col,a,fade(v,.28,.59))
    return hair(col)*(1.04+light*.13-.43*ao)[:,None]
def knot():return knotpaint(v)
def mix1(a,b,t):return a+(b-a)*t
def pen():
    # Lacquered walnut, gold collar, then a blue-steel split point.
    a=2*pi*(u-.5)
    f=cos(a);spec=stroke(f+.52,.19)
    grain=sin(a*17+1.12*sin(v*13))*.046+.03*cos(a*11+v)
    c=np.array([151,61,30])*(.82-.36*f+grain)[:,None]+spec[:,None]*[72,52,43]
    c*= (1-.53*stroke(v-.406,.019)-.37*stroke(v-.538,.024))[:,None]
    ferrule=np.array([241,153,53])*(.84-.32*f)[:,None]+(spec+stroke(v-.464,.025))[:,None]*[70,75,69]
    c=mix(c,ferrule,fade(v,.416,.44)*fade(v,.527,.506))
    blue=np.array([157,181,192])*(.77-.37*f)[:,None]
    blue+=(stroke(f-.42,.21)+.6*stroke(f+.8,.11))[:,None]*[100,95,84]
    blue+=stroke(f+.37,.22)[:,None]*[57,47,32]
    blue*= (1-.37*stroke(abs(f)-.9,.17)-.46*stroke(v-.556,.026))[:,None]
    blue+=stroke(v-.58,.022)[:,None]*45
    vent=fade(((f/.315)**2+((v-.732)/.05)**2),1.5,.55)
    slit=fade(abs(f),.18,.044)*fade(v,.72,.76)
    blue=mix(blue,np.array([18,24,37]),np.maximum(slit,vent))
    c=mix(c,blue,fade(v,.549,.568))
    base=knotpaint(np.interp(u,[0,.25,.50,.75,1],[.375,.375,.5,.5,.375]))
    return mix(c,base,fade(v,.156,.105))

def metal(name):
    if name.startswith('rim'):
        s=1 if name=='rim1' else -1
        # Gloss bands around and across a rolled rim, plus a few pin lights.
        a=2*pi*u
        l=.56*sin(a)-.44*cos(a)*s
        cross=v
        edge=np.interp(cross,[0,.065,.145,.198,.29,.36,.46,.58,.71,.87,.98,1],
                             [.01,.25,1.07,1.31,.49,.09,.71,.54,.16,.59,.14,.01])
        glint=stroke(l-.58,.073)+.9*stroke(l+.52,.082)
        energy=edge*(.90+.29*l)+.49*glint
        c=mix(np.array([62,20,7]),np.array([255,174,40]),sat(energy))
        return mix(c,np.array([255,251,200]),fade(energy,.88,1.44))
    edge=np.interp(u,[0,.046,.13,.18,.252,.34,.47,.56,.72,.79,.94,1],
                     [.05,.19,.99,1.26,.47,1.20,.29,.11,.21,.09,.26,.05])
    if name=='bridge':
        edge+=.31*stroke(v-.40,.095)
    else:
        edge*=1-.38*fade(v,.59,.87)-.53*fade(v,.835,.99)
        edge+=.39*stroke(v-.21,.034)-.36*stroke(v-.146,.025)-.39*stroke(v-.267,.021)
    c=mix(np.array([70,24,9]),np.array([255,172,44]),sat(edge))
    return mix(c,np.array([255,252,205]),fade(edge,.82,1.32))

def savepic(a,path):
    h,w=a.shape[:2]
    im=bpy.data.images.new('print',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(a,dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def material(o):
    global rng
    rng=np.random.default_rng(144)
    source()
    data=surface_bake(o,o.data,80)
    art=np.zeros((1024,1024,3),'f')+[60,44,50]
    for name in boxes:
        j,i=setup(data,name)
        if len(i)==0:continue
        if name=='portrait':c=portrait()
        elif name=='knot':c=knot()
        elif name=='pen':c=pen()
        elif name.startswith(('rim','arm','bridge')):c=metal(name)
        else:c=lower(name)
        art[j,i]=c
    art=expand(art,data[:,:,7].astype(bool),9)
    arr=np.ones((1024,1024,4),'f');arr[:,:,:3]=sat(art[::-1]/255)
    im=bpy.data.images.new('Pigment',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(arr.ravel())
    sc=bpy.context.scene;sc.view_settings.view_transform='Standard'
    fmt=sc.render.image_settings;fmt.file_format='JPEG';fmt.color_mode='RGB'
    path=os.path.abspath('tmp/colour.jpg')
    # use display encoded values as source pixels
    im.file_format='JPEG';im.filepath_raw=path
    for quality in [90,89,88,87,86,84]:
        fmt.quality=quality;im.save(quality=quality)
        if os.path.getsize(path)<259000:break
    print('jpg',os.path.getsize(path),quality)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(path,check_existing=False)
    mat=bpy.data.materials.new('body');mat.use_nodes=True
    tree=mat.node_tree;tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
    tree.links.new(tex.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    tree.nodes.active=tex;o.data.materials.append(mat)

def stroke(x,d):
    return exp(-(x/d)**2)
def seam(col,dist,run,thread=(232,172,95),a=1):
    # bevel and intermittent lockstitch
    c=col*(1+(-.35*stroke(dist,1.15)+.18*stroke(dist+1.4,.9))*a)[:,None]
    return mix(c,np.array(thread),a*.77*stroke(dist-2,.58)*fade(cos(run*1.08),-.78,-.14))
def wool(c):
    k=fade(c[:,2]-c[:,0],-9,24)
    c=mix(c,c*[1.19,1.26,1.41]+[0,3,5],k)
    return c*(1+.22*light-.67*ao)[:,None]+noise[:,None]*1.4
def tunic():
    d=abs(theta)
    z=v*392
    xp=[0,20,35,59,93,133,162,175,205,245,303,358,379,392]
    # Painting coordinates follow the shape of each tailored panel
    yf=np.interp(z,xp,[302,321,335,356,386,434,465,480,521,585,686,775,810,825])
    yb=np.interp(z,xp,[270,285,301,322,368,433,463,480,521,585,686,775,810,825])
    radius=np.interp(z,xp,[38,54,87,119,123,110,96,92,115,145,174,194,197,186])
    xf=sin(theta)*radius
    yf-=sin(theta)**2*(14*fade(z,93,43)+10*fade(z,275,375))
    yb-=sin(theta)**2*(6*fade(z,75,25)+10*fade(z,275,375))
    x1=np.clip(xf,-1,1)*np.minimum(abs(xf),np.interp(z,xp,[38,46,73,101,102,97,89,82,97,138,164,184,187,178]))
    x2=np.clip(xf,-1,1)*np.minimum(abs(xf),np.interp(z,xp,[41,50,78,99,97,94,80,82,100,136,164,184,187,178]))
    # avoid contamination from paper in the gap between arm and skirt
    x1*=1-.125*stroke(z-153,28)*fade(d,.76,1.06)
    x2*=1-.125*stroke(z-153,28)*fade(d,2.52,2.16)
    x1*=1-.10*fade(z,84,62)-.19*stroke(z-52,21)*fade(abs(xf),46,17)
    front=paint(298+x1,yf)
    back=paint(1261-x2,yb)
    # navy inserts between front and back, under arms
    panel=paint(1225+24*sin(theta*6),np.clip(482+(yb-480)*.86,367,753))
    front=mix(front,panel,fade(d,.90,1.33)*fade(z,49,78)*fade(z,373,351))
    back=mix(back,panel,fade(d,2.13,1.82)*fade(z,43,86)*fade(z,373,351))
    c=mix(front,back,fade(d,1.26,1.83))
    # scalloped continuation of the lace over the shoulder seam
    edge=sin(theta*22)*2.4+43
    lace=paint(1265+38*sin(theta*3),314+(z-edge)*.97)
    c=mix(c,lace,fade(d,.85,1.31)*fade(d,2.35,1.78)*fade(z-edge,10,3)*fade(z,15,26))
    # press the coat fronts just inside the armhole seam
    c*= (1-.24*stroke(d-1.02,.051)*fade(z,42,63)*fade(z,155,133))[:,None]
    c=mix(c,np.array([22,15,30]),fade(z,377,382))
    # golden braid at hem, stitched with a darker welt on top
    h=z-375
    c=mix(c,np.array([244,154,36])+(31*stroke(h+2,1.4)-58*stroke(h-1.6,1.7))[:,None],fade(abs(h+2),5.8,4.2))
    c=seam(c,z-365,theta*104,a=fade(z,301,355))
    # follow double-breasted braid
    piping=np.interp(yf,[352,365,386,417,457,480,530,620,750,810],[46,59,71,65,54,53,59,73,93,100])
    c=seam(c,abs(xf)-piping-7,z*.94,a=fade(d,1.23,.94)*fade(z,64,97)*fade(z,369,356)*.68)
    c=seam(c,z-175,theta*85,a=fade(d,.78,1.05)*.52)
    c=seam(c,(d-1.57)*115,z,a=fade(z,148,190)*fade(z,360,336)*.52)
    c=seam(c,(pi-d)*90,z,(202,151,89),fade(z,62,92)*fade(z,351,324)*.55)
    # accent gathered hollows
    c*= (1+.143*cos(theta*8+.3*sin(theta*3))*fade(z,180,331))[:,None]
    return wool(c)
def sleeve():
    z=v*280
    d=abs(theta-pi/2);d=np.minimum(d,2*pi-d)
    y0=np.interp(z,[0,41,74,96,113,153,169,181,221,232,267,280],[327,352,374,391,412,448,464,482,510,521,565,583])
    # Sample from rolled sleeve in profile. Paint into creases with a pleat pattern.
    xx=782-39*cos(theta)*np.interp(z,[0,55,114,219],[.54,1,.74,.67])
    c=paint(xx,y0)
    c=mix(c,paint(1224+24*sin(2*theta),438+(z-136)*.76),fade(z,110,130))

    c=mix(c,paint(1203+27*sin(theta*2),430+z*.42),fade(z,95,115)*fade(z,133,115))
    c=mix(c,paint(1196+22*cos(theta*2),421+z*.46),fade(z,195,215))
    pleat=(cos(theta*5+.4*sin(z*.06))+.46*cos(8*theta+.4))*fade(z,103,68)*fade(z,-10,24)
    c*= (1+.20*pleat-.32*stroke(z-107,6)+.16*stroke(z-89,8)-.15*stroke(z-176-5*sin(theta),4))[:,None]
    c*= (1-.44*stroke(z,9)+.14*stroke(z-42,18)+.135*cos(5*theta+.33)*stroke(z-23,24))[:,None]
    c=seam(c,z-4,theta*50,(218,177,95),.53)
    c=seam(c,z-104,theta*39,a=.69)
    c=seam(c,z-207,theta*31,a=.58)
    c=seam(c,(d-2.41)*34,z,a=fade(z,104,132)*.62)
    cuff=paint(781-32*cos(theta),525+(z-226)*.82)
    cuff=seam(cuff,z-258,theta*34,(255,239,171),.75)
    cuff*= (1+.13*stroke(z-237,3)-.15*stroke(z-226,3)-.35*stroke(z-278,8))[:,None]
    c=mix(c,cuff,fade(z,222,226))
    return wool(c)
def boot(s):
    z=v*257
    d=abs(theta)
    a=sin(theta)
    fy=np.interp(z,[0,26,48,65,75,91,118,143,169,191,209,223,230,248],[815,830,853,864,867,882,906,923,936,953,977,992,997,1014])
    fx=202+a*np.interp(z,[65,91,118,143,169,191,209,223,230],[34,42,43,44,51,55,57,57,60])-fade(z,137,197)*16
    fx=np.maximum(fx,np.interp(fy,[865,910,927,942,959,980],[178,178,173,161,144,142]))
    fx=np.minimum(fx,236-(fy-870)*.08)
    fr=paint(fx,fy)
    sx=765+y-.108*s*x
    sx=np.clip(sx,620,816)
    sx=np.maximum(sx,np.interp(z,[0,95,118,143,169,193,210],[729,726,718,708,696,638,621]))
    sy=np.interp(z,[0,26,48,65,75,91,118,143,169,191,209,223,230,248],[816,830,852,868,875,889,913,936,950,965,979,994,998,1015])
    side=paint(sx,sy-8*fade(sx,710,620)*fade(z,160,203))
    back=paint(1172-a*52,sy-3)
    c=mix(fr,side,fade(d,.58,1.15))
    c=mix(c,back,fade(d,2.32,2.82))
    c=mix(c,paint(789+14*cos(theta),912+16*sin(theta)),fade(c[:,1],119,186)*fade(d,.5,.85))
    # leather toe, raised welts and boot top
    c=seam(c,z-220,theta*64,(249,172,82),.94)
    c=seam(c,z-80,theta*39,(243,163,76),.69)
    c*= (1+.22*stroke(z-188,15)*fade(d,1.3,.6)-.19*stroke(z-149,8)*fade(d,1.2,.72))[:,None]
    c=mix(c,np.array([68,38,28])+(sin(theta*30)[:,None]*4),fade(z,231,241))
    c=mix(c,np.array([46,24,23]),fade(z,246,249))
    c=mix(c,np.array([90,51,32]),fade(z,79,68))
    stocking=paint(213+a*25,829+.42*z)*[1,1.09,1.42]
    stocking=seam(stocking,(pi-d)*34,z,(177,124,84),.48)
    c=mix(c,stocking,fade(z,72,67))
    return c*(1+.26*light-.65*ao)[:,None]+noise[:,None]*1.3
def skin(name):
    isthumb=name.startswith('thumb')
    isfinger=name.startswith('digit')
    # peaches, warm knuckle highlights and a red bounce at the tips
    c=paint(774+26*cos(theta),590+37*v)*[1.03,1.02,1.01]
    if isfinger:
        c=mix(c,np.array([240,158,107]),.64*fade(v,.29,0))
    if not isthumb and not isfinger:
        c=mix(c,np.array([240,158,107]),.64*fade(v,.72,1))
    if isthumb or isfinger:
        c=mix(c,np.array([219,111,65]),.43*fade(v,.2,.86))
        q=(u-.5)*2*pi
        if isfinger:q=u*2*pi+([0,.9,.9,1.03][int(name[-1])])-1.57
        else:q=q+pi-.43
        q=np.arctan2(sin(q),cos(q))
        nail=sqrt((q/.87)**2+((v-.764)/.146)**2)
        c*= (1-.31*stroke(nail-1,.2)+.105*stroke(q/.78,1)*fade(v,.02,.23))[:,None]
        c=mix(c,np.array([252,192,146]),fade(nail,1,.68)*.85)
        c*= (1-.19*stroke(v-.38-.021*cos(q*3),.024)-.15*stroke(v-.615,.024))[:,None]
        if '-1' in name and (isthumb or name[-1] in '01'):
            pool=v+.058*sin(3*q+2)+.028*sin(9*q+v*32)+.012*noise
            if isfinger:pool+=.10*cos(q-.5)
            ink=fade(pool,.49 if name[-1]=='0' else .69,.86)
            ink+=.68*stroke(q-1.4,.33)*stroke(v-.43,.055)
            ink+=.72*stroke(q+.45,.24)*stroke(v-.57,.06)
            ink=mix1(ink,.87,fade(v,.84,.94))
            c=mix(c,np.array([40,37,75]),sat(ink*.96))
    else:
        c*= (1-.32*stroke(v,.11)+.07*cos(theta*8)*stroke(v-.78,.20))[:,None]
    return c*(.92+.17*light-.71*ao)[:,None]+noise[:,None]*1.7
def lower(name):
    if name=='tunic':return tunic()
    if name.startswith('puff'):return sleeve()
    if name.startswith('boot'):return boot(int(name[4:]))
    if name=='lining':return np.array([30,22,39])*(1-.7*ao)[:,None]
    return skin(name)
