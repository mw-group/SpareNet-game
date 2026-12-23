"""Bake projected gouache, directionally brushed vine skin and soft occlusion."""
import math,os,bpy,numpy as np
from math import pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sprig as m
from bake import expand

def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
def cv(x):return np.asarray(x)[...,None]
def mix(x,y,a):
    return np.asarray(x)+(np.asarray(y)-np.asarray(x))*cv(a)
def ss(x,lo=0.,hi=1.):
    u=np.clip((x-lo)/(hi-lo),0,1)
    return u*u*(3-2*u)
def gauss(x,r):return np.exp(-(x/r)**2)
def sample(im,x,y):
    x=np.clip(x-.5,0,im.shape[1]-1.0001);y=np.clip(y-.5,0,im.shape[0]-1.0001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(im[j,i],im[j,i+1],x-i),mix(im[j+1,i],im[j+1,i+1],x-i),y-j)
def load(path):
    im=bpy.data.images.load(os.path.abspath(path))
    w,h=im.size
    p=np.empty(w*h*4,'f');im.pixels.foreach_get(p)
    return p.reshape(h,w,4)[::-1,:,:3].copy()*255

def tooth(a,b):
    # variable pressure brush, short broken bristle lines
    v=b+.46*np.sin(3*a+b*.83)+.35*np.sin(5*a-.12*b)
    return (3*np.sin(3*v+np.cos(a*4)) + 3*np.cos(v*.93+a*2)+1.6*np.sin(v*7+a*3)+
            1.7*np.sin(10*v+np.cos(a*8))+2.5*np.sin(.37*v+a*.75))

def coils(t,v):
    h=v*206
    u=t*206
    phase=h+.22*u+32*np.sin(u*.014+np.sin(h*.009))+10*np.sin(.029*u+h*.035)
    # massive alternating diagonal coils
    q=phase/63
    frac=q-np.floor(q)
    flag=(np.floor(q)%3)
    dark=mix([41,15,40],[68,16,39],flag*.5)
    bright=mix([115,44,88],[184,52,74],flag*.5)
    lit=ss(v,-1.2,.7)
    hue=mix(dark,bright,np.sin(pi*frac)**.78*(.38+lit*.56))
    accent=gauss(frac-.71,.11)*(.58+.41*np.sin(u*.044+phase*.05))
    return hue+cv(accent*lit)*[49,36,24]+cv(tooth(u/42,phase*.62))*[1,.75,.66]+cv(gauss(frac-.92,.024))*[15,6,4]

def swirl(col,t,v):
    # scumbling across the joins between the two orthographic paintings
    a=np.abs(t)
    x=(a-1.54)*210
    h=v*206
    def stroke(pic,y,wide,alpha,low,high):
        q=(h-y)/wide
        w=1-np.abs(q)
        stripe=ss(q,-1,.55)*ss(q,1,.55)
        value=(np.clip(w,0,1)**.51+.36*stripe)*.77
        inside=mix(low,high,value)
        inside+=cv(gauss(q-.53,.11)*(.42+.34*np.cos(x*.043+h*.01)))*[38,28,23]
        inside+=cv(gauss(q-.90,.04))*[20,10,7]
        inside+=cv(tooth(x*.03,(h-y)*.85))*[1.3,.76,.68]
        shadow=1-.36*gauss(w,.33)*alpha
        return mix(pic*cv(shadow),inside,alpha*ss(w,-.06,.08))
    upper=ss(a,.68,1.21)*ss(a,2.51,1.91)
    col=stroke(col,145-.55*x+9*np.sin(.027*x),28,upper,[62,18,43],[160,56,100])
    col=stroke(col,-36-.16*x+33*np.cos(x*.018+1.8),37,ss(a,.85,1.27)*ss(a,2.38,1.8),[43,12,39],[123,38,67])
    col=stroke(col,53-.41*x+13*np.cos(x*.024+.5),29,upper,[62,15,40],[186,57,81])
    col=stroke(col,-122+.37*x+10*np.cos(x*.035),28,ss(a,.9,1.3)*ss(a,2.7,1.82),[45,15,36],[133,44,59])
    return col

def head(xy,p,n,ao,im):
    t,v=xy.T
    t=(t+pi)%(2*pi)-pi
    h=np.abs(t)
    off=np.cos(v)*np.sin(t)
    fx=344+217*off-10*off**2
    y=486-206*np.sin(v)
    bx=1438-off*213
    c=coils(t%(2*pi),v)
    # unroll the two paintings toward the temples. Keep the sprout and thorn
    # silhouettes out of the projections, including the turn under the chin.
    original,revision=im
    # Match the raised brow to the relief, then let the lower coil turn
    # back into the earlier painting. Both views use the same amber rims.
    X=fx-344
    raised=(19*gauss(X,48)+3*ss(X,0,65)-3*gauss(X+74,34))*gauss(y-391,44)
    f=sample(revision,fx-3.1,y-6-raised)
    f=mix(f,sample(original,fx,y),ss(y,551,596))
    # Tuck the envelope down by a few brush widths below the thorns.
    band=ss(bx,1260,1340)*ss(bx,1660,1570)*ss(y,288,362)*ss(y,626,539)
    by=y-band*(17+25*ss(y,500,384)*ss(bx,1430,1510))
    bx=bx+band*(22+.06*(bx-1450))
    b=mix(sample(revision,bx,by),sample(original,bx,by),ss(by,326,351))
    u=ss(h,1.43,1.04)*ss(v,1.28,.93)*ss(v,-1.44,-1.09)
    u*=ss(np.hypot((fx-155)*.81,y-375),47,77)
    u*=ss(np.hypot((fx-455)*.79,y-303),36,65)
    u*=ss(np.hypot(fx-555,y-392),38,64)
    u*=ss(np.hypot(fx-258,y-270),25,50)
    w=ss(h,1.72,2.08)*ss(v,1.42,1.04)*ss(v,-1.44,-1.04)
    for x0,y0,r in [(1235,387,52),(1319,300,41),(1645,388,44),(1531,265,36)]:
        w*=ss(np.hypot(bx-x0,y-y0),r,r+30)
    u*=ss(f[:,1],142,102)+ss(np.hypot(fx-345,y-478),159,120)*ss(f[:,1],102,142)
    # for the angled corner keep all the cream and the seal
    bmask=(bx>1368)&(bx<1604)&(by>338)&(by<541)&(by>436-.58*(bx-1378))
    bmask&=(bx<1549+.39*(by-345))
    w*=np.where((by<359)&(bx>1560),0.,1.)
    w*=np.where(bmask,1,ss(b[:,1],140,102))
    w=np.where(bmask, np.maximum(w,ss(h,1.97,2.17)*ss(v,.97,.77)),w)
    f=f*[1.06,1.045,1.055]
    # more hot honey at the eye, reflected fire beneath the sockets
    eye=np.minimum(np.hypot((fx-424)*1.06,y-471),np.hypot((fx-264)*1.06,y-477))
    gold=ss(eye,58,47)*ss(f[:,1],48,145)
    f=f+cv(gold)*[14,22,19]+cv(gauss(eye,65))*[12,3,0]
    glint=np.minimum(np.hypot(fx-259,y-449),np.hypot(fx-429.5,y-439))
    f=mix(f,[255,251,210],ss(glint,10,6))
    f+=cv(gauss(glint,13))*[25,16,6]
    # A short uncertain line, pinched up on one side and trembling in the middle.
    lip=y-541-.012*X**2-1.95*np.cos(X*.235)+.067*X
    pout=gauss(lip,4.3)*ss(abs(X),37,28)
    f=mix(f,[25,7,29],.89*pout)
    f+=cv(gauss(lip-5.5,2.6)*gauss(X,21))*[37,18,21]
    col=mix(mix(c,f,u),b*[1.06,1.03,1.04],w)
    col=swirl(col,t,v)
    # Keep the reflected plum light on the shadow side
    side=1-np.maximum(u,w)
    light=ss(np.sum(n*[-.52,-.28,.82],axis=1),-.62,.85)
    col*=cv(1+side*(light-.55)*.54)
    col+=cv(side*ss(v,.16,1.3))*[15,5,10]
    # A plum glaze softens busy brushwork at the broad foot of each prickle.
    # Work in object space so the colour follows the curve over the UV cuts.
    for name,edge in m.joins.items():
        if not name.startswith('thorn'):continue
        mid=m.P[[m.remap[k] for k in edge]].mean(0)
        dist=np.linalg.norm(p-mid,axis=1)
        glaze=mix([82,28,64],[156,55,85],light)
        col=mix(col,glaze,ss(dist,96,43)*.67)
    # Ground the stem in pooled colour.
    col*=cv(1-.39*ss(v,1.13,1.42))
    return col*cv(1-.89*ao)

def insertion(tag,v,p,n,ao,im):
    # Continue the grain of the body onto each new shoot. Carry the
    # angular parameters across the seam on the back of the seed.
    edge=np.array([m.src[k] for k in m.joins[tag]])
    edge=np.vstack((edge,edge[0]))
    edge[:,0]=np.unwrap(edge[:,0])
    a=v*(len(edge)-1)
    i=np.clip(a.astype(int),0,len(edge)-2)
    uv=mix(edge[i],edge[i+1],a-i)
    return head(uv,p,n,ao,im)

def colour(tag,xy,p,n,ao,im):
    n=norm(n)
    if tag in ['face','nape']:return head(xy,p,n,ao,im)
    u,v=xy.T
    x,y,z=p.T
    # top left key, broad sky bounce and a cooler narrow rim
    light=np.sum(n*norm(np.array([-.54,-.49,.81])),axis=1)
    rim=ss(np.sum(n*norm(np.array([.89,.47,.3])),axis=1),.6,.98)
    l=ss(light,-.85,.92)
    spec=ss(light,.76,1)**3
    shade=(1-ao*.8)
    if tag.startswith('arm') or tag=='stem':
        # bundled twisting fibres
        arm=tag!='stem'
        a=u*(12 if arm else 3)
        w=v*2*pi+u*(4.5 if arm else 1.7)+.14*np.sin(a*1.8)
        b=np.sin(w*3+a*.29+np.sin(2*w+a*.72)*.49)
        hue=ss(np.sin(w*2+.6),-.85,.85)
        depth=ss(b,-.94,.64)
        col=mix([50,15,40],[148,40,69],l)+cv(depth)*[16,6,10]+cv(hue)*[20,2,-3]
        col+=cv(tooth(a,w*8))*[1.15,.85,.9]
        col+=cv(spec*(.6+.4*depth))*[63,48,39]+cv(rim)*[33,19,25]
        col-=cv(gauss(b+.99,.09))*[26,9,11]
        col+=cv(gauss(b-.77,.16)*ss(l,.45,.88))*[35,18,13]
        col+=cv(gauss(b-.36,.061)*ss(l,.35,.9))*[18,8,6]
        col*=cv(.78+.22*ss(u,0,.16))
        if arm:
            t=ss(u+.008*b,.77,.89)
            c=mix([149,58,20],[255,183,44],l)+cv(depth)*[11,9,4]+cv(np.maximum(rim,spec))*[50,53,45]+cv(tooth(a,w*7))
            c+=cv(ss(u,.89,1))*[26,26,9]
            col=mix(col,c,t)
        else:
            col=mix(col,mix([83,57,18],[170,142,24],l),ss(u,.29,1))
    if tag.startswith('thorn'):
        base=insertion(tag,v,p,n,ao,im)
        w=v*2*pi
        grain=np.sin(w*5+1.7*u)+.55*np.sin(w*11+2*u)
        t=u+.017*grain
        plum=mix([70,22,54],[162,58,92],l)
        gold=mix([156,72,22],[255,177,37],l)
        gold+=cv(ss(u,.37,.89))*[24,28,10]+cv(spec)*[41,50,72]+cv(rim)*[28,37,13]
        gold+=cv(gauss(light-.94,.047))*[39,41,36]
        col=mix(plum,gold,ss(t,.056,.535))
        col+=cv(grain)*[6,5,3]+cv(tooth(u*3,w*7))*[1,.85,.65]
        col+=cv(gauss(light-.86,.068)*ss(t,.05,.47))*[24,20,11]
        col+=cv(gauss(light-.962,.036)*ss(t,.15,.62))*[39,38,31]
        return mix(base,col*cv(shade),ss(u,0,.205))
    if tag.startswith('leaf'):
        # central fold, graduated side veins, fine glancing light
        a=v*2*pi-pi*.20
        b=-np.cos(a);f=np.abs(b)
        vein=f+.045*np.sin(u*9)
        ar=u-.122*f-.038*f*f
        flow=np.sin(ar*16+np.cos(5*a))
        dark=mix([24,64,33],[78,111,20],ss(u,.08,.86))
        bright=mix([95,158,24],[207,217,48],ss(u,.02,.83))
        col=mix(dark,bright,l*.88+.12*ss(flow,-1,1))
        col+=cv(gauss(vein,.064)*(1-u*.62))*[74,46,11]
        d=(ar*5.4+.2)%1
        col+=cv(gauss(d-.51,.078)*ss(f,.03,.22)*ss(f,1,.8))*[31,20,7]
        col-=cv(gauss(d-.38,.12))*[13,11,4]
        col-=cv(gauss(vein-.10,.12))*[27,18,5]
        col+=cv(f**10)*[33,22,6]+cv(spec)*[32,35,28]
        col+=cv(tooth(u*5,ar*69+3*b))*[1.2,1.1,.42]
        col+=cv(rim)*[17,27,8]
    if tag.startswith(('foot','sole')):
        col=root_paint(p,l,rim,spec)
    col*=cv(shade)
    if tag in m.joins:
        depth=.32 if tag=='stem' else (.092 if tag.startswith('arm') else .197)
        where=u<depth
        base=insertion(tag,v[where],p[where],n[where],ao[where],im)
        col[where]=mix(base,col[where],ss(u[where],0,depth))
    return col

def root_paint(p,light,rim,spec):
    x,y,z=p.T
    side=np.sign(x)
    X,Y,theta,t=m.root_frame(p)
    # Cut across the main twists with a second, darker set running under
    # them. Keep the transverse ridges broad enough for the walk cycle.
    def fibre(q,depth,width):
        # Signed distance across an individual strand and a tapered stroke.
        a=q%(2*pi)-pi
        f=a/pi
        r=(1-abs(f)).clip(0,1)
        crown=np.sqrt(r)*(.42+.58*light)
        sun=gauss(f-.25,.34)*(.36+.64*light)
        shadow=gauss(abs(f)-.94,.12)
        mark=tooth(depth,f*width+.86*np.sin(depth*1.94+f*2))
        pic=mix([40,15,26],[124,55,28],crown)
        pic+=cv(sun)*[39,24,13]+cv(f)*[10,6,2]
        pic-=cv(shadow)*[20,12,5]
        pic+=cv(mark)*[1.67,1.15,.63]
        pic+=cv(gauss(f-.45,.071)*ss(mark,-6,6))*[53,36,13]
        pic-=cv(gauss(f+.36,.084)*ss(mark,-6,4))*[26,13,6]
        pic+=cv(np.sin(f*14+.7*np.sin(depth*2+f*4))*crown)*[15,10,6]
        return pic
    cross=4*theta-z*.044+.8+.39*np.sin(theta*2+.055*z)
    heart=fibre(cross+pi,z*.037+side*.7,12)
    main=t+.082*np.sin(.063*z+theta)+.055*np.sin(5*theta+side)
    arch=np.cos(2*main)
    wrap=fibre(4.77*np.arcsin(np.sin(2*main))*.5+pi,z*.051,13)
    heart*=cv(1-.57*ss(arch,-.63,.21))
    wrap+=cv(gauss(arch-.59,.12)*light)*[19,14,8]
    wrap+=cv(gauss(arch-.99,.21))*[15,7,4]
    col=mix(heart,wrap,ss(arch,.12,.31))
    col+=cv(spec)*[36,29,14]+cv(rim)*[21,12,8]
    col=mix(col,[63,20,45],ss(z,120,222)*.68)
    col*=cv(.69+.31*ss(z,13,65))
    # A root curling in on itself over compacted soil. A single projection
    # spans the sole and the underside of the turning root.
    u=X+6*side
    v=Y+3
    a=np.arctan2(v,u)
    r=np.hypot(u,v)
    rad=r+2.9*np.sin(3*a-.039*r)+1.8*np.cos(5*a+.043*r)
    curl=rad*.135-a+side*.34
    ridge=ss(np.cos(curl),-.96,.64)
    wood=mix([46,21,24],[109,55,30],ridge*(.93-.17*np.sin(a)))
    wood+=cv(gauss(np.sin(curl)-.72,.24)*ridge)*[33,20,10]
    wood+=cv(np.sin(3*curl+np.sin(a)*.8))*[10,5,2]
    wood+=cv(tooth(r*.038,curl*3))*[1.35,.91,.53]
    wood=mix([63,28,17],wood,ss(r,0,15))
    col=mix(col,wood,ss(r,84,62)*ss(z,28,11))
    # Clinging flecks, some pale dry crumbs against the damp brown.
    def specks(A,B,scale):
        A=A/scale;B=B/scale
        def jitter(n):
            return np.mod(np.sin(np.floor(A)*57.32+np.floor(B)*15.53+n)*21847.,1.)
        du=A%1-.5+.37*(jitter(1)-.5)
        dv=B%1-.5+.34*(jitter(4)-.5)
        size=.11+.21*jitter(3)
        dot=np.hypot(du,dv)/size
        return ss(dot,1.25,.76)*ss(jitter(7),.55,.86),ss(dot,1.62,.7)
    A=X+.36*Y+.67*z
    B=Y-.57*X+.47*z
    dry,loam=specks(A,B,18)
    grains,grit=specks(A+B*.22,B-A*.37,9)
    mud=ss(z,121,39)*(.76+.22*np.sin(.12*Y+.07*X))
    col=mix(col,[43,21,16],(loam*.42+grit*.31)*mud)
    col+=cv(mud*(dry+grains*.52))*[101,75,39]
    return col

def bake(obj,fast=False):
    im=load('concept.png'),load('revision.png')
    mesh=obj.data
    pos=m.P
    ids=np.array([p.vertices[:] for p in mesh.polygons])
    normals=np.array([v.normal[:] for v in mesh.vertices])
    tree=BVHTree.FromPolygons(pos,ids,all_triangles=True)
    dirs=[]
    count=44 if fast else 160
    for i in range(count):
        a=2*pi*i*.61803399;z=(i+.5)*2/count-1;r=math.sqrt(1-z*z)
        dirs.append(Vector((math.cos(a)*r,math.sin(a)*r,z)))
    occ=[]
    for point,normal in zip(pos,normals):
        p=Vector(point);n=Vector(normal)
        val=total=0
        for d in dirs:
            c=n.dot(d)
            if c<.01:continue
            hit,_,_,dist=tree.ray_cast(p+n*2,d,176)
            total+=c
            if hit:val+=c*(1-dist/176)**2
        occ.append(val/total)
    vert=np.column_stack((pos,normals,occ))
    uv=np.array([l.uv[:] for l in mesh.uv_layers.active.data]).reshape(-1,3,2)*[512,-512]+[0,512]
    params=np.array([a.vector[:] for a in mesh.attributes['param'].data]).reshape(-1,3,2)
    idx=np.array([t.value for t in mesh.attributes['cloth'].data])
    scale=1 if fast else 3
    size=512*scale
    pix=np.zeros((size,size,3),'f');mask=np.zeros((size,size),bool)
    # supersample the colour in each triangle
    for k,tag in enumerate(m.boxes):
        tx=[];ty=[];vals=[]
        for j in np.flatnonzero(idx==k):
            t=uv[j]*scale
            x0,y0=np.floor(t.min(0)).astype(int)
            x1,y1=np.ceil(t.max(0)).astype(int)
            y,x=np.mgrid[y0:y1,x0:x1]
            inv=np.linalg.inv(np.vstack((t.T,np.ones(3))))
            w=inv@np.stack((x.ravel()+.5,y.ravel()+.5,np.ones(x.size)))
            ok=w.min(0)>-1.e-8
            tx.append(x.ravel()[ok]);ty.append(y.ravel()[ok])
            vals.append(w[:,ok].T@np.column_stack((params[j],vert[ids[j]])))
        v=np.concatenate(vals)
        x=np.concatenate(tx);y=np.concatenate(ty)
        pix[y,x]=colour(tag,v[:,:2],v[:,2:5],v[:,5:8],v[:,8],im)
        mask[y,x]=True
    # pull boundaries into the mip gutter
    if scale>1:
        hits=mask.reshape(512,scale,512,scale).sum((1,3))
        pix=pix.reshape(512,scale,512,scale,3).sum((1,3))/np.maximum(hits,1)[:,:,None]
        mask=hits>0
    # A short unsharp pass for glints, ink and grain at actual game resolution.
    full=expand(pix,mask.copy(),19)
    blur=full
    for j in range(2):
        for a in (0,1):
            blur=.5*blur+.25*(np.roll(blur,1,a)+np.roll(blur,-1,a))
    pix=full+.56*(full-blur)
    pix[np.max(pix,axis=-1)==0]=[60,19,44]
    return np.clip(pix,0,255)
def savepic(arr,path):
    h,w,c=arr.shape
    im=bpy.data.images.new('Gouache',width=w,height=h,alpha=(c==4))
    im.colorspace_settings.name='sRGB'
    data=np.ones((h,w,4),'f')
    data[:,:,:c]=arr
    im.pixels.foreach_set(data.ravel())
    im.filepath_raw=os.path.abspath(path)
    im.file_format='PNG'
    im.save(quality=98)
    bpy.data.images.remove(im)

def material(obj,pix):
    savepic(pix[::-1]/255,'tmp/atlas.png')
    im=bpy.data.images.load(os.path.abspath('tmp/atlas.png'),check_existing=False)
    im.pixels[0]
    im.file_format='JPEG'
    im.filepath_raw=os.path.abspath('tmp/atlas.jpg')
    im.save(quality=98)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(os.path.abspath('tmp/atlas.jpg'),check_existing=False)
    for name in ('body','eyes_shine'):
        mat=bpy.data.materials.new(name);mat.use_nodes=True
        mat.use_backface_culling=True
        t=mat.node_tree
        tex=t.nodes.new('ShaderNodeTexImage');tex.image=im
        t.links.new(tex.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
        t.nodes.active=tex
        obj.data.materials.append(mat)
    print('eyes',sum(f.material_index for f in obj.data.polygons),'jpeg',os.path.getsize('tmp/atlas.jpg'))
