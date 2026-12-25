"""Gouache atlas. Paint in portrait, profile, and local garment coordinates.
Bake vertex AO, interpolated normals and location to chart space first."""
import bpy,numpy as np,os,math,random
from numpy import pi, sin, cos, exp, sqrt, abs, minimum as mn, maximum as mx, interp, clip
import bake
def savepic(p,path,q=95):
    h,w=p.shape[:2]
    a=np.ones((h,w,4),dtype='f');a[:,:,:3]=clip(p[::-1,:,:3],0,1)
    im=bpy.data.images.new('Orlo',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='JPEG' if path.endswith('jpg') else 'PNG'
    im.save(quality=q)
    bpy.data.images.remove(im)
def loadpic(file):
    im=bpy.data.images.load(os.path.abspath(file),check_existing=False)
    w,h=im.size
    a=np.empty(w*h*4,'f');im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1,:,:3].copy()*255
def arrange(boxes):
    # non-overlapping guillotine-free rectangle placement. allow rotations
    gen=random.Random(757)
    for trial in range(400):
        rect=[(0,0,1024,1024)];out={}
        keys=sorted(boxes,key=lambda k:-np.prod(boxes[k])**.5*(1+gen.random()*min(1,.02*trial)))
        for key in keys:
            options=[]
            for r in rect:
                x,y,w,h=r
                for rotate in (False,True):
                    a,b=boxes[key][::(-1 if rotate else 1)]
                    a+=10;b+=10
                    if a<=w and b<=h:
                        score=[min(w-a,h-b),y+b,w*h-a*b,max(w-a,h-b)][trial%4]
                        options.append((score,y+b,x,a,b,rotate,y))
            if not options:break
            _,_,x,a,b,rot,y=min(options)
            out[key]=(x+5,y+5,a-10,b-10,rot)
            pieces=[]
            for i,j,w,h in rect:
                if x>=i+w or i>=x+a or y>=j+h or j>=y+b:pieces.append((i,j,w,h));continue
                if i<x:pieces.append((i,j,x-i,h))
                if j<y:pieces.append((i,j,w,y-j))
                if i+w>x+a:pieces.append((x+a,j,i+w-x-a,h))
                if j+h>y+b:pieces.append((i,y+b,w,j+h-y-b))
            rect=[r for r in set(pieces) if not any(r!=s and r[0]>=s[0] and r[1]>=s[1] and r[0]+r[2]<=s[0]+s[2] and r[1]+r[3]<=s[1]+s[3] for s in pieces)]
        if len(out)==len(boxes):return out
    raise ValueError('Overfull atlas')
def sample(a,x,y):
    x=clip(x,0,a.shape[1]-1.001);y=clip(y,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[:,None];v=(y-j)[:,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def S(x,a,b):
    u=clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def mix(a,b,t):
    return np.asarray(a)+(np.asarray(b)-np.asarray(a))*np.asarray(t)[...,None]
def C(a):return np.asarray(a)[...,None]
def G(x,w):return exp(-(x/w)**2)
def rgb(x,y,z):return np.stack([x,y,z],-1)
def skin(c):
    return c*[.89,.98,1.07]+[1,1,4]
def filaments(p,t):
    # Broken glints along the lock. Larger shadow groups survive the smaller mip.
    a=p+1.5*sin(4*t+.072*p)+.8*cos(t*8+.14*p)
    faceted=8*sin(.163*a)+5.5*cos(.34*a+2*sin(3*t+.05*a))
    strands=5*sin(.77*a+sin(.19*a))+3.5*cos(1.24*a)+2*sin(2.37*a+.3)
    bristle=G(sin(.39*a+.5*sin(.12*a)),.18)
    return faceted+strands+(16*bristle-3)*(.6+.4*cos(11*t+.3*a))

def silver(b,h,q,sun,occ):
    # Follow the ridge in the side portrait over the ear. Shift the
    # projection at the temples so the highlights turn onto the front.
    y=b+.34*(abs(q)-206)*S(b,1230,1080)
    start=1021+7*G(h-445,76)-14*G(h-505,29)
    xx=1106+.745*(y-start)
    xx=mx(1101+4*sin(h*.041),xx)
    # A patch bounded by two curves (cap and helix) keeps the brushwork
    # travelling at the same speed across the crown and lower turns.
    top=interp(b,[1010,1056,1110,1162,1225,1290,1350],[231,266,279,311,343,356,359])
    cap=269+.568*(xx-1106)
    helix=interp(xx,[1102,1125,1154,1172,1204,1236,1252,1277,1299,1342],[503,489,451,426,417,420,429,446,546,560])
    low=interp(b,[1010,1056,1080,1110,1160,1225,1260,1290,1350],[523,515,491,483,472,484,512,600,582])
    d=(h-top)/(low-top)
    yy=cap+(helix-cap)*d
    yy=mn(yy,helix+4)
    c=sample(grainref,mn(xx,1351),yy)
    c+=C(10*S(b,1195,1270)*S(h,477,410))
    c+=C(filaments(sqrt(((y-1215)*.8)**2+(h-299)**2),b/180)*.45)
    # A second projection from the front keeps the fluting on the
    # outer corners of the white locks visible in silhouette.
    h0=interp(h,[275,337,384,419,457,478],[291,338,373,397,427,437])
    x0=interp(h0,[291,337,374,402,428,437],[610,624,641,648,639,635])
    x0-=mx(0,(interp(h,[275,337,384,419,457,478],[213,230,262,281,270,254])-abs(q))*.67)
    bright=sample(grainref,clip(x0,582,644),mn(h0,425))
    c=mix(c,bright,.64*S(abs(q),219,258)*S(b,1180,1097)*S(h,465,427))
    c=c*C(.965+.068*sun-.20*occ)
    # Roll under the crown at the nape, breaking the edge into short curls.
    j=np.arctan2(abs(q),b-1190)*219+14*sin((h-413)*.028)+6*sin(h*.039+q*.036)
    val=filaments(j,h/102)+17*cos(j*.078)-20*G(sin(j*.041+1.41),.32)-46*S(h,465,640)
    val+=16*sun-54*occ-14*S(h,440,525)-11
    back=[250,225,205]+C(val)*[.94,1.02,1.1]
    return mix(c,back,mx(S(b,1270,1348),S(abs(q),218,153)*S(b,1220,1302)))

def hair_edge(b,h):
    # Pointed white sideburn wrapping forward, then a low curl above the ear.
    border=interp(b,[980,1005,1024,1047,1079,1094,1128,1171,1194,1230,1262,1290],
                    [506,525,522,513,492,476,478,473,472,481,512,589])
    return border+3*sin(b*.25)+2*sin(b*.57)

def chin(q,h,sun,occ):
    # Shared colour field on both sides of the beard's root.
    k=G(q,47)*G(h-638,42)
    key=143+21*k-29*S(h,647,710)+13*sun+4*sin(q*.47+h*.26)
    c=rgb(key,.58*key-8,.35*key-5)
    return c*C(1-.24*occ)
def render(name,u,v,attr):
    x,y,z,nx,ny,nz,occ=attr[:,:7].T
    x=x*1000;y=y*1000;z=z*1000
    a=2*pi*(u-.5)
    N=mx(.001,sqrt(nx*nx+ny*ny+nz*nz));nx=nx/N;ny=ny/N;nz=nz/N
    sun=clip(.72*nz-.46*nx-.52*ny,-1,1)
    light=.84+.22*sun-.46*occ+.075*nx**4
    q=x/.77;h=(1890-z)/.77;b=y/.77+1220
    if name=='face':
        f=abs(u-.5)*28
        # frontal landmarks levelled about the nose and lips
        d=h+3*np.sign(q)*G(h-400,83)
        center=interp(d,[185,300,390,500,610,700],[393,394,395,402,403,404])
        xx=center+q+np.sign(q)*4*G(abs(q)-84,42)*G(d-390,38)
        d=d-8*G(d-390,38)*G(abs(q)-86,42)
        front=sample(port,xx,mx(d,186+.00233*q*q))
        # soften the very outside of the lid, warm the iris
        lid=S(abs(q),129,150)*G(d-403,16)
        front=mix(front,sample(port,xx,425+d*.012),lid*.86)
        # use clear skin from below the moustache behind its silhouette
        t=S(d,502+.19*abs(q),517+.16*abs(q))*S(abs(q),40,62)
        recess=sample(port,1074+22*cos(q/36),clip(d,500,598))
        front=mix(front,recess,t*S(d,644,620))
        # chin, underside of whiskers and growth at the chin
        edge=S(d,600,645)*S(abs(q),73,94)
        front=mix(front,recess,edge)
        whisk=S(d,515,551)*S(d,614,591)*S(abs(q),11,28)
        front=mix(front,recess,whisk*S(abs(q),75,60))
        front=mix(front,recess,S(d,651,701)*S(abs(q),15,30))
        front=mix(front,recess,S(d,520,604)*S(abs(q),132,145))
        front=mix(front,recess, S(d,523,560)*S(abs(q),158,176))
        front=mix(front,recess,S(abs(q),119,154)*S(d,491,539))
        front=mix(front,recess,S(abs(q),38,57)*S(d,540,570)*S(d,614,597))
        # side projection with registration along the orbital rim, cheek and mandible
        sx=interp(f,[3,4,5,6,7,8,9],[1003,1022,1045,1072,1106,1141,1190])
        sy=h+S(h,310,446)*S(h,620,480)*8
        side=sample(port,sx,clip(sy,210+mx(0,sx-1030)*.49,612))
        face=mix(front,side,S(f,4.86,5.99))
        face=mix(face, sample(port,1053+q*.06,477+12*cos(d*.029)),S(d,553,617)*S(f,4.1,6.55)*.84)
        face=mix(face,[119,60,41],S(h,625,705)*S(f,1.1,4.8))
        # shy smile that stays legible in the lower mips
        smile=h-(614-.0068*q*q)
        face=mix(face,[218,124,82],.69*G(smile-10,8)*G(q,29)*S(f,2.9,1.7))
        face=mix(face,[66,25,16],.95*G(smile,4.35)*S(abs(q),62,35)*S(f,3.1,1.7))
        # Continue the oblique cheek across the mandible. The cheekbone
        # details above and the smile at centre retain their original paint.
        jaw=sample(grainref,interp(f,[2,4,5,6,7,8,9],[1018,1030,1049,1078,1117,1131,1135]),
                  547+(h-548)*.89)
        face=mix(face,jaw,.68*S(h,511,560)*S(f,2.35,4.29)*S(f,8.8,6.9)*S(h,665,595))
        face=skin(face)
        # A soft swept hairline with two wisps in front of each ear
        hair=silver(b,h,q,sun,occ)
        sideburn=6.73-.37*G(h-353,66)-.41*G(h-511,27)+.018*sin(h*.13)
        edge=hair_edge(b,h)
        wisp=S(f,sideburn-.094,sideburn+.091)*S(h,edge+6,edge-8)*S(f,8.7,8.2)
        nape=S(f,10.39,11.07)*S(h,642+7*sin(f*3.8),621+7*sin(f*3.8))
        face=face*C(1-.29*occ-.13*S(h,253,184))
        # Cast the moustache softly onto the cheek and under the lip.
        face*=C(1-.25*G(abs(q)-92,46)*G(h-591,55)*S(f,6,3))
        face*=C(1-.26*G(f-sideburn+.16,.23)*S(h,548,498))
        face=mix(face,chin(q,h,sun,occ),S(f,3.47,1.94)*S(h,624,641))
        face=mix(face,[112,56,33],S(f,3.1,2.1)*S(f,1.15,1.98)*G(h-566,27))
        return mix(face,hair,mx(nape,wisp))
    if name=='cap':
        # Inverse of the cap chart density adjustment.
        a=2*pi*np.sign(u-.5)*interp(abs(u-.5),[0,.120,.165,.33,.5],[0,.0416667,.0833333,.25,.5])
        # royal indigo wool, worn bullion binding
        blue=sample(port,273+25*sin(a*4)+11*sin(v*13),86+12*cos(v*22+sin(a)))
        blue=blue*[.75,1.04,1.54]+[3,10,26]
        blue=mix(blue,[42,42,91],.35)
        band=sample(port,489+17*cos(3*a),interp(v,[0,.05,.10,.26,.32,.36],[178,164,151,116,102,90])+.002*(101+17*cos(3*a))**2)
        # Six shaped panels, seam piping and a row of running stitch.
        panel=cos(a*3+.11*sin(v*9))
        blue+=C((7*G(panel-.10,.087)-17*G(panel,.065)+4*sin(a*6.)) * S(v,1,.79))
        blue+=C((14*G(v-.71,.082)-8*G(v-.67,.024))*S(v,.97,.84))
        blue+=C(G(v-.426,.009)*S(cos(59*a),-.32,.4))*[51,54,63]
        band+=C(G(v-.12,.012)*S(cos(a*68),-.37,.24))*[16,34,35]
        c=mix(blue,band,S(v,.36,.34))
        c=mix(c,[26,18,39],.47*G(v-.366,.021))
        emblem=sample(port,388+q,mx(14,h-4+.001*q*q))
        c=mix(c,emblem,S(abs(a),.34,.21)*S(v,.84,.55))
        return c*C(.93+.15*sun-.18*occ)
    if name.startswith('ear'):
        # Concentric folds around the opening of the ear
        ex=(u-.5)*2;ey=(v-.5)*2
        radius=sqrt(ex*ex+ey*ey)
        px=ex-.23*ey
        py=ey
        col=sample(port,1206+px*78,509+py*96)
        col=mix(col,[162,78,43],S(radius,.631,.77))
        col+=C(22*G(radius-.645,.075)-13*G(radius-.46,.052))
        col=mix(col,[145,71,44],S(radius,.77,.99))
        ear=skin(col)*C(.97+.14*sun-.31*occ)
        back=S(radius,.745,.963)
        ear+=C(back*(17*G(radius-.86,.046)+15*G(h-543,41)-16*G(h-487,33)))
        edge=hair_edge(b,h)
        tuft=mx(S(h,edge+6,edge-8),S(b,1273,1299)*S(h,618,554))
        return mix(ear,silver(b,h,q,sun,occ),S(radius,.85,.95)*tuft*S(abs(q),246,200))
    if name.startswith('wave'):
        return silver(b,h,q,sun,occ)
    if name.startswith('mou'):
        # Traverse the painted tuft on an arc normal to the direction of
        # growth. The returns are shaded with warm light from the chin.
        t=[0,.10,.19,.32,.51,.68,.83,.94,1]
        tx=interp(v,t,[429,435,445,471,499,513,507,494,494])
        ty=interp(v,t,[566,565,564,576,606,650,693,728,748])
        r=interp(v,t,[6,16,24,28,25,18,11,7,4])
        angle=interp(v,t,[.27,.26,.31,.56,1.,1.55,1.94,1.64,1.2])
        f=a+.13*sin(7*v)
        skew=r*sin(f)
        c=sample(grainref,tx+skew*sin(angle),ty-skew*cos(angle))
        # Keep the chestnut lip and the paper outside the loaded brush.
        # On the return, carry the same comb marks into the warm shadow.
        safe=S(c[:,1],137,193)*S(c[:,2],248,228)
        guide=sample(grainref,514+14*sin(f),624-6*cos(f)+35*v)
        c=mix(guide,c,safe)
        c=mx(c,[202,171,145])
        # Combed strands with a few marked partings that survive 512 px.
        phase=a+.32*v+.17*sin(5*v+a)
        val=filaments(33*f,v)*.94+9*sin(5*phase+2)
        val+=14*sin(13*phase+.78)+8*cos(20*phase+1.6)
        val+=20*G(sin(5*phase+1.1),.32)-9
        val+=18*G(f-.39,.44)-16*G(f+.64,.17)+9*G(v-.35+.09*sin(a),.14)
        val+=15*sun-33*occ-18-14*G(v,.145)+11*cos(a)+11*S(v,.77,1.)
        # At the soft end of the lock the streaks coalesce before
        # the last few triangles converge to a point.
        c+=C(val)*[.96,1,1.04]
        c=mix(c,[225,196,175],.90*S(v,.834,.98))
        # Darken the roots and break the line along the lip into hairs.
        # The return tucks into the cheek in a crescent.
        feather=.005+.029*sin(4*a)+.014*sin(13*a+.8)+.157*G(abs(a)-2.81,.65)
        return mix([112,56,33],c,S(v,feather-.034,feather+.097))
    if name=='beard':
        # strands arc with the taper
        ty=clip(h,645,972)
        tx=interp(ty,[673,725,779,820,863,900,950,972],[405,404,401,404,410,407,382,381])
        r=interp(ty,[673,725,779,820,863,900,950,972],[35,58,50,33,23,19,9,6])
        c=sample(port,tx+r*sin(a),ty)
        t=abs(q)
        edge=638+.66*t+4*sin(1.2*q)+4*sin(.33*q)+40*S(abs(a),.94,2.6)
        c=c*C(.96+.14*sun-.27*occ-.06*G(h-674,24))
        return mix(chin(q,h,sun,occ),c,S(h,edge-3,edge+23)*S(v,.015,.121))
    return clothes(name,u,v,x,y,z,nx,ny,nz,occ,light,sun)
def material(obj,boxes):
    global port,art,grainref
    grainref=loadpic("silver.png")
    port=loadpic('portrait.png');art=loadpic('concept.png')
    m=obj.data;layout=arrange(boxes)
    xy=np.array([l.uv[:] for l in m.uv_layers.active.data])
    for p,i in zip(m.polygons,m.attributes['cloth'].data):
        x,y,w,h,r=layout[list(boxes)[i.value]]
        sel=slice(p.loop_start,p.loop_start+3)
        if r:xy[sel]=xy[sel,::-1]
        xy[sel]=xy[sel]*[w,h]+[x,y]
    m.uv_layers.active.data.foreach_set('uv',np.array((xy-[0,1024])/[1024,-1024],dtype='f').ravel())
    m.update()
    attr=bake.surface_bake(obj,m,samples=100)
    atlas=np.zeros((1024,1024,3),'f')
    rng=np.random.default_rng(562)
    for key,(x,y,w,h,r) in layout.items():
        data=attr[y:y+h,x:x+w]
        j,i=np.where(data[:,:,7]>0)
        u=(i+.5)/w;v=(j+.5)/h
        if r:u,v=v,u
        c=render(key,u,v,data[j,i])
        # subtle tooth of dry pigment
        noise=rng.normal(size=len(i))*1.77+1.3*sin(i*.89+j*1.3+sin(j*.28)+sin(i*.62))
        atlas[y+j,x+i]=c+C(noise)
    atlas=bake.expand(atlas,attr[:,:,7]>.5,9)
    for quality in [95,93,92,91,90,89,87,85,83,81]:
        savepic(atlas/255,'tmp/orlo.jpg',quality)
        print('JPEG',quality,os.path.getsize('tmp/orlo.jpg'))
        if os.path.getsize('tmp/orlo.jpg')<=259900:break
    im=bpy.data.images.load(os.path.abspath('tmp/orlo.jpg'),check_existing=False)
    im.pack()
    mat=bpy.data.materials.new('body');mat.use_nodes=True
    mat.use_backface_culling=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
    tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    tree.nodes.active=tex
    m.materials.append(mat)
    return mat

def clothes(name,u,v,x,y,z,nx,ny,nz,occ,light,sun):
    a=2*pi*(u-.5)
    t=abs(a)
    grain=sin(x*.5+sin(y*.31)+cos(z*.41))+sin(z*.37+x*.22+sin(z*.19+y*.13))+.5*cos(.91*y-.62*z)
    def stripe(c,d,width,f=1):
        q=abs(d)/width
        c=mix(c,[33,13,21],.63*G(q-1,.29))
        k=clip(.99-.14*d/width+.24*G(q-.67,.13)-.31*S(q,.84,1.02)+.017*grain,.3,1.4)
        gold=rgb(253*k,174*k**1.65,53*k**2.6)
        return mix(c,gold*C((.91+.17*sun-.22*occ)*f),S(q,1.09,.9))
    def stitch(c,d,s,intensity=.85):
        # interrupted thread, with the indentation underneath
        m=G(d,1.22)*S(cos(s*2*pi),-.53,.21)
        c=mix(c,[17,8,18],G(d-.74,1.8)*.58)
        return mix(c,[245,194,119],intensity*m)
    def medal(c,xx,yy,r,flame=False):
        h=xx/r;k=yy/r;R=sqrt(h*h+k*k)
        c=mix(c,[13,8,19],G(sqrt(h*h+(k-.32)**2),1.18)*.92)
        g=1-.31*k-.18*h+.14*G(R-.73,.07)-.23*S(R,.79,1)+.025*grain
        button=rgb(239*g,152*mx(g,0)**1.6,39*g*g)
        button=mix(button,[255,251,186],G(h+.28,.33)*G(k+.42,.21))
        button+=C(G(R-.83,.084)*34)
        if flame:
            icon=sample(art,325+13*h,267+13*k)
            button=mix(button,icon,S(R,.97,.78))
        return mix(c,button,S(R,1.09,.92))
    def wool(folds=0):
        diffuse=clip(light+.065*grain*.24+folds,0,1.45)
        c=mix([17,13,37],[53,65,135],clip(diffuse**1.24-.23,0,1.3))
        edge=mx(nx,0)**4
        c+=C(.48*G(sun-.84,.22)+edge*.28)*[24,32,60]
        c+=C(occ)*[14,1,0]
        return c
    if name=='neck':
        return rgb(175+43*sun,91+34*sun,63+22*sun)*C(.94-.53*occ-.23*(1-v)-.23*G(v-.9,.17))
    if name=='coat':
        # narrow folds, kick pleat, falling away at the waist
        phase=9*a+.49*sin(7*v+2*a)+.19*sin(16*v-a)
        folds=.092*sin(phase)-.18*G(cos(phase*.5),.24)+.06*cos(2*phase)+.035*cos(13*a-4*v)
        c=wool(folds*(.5+.65*v))
        c*=C(.71+.29*S(v,.02,.21))
        ax=abs(x)
        c=stitch(c,(t-pi)*53+2,v*50,.62)
        c=stitch(c,(t-1.8)*62,v*52,.54)
        # slit edges turn inwards and catch firelight
        spread=35*S(v,.32,1.09)+4*S(v,.40,.56)
        d=ax-spread
        lining=rgb(255-63*G(d,11),155+44*v-76*G(d,19),26+54*v-39*G(d,24))
        lining*=C(.56+.5*S(v,.48,.95))
        c=mix(c,lining,S(d,3,-1)*S(t,.88,.6)*S(v,.37,.47))
        c=stripe(c,(v-.947)*850,18)
        c=stitch(c,(v-.918)*370,a*16)
        placket=mix(stripe(c,d,7),stripe(c,x-7,6.5),S(v,.44,.366))
        c=mix(c,placket,S(t,1.28,.95))
        c=mix(c,stitch(c,(d-14)*.57,v*45),S(t,.93,.67))
        for h in [965,866,765]:
            c=mix(c,medal(c,ax-37,h-z,16),S(t,1.2,.90))
        c=mix(c,[54,23,30],S(v,.968,.99)*.82)
        return c
    if name=='mantle':
        w=sin(8*a+1.2*v)
        folds=(.098*w+.08*cos(16*a-.81*v)-.18*G(w+.82,.35))*S(v,.13,.8)
        band=abs(x)-(84*(1-S(v,.06,.727))**.81)
        c=wool(folds-.26*G(band-21,10)*S(t,1.5,.89)+.2*G(band-34,9)*S(t,1.5,.92))
        c*=C(1-.31*G(v-.18,.06))
        c=stripe(c,(v-.84)*350,11)
        c=stitch(c,(v-.788)*161,a*15)
        edge=stripe(c,band,9)
        c=mix(c,edge,S(v,.795,.675)*S(t,1.51,.93))
        c=mix(c,medal(c,x,1142-z,36,True),S(t,.71,.43))
        # back badge follows the curve of the raised shoulder cape
        bx=1218-x*.475;by=265-(z-1132)*.668
        embroidery=sample(art,bx,by)
        motif=S(abs(bx-1218),73,67)*S(by,187,197)*S(by,334,324)*S(t,2.22,2.47)
        border=clip((embroidery[:,0]-embroidery[:,2]+9)/88,0,1)*motif
        c=mix(c,embroidery*C(1+.09*sun),border)
        return c*C(1-.45*S(v,.894,.982))
    if name.startswith('sleeve'):
        f=.08*sin(a*5+4*v)+.11*G(v-.46+.023*sin(a*2),.04)-.18*G(v-.40+.03*sin(a*2),.024)
        c=wool(f)*C(.72+.28*S(v,0,.4))
        c=stitch(c,a*31-52,v*21,.59)
        for v0 in [.73,.852]:
            c=stripe(c,(v-v0)*311,10)
        c=stitch(c,(v-.927)*174,a*8)
        return c*C(.54+.46*S(v,1,.953))
    if name.startswith('boot'):
        # hand-burnished oxblood, creases, toe and sewn welts
        s=.83+.31*sun-.4*occ+.16*cos(a*3+3*v)+.04*grain
        c=rgb(103*s**1.3,54*s**1.5,41*s**1.32)
        c+=C(G(v-.683,.07)*G(a+.23,.78))*[67,51,21]
        c*=C(1-.33*G(v-.448,.039)-.25*G(v-.54+.021*cos(a*3),.021)+.09*G(v-.506,.025))
        c=mix(c,[35,22,30],S(v,.222,.163))
        c+=C(G(v-.25,.07))*[21,10,4]
        c=stitch(c,(v-.362)*168,a*7)
        c+=C(19*G(v-.393,.013)+10*G(v-.225,.017))
        c=stitch(c,(v-.753)*159,a*9)
        c=stitch(c,(t-1.27-.14*sin(8*v))*23,v*17,.6)
        c=c*C(1+.29*G(v-.788,.014))
        sole=mix([32,20,29],[82,53,45],clip(light-.17+grain*.03,0,1))
        sole*=C(1-.39*G(cos(14*a),.2)*S(v,.86,.93))
        return mix(c,sole,S(v,.788,.803))
    if name.startswith(('palm','finger','thumb')):
        c=rgb(176+53*sun,92+47*sun,58+40*sun)
        c*=C(.98-.46*occ)
        if name.startswith('palm'):
            c*=C(.71+.29*S(v,.0,.44))
            c+=C(G(v-.88,.1)*(cos(a*8)+.45))*[9,7,4]
            c+=C((6*sin(a*9+v*3)+3*sin(a*16-v*4))*G(v-.68,.22))
            c=mix(c,[95,37,26],G(v-.71-.059*sin(a*2),.019)*G(a+1.82,.83)*.4)
        else:
            c*=C(1-.18*G(v-.43-.025*cos(a),.036)-.11*G(v-.716,.029)+.088*G(v-.36,.045))
            c=mix(c,[231,154,111],G(v-.79,.12)*G(a-1.03,.78)*.84)
        return c
    if name=='sole':return np.zeros((len(u),3))+[67,33,19]
    if name=='pole':
        shine=G(nx+.48,.21)+.38*G(nx-.73,.092)
        spec=37*shine+43*sun
        c=rgb(107+spec,55+.78*spec,31+.49*spec)+C(5*sin(9*a+sin(.015*z))+grain*1.24)
        k=.81+.29*sun+.46*shine+.029*grain+.10*G(t-.82,.11)
        brass=rgb(222*k,128*k**1.6,38*k**2.3)
        c=mix(c,brass,mx(S(z,87,72),S(z,1730,1740)))
        for d,r in [(31,9),(88,9),(244,9),(679,15),(1102,11),(1587,12),(1740,12),(1830,10),(1911,13)]:
            c=stripe(c,z-d,r,.78+.39*shine)
        c+=C(G(z-1885,96)*S(nx,-.23,.93))*[96,61,15]
        return c
    if name=='lantern':
        # Curved spun brass with a warm reflection from the burner.
        shine=G(nx+.49,.23)+.32*G(nx-.74,.10)
        rim=.14*G(ny,.3)
        k=.78+.27*sun+.48*shine+.031*grain+rim+.105*cos(a*8+.36)
        k*=1-.38*G(v-.013,.037)-.21*G(v-.243,.023)-.34*G(v-.885,.029)
        brass=rgb(229*k,132*k**1.66,42*k**2.15)
        c=brass.copy()
        c=mix(c,brass*[.84,.76,.84],S(v,.099,.113)*S(v,.266,.229))
        for d,r in [(.073,.019),(.283,.027),(.815,.036),(.947,.016)]:
            c=stripe(c,(v-d)*324,r*324,.79+.42*shine)
        bounce=G(v-.37,.057)+G(v-.751,.04)
        c+=C(bounce)*[111,77,12]
        # The flame is seen through the two opposite panes. Paint a softer,
        # partial reflection on the narrow side panes under the brass eaves.
        xx=np.mod(u*4+.5,1)*2-1
        yy=(z-1823)/130
        d=abs(xx)
        aura=G(d,.8)*G(yy-.4,.58)
        glass=mix([194,72,11],[255,184,36],aura*1.14)
        glass+=C(G(d-.74,.06)*G(yy-.57,.24))*[27,41,38]
        glass*=C(1-.43*G(yy-.98,.086)-.25*G(yy,.036))
        f=xx+.19*sin(yy*7.1)-.07
        rad=interp(yy,[.04,.09,.17,.3,.43,.57,.72,.83,.95],[0,.21,.38,.49,.44,.31,.19,.093,0])
        fire=S(abs(f),rad+.053,rad-.038)*S(yy,.012,.084)*S(yy,.97,.92)
        amber=mix([255,241,82],[255,255,223],G(f,.285)*G(yy-.34,.39)*1.25)
        amber+=C(G(f-.14,.13)*G(yy-.36,.25))*[8,21,33]
        reflection=G(xx+.17,.65)*G(yy-.37,.52)
        side=cos(2*a)<0
        glass=mix(glass,amber,np.where(side,reflection*.72,fire))
        glass+=C(G(yy-.12,.07)*G(xx,.65))*[72,39,8]
        glass=mix(glass,brass*[.94,.86,.86],S(d,.874,.956))
        return mix(c,glass,S(v,.381,.4)*S(v,.752,.726))
    raise ValueError(name)
