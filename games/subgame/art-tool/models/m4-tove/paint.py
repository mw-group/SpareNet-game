"""Surface pigments, handmade pattern masks and lighting bake, in sRGB."""
import bpy,os,numpy as np
from math import pi
from numpy import cos,sin,exp,abs,sqrt,arctan2,maximum,minimum
import bake
from layout import layout
def sat(x):return np.clip(x,0,1)
def sm(x,a,b):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return a*(1-t)+t*b
def gain(c,x):return c*np.asarray(x)[...,None]
def ga(r):return exp(-r*r)
def wave(t):return 1-abs(1-t%2)
def band(x,a,b,w=1.2):return sm(x,a-w,a+w)*sm(x,b+w,b-w)
def pic(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    b=np.empty((h,w,4),'f');im.pixels.foreach_get(b.ravel());bpy.data.images.remove(im)
    b=b[::-1,:,:3]*255
    def sample(x,y):
        x=np.clip(x-.5,0,w-1.001);y=np.clip(y-.5,0,h-1.001)
        i=x.astype(int);j=y.astype(int);s=x-i;t=y-j
        return mix(mix(b[j,i],b[j,i+1],s),mix(b[j+1,i],b[j+1,i+1],s),t)
    return sample

def shade(c,l,ao,strength=1):
    mid=.93+.24*l+.057*l*l
    return gain(c,1+strength*(mid-1-ao*.65))+np.array([7,2,-3])*((l-.12)*strength)[:,None]+np.array([3,3,12])*(strength*sm(l,.1,-.9))[:,None]
def hair(u,v,l,ao):
    m=2*pi*(u+.07*sin(v*5+u*2)+.06*sin(v*2.8-u))
    strand=cos(m)-.48*cos(2*m)+.23*sin(m*5+v)+.18*cos(m*9)
    return shade([77,39,29]+np.array([13,9,6])*strand[:,None]+np.array([54,32,17])*(ga((v-.53+.13*sin(u*1.6))/.19)*sm(cos(m),-.8,.3))[:,None],l,ao,1.44)
def fleece(u,v,l,ao):
    
    # avoid picking up brim contours by grazing the centre of the roll
    wool=portrait(312+183*wave(u/183),231+66*wave(v/66))
    f=sin(.067*u+.38*sin(v*.12))*sin(v*.135)
    return shade(gain(wool,.98+.033*f),l,ao,.98)
def temple(x,y,z,l,ao):
    # Comb the hair round the ear towards the tie at the nape.
    a=arctan2(abs(x),-y)
    t=3.42*(a-.58)+.33*sin((z-945)*.023+1.3*a)+.24*sm(z,906,961)
    t+=.34*sm(z,1000,888)*sin(a*3.3+.7)
    v=(z-802)/205.
    sheen=ga((v-.52-.097*cos(4*a))/.27)
    stroke=cos(t*6.283)+.27*sin(17*t)+.22*cos(25*t+2*v)+.15*cos(36*t)
    c=[68,34,25]+np.array([11,7,5])*stroke[:,None]
    c=c+np.array([41,24,12])*(sheen*(.75+.18*stroke))[:,None]
    hair=shade(c,l,minimum(ao,.47),1.06)
    # Swept-back strands continue across the join under the brim,
    # past the top of the ear and into the first turn of each plait.
    sweep=(z-917+.375*y-0.0014*y*y)/32
    flow=sweep*5+.59*sin(1.17*sweep+.05*y)
    w=sm(y,-102,-57)*sm(y,164,81)*sm(z,810,862)*sm(z,1017,946)
    wave=cos(flow)+.34*cos(2*flow+.51)+.33*cos(3*flow-.04*y)
    glint=ga((y-16+11*sin(sweep))/44)
    locks=gain([80,41,28],.98+.125*wave+.21*glint)
    return mix(hair,shade(locks,l,minimum(ao,.33),.66),w)
def hairline(x,y,z,l,ao):
    # Curve back behind the ear and turn up under the brim.
    edge=-7-39*sm(z,833,898)-18*sm(z,888,948)-69*sm(z,921,1017)
    edge+=4*sin(.07*(z-906))
    d=y-edge+17*sm(z,1017,1059)
    root=sm(d,-10,9)
    base=temple(x,y,z,l,ao)
    base=gain(base,1-.14*ga((d-1)/8)+.18*ga((d-15)/8))
    return base,root,d
def curl(c,x,y,z,l,ao):
    # A single S curling up to a point level with the ear opening.
    # Stroke in profile. Project onto each segment so even the fine
    # horizontal end of the lock has a smooth, rounded contour.
    dist=np.full_like(y,1.e6)
    t=np.zeros_like(y)
    progress=t.copy()
    def curve(p0,p1,p2,p3):
        s=np.linspace(0,1,28)[:,None]
        return (1-s)**3*p0+3*s*(1-s)**2*p1+3*s*s*(1-s)*p2+s**3*p3
    path=np.vstack([curve([-120,1006],[-111,980],[-92,969],[-105,941]),
                    curve([-105,941],[-117,917],[-121,895],[-97,903])[1:]])
    for i,((a,b),(c1,c2)) in enumerate(zip(path,path[1:])):
        u,v=c1-a,c2-b
        d=length2(u,v)
        r=sat(((y-a)*u+(z-b)*v)/(d*d))
        ds=length2(y-a-u*r,z-b-v*r)
        keep=ds<dist
        t=np.where(keep,((z-b)*u-(y-a)*v)/d,t)
        progress=np.where(keep,(i+r)/(len(path)-1),progress)
        dist=minimum(dist,ds)
    w=1+8*sm(progress,1,.56)+6*sm(progress,.45,.09)
    t=t/w
    cover=sm(z,1020,990)
    shadow=ga(dist/(w+7))*sm(progress,1.01,.86)*cover
    c=gain(c,1-.33*shadow)
    gleam=ga((z-937)/19)+.60*ga((z-981)/14)
    lines=.095*cos(9*t+.02*z)+.052*cos(17*t-.042*z)
    stroke=mix([55,26,19],[122,66,41],ga((t+.1)/.7)*(.41+.72*gleam)+lines)
    stroke+=np.array([38,21,10])*(gleam*ga((t+.25)/.21))[:,None]
    return mix(c,shade(stroke,l,ao,.76),sm(dist-w,3.1,-2.5)*cover)
def length2(x,y):return sqrt(x*x+y*y)
def skin(tag,u,v,x,y,z,l,ao):
    if tag=='chin':
        return shade(np.array([129,61,43]),l,ao)
    if tag.startswith('shell'):
        c=portrait(1156+(u-.538)*147,675-(v-898)*1.44)
        r=length2((u-.52)*2.24,(v-898)/46)
        return shade(mix(c*[.91,.91,.92],[177,78,42],sm(r,.868,1.02)),l,ao,.49)
    r=abs(x);a=abs(arctan2(x,-y))
    h=820-(z-797)/.604
    # displace irises separately, preserving the shape of the lids
    dx=x/.765
    q=abs(dx)
    shift=sm(q,36,90)*sm(q,151,119)*band(h,517,579,19)*14
    hx=438+dx-np.sign(x)*shift
    # extend the skin tones toward the temple
    hy=minimum(h,801-72*(r/168)**2)
    front=portrait(hx,hy)
    # Preserve a round limbal ring within each lid
    rr=length2(q-108,h-547)
    iris=portrait(438+np.sign(x)*(q-15),h)
    front=mix(front,iris,sm(rr,38,30)*sm(h,578,569))
    # Wrap a skin wash from the profile study to the back of the ears.
    # Use y and z here so the cheek isn't stretched sideways to the jaw.
    sx=970+.221*(y+156)
    sy=723+.31*(899-z)
    side=portrait(sx,sy)
    side+=np.array([9,22,20])*sm(z,840,935)[:,None]
    side=mix(side,[182,91,60],sm(y,-117,-45)*.74)
    side=gain(side,1-.255*sm(z,879,807)-.18*sm(z,972,1050))
    side=side*np.array([1.,1.014,1.04])
    # Keep the lash corners, eyebrows and laughing creases in the study.
    lid=band(h,472,573,16)
    brow=band(h,384,444,28)
    limit=132+53*lid+49*brow+45*sm(h,407,384)-26*sm(h,690,760)
    blend=sm(q,limit-14,limit+22)
    blend=maximum(blend,sm(a,.89,1.04))
    blend=maximum(blend,sm(h,765,820)*sm(q,65,140))
    # Warm blush brushed onto the curved apple of each cheek. Retain
    # the freckles and highlights, including those under the eyelid.
    radius=((a-.68)/.208)**2+((z-913-3*sin(a*5))/30)**2
    blush=exp(-radius)
    mottling=portrait(974+(a-.72)*81,625+(913-z)*1.14)
    detail=mottling-portrait(974+(a-.72)*81+3,622+(913-z)*1.14)
    side=side+np.array([10,-61,-33])*blush[:,None]+detail*blush[:,None]*.45
    c=mix(front,side,blend)
    # luminous warm umber skin, keep teeth, reflections and sclera bright
    bright=sm(c[:,1],144,202)*sm(c[:,2],90,165)*band(h,486,681,12)
    tint=mix([.838,.835,.914],[1.05,1.05,1.057],bright)
    c=shade(c*tint,l,ao,.48)
    rouge=ga(q/58)*ga((h-585)/34)
    c=c+(rouge+blush)[:,None]*[18,-15,-4]
    sparkle=length2(q-(108-12*np.sign(x)),h-530)
    c=mix(c,[255,245,221],.74*sm(sparkle,7.4,3.4))
    base,mask,d=hairline(x,y,z,l,ao)
    if tag.startswith('ear'):
        # The helix is an extension of the skin. Darken only the fold.
        rim=shade(mix([161,68,41],[181,81,43],sm(v,1.1,2)),l,ao,.52)
        c=mix(c,rim,sm(v,.21,1.56))
        # Follow the curve of the helix in profile instead of the edge
        # of the ear's UV island.
        distance=length2((y+75)/44,(z-898)/53)
        mask*=(1-sm(v,.07,.58)*sm(distance,1.24,.65))*sm(v,1.91,1.)
        c=gain(c,1-.1*ga((distance-.87)/.19)*sm(v,.08,.56))
    c=gain(c,1-.2*ga((d+1)/15)*sm(z,860,945))
    left=(x<0)*sm(z,1006,1028)*sm(a,.52,.78)
    mask=maximum(mask,left*sm(z+.38*y,943,978))
    c=mix(c,base,mask)
    return curl(c,x,y,z,l,ao)

def pigment(tag,u,v,attrs):
    x,y,z,nx,ny,nz,ao=attrs.T;x=x*1000;y=y*1000;z=z*1000
    norm=sqrt(nx*nx+ny*ny+nz*nz)+1e-8
    l=(-nx*.43-ny*.53+nz*.74)/norm
    l+=.22*sm(ny,0,1)
    grit=sin(1.3*x-.6*y+1.32*z)+sin(.67*x+1.83*y+.93*z)+.8*sin(.92*x+.26*y-1.3*z)
    if tag in ('face','chin') or tag.startswith(('ear','shell')):
        return skin(tag,u,v,x,y,z,l,ao)
    if tag.startswith('locks'):
        import details
        # Angular projection along the arc of the plait keeps the weave
        # flowing across the individual low-poly faces.
        s=np.sign(x)
        xx=abs(x)+.115*(y-86-.335*(abs(x)-174))/(1+.115*.335)
        yy=y-.335*(xx-174)-7.5*(1-s)
        zz=z+4-s*(.65*(v-1)+2)
        arc=arctan2(xx-247,976-zz)
        along=4.10+5.17*arc
        radial=117-length2(xx-247,976-zz)
        theta=arctan2(radial,yy-98-7*(along-4))
        uu=(theta+5*pi/6)/(2*pi)
        plait=details.braid(uu,along,l,ao)
        root=temple(x,y,z,l,ao)
        c=mix(root,plait,sm(v,.5,2.02))
        # Brush the tuft along its curve, tapering the highlights.
        t=(zz-913)/62
        tx=xx-337-21*sin(t*pi*.99)
        f=.145*tx+.039*yy+.51*sin(.17*tx+t*3)
        val=.10*cos(3*f)+.062*cos(7*f)+.21*cos(f)-.18*ga(t/.37)
        tuft=shade(gain([86,43,28],1+val),l,ao)
        tuft+=np.array([58,36,21])*(ga((t-.62+.093*sin(f))/.23)*(.66+val))[:,None]
        c=mix(c,tuft,sm(v,8.04,9.9))
        c=gain(c,1-.34*ga((v-9)/1.28))
        bow,mask=details.hair_tie(u,v,l,ao)
        return mix(c,bow,mask)
    if tag=='bangs':
        base=hair(5*u+.135*sin(v*.9),v/5,l,ao)
        col=portrait(353+45*wave(v*.52+u*4),355+53*wave(u*8+.17*sin(v)))
        c=mix(base,shade(col,l,ao,.72),.45)
        long=sin(u*2*pi*8+.7*cos(v*1.9+u*7)-v*.89)
        c=gain(c,1.026+.12*long+.062*sin(v*3-long*1.21))
        # a little skin softens the junction under the lock
        root=sm(x,0,17)*sm(z,1065,1035)*sm(v,.63,.11)
        c=mix(c,temple(x,y,z,l,ao),sm(v,1.31,.06))
        return mix(c,[159,80,45],root)
    if tag=='cap':
        wool=fleece(1650*u,37*v,l,ao)
        p=u*22+.17*sin(v*.72+2*pi*u*2)
        d=2*(p%1)-1
        cable=(v*1.49+abs(d)*.444+.13*sin(2*pi*u*3))%1
        knot=.95+.131*cos(3.1*d+.15)+.111*cos(6.28*(cable-.52))+.035*sin(6.28*cable*4+d)+.015*grit
        knot+=.048*sin(6.28*cable*2)-.095*ga(d/.14)
        c=shade(gain([248,101,21],knot),l,ao,1.13)
        return mix(wool,c,sm(v,4.14,4.19))
    if tag in ('pom','crown'):
        import details
        return details.wool_ball(x,y,z,l,ao,study)
    if tag=='wrap':
        q=v+.23*sin(4*pi*u+v*.6)
        fold=(1-.3*ga((q-4)/.5)-.16*ga((q-1)/.44))*(1+.06*cos(q*2.7))
        wool=portrait(358+69*wave(22*u+.08*sin(v*1.3)),878+34*wave(v*1.49))
        base=mix([19,121,131],wool*[.86,1.29,1.26],.33)
        fold*=1-.24*ga((q-4.21)/.44)+.09*ga((q-5.5)/.68)+.075*ga((q-3)/.55)
        fold*=1+.06*sin(q*4.7+.3*sin(4*pi*u))
        return shade(gain(base,fold+.016*grit),l,ao,1.24)
    if tag=='tail':
        mu=np.clip((u-.5)*2.26,-.48,.48)
        a=229-v*4.6+mu*(66+5*v)
        b=496+45.2*v
        c=concept(a,b)
        c=c*[.87,1.24,1.21]
        c=mix([24,113,123],c,sm(abs(u-.5),.32,.21))
        c=mix(c,[246,206,145],sm(c[:,0],89,166))
        return shade(c,l,ao,.75)
    if tag=='bag':
        c=concept(1266+(u-.5)*226,592-(v-548)*.748)
        return shade(c,l,ao,.65)
    import details
    fields=(u,v,x,y,z,l,ao,grit)
    if tag=='gusset':return details.satchel(*fields)
    if tag.startswith('boot'):return details.boot(*fields)
    if tag.startswith('thumb'):return shade(gain([237,85,18],1+grit*.018-.1*ga(v/.55)),l,ao,1.26)
    if tag.startswith('arm'):return details.arm(*fields)
    if tag=='coat':return details.parka(*fields)
def bake_atlas(obj,boxes):
    global portrait,concept,study
    portrait=pic('portrait.png');concept=pic('concept.png')
    study=pic("concept-v2.png")
    surf=bake.surface_bake(obj,obj.data,96)
    out=np.zeros((1024,1024,3),'f')
    for name,(xx,yy,w,h) in layout.items():
        a=surf[yy:yy+h,xx:xx+w]
        j,i=np.where(a[:,:,7]>.1)
        lo,hi=boxes[name]
        u,v=(lo+(hi-lo)*(np.stack([i,j],1)-4.5)/[w-10,h-10]).T
        out[yy+j,xx+i]=pigment(name,u,v,a[j,i,:7])
    return bake.expand(out,surf[:,:,7]>.1,10)
def save_image(path,p,quality=88):
    h,w=p.shape[:2];im=bpy.data.images.new('Snowsong',width=w,height=h,alpha=False)
    f=np.ones((h,w,4),dtype='f')
    f[:,:,:3]=np.clip(p[::-1,:,:3],0,1)
    im.pixels.foreach_set(f.ravel())
    im.filepath_raw=os.path.abspath(path)
    im.file_format='PNG' if path.endswith('.png') else 'JPEG'
    im.save(quality=quality)
    bpy.data.images.remove(im)
def material(obj,p):
    path='tmp/tove.jpg'
    save_image(path,p/255)
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    mat=bpy.data.materials.new('body');mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=1
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    obj.data.materials.append(mat)
    print('texture',os.path.getsize(path))
    return im
