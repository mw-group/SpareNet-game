"""Multiview colour transfer, with wraparound trim, warm form-light and contact shade."""
import bpy,os,math,numpy as np
from numpy import sin,cos,pi,exp,sqrt
from sculpt import boxes
import bake
def image(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    rgba=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(rgba)
    bpy.data.images.remove(im)
    return rgba.reshape(h,w,4)[::-1,:,:3].copy()*255
def write(arr,path,quality=86):
    h,w=arr.shape[:2]
    im=bpy.data.images.new('colour',width=w,height=h,alpha=False)
    rgba=np.ones((h,w,4),dtype='f')
    rgba[:,:,:3]=np.clip(arr[::-1,:,:3]/255,0,1)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw=os.path.abspath(path)
    im.file_format='JPEG' if path.endswith('.jpg') else 'PNG'
    if im.file_format=='JPEG':im.save(quality=quality)
    else:im.save()
    bpy.data.images.remove(im)
def read(a,x,y):
    x=np.clip(x-.5,0,a.shape[1]-1.001);y=np.clip(y-.5,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[...,None];v=(y-j)[...,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def sm(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def near(x,w):return exp(-(x/w)**2)
def mix(a,b,t):
    v=np.asarray(t)[...,None]
    return (1-v)*a+v*b
def lum(a,t):return a*t[...,None]
def scale(a,b):return a+b[...,None]
def spread(x):return x-np.floor(x)
def dress(x,y):return read(ref,x,y)
def portrait(x,y):return read(head,x,y)
def peach(q):
    return q*[1.015,1.03,1.11]+[0,3,6]
def skin(light):
    return light[...,None]*[41,60,57]+[225,147,110]
def wool(light):
    return light[...,None]*[79,36,32]+[158,22,44]
def crown(x,y,z,u,v,key):
    X=x/.000701;h=abs(X);D=-y/.00062;V=(1.64-z)/.0006
    # Facial volume. Warp the iris centres slightly outwards on the curved eye surface.
    fx=h-19*near(h-98,43)*near(V-390,34)
    bound=np.interp(V,[410,470,560,612,660,700,783,823],[240,259,260,253,235,214,106,88])
    fx=np.minimum(fx,bound)
    # uneven closed grin with more lift at the dimple
    smile=near(h-115,70)*near(V-539,44)*9*np.tanh(X/82)
    f=portrait(453+np.sign(X)*fx,np.maximum(30,V)+5*near(h-103,42)*near(V-387,28)+smile)
    f=lum(f,1-.19*near(X-138,10)*near(V-492,10))
    # flour dust and a small gleam on the nose
    dust=near(X+7,21)*near(V-443-3*sin(X*.29),9)
    f=mix(f,[255,252,233],dust*(.65+.31*cos(X*.7+sin(V*2))))
    f=mix(f,[255,247,234],.63*near(X-216,21)*near(V-503-X*.08,13))
    eye=sm(V,319,353)*sm(V,438,406)*sm(h,177,136)*sm(h,33,56)
    f+=eye[...,None]*([-18,20,45]*sm(f[:,2],85,152)[:,None])
    # side brush keeps clear of the smile, orbit and ear
    s=portrait(1435+np.clip((D-82)*.65,0,101),np.clip(V+10,408,733))
    w=sm(D,255,117)*sm(V,332,449)
    w=np.maximum(w,sm(V,691,787)*sm(D,311,178))
    f=mix(f,s,w)
    neck=portrait(1450+np.clip(D*.53,-130,95),np.clip(V,624,786))
    f=mix(f,neck,sm(D,178,35)*sm(V,500,642))
    # smooth the shadow under jaw
    f=mix(f,[210,128,88],sm(V,789,838)*.44)
    # circlet of golden hair. Paint the ear afterwards, shading the hollow behind.
    # compress the curved temple into the painted side view
    sx=1330+D-(sm(D,-193,85)*(29+.31*np.maximum(D,0)))-sm(V,153,424)*sm(D,-143,212)*83
    sy=V+24*sm(D,-130,148)*sin((V-33)*.016)+15*near(V-414,85)*sin(D*.016)
    side=portrait(sx,np.maximum(sy,25))
    # Paint through the reference ear to allow for the different shape of the helix.
    earzone=sm(sx,1233,1261)*sm(sy,403,436)
    recess=portrait(1201+np.sin(4.5*D/210)*37+12*sin(V/49),np.clip(V-32+23*sin(D/69),397,608))
    side=mix(side,lum(recess,.68+.24*sm(D,-21,-92)),earzone)
    # carry the hairline around the head, with a loose point at the temple
    cut=np.interp(V,[0,124,200,255,317,364,392,412,433,466,523,598,652,695,750],[20,227,210,169,151,117,85,89,52,21,12,-14,-78,-192,-356])
    cut+=55*near(V-445,29)-24*near(V-403,31)
    w=sm(D,cut+11,cut-18)
    w=np.maximum(w,sm(V,236,183)*sm(D,330,217))
    w=np.maximum(w,sm(V,420,367)*sm(h,188,232)*sm(D,274,216))
    w=np.maximum(w,sm(V,318,199)*sm(h,163,225))
    f=mix(f,side,w)
    # follow forelock on side with an arc-length coordinate instead of holding the last pixel
    right=X>0
    U=h+np.maximum(0,280-D)*.43
    U=np.maximum(U,h)
    lo=np.interp(V,[20,45,69,113,154,190,221,275,330,390,460],[98,157,194,214,228,235,253,266,305,325,350])
    # plait front painted over the side at the transition
    frontL=portrait(453-np.minimum(U,lo+29),np.maximum(V,17))
    frontR=portrait(453+np.minimum(U,lo+25),np.maximum(V,20))
    a=sm(D,123,237)*sm(U,lo+33,lo-21)
    a=np.maximum(a,sm(D,230,285)*sm(h,188,142))
    a*=sm(V,449,371)*sm(D,85,167)
    f=mix(f,np.where(right[:,None],frontR,frontL),a)
    # Curl the painted strands around the ridge, keeping texture flow in profile
    edge=np.interp(V,[8,39,102,160,200,229,278,320,362,386,410],[160,215,265,281,289,290,332,371,322,275,212])
    coord=np.maximum(h,357*np.arctan2(h,np.maximum(3,D)))
    cap=np.interp(V,[21,53,109,159,200,230,259,278,319,344,373],[171,229,271,277,288,302,323,385,375,349,291])
    fx=np.minimum(coord,cap-4)
    cr=portrait(453+fx,np.maximum(V,18))
    curl=sm(coord,edge+12,edge-21)*sm(V,389,354)*sm(X,0,68)*sm(D,105,224)
    f=mix(f,cr,curl)
    # kerchief wraps over crown
    f=mix(f,side,sm(h,74,185)*sm(D,234,118)*sm(V,127,49)*sm(-D,186,120))
    f=mix(f,side,sm(X,-86,-164)*sm(D,287,213)*sm(V,167,83))
    # Match the side embroidery to the upper sweep of the front neckline.
    cut=np.interp(D,[-130,0,75,147,236,310,377],[304,197,167,158,147,107,91])
    k=sm(-X,14,65)*sm(D,-82,1)*sm(V,cut+6,cut-6)
    panelX=np.clip(191+.60*(D-35),149,397)
    panelY=np.interp(panelX,[145,158,201,238,271,308,357,399],[275,224,180,144,127,111,107,102])
    top=np.interp(panelX,[149,200,255,310,380],[90,55,37,17,10])
    fy=top+(panelY-top)*np.clip((V+13)/(cut+13),.08,1)
    panel=portrait(panelX,fy)
    panel=mix(panel,[164,32,27],.85*near(V-cut+6,5))
    f=mix(f,panel,k)
    f=lum(f,1-.20*near(V-cut-3,11)*sm(-X,50,105)*sm(D,-90,13))
    # cloth over the back of the plait
    by=6+.279*V
    bw=np.interp(by,[6,20,40,75,102,136,162,181,203,230],[17,70,108,136,145,156,154,141,112,70])
    bx=1469-np.sign(X)*np.minimum(h*.373,bw-4)
    back=dress(bx,np.minimum(202,np.maximum(by,10)))
    back=mix(back,dress(1469-np.sign(X)*(np.minimum(h*.28,50)+50),np.minimum(by,192)),sm(by,183,208)*sm(h,144,82))
    bw=sm(-D,182,360)
    bw=np.maximum(bw,sm(h,266,117)*sm(-D,20,202))
    f=mix(f,back,bw*sm(V,744,659))
    # Soft in front of the ear, without picking up the neighbouring tuft
    temple=portrait(1460+.31*(D-90)+.08*(V-460),V+7+6*sin(D*.025))
    wt=sm(V,439,472)*sm(V,631,576)*sm(D,-3,64)*sm(D,208,148)*sm(h,226,257)
    f=mix(f,temple,.85*wt)
    # wrap the brush across the entire lobe using the same space on both charts
    eU=(D-45)*1.07-.48*(h-332)
    eV=(V-519)*.89
    r=sqrt(((eU+.09*eV)/72)**2+(eV/86)**2)
    ear=portrait(1335+eU,519+eV)
    f=mix(f,ear,sm(r,1.09,.81)*sm(h,239,301))
    # ear root shadow and warm reflected light under jaw
    f=lum(f,1-.13*near(D-80,44)*near(V-516,86)*sm(h,209,298))
    f=mix(f,[180,94,60],.45*sm(V,739,817)*sm(D,309,111))
    return peach(f)
def cloth(name,x,y,z,u,v,nx,ny,nz,ao):
    l=np.clip(-.36*nx-.27*ny+.805*nz,-1,1)
    if name.startswith(('ear','head')):
        return lum(crown(x,y,z,u,v,name),1+.078*l-.342*ao-.155*sm(z,1.221,1.162))
    if name=='skirt':
        a=2*pi*(u-.5);b=abs(a)
        p=10*a+.6*sin(3*a)+z*2-.47
        folds=cos(p)+.20*sin(6*a+.3)+.25*sin(2*p-.85)
        g=sm(v,.62,.045)*(.26*sin(25*a)+.20*sin(39*a+.47))
        fabric=wool(l*.62+.51*folds+g+.023)
        # soft slubs weave through the shadowed wool
        grain=dress(158+15*cos(12*a+13*v),285+16*sin(11*a+43*v))
        fabric=scale(fabric,(grain[:,0]-128)*.19)
        # apron gathered into a shorter, irregular hem. Both prints come from the painted study.
        ay=np.interp(v,[0,.042,.166,.309,.51,.79,1],[385,403,438,477,553,682,771])
        ay+=9*sm(v,.41,.79)*sin(5*a+.34)
        r=np.interp(ay,[385,403,438,477,534,613,660,705],[76,89,113,134,154,178,195,209])
        width=1.075-.065*v+.024*sin(v*11)
        ax=312+r*(a/width)
        # keep the pocket centred on the stem
        ax+=16*near(ay-500,83)*near(a-.46,.29)
        ax+=12*near(ay-483,32)*near(a-.40,.26)
        apron=dress(ax,ay)
        clear=sm(ax,358,375)*sm(ay,495,479)*sm(ay,396,405)
        swatch=dress(287+21*sin(4*a+v*7),ay)
        apron=mix(apron,swatch,clear)
        seam=sm(b,width+.006,width-.027)*sm(ay,704,687)
        apron=lum(apron,1+.078*l+.046*folds+.07*g-.24*near(a-.52,.094)*sm(ay,487,449))
        shadow=sm(b,width+.083,width)*sm(ay,711,694)
        c=mix(lum(fabric,1-.47*shadow),apron,seam)
        # a pair of tails press against the back of the skirt
        xb=(pi-b)*np.interp(v,[0,.16,.36,.55],[101,127,154,176])
        yb=400+(v-.037)*397
        px=np.interp(yb,[399,430,462,511,532,558,580],[9,27,38,52,56,43,30])
        ww=np.interp(yb,[399,430,462,511,532,558,580],[8,17,26,31,32,19,4])
        w=sm(abs(xb-px),ww+2,ww-1)*sm(yb,581,578)
        tails=dress(1469+np.sign(a)*xb,yb)
        c=mix(lum(c,1-.43*near((xb-px)/ww,1.37)*sm(yb,599,579)),tails,w)
        # repeat a composited rolling pin and star over every fold
        hx=(spread(10*u+.228)-.228)*191
        hy=708+(v-.823)*354-.00026*hx**2
        hem=dress(314+hx,hy)
        c=mix(c,lum(hem,1+.193*folds+.16*l),sm(v,.813,.823))
        c=lum(c,1-.36*near(v-.992,.014))
        belt=dress(280+55*sin(a*5),382+v*433)
        c=mix(c,lum(belt,.93+.19*l),sm(v,.05,.039))
        return lum(c,1-.46*ao-.18*near(v-.07,.025))
    if name=='bow':
        h=abs(x)
        bx=np.interp(h,[0,.026,.086,.156,.18,.191],[0,15,49,91,101,103])
        zd=z-.004*np.sign(x)*np.interp(h,[0,.026,.086,.156,.18],[0,1,2,3,4])
        cy=np.interp(h,[0,.026,.086,.156,.18],[407,406,412,415,411])
        by=cy+(.806-.014*sm(h,.026,.089)-zd)*np.interp(h,[0,.026,.086,.156,.18],[528,519,480,561,499])
        return lum(dress(1469-np.sign(x)*bx,by),.97+.21*l-.42*ao)
    if name.startswith('tie'):
        xx=np.interp(v,[0,.18,.43,.77,1],[0,15,35,65,80])
        yy=np.interp(v,[0,.18,.43,.77,1],[186,200,221,253,276])
        k=cos(u*pi*2)*np.interp(v,[0,.18,.43,.77,1],[6,12,23,15,1])
        q=dress(1469+np.sign(x)*(xx-.77*k),yy+.67*k)
        q=mix(q,[152,28,32],sm(abs(cos(u*pi*2)),.865,.956))
        return lum(q,1+.18*l-.32*ao)
    if name=='ladle':
        t=2*pi*(u-.5)
        # concave highlight and growth rings on the bowl of the spoon
        r=sqrt((t/1.08)**2+((v-.745)/.21)**2)
        wood=np.array([174,90,28])+l[:,None]*[62,56,33]
        wood=scale(wood,8*sin(t*14+v*6+sin(t*12)*.96))
        q=np.array([146,67,17])+np.clip((.88-v)*3.4,0,1)[:,None]*[83,73,30]
        q=scale(q,9*sin(43*r+3*sin(t*3)+sin(t*4)))
        q=mix(q,[97,36,13],.75*near(r-.89,.14))
        c=mix(wood,q,sm(r,1,.87))
        c=mix(c,[255,191,88],.98*near(r-1.045,.118))
        return lum(c,1-.5*ao-.28*near(v,.105))
    if name in ('bib','cross'):
        t=(u-.5)*pi;b=abs(t)
        c=wool(l*.59+.31*cos(11*t+v*3))
        Y=np.interp(v,[0,.14,.30,.57,.86,1],[222,234,255,304,359,379])
        if name=='bib':
            X=313+np.sin(t)*131
            q=dress(X,Y)
            # her neck shows inside the shawl collar
            q=mix(q,peach(dress(312+24*sin(2*t),249+15*v)),sm(Y,261,234)*sm(b,.65,.32))
            c=mix(c,q,sm(b,1.23,.93))
        else:
            X=148*np.sin(t)
            c=wool(.57*l+.07+.24*cos(8*t+4*v))
            under=dress(1454+113*np.sin(t),263+87*v)
            c=mix(c,under,sm(b,.62,.94)*.78*sm(v,.33,.45))
            # Two continuous bands disappear beneath the collar.
            for sign in (-1,1):
                dx=X-sign*(326-Y)*.92
                tape=dress(271+dx,390+5*sin(Y*.14))
                tape=lum(tape,.99-.16*near(abs(dx)-12,1.5)+.04*l)
                c=lum(c,1-.39*near(dx-3,20))
                c=mix(c,tape,sm(abs(dx),16.7,13.5))
        # Cream shawl opening. The V curves up into a broad back yoke.
        a=abs(np.arctan2(x,-y))
        collar=np.interp(a,[0,.22,.49,.83,1.2,1.57,2.1,3.15],[.532,.45,.355,.284,.253,.244,.268,.297])
        t0=collar-v
        flax=dress(265+28*sin(a*4),392+7*cos(a*5+v*9))
        flax=lum(flax,.98+.115*l-.32*near(t0,.023)+.10*near(t0-.061,.032))
        blend=sm(a,.68,1.14)
        c=mix(lum(c,1-.32*near(t0+.014,.037)*blend),flax,blend*sm(t0,-.009,.013))
        c=mix(c,flax,sm(a,1.81,2.18)*sm(t0,-.01,.024))
        neck=peach(dress(312+24*sin(4*a),242+57*v))
        neck=lum(neck,.83+.15*l-.045*near(v,.05))
        high=.114+.071*near(a,.53)
        c=mix(c,neck,sm(v,high+.012,high-.012))
        return lum(c,1-.415*ao+.065*l)
    if name.startswith('arm'):
        p=u*2*pi
        t=v+.011*sin(3*p+.4)+.005*cos(6*p+1)
        g=7*p-7*v+sin(3*p+1.1)
        w=wool(l*.83+.32*sin(g)*sm(t,.32,.18)+.135*cos(11*p+v*16))
        # crosshatched wool picked up from the rolled sleeve
        snippet=dress(159+23*cos(4*p+v*3),286+20*sin(4*p+v*13))
        w=mix(w,lum(snippet,1.24+.48*l),.30)
        w=lum(w,1-.26*near(v,.029)+.15*near(v-.128,.061))
        w=lum(w,1-.35*near(t-.25,.05)-.26*near(t-.271,.012)+.27*near(t-.319,.036)-.37*near(t-.4,.019))
        w=scale(w,13*sin(102*t+2.1*cos(4*p))*near(v-.35,.073))
        w=mix(w,[249,140,100],near(t-.372,.005)*sm(cos(p*39),-.3,.32)*.81)
        q=skin(l*.93+.14)
        q=lum(q,1-.33*near(v-.406,.06)-.105*near(v-.49,.019)*near(u-.23,.15)-.095*near(t-.8,.018))
        q+=near(v-.462,.145)[:,None]*[7,-13,-11]
        q+=sm(v,.774,.932)[:,None]*[9,-5,-6]
        q=scale(q,6*near(v-.919,.048)*cos(p*5))
        q=lum(q,1-.12*near(v-.83,.022)*near(u-.8,.084))
        # Match the hand root to the knuckle strips
        hand=skin(l*.83+.11)+[9,-4,-4]
        c=mix(w,q,sm(v,.394,.403))
        c=mix(c,hand,sm(v,.806,.945))
        return lum(c,1-(.51-.16*sm(v,.77,.916))*ao)
    if name.startswith(('thumb','f')):
        t=(u-.62 if name.startswith('f') else u-.40)
        q=skin(l*.81+.095)+[9,-4,-4]
        q=lum(q,1-.08*near(v-.24,.18)-.112*near(v-.41,.052)-.07*near(v-.702,.031))
        nail=((t/.101)**4+((v-.768)/.136)**4)
        q=mix(q,[184,93,72],.77*sm(nail,2.52,1.72))
        q=mix(q,[243,168,136],sm(nail,1.41,.71))
        q=scale(q,34*near(v-.83,.047)*near(t,.082))
        return lum(q,1-.35*ao)
    if name.startswith('boot'):
        t=(u-.5)*2*pi
        a=abs(t)
        q=np.array([129,63,31])+l[:,None]*[65,47,24]
        # vamp, turned heel and scuffed top grain
        tx=184+sin(t)*np.interp(v,[.02,.34,.44,.576,.704,.834],[40,41,45,49,57,56])
        ty=np.interp(v,[.025,.23,.415,.576,.704,.834,.885,1],[777,794,811,821,842,854,859,878])
        cap=dress(tx,ty)
        q=mix(q,cap,sm(a,1.24,.76)*.93*sm(cap[:,2],142,68))
        heel=dress(828+40*sin(t+.7),np.maximum(ty,790))
        q=mix(q,heel,sm(a,1.43,1.93)*.47*sm(heel[:,2],142,64))
        line=v-.429+.105*cos(t)
        q=lum(q,1-.36*near(line,.048)+.20*near(line+.036,.039)-.35*near(a-1.79,.037))
        q=mix(q,[253,175,91],.87*sm(cos(38*t),-.5,.27)*(near(line+.033,.009)+near(v-.83,.009)))
        q=mix(q,[236,149,71],.70*near(a-1.727,.018)*sm(cos(v*84),-.1,.57))
        sole=mix([62,33,25],[121,71,44],sm(v,1,.857))
        sole=lum(sole,1-.56*sm(cos(16*t),.49,.91)*sm(v,.938,.96))
        q=mix(q,sole,sm(v,.85,.87))
        q=scale(q,20*near(v-.895,.016)-37*near(v-.861,.009))
        return lum(q,1-.68*ao-.15*sm(v,.62,.19))
    return lum(np.array([62,27,24]),1-.53*ao)
def bake_body(obj,proof):
    global ref,head
    ref=image('concept.png');head=image('head.png')
    attr=bake.surface_bake(obj,obj.data,32 if proof else 126)
    mask=attr[:,:,7]>0
    col=np.zeros((1024,1024,3),dtype='f')
    rnd=np.random.default_rng(41)
    for name,(x0,y0,w,h) in boxes.items():
        j,i=np.where(mask[y0:y0+h,x0:x0+w])
        u=(i+.5)/w;v=(j+.5)/h
        x,y,z,nx,ny,nz,ao=attr[j+y0,i+x0,:7].T
        c=cloth(name,x,y,z,u,v,nx,ny,nz,ao)
        c+=rnd.normal(0,1.48,(len(j),1))
        col[j+y0,i+x0]=np.clip(c,0,255)
    bake.expand(col,mask.copy(),13)
    for quality in range(88,78,-1):
        write(col,'tmp/test.jpg',quality)
        if os.path.getsize('tmp/test.jpg')<258000:break
    print('JPEG quality',quality)
    print('JPEG',os.path.getsize('tmp/test.jpg'))
    im=bpy.data.images.load(os.path.abspath('tmp/test.jpg'),check_existing=False)
    mat=bpy.data.materials.new('body');mat.use_nodes=True;mat.use_backface_culling=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=im
    bs=nodes.get('Principled BSDF')
    mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    nodes.active=tex
    obj.data.materials.append(mat)
