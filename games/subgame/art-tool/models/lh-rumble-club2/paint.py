import numpy as np,math
def dims(n):
 if n.endswith('end'):return 24,17
 for k,(w,h) in [('face',(475,367)),('skull',(325,229)),('crown',(80,69)),('neck',(231,26)),('stem',(79,33)),('petalback',(110,30)),('bloom',(128,128)),('top',(705,242)),('seat',(436,63)),('tail',(115,54)),('puff',(51,51)),('arm',(208,214)),('thumb',(71,48)),('pad',(25,25)),('digit',(65,32)),('boot',(267,85)),('denim',(236,108)),('sole',(54,110)),('ear',(171,85))]:
  if n.startswith(k):return (29,29) if n.endswith('tip') else (w,h)
 raise ValueError(n)
def pack(names):
 def attempt(factor,priority):
    free=[(0,0,1024,1024)]
    res={}
    for name in sorted(names,key=lambda n:-priority(*dims(n))):
        w,h=[round(v*factor)+10 for v in dims(name)]
        choices=[(min(W-a,H-b),max(W-a,H-b),y,x,a,b) for x,y,W,H in free for a,b in [(w,h),(h,w)] if W>=a and H>=b]
        if not choices:return None
        _,_,y,x,a,b=min(choices)
        res[name]=x+5,y+5,a-10,b-10,a!=w
        pool=[]
        for X,Y,W,H in free:
            if X>=x+a or X+W<=x or Y>=y+b or Y+H<=y:pool.append((X,Y,W,H));continue
            if x>X:pool.append((X,Y,x-X,H))
            if y>Y:pool.append((X,Y,W,y-Y))
            if X+W>x+a:pool.append((x+a,Y,X+W-x-a,H))
            if Y+H>y+b:pool.append((X,y+b,W,Y+H-y-b))
        free=[f for f in pool if not any(f!=g and f[0]>=g[0] and f[1]>=g[1] and f[0]+f[2]<=g[0]+g[2] and f[1]+f[3]<=g[1]+g[3] for g in pool)]
    return res
 for factor in np.arange(1.13,.5,-.01):
    for p in [max,lambda a,b:a*b,lambda a,b:a+b,min]:
        r=attempt(factor,p)
        if r:return r
def layout(g):
 global rect
 rect=pack(list(dict.fromkeys(g.group)))
 print('atlas',round(sum(w*h for x,y,w,h,rot in rect.values())/1024**2,3),rect['face'])
 for j,n in enumerate(g.group):
    x,y,w,h,rot=rect[n]
    g.UV[j]=[(x+(v if rot else u)*w,y+(u if rot else v)*h) for u,v in g.UV[j]]
from numpy import sin,cos,sqrt,pi,arctan2,exp,clip,maximum as mx,minimum as mn
def ramp(x,l=0,h=1):
 t=clip((x-l)/(h-l),0,1);return t*t*(3-2*t)
def lerp(a,b,t):
 if isinstance(t,np.ndarray):t=t[...,None]
 return a*(1-t)+b*t
def rgb(a):return np.array(a,dtype=float)
def gain(a,t):return a*t[:,None]
def src(x,y):
 x,y=np.broadcast_arrays(np.asarray(x)-.5,np.asarray(y)-.5)
 i=x.astype(int);j=y.astype(int)
 return lerp(lerp(pic[j,i],pic[j,i+1],x-i),lerp(pic[j+1,i],pic[j+1,i+1],x-i),y-j)
def interp(x,points):return np.interp(x,*zip(*points))
def ellipse(x,y):return sqrt(x*x+y*y)
def skull(x,y,v):
 # back, centre the part and ease the projection around the silhouette
 lim=interp(v,[(60,38),(84,75),(107,95),(139,112),(181,135),(222,144),(261,136),(305,86),(311,58)])
 xx=clip(x*.937,-lim,lim)
 k=src(1387-xx,clip(v,78,307))
 k=lerp(k,src(1377-xx*.7,clip(84-y*.1,80,98)),ramp(v,91,67))
 return k
def head(x,y,z):
 b=skull(x,y,z)
 a=abs(x)
 lim=interp(z,[(49,23),(70,48),(90,75),(110,87),(140,115),(170,135),(200,144),(215,163),(239,157),(260,150),(282,127),(301,102),(311,73),(320,41)])
 xx=clip(x,-lim,lim)
 v=clip(z,53,318)
 f=365+2*ramp(103-a,0,40)*ramp(v,95,170)+xx
 # paint through where the rosette covers the cheek in the turnaround
 # hair roll ends in a curl behind the petals
 f=mn(f,402+clip(z-104,0,19)*.25)
 f=np.where(z>119,365+2*ramp(103-a,0,40)*ramp(v,95,170)+xx,f)
 v=np.where((z<121)&(x>39),mx(v,57),v)
 k=src(f,v)
 # temple, behind pin
 temple=src(365-clip(x,56,81),clip(v,95,142))
 k=lerp(k,temple,ramp(x,38,58)*ramp(z,136,118))
 # keep the socket paint off the bridge of the muzzle
 k=lerp(k,src(368+clip(x,-18,18),clip(v,191,197)),ramp(-y,128,134)*ramp(z,213,205)*ramp(a,16,24))
 blend=ramp(y,-77,26)
 blend=blend*(1-ramp(z,288,324)*.6)
 blend=mx(blend,ramp(y,-110,-60)*ramp(134-z,0,35)*ramp(a,46,77))
 blend=mx(blend,ramp(y,-58,-26)*ramp(110-z,5,30))
 base=lerp(k,b,blend)
 # side burn and a pair of wind-swept locks
 dx=clip(866-y,777,939)
 dz=clip(z,104,304)
 profile=src(dx,dz)
 profile=lerp(profile,src(762-clip(y*.41,-28,28),clip(z,139,264)),ramp(164-z,0,47))
 strength=ramp(y,-102,-45)*ramp(y,101,49)*ramp(a,71,116)
 strength=mx(strength,ramp(y,-90,-43)*ramp(y,90,28)*ramp(z,183,201)*ramp(z,310,259)*ramp(a,90,135))
 base=lerp(base,profile,strength)
 front=src(365+clip(x,-39,38),clip(v,48,127))
 base=lerp(base,front,ramp(131-z,0,23)*ramp(y,-58,-101)*ramp(a,65,40))
 # turn the side of the quiff back into the crown
 base=lerp(base,src(864+clip(-y*.5,-40,45),clip(z,80,144)),ramp(124-z,0,61)*ramp(y,-85,-10)*ramp(85-a,0,32)*ramp(y,50,6))
 base=lerp(base,src(1387-clip(x,-64,64),clip(z,285,301)),ramp(y,1,52)*ramp(z,286,308))
 return base
def lerp1(x,y,t):return x+(y-x)*t
def handfur(x,y,z,nx,ny,nz):
    a=abs(x)
    dx=clip(-y*.25+18*nx*np.sign(x),-26,28)
    c=src(876+dx,clip(529+(z-590)*.94,498,591))
    fingers=src(879+clip((a-210)*.68,-22,22),clip(561+(z-621)*.76,552,608))
    c=lerp(c,fingers,.57*ramp(z,621,645))
    c=gain(c,(.84+.13*(nx*np.sign(x))-.16*nz+.08*abs(ny))*(1-.17*ramp(z,643,668)))
    # worn rose suede on the inside of each paw
    palm=ramp(-nx*np.sign(x),.55,.9)
    pad=ellipse((y+16)/24,(z-606)/14)
    pads=ramp(pad,1,.8)
    for i in range(3):
        d=ellipse((y+21-(i-1)*34)/9,(z-637)/11)
        pads=mx(pads,ramp(d,1,.72))
    return lerp(c,rgb([91,42,29]),palm*pads*.72)
def paint(n,q,u,v):
 x,y,z,e,p,h,nx,ny,nz=q.T
 if n.startswith('arm'):e=np.interp(v*302,[0,39,65,97,112,118,129,147,165,194,225,247,266,283,302],np.arange(-1,14))
 if n.startswith('denim'): e=np.interp(v*159,[0,28,51,69,86,104,113,120,140,148,159],np.arange(-1,10))
 if n.startswith('boot'): e=np.interp(v*128,[0,51,74,92,108,114,122,128],np.arange(-1,7))
 a=abs(x)
 if n in ['face','skull','crown']:
    k=head(x,y,z)
    if n=='face':
        cream=src(367+np.where(x<0,-1,1)*(36+clip(a*.25,0,5)),clip(z+12,218,237))
        cream=lerp(cream,rgb([255,226,175]),.38)
        k=lerp(k,cream,ramp(e,.58,1.36)*ramp(e,4.46,3.95)*ramp(z,242,218)*ramp(a,48,23))
        # soft chocolate around the sides of the button nose
        k=lerp(k,rgb([80,41,32]),.75*ramp(e,3.95,4.5)*ramp(e,5.2,4.7))
        color=src(368+.99*x,z+1)
        nose=ramp(e,4.45,4.98)
        k=lerp(k,color,nose)
    return k
 if n=='neck':
    return gain(src(363+clip(x*.27,-19,19),clamp(z,318,340)),.77+.17*ramp(z,315,334))
 if n.startswith('ear'):
    # dark recessed concha, honey velvet rim
    xx=a-121; vv=z-94
    r=ellipse(xx,vv)
    fac=mn(1,46/mx(1,r))
    front=src(244-xx*fac,94+vv*fac*.97)
    back=src(1507+xx*fac*.86,97+vv*fac*.86)
    k=lerp(front,back,ramp(y,-22,9))
    return lerp(head(x,y,z),gain(k,.84+.19*ramp(a-z,-7,42)),ramp(v,0,.24) if not n.endswith("tip") else np.ones_like(a))
 if n=='stem':
    return gain(src(236+12*cos(5*u),108+v*20),.72+.14*ny)
 if n in ['petalback','bloom']:
    t=arctan2(e,-p)+.155
    r=ellipse(e,p)
    phi=(t+pi/5)%(2*pi/5)-pi/5
    b=r/(47+9*(.72*cos(5*t)-.28*cos(10*t)))
    c=src(454+mn(11,r*sin(abs(phi))*.58)*np.sign(phi),79-37*mn(b,1))
    c=lerp(c,rgb([255,228,204]),.45*exp(-((phi+.16)/.18)**2-((b-.76)/.18)**2))
    c=lerp(c,rgb([186,43,57]),.36*ramp(b,.84,1))
    c=gain(c,(.71+.36*ramp(h,1,3))*(.85+.15*cos(phi*5))*(.95-.11*sin(t-1)))
    dot=src(458+clip(.8*e,-10,10),87+clip(.8*p,-10,10))
    return lerp(c,dot,ramp(14-r,0,3))
 if n in ['tail','puff']:
    r=ellipse(x,z-571)
    fac=mn(1,36/mx(r,1))
    c=src(1389-x*fac,572+(z-571)*fac)
    k=lerp(src(1333+clip(x*.28,-10,10),mn(z,562)),src(1324+x*.3,mx(z,578)),ramp(z,553,562))
    return lerp(k,gain(c,.63+.41*ramp(y,120,173)),ramp(v,.0,.125) if n=="tail" else np.ones_like(y))
 if n=='top':
    hem=589-31*(mn(1,a/162))**2
    fz=mn(z,hem)
    lim=interp(fz,[(320,70),(336,114),(357,121),(445,119),(480,123),(515,145),(548,154),(560,150),(590,64)])
    fx=mn(a,lim)*np.sign(x)
    f=src(366+fx,mx(320,fz))
    bz=mn(z,564)
    lim=interp(bz,[(320,74),(336,103),(362,120),(453,117),(492,124),(525,148),(540,156)])
    bx=clip(-x,-lim,lim)
    # the tail casts a small contact shadow
    bz=mn(bz,534+clip(abs(bx)*.53,0,38))
    b=src(1388+bx,mx(bz,320))
    k=lerp(f,b,ramp(y,-35,35))
    side=ramp(a,109,155)*ramp(z,359,422)
    k=gain(k,1-.17*side*(1-ramp(z,455,525))-.13*ramp(e,11.5,13))
    return k
 if n=='seat' or n.startswith('denim'):
    # jeans, directional denim from both views, turn-up
    dz=z
    if n!='seat':
        dz=np.where(e>4,interp(e,[(4,754),(5,759),(6,765),(7,786),(8,792),(9,792)]),z)
    hem=600-30*(a/150)**2
    lim=interp(z,[(580,146),(621,144),(678,133),(733,128),(760,124),(765,127)])
    dx=mn(a,lim-7)
    dx=mx(dx,interp(z,[(646,0),(675,12),(735,22),(760,23),(765,23)]))
    f=src(366+dx*np.sign(x),clip(mx(hem,dz),564,791))
    b=src(1389-dx*np.sign(x),clip(mx(577+mx(0,43-dx),dz),577,790))
    k=lerp(f,b,ramp(y,-31,31))
    k=lerp(k,src(290+(a-99)*.24,clip(dz,613,668)),ramp(a,110,136)*ramp(dz,677,657))
    bad=mx(ramp(k[:,0],75,119)*ramp(dz,760,740),ramp(k[:,0]-k[:,2],0,20))
    k=lerp(k,src(283+clip(x*.15,-25,25),clip(dz,625,756)),bad)
    cy=clip(dz,600,791)
    stripe=src(864-clip(y*.85,-36,36),cy)
    k=lerp(k,stripe,ramp(a,104,133)*ramp(43-abs(y),1,28)*ramp(z,627,659))
    # broad compression folds across the front and backs of the knees
    wrinkle=dz-721+9*cos((a-53)/24)
    fade=ramp(abs(y),18,54)
    k=gain(k,1+fade*(.16*exp(-((wrinkle-5)/6)**2)-.16*exp(-(wrinkle/4)**2)+.1*exp(-((wrinkle+11)/6)**2)-.14*exp(-((wrinkle+16)/4)**2)))
    return gain(k, .83+.19*ramp(dz-hem,-6,28)-.24*ramp(e,8,9)*(1 if n!='seat' else 0))
 if n.startswith('sole'):return gain(src(292+clip(x*.12,-30,30),856+y*.012),.68+.11*abs(y)/120)
 if n.startswith('boot'):
    # back heel and side profile. Layer the toe and tongue over the vamp.
    f=src(294+clip(a-75,-41,41),clip(z,795,858))
    b=src(1317+clip(75-a,-41,41),clip(z,795,858))
    side=src(854-clip(y,-126,50),clip(z+2,796,858))
    k=lerp(side,b,ramp(y,27,56))
    k=lerp(k,f,mx(ramp(-y,99,130),ramp(45-abs(a-74),0,18)*ramp(-y,32,73)))
    # little cream cross-laces and russet tongue
    dx=a-76
    dy=-y-78
    tongue=ramp(abs(dx),32,26)*ramp(abs(dy),31,22)
    k=lerp(k,rgb([166,50,30]),tongue*.88)
    for row in [-19,-5,9,23]:
        delta=dy-row+dx*dx*.004
        k=lerp(k,rgb([101,30,19]),.64*ramp(abs(delta-2),7,3)*ramp(abs(dx),26,22))
        k=lerp(k,rgb([255,225,177]),.93*ramp(abs(delta),4,2)*ramp(abs(dx),24,21))
    k=lerp(k,rgb([238,192,126]),.63*ramp(e,3,4))
    return gain(k, .86+.16*ramp(z,795,809)-.35*ramp(e,5,6))
 if n.startswith('arm'):
    # shirt grain and vertical candy stripes, sleeve piping
    t=(u-.25)*2*pi
    # remap from the shoulder patch to the cuff
    dz=interp(v,[(0,337),(39/302,370),(65/302,396),(97/302,432),(112/302,448),(118/302,452)])
    dx=clip(49*sin(t),-49,49)
    fabric=src(868-dx*.8,clip(dz,356+17*(dx/49)**2,435))
    fab2=src(278+18*sin(t*2+.4),clip(dz,374,426))
    k=lerp(fab2,fabric,ramp(sin(t),.4,.85))
    k=lerp(k,rgb([255,186,37]),.28)
    seam=v-.035+.009*sin(t*4)
    k=gain(k,1-.12*exp(-(seam/.016)**2)+.07*exp(-((seam-.023)/.015)**2))
    k=gain(k,1+.05*cos(t*8)-.12*ramp(v,.12,.01))
    k=lerp(k,rgb([255,235,194]),.97*ramp(e,1.94,2.05))
    k=lerp(k,rgb([241,96,57]),ramp(e,2.42,2.52))
    k=gain(k,(1-.24*ramp(-sin(t),0,1))*(1-.29*ramp(e,2.8,4.9))*(1-.09*ramp(e,1.75,1.98)))
    armx=876+23*sin(t-.92)+4*sin(t*3)
    av=clip(481+(z-462)*.75,473,595)
    fur=src(armx,av)
    fur=gain(fur,(.73+.31*ramp(e,4.9,6.2))*(.87+.13*sin(t)+.10*abs(cos(t))))
    fur=gain(fur,.95+.05*nx*np.sign(x)-.09*nz)
    fur=lerp(fur,handfur(x,y,z,nx,ny,nz),ramp(z,548,587))
    return lerp(k,fur,ramp(e,4.42,4.82))
 if n.startswith(('digit','thumb','pad')):
    c=handfur(x,y,z,nx,ny,nz)
    if n.startswith("digit"):
        i=int(n[5])
        c=gain(c,1-.34*ramp(abs(y-(-21+34*(i-1))),6,16)*ramp(z,626,640))
    return c
 raise ValueError(n)
clamp=clip
def bake(mesh,g,used,groups,root,args):
 import bpy,os
 global pic
 path=root+'/tmp/honey.jpg'
 if 'reuse' not in args or not os.path.exists(path):
    im=bpy.data.images.load(root+'/concept.png')
    A=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(A)
    pic=A.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
    print('sample',pic[400,340])
    Q=np.array([[*g.P[i],*g.attrs[i],v.normal.x,v.normal.y,-v.normal.z] for i,v in zip(used,mesh.vertices)])
    shade=occlusion(mesh)
    shade=np.where((Q[:,3]>0)&(Q[:,2]>184)&(Q[:,2]<242)&(abs(Q[:,0])<55),np.maximum(shade,.95),shade)
    Q=np.column_stack([Q,shade])
    uv=np.array([l.uv[:] for l in mesh.uv_layers.active.data]).reshape(-1,3,2)
    uv=(uv*[1,-1]+[0,1])*1024
    N=1024
    canvas=np.zeros((N,N,3));mask=np.zeros((N,N),bool)
    table={k:[] for k in rect}
    for j,(f,(a,b,c),name) in enumerate(zip(mesh.polygons,uv,groups)):
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int)
        x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        yy,xx=np.mgrid[y0:y1,x0:x1]
        dx=xx+.5-a[0];dy=yy+.5-a[1]
        (bx,by),(cx,cy)=b-a,c-a;det=bx*cy-cx*by
        if abs(det)<1e-8:print('ZERO',name);continue
        s=(dx*cy-dy*cx)/det;t=(bx*dy-by*dx)/det
        I=(s>=-1e-6)&(t>=-1e-6)&(s+t<1.000001)
        w=np.stack([1-s[I]-t[I],s[I],t[I]],axis=1)
        table[name].append((yy[I],xx[I],w@Q[list(f.vertices)]))
    for n,vals in table.items():
        Y,X,q=[np.concatenate(p) for p in zip(*vals)]
        x,y,w,h,rot=rect[n]
        u=(X+.5-x)/w;v=(Y+.5-y)/h
        c=paint(n,q[:,:-1],*((v,u) if rot else (u,v)))
        canvas[Y,X]=gain(c,q[:,-1])
        mask[Y,X]=True
    print('coverage',mask.mean())
    for _ in range(7):
        m=mask.copy()
        for j,i in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
            pick=np.roll(mask,(j,i),(0,1))&~m
            a,b=np.where(pick)
            canvas[a,b]=canvas[(a-j)%N,(b-i)%N]
            m[pick]=True
        mask=m
    canvas[~mask]=[101,53,32]
    img=bpy.data.images.new('honey',width=N,height=N,alpha=False)
    rgba=np.ones((N,N,4),np.float32)
    rgba[:,:,:3]=np.clip(canvas[::-1]/255,0,1)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.filepath_raw=path;img.file_format='JPEG'
    bpy.context.scene.render.image_settings.quality=98
    img.save(quality=98)
 tex=bpy.data.images.load(path)
 mat=bpy.data.materials.get('wax');mat.use_nodes=True
 nodes=mat.node_tree.nodes;nodes.clear()
 o=nodes.new('ShaderNodeOutputMaterial');b=nodes.new('ShaderNodeBsdfPrincipled')
 t=nodes.new('ShaderNodeTexImage');t.image=tex
 mat.node_tree.links.new(t.outputs[0],b.inputs[0]);mat.node_tree.links.new(b.outputs[0],o.inputs[0])
 nodes.active=t
 mesh.materials.append(mat)

def occlusion(me):
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 tree=BVHTree.FromPolygons([v.co for v in me.vertices],[list(f.vertices) for f in me.polygons],all_triangles=True)
 D=[Vector((sqrt(1-z*z)*cos(t),sqrt(1-z*z)*sin(t),z)) for i in range(128) for z,t in [(i/64-.9921875,i*2.3999632297)]]
 out=[]
 for v in me.vertices:
    n=v.normal
    p=v.co+n*.0015
    shade=0
    for d in D:
        c=d.dot(n)
        if c<.08: continue
        hit=tree.ray_cast(p,d,.123)[3]
        if hit!=None:shade+=c*(1-hit/.123)**1.85
    ambient=.989-.018*shade+.052*n.z-.01*n.x
    out.append(max(.58,ambient))
 return out
