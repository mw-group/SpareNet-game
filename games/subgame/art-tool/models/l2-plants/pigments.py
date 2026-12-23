"""Vertex normal and curvature guided atlas bake. All lighting goes into RGB."""
import numpy as np
from math import pi
from numpy import sin,cos,clip,maximum,minimum,sqrt,arctan2
import bpy,os

def swatch(name):
    im=bpy.data.images.load(os.path.abspath('paint/'+name+'.png'))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    px=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(px)
    return np.ascontiguousarray(px.reshape(h,w,4)[::-1,:,:3]*255)
def sources():
    global leaf,flower,heath,bark,rose,down
    a,b,c=map(swatch,['thorn-gorse','heath-bark','rose-down'])
    leaf=a[3:509];flower=a[516:-2]
    heath=b[2:505];bark=b[514:-1]
    rose=c[2:508];down=c[516:-2]
def f(x):return clip(x,0.,1.)
def ss(a,b,x):
    n=f((x-a)/(b-a))
    return n*n*(3-2*n)
def col(x):return x[:,None]
def mix(a,b,t):return (1-col(t))*a+col(t)*b
def unit(x):return x/maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-9)
def pix(src,u,v):
    y=f(v)*(len(src)-1.001);x=f(u)*(src.shape[1]-1.001)
    i=x.astype('i');j=y.astype('i')
    dx=x-i
    return mix(mix(src[j,i],src[j,i+1],dx),mix(src[j+1,i],src[j+1,i+1],dx),y-j)
def seam(a,b,t):
    # Tuck the splice into the deep parts of the brush painting.
    w=f(t)
    d=(b.max(1)-a.max(1))/165.
    return mix(a,b,ss(.16,.84,w+w*(1-w)*1.7*d))
def belt(src,u,v):
    p=(u+.5)%1-.5
    return seam(pix(src,.917*p+.04,v),pix(src,.917*p+.957,v),.5-11*p)
def bank(src,u,v,pitch):
    # Re-use the upper band under the next brush layer instead of extending
    # the last texel over an oblique shoulder.
    t=.5-v
    row=np.floor(t/pitch+.5)
    q=t-row*pitch
    d=np.sign(q)
    c=belt(src,u+.329*row,.5-q)
    other=belt(src,u+.329*(row+d),.5-(q-d*pitch))
    return seam(c,other,ss(.5*pitch-.106,.5*pitch+.106,abs(q)))
def ground(c,p,base,top,colour):
    x,y,z=p.T
    r=sin(38*x+17*y)*.015+cos(27*y-17*x)*.011
    moss=col(1+.059*sin(21*x-14*y)+.078*cos(31*y+11*x))*colour
    return mix(moss,c,ss(base,top,z+r))
def spray(p,n,curve):
    x,y,z=p.T
    dx=(x-2.118)/1.54
    dy=(y+.096)/.865
    dz=(z-3.78+.11*(x-2.1)+.147*(x-2)**2)/.897
    # Wind runs along +X. Different brush registration on the two cheeks.
    back=ss(-.23,.23,dy)
    u=.465+dx*.351+.017*dz+.016*sin(dz*3-dx)+.05*back
    v=.529-dz*.527+.031*cos(dx*8+dy*2)+.063*back
    cheeks=pix(leaf,u,v)
    crown=pix(leaf,.49+.421*dx+.058*dy,.53-dy*.45)
    base=pix(leaf,.552+.447*dx-.01*dy,.47+dy*.439)
    caps=pix(leaf,np.where(dx<0,.68+dy*.45,.40-dy*.436),.46-dz*.409+.048*sin(5*dy))
    paint=seam(cheeks,caps,ss(.65,1.08,abs(dx)-.26*abs(dy)))
    paint=seam(paint,np.where(col(dz>0),crown,base),ss(.21,.70,abs(dz)-.56*abs(dy)+.175*abs(dx)))
    # Copper notes on edges, cooler olive in shadow
    r,g,b=paint.T
    tip=ss(2.53,3.55,x)*ss(-.49,.22,dz)+.38*ss(-.33,-1,dx)
    copper=ss(61,155,r)*ss(-14,35,r-b)*tip
    paint=mix(paint,paint*[1.48,.79,.84]+[15,1,4],copper*.94)
    haws=ss(1.53,2.24,r/(g+1))*ss(64,123,r)
    paint=mix(paint,paint*[1.232,1.1,1.038]+[16,3,7],haws*.90)
    shade=ss(.51,-.73,dz)
    light=n@[-.48,-.31,.82]
    lit=.874+.225*light+.134*dz+.197*curve+.048*cos(8*x-4*z+3*y)
    AO=1-.23*ss(1.02,1.8,x)*ss(2.65,1.95,x)*ss(3.42,3.03,z)
    tone=mix([7.,10.,5.],[37.,20.,24.],shade)
    return paint*col(clip(lit,.34,1.355)*AO)*[.94,.974,1.02]+tone
def shrub(key,p,n,curve):
    k=['gorse','heather-a','heather-b'].index(key)
    src=[flower,heath,rose][k]
    x,y,z=p.T
    ox,oy,rx,ry,h=[(.052,-.03,1.05,.752,1.135),(-.039,.009,.582,.64,.586),(.011,0,.365,.36,.39)][k]
    dx=(x-ox)/rx;dy=(y-oy)/ry;dz=z/h
    r=np.hypot(dx,dy)
    a=arctan2(dy,dx)
    angle=a/(2*pi)
    # Meridian and polar projections meet among the sprays on the shoulder.
    u=angle*[3,2,2][k]+[.479,.119,.36][k]+.017*sin(a*3+dz*3)+.009*sin(6*a-3*dz)
    v=1.068-dz*(1.13 if k==0 else 1.05)+(.087*cos(a*5+.7)+.056*sin(a*3))*ss(-.01,.34,dz)
    side=bank(src,u,v,.756) if k==0 else bank(src,u,v-.042,.62)
    if k==0:
        top=bank(src,.569+.436*dx-.036*dy,.49-dy*.94-.107*dx,.74)
    else:
        top=bank(src,.462+.373*dx-.077*dy+.032*sin(4*dy),.22-.899*dy+.045*sin(8*dx),.512)
    t=.56*dz+.44*(1-r)+.02*sin(5*a)
    colour=seam(side,top,ss(.34,.61,t))
    # Beneath the blooms the little evergreen leaves continue into moss.
    fresh=belt(flower,u*.5+angle*(.5 if k==0 else 1),.5-.36*sin(6*dz+8*a))
    foliage=col(clip(.61*fresh[:,1]+.29*fresh[:,2],25,103))*[.87,1.12,.59]+[10,13,2]
    tongues=.082*sin(7*a-.51*dz)+.055*cos(14*a-2.6*dz)+.046*sin(20*a-3*dz)
    green=ss(.075,.298,dz+tongues)
    if k:
        shoots=ss(.3,.8,cos(10*a-1.64*dz+.81*sin(6*a)))
        green=ss(.11,.275,dz+tongues-.205*shoots)
        foliage=foliage*[1.13,1.087,.91]+[1,1,2]
    colour=mix(foliage,colour,green)
    red,green,blue=colour.T
    if k==0:
        yellow=ss(0,39,red-green)*ss(95,183,red)
        colour=mix(colour*[.885,1.03,1.16]+[2,3,7],colour*[1.04,1.02,.95]+[12,7,7],yellow)
    else:
        if k==1:
            violet=ss(0,44,blue-green)
            colour=mix(colour,colour*[.81,1.04,1.094]+[5,8,15],violet)
        else:
            colour=colour*[.956,.899,.819]+[7,3,6]
    lit=.587+.282*dz+.285*(n@[-.51,-.38,.787])+.221*curve+.036*sin(5*dx-6*dy+dz*6)
    # Soft little pools of light on the upper left of distinct leaf groups,
    # and a subdued crescent of peat-coloured shade below each one.
    nx=dx-.13*dz
    flanks=cos([6,5,5][k]*a+.52*cos(3*a)+.82*dz+[.65,-.2,.61][k])
    gaps=ss(.27,-.78,flanks)*ss(.28,.67,r)
    petals=sin(7*nx-3*dy+.65*sin(6*dy))+cos(9*dy+nx*3)
    crest=ss(-1.,1.36,petals)
    rolls=ss(.78,.37,r)
    local=rolls*(.27*crest-.118)+(1-rolls)*(.127-.377*gaps)
    lit+=local*(.98 if k==0 else 1.17)
    lit-=.117*ss(.37,.12,dz)
    warm=mix([19,7,16],[11,8,0],ss(.2,.91,dz))
    colour=colour*col(clip(lit,.38,1.32))+warm
    colour+=col(4*ss(.4,.95,dz))*[1.5,1.3,1.]
    return ground(colour,p,-.075,.068 if k==0 else .041,[[127,148,85],[176,148,156],[154,168,98]][k])
def fork_grain(p,n):
    x,y,z=p.T
    # Curving flutes continue across the split in the unwrap.
    h=z-2.226
    center=.585+h*.65+.124*h*h
    side=ss(-.041,.037,y+.046)
    ang=.63+.53*(x-center)+.038*sin(h*7+x*5.1)-.018*cos(h*13-6*x)+.066*side
    grain=pix(bark,ang,.73-h*.58)
    base=col(.87+.237*(n@[-.78,-.57,.112]))*[105,61,39]
    return base*.5+grain*col(.381+.119*(n@[-.78,-.57,.112]))*[.96,.956,1.19]+[5,5,6]
def wood(key,p,n,uv):
    x,y,z=p.T
    if key=='bark':
        s=(uv[:,0]-160)/250;v=(uv[:,1]-372)/80
        a=(v-.767+.5)%1-.5
        t=1-.98*clip((s-.054)/.946,0,1)**.669
        u=.207+.403*a+.022*(s-.484)
        near=pix(bark,u,t)
        c=mix(near,pix(bark,u-np.sign(a)*.403,t),ss(.423,.5,abs(a))*.5)
        light=.874+.34*(n@[-.79,-.57,.12])+.1*sin(4*x+z*3)
        c=c*col(light*clip(1-.12*s,.5,1))*[.84,.968,1.02]+[20,12,14]
        joint=fork_grain(p,n)
        c=mix(c,joint,ss(1.914,2.274,z))
        return ground(c,p,-.14,.165,[127,148,85])
    if key=='limb':
        s=(uv[:,0]-220)/84;v=(uv[:,1]-464)/42
    else:
        s=(uv[:,0]-160)/48;v=(uv[:,1]-464)/42
    a=(v+.5)%1-.5
    c=mix(pix(bark,.414+a*.26,.87-s*.81),pix(bark,.414+(a-np.sign(a))*.26,.87-s*.81),ss(.36,.5,abs(a))*.5)
    light=.703+.256*(n@[-.72,-.45,.48])-.21*s
    c=c*col(light)*[.81,.96,1.02]+[24,15,16]
    joint=fork_grain(p,n)
    c=mix(joint,c,ss(.01,.342,s))
    return mix(c,[56.,50.,27.],ss(.74,1.04,s))
def normal_field(m):
    verts=m.v[m.f]
    ns=np.zeros_like(m.v)
    for i in range(3):
        p=verts[:,i];a=unit(verts[:,(i+1)%3]-p);b=unit(verts[:,i-1]-p)
        angle=np.arccos(clip((a*b).sum(1),-1,1))
        np.add.at(ns,m.f[:,i],col(angle)*m.fn)
    ns=unit(ns)
    # Local convexity. Remove the mean roundness of the canopy.
    curve=np.zeros(len(m.v));count=np.zeros(len(m.v))
    for i in range(3):
        a=m.f[:,i];b=m.f[:,i-1]
        edge=unit(m.v[a]-m.v[b])
        np.add.at(curve,a,(edge*ns[a]).sum(1))
        np.add.at(count,a,1)
    return ns,clip((curve/count-.23)*2.9,-1,.76)
def savejpeg(canvas):
    out=bpy.data.images.new('Slatemoor',512,512,alpha=False,float_buffer=True)
    # Working swatches are in display space. Convert exactly once for Blender.
    rgb=clip(canvas[::-1].copy()/255,0,1)
    rgba=np.ones((512,512,4),'f')
    rgba[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    out.pixels.foreach_set(rgba.ravel())
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=100
    sc.render.image_settings.color_mode='RGB'
    path=os.path.abspath('tmp/set.jpg')
    out.save_render(path,scene=sc)
    return bpy.data.images.load(path)
def raster(m):
    idx=[];xy=[];bary=[]
    for j,T in enumerate(m.uv):
        # Four fixed subpixel locations for a small box integral at final size
        x0,y0=np.floor(T.min(0)).astype(int)
        x1,y1=np.ceil(T.max(0)).astype(int)
        q=np.mgrid[2*x0:2*x1,2*y0:2*y1].reshape(2,-1).T
        pts=(q+.5)/2
        M=np.linalg.inv(np.column_stack([T,np.ones(3)]))
        b=pts@M[:2]+M[2]
        inside=(b.min(1)>=-1.e-7)
        idx.append(np.full(inside.sum(),j))
        xy.append(pts[inside]);bary.append(b[inside])
    ids=np.concatenate(idx)
    pts=np.concatenate(xy);b=np.concatenate(bary)
    ns,cv=normal_field(m)
    tri=m.f[ids]
    P=np.einsum('ni,nij->nj',b,m.v[tri])
    N=unit(np.einsum('ni,nij->nj',b,ns[tri]))
    K=(cv[tri]*b).sum(1)
    keys=m.region[ids]
    rgb=np.zeros_like(P)
    for key in np.unique(m.region):
        a=keys==key
        if key=='leaf':rgb[a]=spray(P[a],N[a],K[a])
        elif key in ('heather-a','heather-b','gorse'):rgb[a]=shrub(key,P[a],N[a],K[a])
        elif key in ('spur','limb','bark'):rgb[a]=wood(key,P[a],N[a],pts[a])
        elif key.startswith('far'):rgb[a]=distance(key,P[a],N[a],pts[a])
        else:rgb[a]=cotton(key,P[a],N[a],pts[a])
    return pts,clip(rgb,0,255)
def bake(models):
    sources()
    canvas=np.zeros((512*512,3))
    weights=np.zeros(512*512)
    for m in models:
        pts,c=raster(m)
        x,y=pts.astype('i').T
        px=y*512+x
        for j in range(3):
            canvas[:,j]+=np.bincount(px,weights=c[:,j],minlength=len(canvas))
        weights+=np.bincount(px,minlength=len(canvas))
    # Nearest-colour extrusion preserves the perimeter through the mip chain.
    print('Area',round((weights>0).mean()*100,1),'%')
    mask=(weights>0).reshape(512,512)
    canvas=(canvas/col(maximum(weights,1))).reshape(512,512,3)
    for step in range(32):
        if mask.all():break
        new=np.zeros_like(mask)
        for axis,d in [(0,-1),(1,1),(0,1),(1,-1)]:
            edge=np.roll(mask,d,axis)&~(mask|new)
            if axis:edge[:,0 if d==1 else -1]=False
            else:edge[0 if d==1 else -1]=False
            y,x=np.where(edge)
            canvas[y,x]=canvas[y-d*(axis==0),x-d*(axis==1)]
            new|=edge
        mask|=new
    canvas[~mask]=[110,100,65]
    # Compensate for bilinear reconstruction of the little blooms.
    low=canvas.copy()
    for axis in (1,0):
        low=(np.roll(low,1,axis)+np.roll(low,-1,axis)+low*2)*.25
    return savejpeg(canvas+.49*(canvas-low))

def cotton(key,p,n,uv):
    if key=='rush':
        s=1-((uv[:,1]-174)%65)/56
        x=(uv[:,0]-484)/22
        glint=.48+.51*(1-abs(x-.355)**1.25*1.669)+.103*cos(15*x+2*s)
        shade=mix([73,85,38],[178,142,56],ss(.132,.74,s))
        shade=mix(shade,[111,63,22],ss(.76,1,s))
        return mix([127,148,85],shade*col(glint)+[9,5,4],ss(.018,.141,s))
    t=(uv[:,1]-372)/80
    group=np.floor((uv[:,0]-422)/31.5)
    s=((uv[:,0]-422)%31.5)/21
    v=.5+.451*cos(t*2*pi+.16)
    texture=pix(down,.075+group*.232+s*.419+.03*sin(t*2*pi),.48*v+.355-.27*s)
    light=1.034-.151*ss(.112,.958,v)-.024*sin(t*2*pi)-.148*ss(.437,0,s)+.019*cos(s*7)
    silk=(texture*.864+[38.,34.,31.])*col(light)*[1.04,1.024,1.024]+col(v)*[1,0,5]
    silk+=col(15.7*(n@[-.34,-.24,.78]))
    silk=mix(silk,[246,230,213],.74*ss(.748,.99,s))
    pearl=ss(187,230,silk[:,0])
    silk+=col(pearl)*[1.,8.,11.]
    silk=mix(silk,col(silk.mean(1))*[.957,1.009,1.059],.31*(1.-pearl))
    fringe=.213+.031*sin(t*6*pi)+.035*cos(t*14*pi+4*s)+.018*sin(t*18*pi-7*s)
    return mix(col(1.2-v*.437)*[149,91,30],silk,ss(.012,fringe,s))
def distance(key,p,n,uv):
    x,y,z=p.T
    if key=='farwood':
        a=arctan2(y+.04,x-(.048+.154*z+.43*maximum(z-1.973,0)))
        sample=np.column_stack([160+250*np.interp(z,[-.42,.025,.39,1.015,1.59,2.28,3.03],[0,.055,.216,.504,.72,1.,1.]),372+80*((a/(2*pi)+.086)%1)])
        c=wood('bark',p,n,sample)
        fork=ss(2.23,2.924,z)
        ridge=.13*sin((x-.59*z)*34.+1.3*sin(z*3))
        return c*col(1+fork*(ridge-.12))
    adj=p.copy()
    adj[:,1]=y*.82
    adj[:,2]=3.77+(z-3.77)*1.011
    c=spray(adj,n,0*x)
    avg=mix([72,53,31],[161,152,49],ss(2.95,4.53,z))
    return mix(c,avg,.1+0*x)
