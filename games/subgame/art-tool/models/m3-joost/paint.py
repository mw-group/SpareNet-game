"""Paint in local garment coordinates and registered front/profile studies. All shading
including occlusion goes into one unlit, padded diffuse atlas."""
import bpy,os,numpy as np
from numpy import sin,cos,sqrt,exp,pi,interp
import sculpt,bake
def read_image(name):
    im=bpy.data.images.load(os.path.abspath(name),check_existing=False)
    w,h=im.size
    buf=np.empty(h*w*4,'f');im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1,:,:3]*255
def sample(a,x,y):
    x=np.clip(x-.5,0,a.shape[1]-1.001);y=np.clip(y-.5,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[...,None];v=(y-j)[...,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def sat(x):return np.clip(x,0,1)
def fade(a,b,x):
    y=sat((x-a)/(b-a))
    return y*y*(3-2*y)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return (1-t)*a+t*b
def gauss(q,w):return exp(-(q/w)**2)
def mul(a,t):return np.array(a)*np.asarray(t)[...,None]
def circle(x,y):return sqrt(x*x+y*y)
def save(tex,filename,q=92):
    h,w=tex.shape[:2]
    im=bpy.data.images.new('Joost',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    p=np.ones((h,w,4),'f');p[:,:,:3]=np.clip(tex[::-1]/255,0,1)
    im.pixels.foreach_set(p.ravel())
    im.file_format='JPEG' if filename.endswith('jpg') else 'PNG'
    im.filepath_raw=os.path.abspath(filename)
    im.save(quality=q)
    bpy.data.images.remove(im)
def portrait(g,a,b,X,D,Z):
    x=X/(.722*1.04);y=(1872-Z)/.765;u=1400-(D-59)/.707
    ax=abs(x)
    # Lift the hanging corners. Compensate the perspective convergence of the source irises.
    r=gauss((ax-80),34)*gauss(y-357,34)
    sx=484+x-np.sign(x)*r*8.5
    sy=y-4*r+gauss(ax-98,41)*gauss(y-530,29)*6
    limit=interp(sx,[150,204,265,310,399,465,543,604,658,731,801],[367,364,326,276,214,214,199,203,232,262,237])
    sy=np.maximum(0,sy-limit)*.91+limit+5+np.minimum(0,sy-limit)*.07
    sy=sy*(1-fade(limit+15,limit+74,y))+(y-4*r+gauss(ax-98,41)*gauss(y-530,29)*7)*fade(limit+15,limit+74,y)
    bottom=interp(ax,[0,33,60,80,121,172,208,239,274,312,340],[867,859,845,831,823,801,773,756,731,695,634])
    sy=np.minimum(sy,bottom-4)
    front=sample(face,sx,sy)
    front=mix(front,[135,57,36],fade(limit+14,limit-19,y)*fade(208,142,ax))
    # Catchlights and cold blue irises
    cold=fade(-3,21,front[:,2]-front[:,0])*fade(45,20,abs(ax-83))*fade(45,28,abs(y-358))
    front+=mul([11,39,47],cold*fade(44,105,front[:,1]))
    if g.startswith('ear'):
        rad=circle(a-.5,b-.5)
        ear=sample(face,1444+140*(a-.5),480+165*(b-.5))
        edge=fade(.35,.5,rad)
        return mix(ear,[167,78,47],edge)
    if g=='nape':
        # Strip under the cap leading into the folded locks.
        tx=1266-x*.305
        start=interp(tx,[1160,1204,1240,1275,1311,1360,1380],[156,156,178,192,195,197,188])
        front=sample(concept,tx,start+(239-start)*b)
    else:
        k=8+5*a if g.startswith('mane') else abs(a-.5)*16
        l=b*13 if g.startswith('mane') else interp(b,sculpt.fy,np.arange(14))
        # Flow off the cheeks onto the profile, then roll under the beard.
        uu=interp(k,[0,2,3,4,5,6,7,8,9,10,11,12,13],[951,977,1011,1062,1112,1168,1217,1252,1299,1357,1411,1492,1554])
        top=interp(uu,[1200,1290,1380,1480,1560],[262,302,330,369,414])
        mid=interp(uu,[950,1050,1170,1260,1350,1440,1550],[637,615,587,557,565,595,575])
        bot=interp(uu,[950,1000,1040,1070,1150,1200,1250,1310,1340,1425,1460,1500,1554],[768,821,843,844,827,807,783,764,744,698,711,704,685])
        vv=top+(mid-top)*np.minimum(1,l/8.8)+(bot-mid)*sat((l-8.8)/4.2)
        uu+=sin(l*.86+k*.17)*8+fade(10.5,13,l)*fade(9.5,5.5,k)*40
        profile=sample(face,uu,vv)
        side=fade(6.83,8.8,k)
        side=mix(side[:,None],fade(2.83,5.51,k)[:,None],fade(8.6,10.4,l))[:,0]
        # Protect sideburns at the ear.
        locks=sample(face,1255+87*(k-8),309+(l*27))
        use=fade(120,59,profile[:,0]-profile[:,2])
        profile=mix(profile,locks,(1-use)*fade(10.36,9.22,k)*fade(7,5,l))
        # Pale wind-swept sideburn fills the root of the ear
        lock=sample(face,1280+126*sat((k-9)/3),367+30*sat(l/3))
        profile=mix(profile,lock,fade(8.3,9.55,k)*fade(5,3,l))
        profile=mix(profile,[177,121,96],fade(9.68,10,k)*fade(2,3.4,l)*fade(9.4,8,l)*.7)
        front=mix(front,profile,side)
        front=mul(front,1-.11*gauss(k-2.2,.34)*fade(9,12,l)-.11*gauss(k-5.04,.36)*fade(10,12.6,l))
        if g.startswith('mane'):
            tx=1266-x*.305
            start=interp(tx,[1160,1204,1240,1275,1311,1360,1380],[156,156,178,192,195,197,188])
            back=sample(concept,tx,start+(239-start)*b)
            front=mix(front,back,fade(.84,1,a))
    return front
def hem(col,q,r,width=1):
    # two lines of waxed thread over the lower folded edge
    line=gauss(q,1.28*width)
    stitch=fade(-.67,.12,sin(r*1.1)) * gauss(q,.65*width)
    col=mul(col,1-.33*line+.19*gauss(q-1.3*width,width))
    return mix(col,[252,194,116],stitch*.94)
def marine(c):
    cool=fade(13,-9,c[:,0]-c[:,2])*fade(26,62,c[:,2])
    return mix(c*[1.1,1.12,1.1],c*[1.05,1.32,1.55]+[5,3,8],cool)
def paintcoat(a,b,X,Z,grain):
    q=np.sign(a-.5)*interp(abs(a-.5),[0,.115,.226,.299,.391,.5],[0,2,4,6,9,12])
    aq=abs(q)
    y=interp(b,sculpt.ty[::-1],[190,226,255,326,423,515,630,744,874,930,957,974])
    # Front follows the free edge from the hem up to the lapel notch
    xx=interp(q,[-6,-4,-3,-2,-1,0,1,2,3,4,5,6],[36,106,191,265,282,401,516,535,609,693,718,739])
    side=fade(390,674,y)
    xx+=np.sign(q)*(-7+side*9)*gauss(aq-2,.71)
    xx=np.clip(xx,interp(y,[187,240,332,439,519,808,929],[172,112,134,142,110,80,79]),interp(y,[187,255,350,448,511,797,940],[649,680,659,660,701,714,713]))
    front=marine(sample(coat,xx,y-13*fade(3,4,aq)))
    # Supply sleeve-side cloth from the back panel, with the same hem stitch.
    k=12-aq
    xb=1150-np.sign(q)*interp(k,[0,1,2,3,4,6],[0,93,167,228,259,271])
    yb=interp(b,sculpt.ty[::-1],[122,154,194,265,395,514,647,755,866,935,954,973])
    yb-=fade(790,912,yb)*k**1.45*4
    back=marine(sample(coat,xb,yb))
    base=marine(sample(coat,997+sin((aq-4)*1.8)*69,np.maximum(yb,175-30*sin(aq-4))))
    base=mix(base,back,fade(6,8,aq))
    base=mix(base,front,fade(4.49,3.88,aq))
    base=mix(base,[63,95,132],fade(148,185,base[:,2])*fade(3.2,4.3,aq)*fade(350,260,y))
    clean=mul([61,99,134],.95+.037*grain+.069*sin(57*b+.5*aq))
    # Cover the shoulder and the short roll of cloth below each armhole
    base=mix(base,clean,fade(3.32,4.23,aq)*fade(8.98,8,aq)*fade(254,169,yb))
    base=mix(base,clean,fade(3.5,4.5,aq)*fade(6,5,aq)*fade(565,355,y))
    base=mix(base,clean,fade(7.8,6.97,aq)*fade(3.29,5.17,aq)*fade(360,255,y)*fade(190,115,base[:,2]))
    # keep the underside of the hem and the trousers distinct
    base=mix(base,[51,41,54],fade(.912,.935,b)*fade(1.65,2.4,aq))
    base=mix(base,[51,41,54],fade(.968,.993,b))
    return base
def arms(a,b,X,Z,grain):
    x=a*224;y=b*192
    wave=sin(x*.11+1.9*sin(y*.08))
    c=mul([60,101,136],1+.068*grain+.034*wave+.021*sin(x*.23-y*.17)+.045*sin(.146*x+.06*y))
    fold=b+.025*sin(a*4*pi+1)+.011*sin(a*8*pi+1)
    c=mul(c,1-.24*gauss(fold-.535,.036)+.155*gauss(fold-.49,.04)-.23*gauss(fold-.636,.026)+.115*gauss(fold-.585,.034))
    # leather oval patch on the back of the elbow
    dx=(a-.692)/.086;dy=(b-.452)/.143
    r=circle(dx,dy)
    th=np.arctan2(dy,dx)
    patch=mul([134,73,43],1+.047*grain+.113*sin(dy*4+dx*2)+.38*gauss(r-.87,.042)-.32*gauss(r-.994,.048))
    c=mul(c,1-.4*gauss(circle(dx-.05,dy-.092)-1,.14))
    c=mix(c,patch,fade(1.03,.98,r))
    c=mix(c,[254,192,113],fade(.59,.88,cos(15*th))*gauss(r-.975,.113))
    # double seam and thumb-worn cuffs
    c=hem(c,224*(a-.55),y,.86)
    c=hem(c,192*(b-.117-.024*sin(6*pi*a)),x,1)
    cuff=mul([70,107,139],1+.064*grain+.044*wave+.113*sin(a*17)-.45*gauss(b-.67,.036)+.145*gauss(b-.735,.03)+.18*gauss(b-.877,.025))
    cuff=mix(cuff,[226,166,92],sat(grain*.7+.26)*(.72*gauss(b-.882,.016)+.55*gauss(b-.719,.009)))
    cuff=hem(cuff,y-.874*192,x,1.26)
    cuff=hem(cuff,x-.415*224,y,1)
    c=mix(c,cuff,fade(.648,.668,b))
    dx=(a-.451)*224;dy=(b-.786)*192
    stud=sample(coat,578+dx*3.45,478+dy*3.37)
    c=mix(c,stud*1.15,fade(11,8.04,circle(dx,dy)))
    c=mix(c,[26,35,49],fade(.902,.923,b))
    return mix(c,[218,126,93],fade(.953,.969,b))
def legs(g,a,b,X,D,Z,grain):
    s=np.sign(X)
    if g.startswith('trouser'):
        x=a*235;y=b*152
        t=b+.035*sin(a*4*pi+1.8)+.07*sin(2*pi*a)
        c=mul([52,45,59],1+.052*grain+.07*sin(x*.24+y*.043)+.044*sin(.114*x+.085*y))
        c=mul(c,.96-.37*gauss(t-.04,.081)-.29*gauss(t-.65,.052)+.21*gauss(t-.79,.085)+.13*gauss(t-.52,.042)-.38*gauss(b-1,.089))
        return hem(c,x-177,y,.61)
    if g.startswith('sole'):
        return mul([57,32,31],.76+.39*(sin(D*.13)>.0)+.046*grain)
    x=159*a;y=231*b
    light=gauss(a-.5,.128)*gauss(b-.798,.052)+.4*gauss(a-.69,.07)*gauss(b-.196,.09)
    c=mul([139,70,39],1+.048*grain+.027*sin(.58*x+.29*y)+.067*sin(.22*x+.9*sin(.1*y))+.036*cos(.16*y-.06*x))
    f=b+.014*sin(4*pi*a)+.006*sin(8*pi*a+.7)
    c=mul(c,1+.16*gauss(f-.56,.025)-.22*gauss(f-.613,.04)+.114*gauss(f-.652,.032)-.22*gauss(f-.685,.018)-.12*gauss(b-.87,.024))
    c+=mul([66,51,30],light*sat(1+.23*grain))
    outer=abs(a-.5)
    c=hem(c,(outer-.278)*159,y,.78)
    cap=b-.662-.125*fade(.05,.22,outer)
    c=hem(c,231*cap,x,1.14)
    # short creases at the toe cap
    c=mul(c,1-.21*gauss((a-.5)*159,.74)*fade(.708,.745,b))
    cuff=mul([154,79,43],1+.056*grain+.032*sin(.425*x-.117*y)+.086*sin(.187*x)+.05*cos(x*.24+b*6.1))
    cuff=mul(cuff,1.02+.17*gauss(b-.105,.027)+.24*gauss(b-.287,.016)-.33*gauss(b-.33,.03))
    cuff=hem(cuff,y-62,x,1.3)
    cuff=mix(cuff,[218,148,86],gauss(y-67,2)*sat(.29+.65*grain))
    c=mix(c,cuff,fade(.39,.331,b))
    c=mul(c,1-.57*gauss(b-.374,.047))
    c=hem(c,y-198.4,x,.95)
    c=mix(c,mul([73,45,37],1+.056*grain+.49*gauss(b-.909,.015)-.28*gauss(b-.954,.013)-.42*fade(-.01,.4,cos(113*a))*fade(.955,.984,b)),fade(.881,.899,b))
    return mul(c,.58+.42*fade(.003,.101,b))
def oar(a,b,X,D,Z,grain):
    # bleached ash under chipped turquoise paint and binding at the throat
    x=a*82;y=b*520
    channel=x+.59*sin(y*.091+x*.26)+1.75*sin(y*.026+x*.43)+sin(y*.039)
    fibers=.062*sin(2.7*channel)+.049*cos(.81*channel+sin(channel))+.036*sin(.6*x+.072*y)+.036*grain
    c=mul([220,161,99],.982+fibers+.092*cos(x*.46))
    stripe=Z+6*grain+9*sin(x*1.32)+14*sin(x*.78)+15*sin(2.51*x)
    dip=np.maximum(fade(256,241,stripe),fade(21,11,abs(stripe-304)))
    teal=mul([34,147,154],1+fibers+.085*sin(x*.42))
    c=mix(c,teal,dip*fade(-1.55,-.56,grain))
    c=mix(c,[255,209,115],gauss(Z-275,8))
    c=mul(c,1-.25*gauss(Z-4,13)+.12*gauss(Z-20,8))
    for z in (472,1750):
        ring=Z-z+3*sin(x*.1)
        band=mul([128,69,42],1+.22*sin(ring*.39)+.06*grain)
        c=mix(c,band,fade(42,36,abs(ring)))
        c=mix(c,[249,177,79],fade(8,4,abs(abs(ring)-29)))
    return c
def hands(g,a,b,X,D,Z,grain):
    c=mul([225,130,96],1+.019*grain+.02*sin(X*.18+D*.12+Z*.18))
    if g.startswith('hand'):
        q=(a*10)%1
        c=mul(c,1-.032*gauss(b,.1)+.145*gauss(b-.76,.126)*sin(q*pi)-.263*gauss(np.minimum(q,1-q),.12)*fade(.63,.93,b))
        for f in (.69,.775):
            c=mul(c,1-.109*gauss(b+.067*sin(a*15)-f,.021)*fade(.45,.3,a))
    else:
        q=gauss(a-.628,.153)
        c=mul(c,1+.07*q*fade(.02,.32,b)-.235*gauss((a-.125)%.25-.125,.041)-.18*gauss(b-.549-.029*sin(17*a),.038))
        nail=circle((a-.623)/.089,(b-.727)/.116)
        c=mul(c,1-.26*gauss(nail-1,.15))
        c=mix(c,[251,183,149],.76*fade(1,.78,nail))
        c+=mul([31,31,28],gauss(nail-.81,.094)*fade(.716,.8,b))
    return mix(c,[224,132,95],fade(.17,0,b)*.67) if g.startswith("thumb") else c
def cloth(g,a,b,X,D,Z,nx,nd,nz,L,occ,grain):
    t=1
    if g in ('cap','crown'):
        ang=np.arctan2(X+26,D-38)
        x=ang*74
        y=(Z-.20*X-.24*D)*.49
        herring=sin(3.1*(abs((x+4)%8-4)-y*.69))
        t=.95+.045*herring+.06*sin(x*.87)+.04*grain
        col=mul([47,64,111],t)
        seam=abs((ang+.41)%.785-.393)
        col=mul(col,1-.17*gauss(seam,.018)+.055*gauss(seam-.037,.016))
        if g=='cap':
            col+=mul([65,58,42],gauss(b-.425,.035)*sat(grain)*fade(60,200,D))
            col=mix(col,mul([27,33,59],1+.18*gauss(b-.808,.03)),fade(.55,.72,b))
            col+=mul([151,113,70],gauss(b-.798,.006)*fade(-.08,.08,sin(x*.85)))
        return col
    if g=='collar':
        k=abs(a-.5)*2
        f=sample(coat,1130+93*cos(17*a),interp(b,[0,.27,.52,.82,1],[43,53,63,69,74]))
        c=mul([219,57,42],1+.08*sin(a*13+b*17)+.031*grain+.17*gauss(b-.63,.06)-.33*gauss(b-.76,.069))
        return mix(c,mul(f,.97+.057*cos(2*pi*(a*34+b*.34))),fade(.346,.31,b+.025*cos(a*19)))
    if g=='jacket':return paintcoat(a,b,X,Z,grain)
    if g.startswith('arm'):return arms(a,b,X,Z,grain)
    if g.startswith(('trouser','boot','sole')):return legs(g,a,b,X,D,Z,grain)
    if g=='oar':return oar(a,b,X,D,Z,grain)
    return hands(g,a,b,X,D,Z,grain)
def atlas(body):
    global face,concept,coat
    coat=read_image("coat.png")
    face=read_image('face.png');concept=read_image('joost.png')
    arr=bake.surface_bake(body,body.data,samples=96)
    mask=arr[:,:,7]>0
    paint=np.zeros((1024,1024,3),'f')
    rng=np.random.default_rng(742)
    for g,(x0,y0,w,h) in sculpt.boxes.items():
        j,i=np.nonzero(mask[y0:y0+h,x0:x0+w])
        a,b=(i+.5)/w,(j+.5)/h
        j+=y0;i+=x0
        if g=='oar':a,b=b,a
        X,D,Z,nx,nd,nz,occ,_=arr[j,i].T
        X=X*1000;D=-D*1000;Z=Z*1000;nd=-nd
        L=np.clip((-.50*nx+.33*nd+.78*nz)/np.maximum(.25,sqrt(nx**2+nd**2+nz**2)),-1,1)
        grain=rng.normal(size=len(X))*.6+sin(i*1.7+j*.4)*sin(j*1.1)*.35+sin(X*.2+D*.36+sin(Z*.13))*sin(Z*.296)*.55
        if g.startswith(('face','mane','nape','ear')):
            col=portrait(g,a,b,X,D,Z)
            # cool white hair, neutral rosy cheeks
            skin=fade(40,87,col[:,0]-col[:,2])
            col=mix(col*[1.025,1.065,1.14],col*[.99,.985,1.14],skin)
            gain=.975+.122*L-.48*occ
        else:
            col=cloth(g,a,b,X,D,Z,nx,nd,nz,L,occ,grain)
            gain=.927+.311*L-.62*occ
            if g=='jacket':gain=mix(gain[:,None],(.965+.14*L-.43*occ)[:,None],fade(3.3,2.6,abs((a-.5)*24)))[:,0]
        paint[j,i]=mul(col,np.maximum(gain,.39))+mul([8,4,1],np.maximum(L,0)**4)+mul([3,2,6],sat(-L))
    paint=bake.expand(paint,mask.copy(),9)
    return paint
def material(body):
    pixels=atlas(body)
    file='tmp/atlas.jpg'
    for quality in [94,92,90,88,86,84,82,80]:
        save(pixels,file,quality)
        if os.stat(file).st_size<242000:break
    print('texture',quality,os.stat(file).st_size)
    im=bpy.data.images.load(os.path.abspath(file),check_existing=False)
    m=bpy.data.materials.new('body');m.use_nodes=True
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im
    m.node_tree.links.new(n.outputs[0],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    m.node_tree.nodes.active=n
    body.data.materials.append(m)
