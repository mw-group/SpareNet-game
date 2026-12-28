import numpy as np,bpy,os,math
from sculpt import F,P,V
# Pixel-edge coordinates; keep twelve clear texels between charts
box=dict(face=(6,6,410,304),bang=(422,6,1018,159),mane=(422,171,1018,424),
         tail=(6,316,410,480),crown=(422,436,730,480),neck=(742,436,902,480),
         skirt=(6,492,1018,702),top=(6,714,358,852),bow=(550,864,758,945),
         lining=(556,972,1018,1018))
for n,s in enumerate(['-1','1']):
    def rect(k,x,y,w,h,dx=0,dy=0):
        x+=n*dx;y+=n*dy
        box[k+s]=(x,y,x+w,y+h)
    rect('ear',914,436,46,44,58)
    rect('sleeve',370,714,188,138,200)
    rect('leg',770,714,248,117,0,129)
    rect('curl',6,864,128,154,140)
    rect('palm',286,864,120,43,132)
    for j in range(4):rect('finger'+str(j)+'_',286+33*j,919,21,37,132)
    rect('thumb',286,968,55,50,67)
    rect('sole',420,968,55,50,67)
def uvpx(k,uv):
    x,y,X,Y=box[k]
    if k=='bow':uv=uv[:,::-1]
    return uv*[X-x,Y-y]+[x,y]
def sat(t):return np.clip(t,0,1)
def smooth(t):
    a=sat(t);return a*a*(3-2*a)
def step(a,b,t):return smooth((t-a)/(b-a))
def g(t,c,r):return np.exp(-((t-c)/r)**2)
def ell(x,y,a,b,w,h):return g(x,a,w)*g(y,b,h)
def col(a):return np.array(a,dtype='f')
def vec(t):return np.asarray(t)[...,None]
def mix(a,b,t):
    return a+(np.asarray(b)-a)*vec(sat(t))
def ramp(t,*pairs):
    return np.column_stack([np.interp(t,[p[0] for p in pairs],[p[1][i] for p in pairs]) for i in range(3)])
pi=np.pi; sin=np.sin; cos=np.cos
def project(x,y):
    x=np.array(x)-.5;y=np.array(y)-.5
    i=np.floor(x).astype(int);j=np.floor(y).astype(int)
    return mix(mix(painting[j,i],painting[j,i+1],x-i),mix(painting[j+1,i],painting[j+1,i+1],x-i),y-j)
def loadconcept():
    global painting
    im=bpy.data.images.load(os.path.abspath('concept.png'),check_existing=False)
    ar=np.empty(im.size[1]*im.size[0]*4,'f');im.pixels.foreach_get(ar)
    painting=ar.reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()*255
    bpy.data.images.remove(im)
def streak(t,v):
    # tapering striations in locks, in three scales
    t=t+.016*sin(t*13+v*8)+.006*sin(t*24+v*12)
    f=2*pi*t
    return (cos(f)*6.2+cos(2*f+.9)*3.7+cos(3*f-1)*2+cos(6*f+.3*v)*2.7+
        (sin(11*f+7*v)+cos(14*f)+cos(17*f-4*v))*1.7-
        12*g((t+.25)%1,.5,.051))
def sideburn(z):
    return -69+39*step(160,202,z)+24*step(218,281,z)-7*g(z,188,9)

def facepaint(u,v,x,y,z):
    ax=abs(x)
    # Painting is orthographic in the central region, then wrap the temples
    # round the face with skin glazes instead of stretching the edge of the reference.
    glow=ell(ax,z,0,161,142,117)
    c=mix([228,133,91],[255,220,171],glow)
    c+=vec(g(z,151,91)*10-18*step(90,129,ax))*[.6,.83,.75]
    c=mix(c,[255,142,99],.82*ell(ax,z,77,216,30,23))
    upper=np.interp(ax,[0,13,26,40,53,70,83,92],[87,87,96,112,127,137,149,155])
    lower=np.interp(ax,[0,42,76,95,110],[275,270,254,240,218])
    px=574.2+x
    py=z
    src=project(px,py)
    mask=step(np.maximum(139,upper+1),np.maximum(166,upper+19),z)*step(lower,lower-34,z)*step(96,76,ax)
    mask=np.maximum(mask,step(86,80,ax)*step(165,170,z)*step(199,188,z))
    c=mix(c,src,mask)
    c+=vec(-60*g(v,0,.12)-36*g(ax,111,15)*g(z,191,56))*[.64,1,.85]
    c+=vec(-31*step(240,280,z))*[.62,1,.76]
    h=(ax-34)/35
    dy=z-(126.5-4*h+14*h*h)
    width=5.3-3.95*sat(h)**1.48
    dist=np.hypot(dy,np.maximum(0,np.maximum(34-ax,ax-69)))-width
    c=mix(c,[165,81,69],.22*g(dist,0,3.6))
    brow=mix([80,39,56],[138,76,77],step(.15,-2.6,dist))
    brow+=vec(22*g(dy,-2.45,.99))
    c=mix(c,brow,step(.6,-.58,dist))
    cut=sideburn(z)
    c-=vec(32*g(y,cut,12))
    temple=hair('mane',u,v,x,y,z,x/135,y/149,(160-z)/132)
    c=mix(c,temple,step(-1,1,y-cut))
    return c
def hair(k,u,v,x,y,z,nx,ny,nz):
    ax=abs(x)
    if k=='bang':
        t=abs(u-.5)*2
        # curved ribbons from part to ears
        strand=v-.122*sin(pi*t*1.49)-.053*sin(pi*t*2.9)
        stripe=streak(strand*6.55+.083*sin(30*v+8*t),t)
        c=ramp(v,(0,[207,198,229]),(.19,[221,210,236]),(.41,[198,184,217]),(.63,[185,167,202]),(.81,[159,141,180]),(1,[86,62,99]))
        l=58*g(t,.265+.09*(.7-v),.144)*g(v,.39,.41)+20*g(t,.314,.072)*g(v,.39,.3)+24*g(t,.88,.154)*g(v,.49,.33)
        l+=15*g(strand,.39,.033)*g(t,.28,.31)-30*g(strand,.241,.064)*step(.24,.6,t)
        l-=44*g(t,0,.06)+12*g(v,.98,.04)
        c+=vec(l)*[1.07,1,.76]+vec(stripe)
        blend=np.maximum(step(.69,.974,t),step(.245,.024,v))
        return mix(c,hair('mane',u,v,x,y,z,nx,ny,nz),blend)
    if k in ('mane','crown'):
        # Flow to the nape, softly lighten the crown
        h=(z-23)/251
        f=np.arctan2(x,272-z+.31*(175-y))
        f+=.003*x-.25*sin(x/61)*(h-.1)+.01*cos(z*.053+x*.012)
        stripe=streak(f*3.48,h)
        stripe=stripe*step(252,179,z)+streak(.006*x+.033*z+.004*y,h)*step(172,222,z)*.78
        c=ramp(h,(0,[212,201,233]),(.24,[211,198,224]),(.5,[176,158,194]),(.74,[146,126,166]),(1,[115,93,131]))
        c+=vec(44*g(h,.335+.08*sin(x*.03),.156)+13*nz-11*(abs(nx))**3+stripe)*[1.03,1,.79]
        # Preserve the broad combed fans from the back painting
        xx=ax*(1-.075*step(96,162,ax))
        yy=z+3
        side=np.interp(yy,[22,30,45,65,89,114,143,177,205,237,262,279],[4,52,86,114,137,149,154,149,133,107,65,0])
        wt=step(0,35,side-xx)*step(0,75,y)*step(250,232,z)
        src=project(1585-x*(1-.075*step(96,162,ax)),yy)
        c=mix(c,src+vec(.18*stripe),wt*.94)
        c-=vec(33*ell(x,z,0,251,79,39)+26*step(45,-14,y)*step(64,139,z)+18*g(z,202,30)*step(74,0,y))
        c-=vec(30*ell(y,z,-14,202,32,26))
        c-=vec(24*g(x,0,5)*step(40,-58,y)*step(62,39,z))
        return c
    if k.startswith('curl'):
        t=u+.064*sin(5*v)+.027*sin(10*v)
        c=ramp(v,(0,[105,85,126]),(.15,[162,143,185]),(.34,[209,194,222]),(.42,[218,201,224]),(.65,[158,140,183]),(.844,[163,144,191]),(.92,[197,180,208]),(1,[186,170,204]))
        l=streak(5*t,v)+sin(t*2*pi*2+v*1.8)*6
        l+=38*g(v,.379+.039*sin(t*9),.113)+20*g(v,.94,.062)
        l+=(-ny*16+nx*np.sign(x)*9+nz*13)-9
        return c+vec(l)*[1.1,1,.8]
    if k=='tail':
        t=u-.044*sin(6*v)+.012*sin(8*v+u*16)
        c=ramp(v,(0,[118,95,139]),(.21,[154,132,169]),(.39,[212,198,225]),(.51,[197,180,208]),(.78,[155,136,174]),(.9,[169,150,186]),(1,[208,194,224]))
        c+=vec(34*g(v,.424+.067*sin(12*t),.117)+streak(t*10,v)+ny*16+nz*16-6-17*g(u,.5,.27)*g(v,.18,.12))*[1.07,1,.76]
        c=mix(c,hair('mane',u,v,x,y,z,nx,ny,nz),step(.071,.012,v))
        strap=v+.016*cos(2*pi*u)
        c=mix(c,ramp(strap,(.066,[30,22,58]),(.076,[96,105,161]),(.084,[64,69,119]),(.116,[46,42,91]),(.133,[26,22,47])),step(.057,.07,strap)*step(.145,.132,strap))
        ends=abs((u-.5)*6)
        band=abs(ends-(.26+.65*(v-.16)))-.077
        edge=np.maximum(band,(v-.308+.036*step(-.003,-.079,band))*2)
        c=mix(c,[42,34,62],step(.064,-.014,edge)*step(.105,.17,v))
        c=mix(c,ramp(edge,( -.09,[69,78,142]),(-.035,[75,86,147]),(-.02,[104,107,160]),(0,[26,24,59])),step(.006,-.01,edge)*step(.089,.121,v))
        return c
    if k=='bow':
        q=abs(v-.5)*2
        t=(u-.5)*2
        h=t-.12*np.sign(x)*0+.034*sin(13*q)
        c=ramp(q,(0,[70,79,139]),(.114,[61,66,119]),(.17,[27,24,61]),(.219,[42,41,82]),(.57,[63,72,131]),(.76,[57,65,113]),(.85,[88,99,165]),(.96,[38,32,64]))
        add=35*g(h,-.22,.159)+14*g(h,-.38,.05)-40*g(h,.076,.095)*g(q,.41,.35)-14*g(h,.24,.26)
        add+=18*ell(h,q,-.19,.06,.07,.09)+17*g(h,-.25,.033)
        return c+vec(add+9*ny+11*nz)
    raise ValueError(k)
def spark(c,x,y,w=1):
    x=x/w;y=y/w
    r=np.sqrt(abs(x))+np.sqrt(abs(y)*.78)
    r=r*r
    c=mix(c,[42,29,72],.45*g(r,7,8))
    c=mix(c,[252,176,78],step(13.2,10,r))
    c=mix(c,[255,242,186],step(9,6,r+2*sin(np.arctan2(y,x)*2)))
    return mix(c,[255,248,217],.85*ell(x,y,-.5,-1.2,1.85,2.1))
def garment(k,u,v,x,y,z,nx,ny,nz):
    ax=abs(x)
    if k=='skirt':
        p=(u*10+.5)%1-.5
        t=(p+.019*sin(u*25.13+v*3.2)+.014*sin(u*12.57-v*4.4))*2*pi
        hem=v*195
        c=ramp(v,(0,[66,73,118]),(.064,[79,93,150]),(.24,[98,115,181]),(.62,[103,121,189]),(1,[90,104,165]))
        add=15*cos(t)-10*g(abs(p),.48,.068)+4*sin(t*2+.5)+4*sin(t*3-.35)*g(v,.44,.55)
        add+=g(v,0,.163)*(17*sin(t*3)+11*sin(t*5+.5)-12*cos(4*t)-14*g(v,0,.065))
        add+=7*g(v,.54,.38)*cos(2*pi*u*3)-25*g(u,.5,.18)*g(v,0,.18)
        add-=g(v,0,.38)*(22*g(u,0,.12)+22*g(u,1,.12))
        c+=vec(add+4*nz)*[.91,.96,1.16]
        # embroidered wave panel adapted to the scallop, star-on-the-centre pleats
        ox=p*84
        src=project(574.15+ox, np.clip(594-(1-v)*191-6*(abs(p)*2)**2,489,594))
        mask=step(129,145,hem)
        star=step(.7,.27,abs(sin(pi*2*u)))*step(96,107,hem)*step(134,123,hem)*step(21,14,abs(ox))
        src+=vec(-9*g(abs(p),.5,.063)+3*cos(t)-9*step(.969,1,v))
        c=mix(c,src,np.maximum(mask,star))
        c=spark(c,ox,hem-119,step(.35,.49,abs(sin(pi*2*u)))*.95+.00001)
        c=mix(c,[252,203,134],.9*ell(abs(ox),hem,29,129,1.4,1.55))
        return c
    if k=='top':
        c=ramp(v,(0,[63,69,131]),(.4,[103,119,185]),(.58,[111,129,198]),(.74,[86,101,164]),(.83,[81,96,152]),(1,[49,60,113]))
        c+=vec(8*cos((u-.5)*pi*4)-20*step(46,77,ax)*g(z,361,31)-18*step(5,47,y))
        c+=vec(17*g(v,.882,.039)-19*g(v,.818,.035)+11*g(v,.846,.013)-13*g(v,1,.024))
        # stitched collar with petal points and narrow piping
        arc=(u-.5)*2*pi
        r=abs(arc)
        r=abs(np.arctan2(x,-y))
        d=315+23*g(r,.61,.535)-19*np.exp(-r*7)+9*g(r,pi,.72)
        distance=z-d+.23*np.maximum(ax-44,0)
        seam=step(47,66,ax)*step(397,370,z)
        c=mix(c,ramp(z,(320,[115,128,190]),(345,[93,103,165]),(374,[58,66,125])),seam)
        shadow=step(14,1,distance)
        c=mix(c,[27,30,66],.6*shadow)
        collar=ramp(v,(0,[213,151,116]),(.034,[222,173,142]),(.18,[244,218,192]),(.36,[255,245,223]),(.47,[248,220,189]))
        collar+=vec(10*g(distance,-4,2)-32*g(distance,-1,1.6)-14*g(distance,-5,1.0))
        c=mix(c,collar,step(.8,-.8,distance))
        # crescent clasp
        dx=arc*67;dy=(v-.443)*98
        dd=np.hypot(dx,dy)
        hole=np.hypot(dx-5.6,dy+3.9)
        sdf=np.maximum(dd-14.9,11.8-hole)
        c=mix(c,[40,19,52],.54*step(4,0,sdf-1.3*dy/15))
        gold=ramp(sdf,( -6,[255,212,100]),(-3,[255,218,110]),(-1.7,[255,184,54]),(0,[155,72,30]))
        gold+=vec(75*g(sdf,-2.7,1.25)*step(13,-5,dy+dx))
        c=mix(c,gold,step(.62,-.62,sdf))
        c=spark(c,dx-7,dy+4,.38)
        return c
    if k.startswith('sleeve'):
        t=u*2*pi+pi
        c=ramp(v,(0,[70,84,142]),(.25,[105,121,187]),(.6,[105,122,189]),(.71,[90,105,172]),(.769,[61,70,121]),(.812,[107,124,188]),(.91,[87,102,164]),(.957,[48,55,98]),(1,[37,43,80]))
        shade=17*cos(t)+6*sin(t*2+1)-6*cos(3*t-2*v)
        shade+=sin(5*t+cos(v*11))*5*g(v,.63,.22)-15*g(v,.765,.018)+10*g(v,.80,.019)
        shade+=9*g(v,.488+.05*sin(t+9*v),.059)-11*g(v,.45+.043*sin(t+9*v),.048)
        c+=vec(shade+7*nz)
        line=step(.011,.004,abs(v-.913))
        c=mix(c,[253,213,164],line*.96)
        c+=vec(11*g(v,.807,.009)-16*g(v,.93,.014))
        c=spark(c,(u*4+.5)%1*55-27.5,(v-.85)*190,.76)
        c=mix(c,[255,213,126],.98*g((u*12)%1,.5,.089)*g(v,.851,.011))
        root=ramp(z,(320,[115,128,190]),(345,[93,103,165]),(374,[58,66,125]))
        return mix(c,root,step(.19,0,v))
    if k=='lining':
        return ramp(v,(0,[70,80,137]),(.25,[45,46,85]),(.69,[34,28,62]),(1,[25,21,41]))
    if k.startswith('leg'):
        t=abs(u-.5)*2*pi
        # stocking in shadow, slit of pale stocking under the shoe strap
        c=ramp(v,(0,[39,32,52]),(.17,[63,56,83]),(.31,[122,125,161]),(.413,[145,148,177]),(.57,[164,167,198]),(1,[88,78,106]))
        c+=vec(12*cos(t)+7*cos(2*t)-17*g(v,.445,.033))
        edge=.461+.167*np.exp(-(t/.84)**4)+.009*cos(2*t)
        strap=abs(v-.524+.049*cos(t*1.74))-.038
        d=np.maximum(v-edge,-strap)
        shoe=ramp(v,(.36,[40,32,68]),(.5,[54,50,92]),(.69,[64,58,99]),(.8,[39,31,64]),(.85,[28,21,46]),(.87,[57,48,78]),(.955,[41,32,60]),(1,[31,25,49]))
        shoe+=vec(20*g(d,.02,.012)+10*g(v,.866,.009)-19*g(v,.826,.017)+7*cos(2*t+1))
        shoe+=vec(37*ell(t,v,.17,.704,.41,.036)+57*ell(t,v,.15,.704,.18,.014)+22*ell(t,v,2.12,.66,.14,.128)+14*g(d,.041,.011))
        c-=vec(30*g(d,0,.028))
        c=mix(c,shoe,step(-.007,.007,d))
        # narrow edge of the leather heel counter
        c+=vec((13*g(t,2.31,.033)-8*g(t,2.25,.032))*step(.52,.65,v)*step(.805,.72,v))
        # brass strap stud
        q=np.hypot(y+18,z-653)+step(.5,.39,u)*300
        c=mix(c,[26,15,41],step(12,9,q))
        c=mix(c,ramp(q,(0,[255,185,53]),(4,[240,138,39]),(6,[255,213,122]),(9,[105,55,42])),step(9,8,q))
        c+=vec(104*ell(y,z,-21,650,3.6,2.4)*step(.51,.71,u))
        return c
    if k.startswith('sole'):
        d=np.hypot((u-.5),(v-.5))
        c=ramp(d,(0,[61,44,66]),(.39,[57,40,56]),(.421,[98,65,81]),(.441,[48,27,51]),(.5,[39,28,51]))
        c+=vec(cos((v-.29*abs(u-.5))*pi*23)*9*step(.406,.345,d))
        return c
    if k=='neck':
        return ramp(v,(0,[190,104,78]),(.63,[212,122,84]),(.97,[244,164,116]),(1,[219,135,93]))
    if k.startswith('ear'):
        c=ramp(v,(0,[202,118,88]),(.35,[244,147,104]),(.56,[255,175,128]),(.69,[252,161,114]),(.76,[212,109,84]),(.93,[182,75,49]),(1,[224,110,72]))
        r=np.hypot((y+18+.109*(z-200))/18,(z-200)/21)
        w=step(1.18,.91,r)
        main=hair('mane',u,v,x,y,z,nx,ny,nz)
        main=mix(main,[199,111,80],step(1,-1,y-sideburn(z)))
        detail=c+vec(nz*13+8)
        detail+=vec(23*ell(y,z,-23,206,5,6)+18*ell(y,z,-17,185,8,4))
        return mix(main,detail,w)
    if k.startswith(('palm','thumb','finger')):
        if k.startswith('palm'):v=v*.51
        if k.startswith('finger'):v=.51+v*.49;u=(int(k[6])+u)/4
        q=nx*np.sign(x)
        c=ramp(v,(0,[181,93,71]),(.15,[245,163,114]),(.37,[255,191,132]),(.51,[249,170,120]),(.82,[250,163,110]),(1,[234,137,98]))
        if k.startswith('thumb'):
            c=mix(c,[252,179,130],step(.5,0,v))
            c+=vec(4+11*ell(u,v,.37,.7,.15,.17))
        else:
            c-=vec(31*step(.354,.55,v)*g(v,.596,.311)*g(abs((u*4)%1-.5),.5,.187))
            c+=vec(22*ell((u*4)%1,v,.5,.815,.18,.1))
        return c+vec(13*nz+13*q-7*ny)*[.54,1,1]
    raise ValueError(k)
def occlusion(me,norm):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    tr=BVHTree.FromPolygons(V.tolist(),[f for k,f,u in F],all_triangles=True)
    light=[]
    samplecount=240
    rays=[]
    for j in range(samplecount):
        a=j*2.399963;z=(2*j+1)/samplecount-1;r=math.sqrt(1-z*z)
        rays.append(Vector((r*math.sin(a),r*math.cos(a),z)))
    for p,n in zip(V,norm):
        n=Vector(n)
        org=Vector(p)+n*.002
        shade=weight=0.
        for ray in rays:
            dot=n.dot(ray)
            if dot<=.006:continue
            q=dot*(1+.44*ray.z)
            weight+=q
            d=tr.ray_cast(org,ray,.234)[3]
            if d is not None:shade+=q*(1-d/.234)**1.33
        light.append(shade/max(weight,.01))
    return np.array(light)

def bake(me,ss=2):
    loadconcept()
    rgb=np.zeros((1024,1024,3),np.float32)
    alpha=np.zeros((1024,1024),bool)
    norm=np.array([v.normal[:] for v in me.vertices])
    occ=occlusion(me,norm)
    uvmap=me.uv_layers.new(name='Lune')
    corner=[]
    for k,t,uv in F:
        for x,y in uvpx(k,np.array(uv)):corner.extend([x/1024,1-y/1024])
    uvmap.data.foreach_set('uv',np.array(corner,'f'))
    for k,(x0,y0,x1,y1) in box.items():
        w=x1-x0;h=y1-y0
        grid=np.zeros((h*ss,w*ss,7),'f')
        hits=np.zeros((h*ss,w*ss),np.uint8)
        for name,t,uv in F:
            if name!=k:continue
            uv=np.array(uv); uv=uv if k!='bow' else uv[:,::-1]
            a,b,c=uv*[w*ss,h*ss]-.5
            x,y=np.maximum(0,np.ceil(np.minimum(a,np.minimum(b,c))).astype(int))
            X,Y=np.minimum([w*ss,h*ss],np.floor(np.maximum(a,np.maximum(b,c))).astype(int)+1)
            if x>=X or y>=Y:continue
            yy,xx=np.mgrid[y:Y,x:X]
            bc=np.linalg.inv(np.stack((b-a,c-a)).T)@np.array([xx.ravel()-a[0],yy.ravel()-a[1]])
            m=np.vstack((1-bc[0]-bc[1],bc))
            inside=m.min(axis=0)>=-1.e-7
            ix=xx.ravel()[inside];iy=yy.ravel()[inside]
            grid[iy,ix]=m[:,inside].T@np.column_stack((P[t],norm[t],occ[t]))
            hits[iy,ix]+=1
        yy,xx=np.where(hits>0)
        u=(xx+.5)/(w*ss);v=(yy+.5)/(h*ss)
        if k=='bow':u,v=v,u
        if k=='face':c=facepaint(u,v,*grid[yy,xx,:3].T)
        elif k.startswith(('bow','curl','bang','mane','tail','crown')):c=hair(k,u,v,*grid[yy,xx,:6].T)
        else:c=garment(k,u,v,*grid[yy,xx,:6].T)
        n=grid[yy,xx,3:6]
        occvalue=grid[yy,xx,6]
        ao=np.clip(occvalue,0,.82)**.85
        strength=.37 if k in ('face','neck') else .45
        c*=1-vec(strength*ao)*[.88,1.07,.85]
        if k.startswith(('skirt','top','sleeve')):
            c+=vec(7+7*n[:,2]-3*n[:,1])*[.8,1,1.43]
            weave=sin(u*w*2.3+v*h*1.7)+sin(u*w*2.7-v*h*.9)
            c+=vec(weave*2.4)
        if k.startswith(('ear','thumb','palm','finger')):
            c+=vec(n[:,2]*11)*[.6,1,.75]
        if k.startswith(('tail','bang','mane','curl','crown')):
            c+=vec(7*n[:,2]-2+3.5*n[:,0])*[.8,1,.55]
        # Fine directional tooth, restrained enough to survive miniatures.
        noise=(np.random.default_rng(sum(map(ord,k))).normal(0,1.2,len(u))+sin(u*w*2.4+v*h*1.3)*.93)
        c+=vec(noise)
        rs=np.zeros((h*ss,w*ss,4),'f')
        rs[yy,xx,:3]=c
        rs[yy,xx,3]=1.
        ar=rs.reshape(h,ss,w,ss,4).sum((1,3))
        rgb[y0:y1,x0:x1]=ar[:,:,:3]/np.maximum(ar[:,:,3:],1.)
        alpha[y0:y1,x0:x1]=ar[:,:,3]>0
    global coverage
    coverage=float(np.mean(alpha))
    print('coverage',coverage)
    for i in range(10):
        if alpha.all(): break
        c=np.zeros_like(rgb)
        count=np.zeros_like(alpha,dtype='i')
        for d in [1,-1]:
            for a in [0,1]:
                c+=np.roll(rgb,d,a)
                count+=np.roll(alpha,d,a)
        fill=(~alpha)&(count>0)
        rgb[fill]=c[fill]/count[fill,None]
        alpha[fill]=True
    rgb[~alpha]=[92,87,134]
    rgb=np.clip(rgb/255,0,1)
    im=bpy.data.images.new('Sea Lavender',1024,1024,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(np.dstack((rgb[::-1],np.ones_like(alpha))),np.float32).ravel())
    im.filepath_raw=os.path.abspath('tmp/SeaLavender.jpg');im.file_format='JPEG'
    im.save(quality=98)
    bpy.data.images.remove(im)
    return bpy.data.images.load(os.path.abspath('tmp/SeaLavender.jpg'),check_existing=False)
