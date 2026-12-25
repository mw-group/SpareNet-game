"""Baking in unwrapped space. Painted studies are sampled in separate conforming
charts for cheeks, temples, ears, fringe, crown and occiput. Coordinates in px."""
import os,bpy,numpy as np
from numpy import sin,cos,pi,exp,sqrt,abs,maximum as mx,minimum as mn
from bake import expand
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import model,locks
boxes={'face':(6,6,282,306),'hair':(298,6,524,306),'ear1':(832,6,86,100),'ear-1':(928,6,86,100),
       'occ508':(832,116,86,54),'occ494':(928,116,86,54)}
def sm(a,b,v):
    t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return np.asarray(a)*(1-t)+np.asarray(b)*t
def gauss(x):return exp(-x*x)
def interp(x,arr):
    return np.interp(x,np.linspace(0,1,len(arr)),arr)
def load(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    data=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(data)
    rgb=data.reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()
    bpy.data.images.remove(im)
    return rgb*255
def sample(im,x,y):
    x=np.clip(x,0,im.shape[1]-1.01);y=np.clip(y,0,im.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int);u=x-i;v=y-j
    return mix(mix(im[j,i],im[j,i+1],u),mix(im[j+1,i],im[j+1,i+1],u),v)
def front(x,y):return sample(portrait,x,y)
def design(x,y):return sample(concept,x,y)
def crown(xx,d,t):
    col=locks.brush(xx,d,t)
    # The forelock curls over her forehead. Match the original painted
    # tendril where it meets the skin and fade its roots into the part.
    center=locks.spline(t,[58,88,111,136,170,207,262],[-10,-2,-28,-49,-54,-50,-36])
    radius=locks.spline(t,[58,88,108,136,161,204,262],[6,39,42,38,34,36,22])
    lock=front(496+xx,t)
    mask=sm(radius+17,radius-4,abs(xx-center))*sm(64,102,t)*sm(214,253,d)
    return mix(col,lock,mask)

def tint_skin(col):
    return col*[.997,1.022,1.06]+[1,3,5]
def headpaint(tag,u,v,x,y,z):
    t=(model.headtop-z)/.623;d=(-y-22)/.613;xx=x/.648
    if tag=='face':
        # map narrow cheek plane to the outer part of the study
        fx=xx-np.sign(xx)*mx(0,abs(xx)-132)*.33
        limit=np.interp(t,[0,440,491,524,551,578,600,622,640],[163,162,147,137,121,95,73,41,14])
        fx=496+np.clip(fx,-limit,limit)
        col=front(fx,mn(t,623))
        col=mix(col,front(496+np.clip(fx-496,-118,118),mn(t,510)),sm(142,175,abs(xx))*sm(390,427,t)*sm(500,440,t))
        col=mix(col,front(614+mn(27,mx(0,(fx-617)*.41)),t),sm(617,651,fx)*sm(380,322,t)*sm(213,265,t))
        # temple is painted from the profile, keeping the front eye intact
        sy=t+14
        sx=1325+d*.82
        sx=mx(sx,1369+.08*(t-390))
        sy=mn(sy,545+mx(0,sx-1385)*.53)
        side=front(sx,sy)
        grey=sm(70,20,side[:,0]-side[:,2])*sm(6,45,side[:,1])
        side=mix(side,side*[.67,.26,.18],grey*sm(426,372,sy)*(xx>0))
        # follow the same hairline down to the ear, keeping colour in the jaw shadow
        fac=sm(206,123,d)*sm(70,134,abs(xx))
        fac*=1-sm(515,575,t)
        col=mix(col,front(992-fx,mn(t,548)),sm(405,430,t)*sm(478,458,t)*sm(73,113,xx))
        col=mix(col,side,fac)
        # warm the temple under the chestnut wave
        col=mix(col,col*[.91,.53,.41],(xx>0)*sm(80,126,d)*sm(206,168,d)*sm(382,326,t)*sm(135,80,col[:,1]))
        # Keep the silver strand on her right only
        col=mix(col,col*[.77,.39,.32],sm(124,153,xx)*sm(348,313,t)*sm(172,112,col[:,1]))
        edge=sm(522,586,t)*sm(1,0,(d-90)/134)
        col=mix(col,[186,105,74],edge)
        strand=sm(125,162,xx)*sm(397,331,t)*sm(67,22,col[:,0]-col[:,2])
        col=mix(col,col*[.84,.46,.34],strand)
        chestnut=front(657+(128-d)*.53,288+(t-332)*.89)
        col=mix(col,chestnut,sm(127,163,xx)*sm(188,129,d)*sm(408,371,t))
        col=mix(col,[137,60,34],sm(84,51,d)*sm(405,367,t)*sm(285,335,t)*(xx>0)*.72)
        # A few of the pale hairs in the portrait used to peek out from
        # under the edge of the new lock. Keep just a warm shadow here.
        brow=sm(92,44,col[:,0]-col[:,2])*sm(12,59,col[:,1])*sm(394,362,t)*sm(-53,-85,xx)
        col=mix(col,col*[.78,.38,.21],brow*sm(348,300,t)*sm(0,26,t-232)+brow*sm(-116,-155,xx)*sm(294,355,t))
        # One continuous hairline through the temple on both sides.
        w=abs(xx)+mx(225-d,0)*.54
        left=locks.spline(w,[0,44,77,98,131,172,220,274,301],[178,178,211,247,277,314,349,373,378])
        right=locks.spline(w,[0,44,77,98,131,172,220,274,301],[178,180,189,194,216,256,304,336,355])
        limit=np.where(xx<0,left,right)
        hair=sm(limit+5,limit-8,t)
        forelock=sm(-96,-75,xx)*sm(-12,-24,xx)*sm(205,250,d)
        hair*=1-forelock*sm(160,190,t)
        sel=hair>0
        col=tint_skin(col)
        col[sel]=mix(col[sel],crown(xx[sel],d[sel],t[sel])*.966,hair[sel])
        return col
    if tag.startswith('ear'):
        ey=399+(u-.15)*122
        ex=1259+(1-v)*110+10*sin(u*pi)+9*sm(.68,1,u)
        ey+=15*abs(2*v-1)**2
        ey=mx(ey,429-.17*(ex-1264))
        col=front(ex,ey)
        col=mix(col,[119,49,29],sm(.71,1,v)*.7)
        col=mix(col,[112,46,26],.63*sm(.76,1,u)**2+.49*sm(.22,0,u))
        shade=sm(.28,.01,u)*(1-.36*gauss((v-.6)/.29))
        col=mix(col,[91,29,17],shade)
        col=mix(col,[185,80,52],sm(.36,.06,u)*sm(.64,.95,v))
        col*=1+.15*gauss((v-.54)/.22)[:,None]*sm(.8,1,u)[:,None]
        col=tint_skin(col)
        edge=u-.17+.095*gauss((v-.61)/.31)
        root=crown(xx,d,t)
        return mix(col,root,sm(.095,-.022,edge))
    if tag=='hair' or tag.startswith('occ'):return crown(xx,d,t)
def paint(tag,u,v,x,y,z,nx,ny,nz,ao):
    col=headpaint(tag,u,v,x,y,z)
    if col is None:
        if tag=='coat':col=attire(u,v,x,y,z)
        else:col=limbs(tag,u,v,x,y,z)
        if col is None:col=extras(tag,u,v,x,y,z)
        l=-.49*nx-.4*ny+.83*nz
        a=1.008+.209*l-.55*ao
        if tag=='braid':
            # Exact boundary colour at the nape, across the plait UV split.
            edge=np.asarray(model.V)[model.nape+[model.nape[0]]]
            X,Y,Z=np.array([np.interp(u*10,np.arange(11),line) for line in edge.T])
            cont=locks.brush(X/.648,(-Y-22)/.613,(model.headtop-Z)/.623)
            col=mix(col,cont,sm(.03,.004,v))
            a+=(.95+.103*(-.42*nx-.55*ny+.72*nz)-.48*ao-a)*sm(.077,.024,v)
        if tag=='coat':
            a+=(.001-.113*l+.18*ao)*sm(.2,.168,v)
        if tag.startswith(('hand','mail','thumb','paper','neck')) or tag[0] in 'LR':a=.998+.147*l-.37*ao
        return col*a[:,None]+[2,0,4]
    light=(-.42*nx-.55*ny+.72*nz)
    a=.95+.103*light-.48*ao
    if tag=='face':a=.985+.044*light-.33*ao
    return col*a[:,None]+[2,0,2]
def uvmap(key,uv):
    x,y,w,h=boxes[key]
    return np.array(uv)*[w,h]+[x,y]
def bake(me):
    global concept,portrait,coat
    coat=load("coat.png")
    concept=load('design.png');portrait=load('portrait.png')
    tree=BVHTree.FromPolygons(model.V,model.F,all_triangles=True)
    dirs=[]
    for k in range(96):
        a=2*pi*.61803399*k;z=(k+.5)*2/96-1;r=sqrt(1-z*z)
        dirs.append(Vector((cos(a)*r,sin(a)*r,z)))
    val=[]
    for i,p in enumerate(me.vertices):
        n=p.normal
        occ=tot=0
        origin=Vector(model.V[i])+n*2.2
        for d in dirs:
            weight=d.dot(n)
            if weight<=0:continue
            dist=tree.ray_cast(origin,d,208)[-1]
            if dist:occ+=weight*(1-dist/208)**2
            tot+=weight
        val.append([*model.V[i],*n,occ/max(.001,tot)])
    tex=np.zeros((1024,1024,3),'f')+[106,44,32]
    mask=np.zeros((1024,1024),bool)
    val=np.array(val)
    uv=me.uv_layers.active.data
    loops=np.zeros((len(me.loops),2),'f')
    charts={}
    for i,p in enumerate(me.polygons):
        ids=model.F[i];tag=model.T[i]
        q=uvmap(tag,model.U[i])
        for l in p.loop_indices:loops[l]=q[ids.index(me.loops[l].vertex_index)]
        charts.setdefault(tag,[]).append(i)
    uv.foreach_set('uv',np.ascontiguousarray((loops-[0,1024])/[1024,-1024],dtype='f').ravel())
    for tag,ids in charts.items():
        q=uvmap(tag,np.asarray(model.U)[ids])
        start=np.floor(q.min(1)).astype(int);wh=np.ceil(q.max(1)).astype(int)-start
        size=wh[:,0]*wh[:,1]
        i=np.repeat(np.arange(len(ids)),size)
        loc=np.arange(len(i))-np.repeat(size.cumsum()-size,size)
        x=loc%wh[i,0]+start[i,0];y=loc//wh[i,0]+start[i,1]
        d1=q[:,1]-q[:,0];d2=q[:,2]-q[:,0]
        dx=x+.5-q[i,0,0];dy=y+.5-q[i,0,1]
        det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[i]+1e-18
        u=(dx*d2[i,1]-dy*d2[i,0])/det
        v=(dy*d1[i,0]-dx*d1[i,1])/det
        good=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)
        ix=np.asarray(model.F)[np.array(ids)[i[good]]]
        x=x[good];y=y[good];u=u[good,None];v=v[good,None]
        values=val[ix[:,0]]*(1-u-v)+val[ix[:,1]]*u+val[ix[:,2]]*v
        n=values[:,3:6];n/=np.maximum(1.e-8,np.linalg.norm(n,axis=1)[:,None])
        a,b,w,h=boxes[tag]
        if tag=='hair' or tag.startswith('occ'):
            # Four jittered taps remove moiré from fine strands near the pole.
            D=det[good,None]
            Ne=i[good]
            c=0
            for px,py in ((.13,.37),(-.37,.13),(-.13,-.37),(.37,-.13)):
                du=(px*d2[Ne,1:2]-py*d2[Ne,0:1])/D
                dv=(py*d1[Ne,0:1]-px*d1[Ne,1:2])/D
                sub=values+(val[ix[:,1]]-val[ix[:,0]])*du+(val[ix[:,2]]-val[ix[:,0]])*dv
                c+=paint(tag,(x+.5+px-a)/w,(y+.5+py-b)/h,*sub.T)/4
        else:
            c=paint(tag,(x+.5-a)/w,(y+.5-b)/h,*values.T)
        tex[y,x]=c;mask[y,x]=1
    print('Atlas usage %.2f%%'%(mask.mean()*100))
    return expand(tex,mask,8)
def material(obj,tex,quality=90):
    path=os.path.abspath('tmp/gouache.jpg')
    im=bpy.data.images.new('Gouache',width=1024,height=1024,alpha=True,float_buffer=True)
    rgba=np.ones((1024,1024,4),'f')
    rgb=np.clip(tex[::-1]/255,0,1)
    rgba[:,:,:3]=np.where(rgb>.04045,((rgb+.055)/1.055)**2.4,rgb/12.92)
    im.pixels.foreach_set(rgba.ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    fmt=sc.render.image_settings;fmt.file_format='JPEG';fmt.color_mode='RGB';fmt.quality=quality
    im.save_render(path)
    bpy.data.images.remove(im)
    print('JPEG bytes',os.path.getsize(path))
    im=bpy.data.images.load(path,check_existing=False)
    im.pack()
    m=bpy.data.materials.new('body');m.use_nodes=True
    m.use_backface_culling=True
    tree=m.node_tree
    node=tree.nodes.new('ShaderNodeTexImage')
    node.image=im
    tree.links.new(node.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    tree.nodes.active=node
    obj.data.materials.append(m)
boxes.update({'neck':(832,180,182,63),'coat':(6,322,587,414)})
for i,s in enumerate('LR'):
    x=i*204+603
    boxes.update({'arm'+s:(x,322,192,221),'hand'+s:(x,553,138,74),'thumb'+s:(x+148,553,44,74),'boots'+s:(6+208*i,746,198,271),'sole'+s:(930+i*47,746,37,64),'lining'+s:(832,253+i*32,182,22)})
    for j in range(4):boxes[s+str(j)]=(x+50*j,637,40,70)
boxes.update({'braid':(422,746,156,271),'bag':(588,746,323,153),'mail':(588,909,108,106),'paper':(706,909,108,106),'base':(824,909,91,75)})
def stitch(t,v,rate,wide=1):
    return sm(1.4,.32,abs(v)/wide)*sm(.13,.26,abs(t/rate-np.round(t/rate)))
def attire(u,v,x,y,z):
    # around the coat from placket to back seam
    a=u*2*pi
    front=cos(a)>=0
    f=abs(cos(a));g=sin(a)
    q=v*1000
    r=np.interp(q,[0,31,101,190,214,268,353,366,422,489,640,847,965,1000],[60,67,124,205,141,144,109,115,112,160,236,312,342,342])
    cap=sm(221,190,q)
    hem=sm(680,965,q)
    # flatten the lapels and keep medallions circular
    diff=abs(g)**4
    h=x*np.interp(q,[0,100,194,240,350,430,542,850,965],[.83,.78,.85,.95,.97,.98,.994,1.27,1.3])
    h=h*(1-diff)+r*g*diff
    c=abs(h)/r
    b=q-hem*(68*c**1.8-16)
    b+=cap*sm(105,158,q)*(1-sm(161,189,q))*np.where(front,-14-21*gauss((c-.265)/.24),43*f)
    b+=mx(0,60-q)*.54
    tu=np.where(front,384+h,1152-h)
    b=np.where(v>.965,981-68*c**1.8-(v-.965)*280,b)
    b=mn(b,np.interp(abs(h),[0,95,125,210,270,310,347],[988,986,978,957,939,925,901]))
    b+=sm(148,197,q)*sm(260,226,q)*-9*front
    col=sample(coat,tu,b)
    # turn the side rolls below the gold binding
    s=sm(.38,.01,f)
    side_h=mn(abs(h),r*.87)
    col=mix(col,sample(coat,384+side_h,mn(b,961-55*c)),s)
    col=mix(col,[79,22,31],sm(.964,.981,v))
    col=mix(col,[78,24,32],sm(218,235,col[:,1])*(1-cap)*sm(165,221,q))
    # Ivory fleece. Take only the nap from a clean patch of the painting.
    # A single roll and binding wrap around the neck, including the UV seam.
    border=q-np.where(front,189-8*gauss(h/28)-17*gauss((abs(h)-54)/39),189)
    across=sin(2*a+.35*sin(4*a)+.003*q)
    tu=1154+108*across
    tv=178+20*sin(.054*q+.34*sin(5*a))
    nap=np.clip(sample(coat,tu,tv)[:,1]-181,-14,17)
    fold=q-88+46*g*g-6*cos(3*a)
    rear=sm(.18,-.72,cos(a))
    texture=.88*nap+2.4*sin(13*a+2*cos(.07*q))+1.8*sin(22*a-.09*q)
    texture+=4.9*gauss((q-34)/14)-10*gauss(q/10)
    texture+=rear*(11*gauss((fold+13)/12)-29*gauss(fold/8)-14*gauss((fold-9)/17))
    texture+=6*gauss((border+23)/8)-8*gauss((border+14)/4)
    fleece=np.array([234.,213.,174.])+texture[:,None]*[.82,.96,1.18]
    # Keep the fitted inner collar where it emerges between the lapels.
    bib=sample(coat,384+h,32+.78*q)
    tail=np.interp(q,[0,42,81,111,138,167,180],[76,81,62,44,25,7,0])
    inner=front*sm(.34,.77,f)*sm(202,146,bib[:,1])*sm(tail+9,tail-6,abs(h))*sm(174,161,q)
    fleece=mix(fleece,bib*[1.11,1.05,1.04],inner)
    piping=mix([143,71,25],[251,176,73],gauss((border+8.7)/6))
    piping+=gauss((border+9.7)/1.9)[:,None]*[9,34,49]
    piping=mix(piping,[84,32,19],sm(-4.3,.3,border))
    collar=mix(fleece,piping,sm(-15,-11,border))
    under=design(299+10*g,612+q*.34)*(.49+.49*sm(0,45,border))[:,None]
    col=mix(col,under,mx(sm(.83,.52,f),1.-front)*sm(175,192,q)*sm(291,248,q))
    col=mix(col,under,sm(173,190,q)*sm(225,201,q)*sm(71,100,abs(h)))
    col*=np.stack([1.12+.12*gauss((q-480)/380),1.04+.1*gauss((q-540)/400),1.1+.27*gauss((q-581)/409)],1)
    col=mix(col,collar,sm(5,0,border))
    # cross-body leather. Stitching, punched holes and burnished edges
    arc=pi-a
    fd=(x-(-97+.447*(1129-z)))*.9
    zd=954-116*arc+11*arc**2+5*arc**3
    bd=(z-zd)*.8
    dist=np.where((a<1.12)|(a>1.57*pi),fd,bd)
    on=sm(61,26,abs(dist))*sm(179,208,q)*sm(650,611,q)
    on*=np.where(cos(a)>.51,sm(828,855,z),sm(715,754,z))
    col*=1-.44*on[:,None]
    strap=design(345+np.clip(dist*.45,-10,10)+8*sin(z*.023),559+23*cos(z*.093))
    strap*=.94
    strap=mix(strap,[65,26,21],sm(13,18,abs(dist))*.9)
    strap=mix(strap,[236,154,84],gauss((abs(dist)-16)/1.48)*.83)
    strap=mix(strap,[254,199,124],stitch(z+.34*dist,abs(dist)-12,12,1)*.9)
    punch=gauss(dist/3)*gauss(((z+13)%41-20.5)/2.8)*sm(930,884,z)
    strap=mix(strap,[54,20,15],punch)
    col=mix(col,strap,on*sm(22,18,abs(dist)))
    # punched strap keeper
    qx=abs(dist);qy=abs(z-927-dist*.42)
    lip=mx(qx-19,qy-11)
    col=mix(col,[60,23,15],sm(10,4,lip)*on)
    col=mix(col,[140,72,38],sm(5,1,lip)*on)
    col=mix(col,[248,170,81],gauss((lip-1)/2)*on)
    # a bramble with three small dry thorns curled around the rose stem
    for i in range(3):
        px=[179,192,141][i];py=[913,946,897][i]
        dx=384+h-px;dy=b-py;s=1 if i!=2 else -1
        thorn=sm(-3,0,dx*s)*sm(18,14,dx*s)*sm(8,4,abs(dy+.7*dx*s)+.37*dx*s)
        col=mix(col,[117,52,26],thorn*front)
        col=mix(col,[237,160,85],thorn*front*sm(1,-4,dy+.56*dx*s))
    return col
def limbs(tag,u,v,x,y,z):
    a=2*pi*u
    if tag.startswith('arm'):
        # material follows rolled cuff edge and elbow creases
        q=v*415
        angle=a-.42*sin(v*9)-v*.5
        cusp=12*cos(a)+3*sin(a*3)
        col=design(288+11*sin(a*2+v*5),643+38*cos(2*a-v*4))
        col*=np.array([1.06,.93,1.05])
        f=sin(a*4+sin(9*v))*.05+sin(7*a-8*v)*.044
        for h,w,r in [(147,15,-.12),(168,10,.1),(192,11,-.13),(202,6,.1),(254,11,-.14),(274,6,.09)]:
            f+=r*gauss((q-h+cusp*sin(h*.18))/w)
        col*=1+f[:,None]
        seam=sin(a-.2)*64
        col*=1-(gauss(seam/3)*.32*sm(.3,.82,cos(a)))[:,None]
        col=mix(col,[217,117,86],stitch(q,seam-4,11,1.1)*sm(.3,.82,cos(a))*.69)
        col*=1-.19*gauss(q/24)[:,None]
        cuff=design(113+13*sin(a*3.1+v*8),490+11*cos(a+v*7))
        cuff=mix(cuff,[77,16,33],.27)*[1.25,1.02,1.22]
        cuff*=1+(.08*cos(a*3)+.14*gauss((q-365)/14)-.43*gauss((q-393)/24))[:,None]
        col=mix(col,cuff,sm(270,278,q))
        edge=q-286+2.8*cos(a*2)
        col=mix(col,[76,23,20],gauss((edge-6)/5)*.95)
        col=mix(col,[201,119,53],sm(6,4,abs(edge)))
        col=mix(col,[255,206,109],gauss((edge+1.8)/2.2))
        col=mix(col,[255,161,100],stitch(a*63,q-366,12,1.25)*.75)
        dx=((u-.845+.5)%1-.5)*405;dy=q-334
        button=sample(coat,334+1.54*dx,214+dy*1.54)
        col=mix(col,button,sm(18,15,sqrt(dx*dx+dy*dy)))
        return col
    if tag.startswith('boot'):
        q=v*1000
        g=sin(a);c=cos(a)
        col=design(208+15*sin(a*3+q*.006),777-24*cos(a*.2+q*.016))*[.96,1.13,1.46]
        col*=1+(.097*cos(a*4+v*7)+.08*sin(a*2)-.46*gauss((q-102)/75))[:,None]
        col=mix(col,[190,105,93],stitch(q,g*54-46,16,1.1)*sm(.1,-.3,c)*.76)
        # Bring the welt and leather together around a laced tongue
        b=np.interp(q,[336,382,440,563,645,746,817,892,928,1000],[826,833,848,888,916,937,954,978,986,1003])
        width=np.interp(b,[826,850,888,916,937,958,975,1000],[37,35,31,39,50,54,59,64])
        h=width*g
        front=design(219+h,b)
        side=design(218+h,mn(974,b))
        leather=design(1182+12*cos(2*a+b*.2),mn(971,b))
        side=mix(side,leather,sm(.68,.3,c))
        side=mix(side,design(1178+g*31,b),sm(-.44,-.85,c))
        boot=mix(side,front,sm(.38,.78,c))
        boot=mix(boot,leather,sm(111,158,boot[:,1])*sm(.78,.32,c))
        boot=mix(boot,design(708+g*12,mn(975,b)),sm(122,172,boot[:,1])*sm(.87,.31,c))
        boot=mix(boot,leather,sm(135,177,boot[:,1]))
        boot=mix(boot,design(721+g*8,mn(972,b)),sm(.82,.41,c)*sm(898,941,b)*sm(-.87,-.5,c))
        # Orthographic second study, the flank runs from the backstay to the toe.
        sx=np.interp(y,[-248,-217,-165,-110,-57,-18,40,80],[843,828,802,771,734,712,682,671])
        sy=np.interp(z,[41,99,134,152,179,218,276],[976,953,941,925,904,876,837])
        sx=mn(sx,np.interp(sy,[830,884,920,936,950,972],[722,726,745,789,817,828]))
        flank=design(sx,sy)
        flank=mix(flank,[91,38,24],sm(157,199,flank[:,1]))
        boot=mix(boot,flank,sm(.8,.38,c)*sm(-.98,-.72,c)*sm(814,861,b))
        seam=y+102-.16*(z-131)
        boot=mix(boot,[65,25,16],gauss(seam/4)*.56)
        boot=mix(boot,[229,137,81],stitch(z,seam+5,12,1.5)*.79)
        boot=mix(boot,[72,35,28],sm(980,983,b))
        boot=mix(boot,[178,88,43],gauss((b-982)/1.7)*.87)
        boot=mix(boot,[255,181,103],stitch(a*84,b-976,15,1)*.93)
        boot*=1+(.09*sin(3*a)+.085*cos(a*2+b*.11)+.07*sin(a*4+b*.14)-.28*gauss((b-829)/5))[:,None]
        col=mix(col,boot,sm(348,354,q))
        return col
    if tag.startswith('sole'):return np.tile([61,27,23],(len(v),1))
    if tag.startswith('lining'):return np.tile([70,22,37],(len(v),1))
    if tag=='neck':
        col=np.tile([238,159,112],(len(x),1))
        return mix(col,[249,183,139],sm(.25,.72,v))*(1-.19*gauss((v-.14)/.24)-.14*gauss((v-.995)/.15))[:,None]
    if tag.startswith('hand') or tag.startswith('thumb') or tag[0] in 'LR':
        skin=np.tile([249,168,124.],(len(x),1))
        if tag.startswith('hand'):
            skin*=(1-.26*gauss(v/.25)+.059*cos(a*2+v)+.09*gauss((v-.7)/.14))[:,None]
            crease=(v-.55-.13*sin(a*1.6))
            skin=mix(skin,[181,83,48],sm(.1,-.84,cos(a))*gauss(crease/.033)*.37)
            skin=mix(skin,[253,132,102],gauss((v-.83)/.19)*(.28+.17*cos(6*a)))
        else:
            skin=mix(skin,[239,136,99],sm(.56,1,v)*.71)
            skin=mix(skin,[255,190,133],gauss((v-.35)/.24)*.5)
            skin*=1-(.04*gauss((v-.5)/.08)+.08*gauss((v-.1)/.11)+.065*sin(a*2))[:,None]
            nail=sm(1.27,.83,(((v-.764)/.126)**4+((u-.25)/.112)**4)**.25)
            skin=mix(skin,[255,208,173],nail*.81)
            skin=mix(skin,[243,157,111],.33*sm(.25,.03,v))
        return skin
def extras(tag,u,v,x,y,z):
    a=u*2*pi
    if tag=='braid':
        # pin the large overlapping lobes and the red tie to the swept sections
        yy=np.interp(v*450,[0,35,73,104,132,156,181,207,229,249,276,298,312,322,343,366,399,421,440,450],
                      [175,193,215,234,251,265,281,302,320,336,350,366,381,394,415,435,461,477,487,492])
        xx=np.interp(yy,[175,205,225,247,276,301,323,343,361,380,398,413,437,455,475,492],[233,227,221,211,213,210,196,199,207,208,209,209,207,205,206,192])
        w=np.interp(yy,[175,205,226,250,278,304,326,345,362,385,405,421,445,462,481,492],[17,28,28,35,36,31,28,31,24,15,13,13,20,24,14,5])
        col=design(xx+w*.90*sin(a),yy)
        safe=design(xx+w*.45*sin(a),yy)
        col=mix(col,safe,sm(.62,.97,abs(sin(a)))*sm(213,271,yy))
        col=mix(col,safe,sm(.46,.94,abs(sin(a)))*sm(270,230,yy))
        col=mix(col,[78,24,14],sm(174,207,col[:,1])*.84)
        col*=1-(.24*abs(sin(a))**6+.17*sm(-.25,-.75,cos(a)))[:,None]
        return locks.connect(u,v,col*[1.12,1.08,1.09])
    if tag=='bag':
        q=np.interp(v,[.109,.176,.445,.55,.64,.916,1],[496,505,558,570,580,617,626])
        h=sin(a)
        b=cos(a)
        front=design(398+41*h+.15*(q-542),q-5*h*h-3*h)
        side=design(356+4*cos(a*4)+.08*(q-552),q+3)
        flap=mix(front,side,sm(.63,.16,b))
        rear=design(371+19*h,604+14*cos(a*2+v*3))
        flap=mix(flap,rear,sm(-.18,-.65,b))
        flap=mix(flap,[241,166,88],stitch(v*216,(abs(h)-.947)*139,12,1.2))
        flap=mix(flap,[119,54,29],sm(159,206,flap[:,1]))
        return flap*[1.09,1.11,1.1]
    if tag in ('mail','paper'):
        dx=x-91;dy=y+184-.215*(z-685)
        X=(dx*cos(.39)+dy*sin(.39))/.89
        Y=z-.132*X
        pink=sm(-3,5,X)
        flap=np.where(X<0,812+.16*(X+35)+.62*abs(X+35),788-.23*(X-36)+.62*abs(X-36))
        col=mix([251,224,168],[244,147,144],pink)
        col=mix(col,[149,61,40],.63*gauss((Y-flap+1)/2)+.17*gauss((Y-flap+4)/5))
        col=mix(col,[255,249,202],.62*gauss((Y-flap-2)/1.6))
        col=mix(col,[113,41,24],.49*gauss(X/2.2))
        col=mix(col,[152,38,41],sm(7,5,sqrt((X+35)**2+(Y-813)**2)))
        return col*(.63+.37*sm(761,783,Y))[:,None]
    if tag.startswith('rim'):
        val=92+16*sin(4*pi*u)+4*sin(32*v)+21*sm(.19,.24,u%(.25))
        col=val[:,None]*[1.19,.63,.356]
        col=mix(col,[243,169,91],stitch(v*86,((u+.024)%.25-.06)*98,12,1.5))
        col=mix(col,[73,25,20],gauss((v-.737)/.061))
        return mix(col,[239,163,79],gauss((v-.743)/.039))
    if tag=='fold':return mix([255,238,188],[255,183,156],sm(.4,.56,u))
    return np.tile([126,60,29],(len(v),1))
boxes.update({'rim0':(926,864,87,69),'rim6':(926,942,87,70),'tab0':(928,819,32,26),'tab6':(969,819,32,26),
              'fold':(824,994,92,22)})
