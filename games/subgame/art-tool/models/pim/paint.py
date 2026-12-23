import numpy as np, bpy,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi
from numpy import sin,cos,exp,sqrt,abs,clip,maximum,minimum
from bake import expand
from sculpt import charts
def raster(body,info):
    m=body.data
    pts=np.array([v.co[:] for v in m.vertices])
    normal=np.array([v.normal[:] for v in m.vertices])
    ids=np.array([p.vertices[:] for p in m.polygons])
    tree=BVHTree.FromPolygons(pts,ids,all_triangles=True)
    ns=84
    a=np.arange(ns)*2*pi*.61803399;z=(np.arange(ns)+.5)*2/ns-1;r=sqrt(1-z*z)
    dirs=[Vector(v) for v in np.array([r*cos(a),r*sin(a),z]).T]
    def ambient(x,y):
        p=Vector(x);n=Vector(y);p+=n*.002
        oc=0
        for ray in dirs:
            c=ray.dot(n)
            if c>.03:
                d=tree.ray_cast(p,ray,.235)[3]
                if d is not None:oc+=c*(1-d/.235)**2
        return min(1,oc*4/ns)
    AO=np.array([ambient(x,y) for x,y in zip(pts,normal)])
    at=np.column_stack((pts*1000,normal,AO))
    labels=np.array([v.value for v in m.attributes['cloth'].data])
    uv=(np.array([l.uv[:] for l in m.uv_layers.active.data])*[1024,-1024]+[0,1024]).reshape(-1,3,2)
    attr=np.zeros((1024,1024,10),dtype='f')
    for i,t in enumerate(uv):
        lo=np.floor(t.min(0)).astype(int);hi=np.ceil(t.max(0)).astype(int)
        y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
        den=np.linalg.inv(np.column_stack((t,np.ones(3))))
        w=np.stack([x+.5,y+.5,np.ones_like(x)],-1)@den
        mask=(w.min(-1)>=-1e-7)
        vals=np.column_stack((np.full(3,labels[i]+1),at[ids[i]],info[i]))
        attr[y[mask],x[mask]]=w[mask]@vals
    # Local occlusion on a two-pixel grid catches contact shadows under
    # the fringe, scarf, cuffs, trouser gathers and folded letters.
    sub=attr[::2,::2]
    ij=sub[:,:,0]>0
    points=sub[ij]
    close=np.empty(len(points),'f')
    for i,p in enumerate(points):
        n=Vector(p[4:7]).normalized()
        start=Vector(p[1:4])*.001+n*.0022
        val=0.
        for ray in dirs[::2]:
            c=ray.dot(n)
            if c>.115:
                d=tree.ray_cast(start,ray,.118)[3]
                if d is not None:val+=c*(1-d/.118)**2
        close[i]=val*8/ns
    grid=np.zeros_like(ij,dtype='f');grid[ij]=close
    co=np.repeat(np.repeat(grid,2,0),2,1)
    ch=np.repeat(np.repeat(sub[:,:,0],2,0),2,1)
    val=attr[:,:,7]*.15;w=np.full_like(val,.15)
    for i in range(-2,3):
        for j in range(-2,3):
            a=np.roll(ch,(i,j),axis=(0,1))==attr[:,:,0]
            amt=a*exp(-((i+.5)**2+(j+.5)**2)/4.7)
            val+=amt*np.roll(co,(i,j),axis=(0,1));w+=amt
    attr[:,:,7]=attr[:,:,7]*.62+.70*val/w
    print('atlas coverage',round(np.mean(attr[:,:,0]>0)*100,2))
    return attr
def fade(x,a,b):
    t=clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def gauss(x,w=1):return exp(-(x/w)**2)
def blend(a,b,t):return a+(np.array(b)-a)*np.asarray(t)[...,None]
def sample(a,x,y):
    x=clip(x-.5,0,a.shape[1]-1.001);y=clip(y-.5,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[...,None];v=(y-j)[...,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def source():
    im=bpy.data.images.load(os.path.abspath('pim-concept.png'))
    w,h=im.size[:]
    p=np.empty(w*h*4,'f');im.pixels.foreach_get(p)
    bpy.data.images.remove(im)
    return p.reshape(h,w,4)[::-1,:,:3]*255
def apply(body,atlas):
    path=os.path.abspath('tmp/paint.jpg')
    im=bpy.data.images.new('Pim',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='sRGB'
    p=np.ones((1024,1024,4),'f');p[:,:,:3]=clip(atlas[::-1]/255,0,1)
    im.pixels.foreach_set(p.ravel())
    sc=bpy.context.scene;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.color_mode='RGB'
    for quality in [96,94,92,90,88,86,84,82]:
        sc.render.image_settings.quality=quality
        im.save_render(path,scene=sc)
        if os.path.getsize(path)<254000:break
    print('JPG',quality,os.path.getsize(path))
    bpy.data.images.remove(im)
    im=bpy.data.images.load(path,check_existing=False);im.pack()
    m=bpy.data.materials.new('body');m.use_nodes=True;m.use_backface_culling=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    m.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    m.node_tree.nodes.active=tex
    body.data.materials.append(m)
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
def band(x,r,f=1.2):return fade(abs(x),r+f,r-f)
def box(x,y,w,h,r):
    dx=abs(x)-w+r;dy=abs(y)-h+r
    return sqrt(maximum(dx,0)**2+maximum(dy,0)**2)+minimum(maximum(dx,dy),0)-r
def seg(x,y,p,q):
    dx,dy=q[0]-p[0],q[1]-p[1]
    X=x-p[0];Y=y-p[1]
    t=clip((X*dx+Y*dy)/(dx*dx+dy*dy),0,1)
    return sqrt((X-dx*t)**2+(Y-dy*t)**2)
def path(x,y,*pts):
    return np.minimum.reduce([seg(x,y,p,q) for p,q in zip(pts,pts[1:])])
def dash(x,p=11):return fade(sin(2*pi*x/p),-.65,.2)
def shift(col,amt):return col+np.asarray(amt)[...,None]*[1,.86,.72]
def dark(col,amt):return col*(1-np.asarray(amt)[...,None]*[.79,1,1.1])
def stud(col,x,y,r,shade):
    dx=x/r;dy=y/r;d=sqrt(dx*dx+dy*dy)
    col=dark(col,.82*gauss(d-1,.4))
    t=clip(.54*dy-.4*dx+.54,0,1)
    button=blend(np.array([147,68,20]),[255,203,78],t)
    button=shift(button,69*gauss(d-.84,.09)+97*gauss(dx+.33,.29)*gauss(dy-.38,.22))
    return blend(col,button*(.63+.37*shade),fade(d,1.08,.93))
def seam(col,d,t,bright=(255,207,127),space=11):
    col=dark(col,.46*gauss(d,3.2))
    col=shift(col,17*gauss(d+4,2.1))
    return blend(col,bright,band(d+6,1.15,1.14)*dash(t,space)*.8)
def layer(col,mark,d):
    col=dark(col,.62*gauss(d,6)+.25*gauss(d,13))
    mark=dark(mark,.6*gauss(d+1,1.9))
    mark=shift(mark,30*gauss(d+3.7,1.5))
    return blend(col,mark,fade(d,1.7,-1.4))
def buckle(col,x,y,shade):
    d=abs(box(x,y,21,13,6))
    col=dark(col,gauss(d,5)*.88)
    ramp=clip(.58+.023*y-.013*x+.32*sin(d*1.2+1.6),0,1)
    gold=blend(np.array([145,70,22]),[255,202,86],ramp)
    gold=shift(gold,77*gauss(d-.8,1)+78*gauss(x+11,4)*gauss(y-12,4))
    return blend(col,gold*(.7+.3*shade),band(d,3.3))
def straps(col,x,y,z,shade):
    # leather with hand sewn welts and sliders
    for s in [-1,1]:
        X=np.where(y<0,x-s*(51+.088*(z-530)+3*sin(z*.026)),(x+s*.49*(z-643))*.895)
        Y=z-(531+s*3)
        d=sqrt(X**2+minimum(Y,0)**2)-16-3*gauss(Y,23)
        leather=shade*[106,54,33]
        leather=shift(leather,9*cos(X*.16)+19*gauss(X+10,4)+11*gauss(Y-25,6))
        leather=blend(leather,[243,180,107],band(d+5,1.03,1.4)*dash(Y,9)*.7)
        leather=dark(leather,.54*gauss(Y-29,1.8)+.30*gauss(Y-32,2))
        col=layer(col,leather,d)
        col=stud(col,X,Y,11.8,shade)
        col=buckle(col,X,(Y-92+s*4-.1*s*X)+500*(y>0),shade)
    return col
def cloth(x,y,z,t,v,shade):
    cream=shade*[255,225,181]
    h=x+sin(z*.04+t)*5
    f=(cos(.094*h+1.5*sin(z*.029))+.38*sin(x*.23+z*.05))
    cream=shift(cream,13*f)
    cream=dark(cream,.2*gauss(h-30*sin(z*.013),9)*gauss(z-583,35)+.22*gauss(abs(x)-96+.33*(z-620),8)*gauss(z-642,39))
    cream=dark(cream,.23*gauss(z-567-7*sin(t*3),13)+.22*gauss(z-704-22*sin(t*4),20))
    p=x-2*sin(z*.05)
    placket=seam(cream,abs(p)-16,z,(255,245,199))
    for H in [585,655]:
        d=sqrt(p*p+(z-H)**2)
        placket=dark(placket,.31*gauss(d-9,3.5)+.4*gauss(d,3))
        placket=shift(placket,31*gauss(d-6,2))
    cream=blend(cream,placket,1.*(y<0))
    # shadows & topstitching on trouser waistband
    low=shade*[221,142,34]
    low=shift(low,(12*sin(14*t+z*.012)+7*cos(8*t-z*.03))*fade(z,536,488)*fade(z,417,488))
    low=dark(low,.18*gauss(z-510,7)+.26*gauss(z-545,7))
    low=seam(low,513-z,t*104)
    low=dark(low,.34*gauss(x+5,2)*fade(z,520,498)+.18*gauss(x-11,2)*fade(z,519,492)*(y<0))
    low=blend(trouser(x,y,z,shade),low,fade(z,415,490))
    col=blend(low,cream,fade(v,547,550))
    return straps(col,x,y,z,shade)
def patchwork(col,x,y,z,shade):
    X=x+97;Y=z-294
    h=X*.958+Y*.29;w=Y*.958-X*.29
    d=box(h,w,44,43,14)+1.2*sin(.15*h)*cos(.18*w)
    leather=shade*[170,69,40]
    leather=shift(leather,6*cos(.13*h+.15*w)+3*sin(.68*w+.4*h))
    col=layer(col,leather,d)
    thread=np.full_like(h,1000)
    for i in [-1,1]:
        for t,r in [(-28,-3),(-6,3),(17,-2),(31,1)]:
            thread=minimum(thread,seg(h,w,(t,i*50),(t+r,i*35)))
        for t,r in [(-27,-4),(-2,3),(23,-3)]:
            thread=minimum(thread,seg(h,w,(i*52,t),(i*36,t+r)))
    col=dark(col,.75*gauss(thread,4.8))
    return blend(col,[255,214,142],band(thread,2.6))
def pocket(col,x,y,z,shade):
    h=x+66;w=z-407+.09*h
    d=maximum(box(h,w,52,45,11),-w-48+.28*abs(h))
    flap=seam(shade*[217,134,36],d,h+w,[255,215,139],13)
    flap=dark(flap,.38*gauss(w-31,3))
    flap=shift(flap,31*gauss(w-35,3))
    flap=blend(flap,[255,222,149],dash(h,12)*band(w-28,1.6))
    return layer(col,flap,d)
def trouser(x,y,z,shade):
    col=shade*[221,142,34]
    f=abs(x)+.24*(z-395)+5*sin(y*.05+z*.026)
    col=shift(col,10*sin(f*.095)+3*sin(z*.06+.15*y))
    col=dark(col,.13*gauss(x,12)*fade(z,430,388)+.26*gauss(x+4,2.4))
    col=dark(col,.21*gauss(abs(x)+.34*(z-400)-104+6*sin(y*.06),6)+.24*gauss(abs(x)+.20*(z-400)-48+3*sin(y*.04),7))
    return col
def pants(x,y,z,t,v,shade):
    col=shade*[221,142,34]
    # gathered cloth catching light at knees
    q=t+.21*sin(t*2+z*.017)+v*.0017
    rib=sin(q*7.0)+.44*sin(q*10.0-1)
    amt=gauss(v-147,44)+.56*gauss(v,65)
    col=shift(col,amt*16*rib+8*sin(4*t-v*.032))
    col=dark(col,.43*gauss(rib+1.26,.4)*amt+.36*gauss(v-179,11))
    col=seam(col,80*(t-pi/2)+3*sin(z*.04),z,[253,192,104],13)
    ribbed=shade*[211,132,31]
    ribbed=shift(ribbed,13*sin(20*t)+25*gauss(v-210,6))
    col=blend(col,ribbed,fade(v,179,186))
    return blend(trouser(x,y,z,shade),col,fade(z,401,338))
def shoes(x,y,z,u,v,s,shade):
    # top of the toe cap, foxing and dark sole
    X=x*s-77+.125*y;toe=fade(y,-93,-177)
    col=shade*[145,74,39]
    col=shift(col,gauss(x*s-65,49)*gauss(z-71,23)*(17+41*toe))
    col=dark(col,.49*gauss(v-50,14)*fade(y,-56,-103)+.49*gauss(v-14,9)+.40*gauss(v-156,6))
    col=seam(col,-y-126+.008*X**2,z+X,[243,174,91],12)
    col=dark(col,.23*gauss(y+89,18))
    col=seam(col,y-28,z+X,[231,156,79])
    col=seam(col,v-159,u*668,[254,191,100],14)
    col=shift(col,22*gauss(v-38,7)+11*gauss(v-145,7))
    sole=shade*[85,48,31]
    sole=shift(sole,26*gauss(v-177,3)+13*gauss(v-183,6))
    sole=dark(sole,.46*gauss(v-197,6)+.42*gauss(v-186,2)+.25*fade(v,188,194)*band(sin(17*pi*u),.3,.12))
    col=blend(col,sole,fade(v,164,167))
    # round leather laces with brass eyelets
    h=v+abs(X)*.27+1000*(y>0)
    for i in [0,1,2]:
        D=53+i*18
        col=stud(col,abs(X)-32,h-D,6.2,shade)
        for s1 in [-1,1]:
            d=seg(X,h,(-31*s1,D),(31*s1,D+16))
            col=dark(col,.81*gauss(d,7.8))
            col=blend(col,shift(shade*[234,160,85],30*gauss(d,2)),band(d,4))
    for side in [-1,1]:
        d=path(X*side,h,(0,62),(18,45),(36,44),(40,54),(34,62),(12,64),(0,62))
        col=dark(col,.79*gauss(d,7))
        col=blend(col,shift(shade*[243,161,80],34*gauss(d,2.5)),band(d,4))
    col=stud(col,X,h-62,8,shade)
    # nicks
    for i in range(8):
        xpos=24*sin(i*7+s)+25*(-1)**i
        cx=X-xpos;cy=z-51-13*cos(i*4+s)
        col=shift(col,56*gauss(cy-.54*cx,1.5)*gauss(cx,5+i%5)*toe)
    return col
def paint(body,info):
    attr=raster(body,info);art=source()
    mask=attr[:,:,0]>.1;sel=attr[mask];rgb=np.zeros((len(sel),3),'f')
    rng=np.random.default_rng(842)
    for i,k in enumerate(charts):
        ix=sel[:,0]==i+1
        if not ix.any():continue
        x,y,z,a,b,c,ao,u,v=sel[ix,1:].T
        l=sqrt(a*a+b*b+c*c)+1e-6;a/=l;b/=l;c/=l
        light=clip(.50-.31*a-.27*b+.57*c,0,1)
        lit=(.62+.48*light)*(1-.63*ao)
        shade=np.stack([lit**.80,lit**1.12,lit**1.24],1)
        t=2*pi*(u-.5)
        # dry-brush grain, with broader broken patches underneath
        grain=2.05*rng.standard_normal(len(x))+1.8*sin(x*.44+y*.37+z*.96+2*sin(.15*z))+1.6*sin(z*.23-x*.35+sin(y*.12))
        skin=np.array([224,124,71])*shade
        col=skin
        if k=='face':
            X=305+x/1.34-.087*(z-995)/1.28
            Y=230-(z-995)/1.28-.086*x/1.34
            mid=304+(Y-230)*.082
            # open up the notch between incisors
            X-=1.94*np.tanh((X-308)/1.5)*gauss(X-308,9)*gauss(Y-263,9)
            ink=sample(art,X,Y)
            m=abs(X-mid)
            span=np.interp(Y,[125,155,180,205,230,257,284,315,331],[20,54,83,84,83,79,75,46,12])
            part=fade(m,span+2,span-11-19*fade(Y,237,260))*fade(Y,137,154)*fade(Y,329,312)
            # keep stray pixels of the painted fringe out of the temples
            part*=1-fade(m,50,74)*fade(Y,192,166)*(X<293)
            part*=1-fade(m,65,80)*fade(Y,199,161)*(X>313)
            part*=1-fade(X,364,371)*fade(Y,236,196)
            part*=1-fade(X,366,371)*fade(Y,204,219)
            part*=1-fade(X,231,215)*fade(Y,220,237)
            ink=dark(ink,.15*ao)
            col=blend(col,[223,115,66],fade(m,96,69)*fade(Y,201,239)*fade(Y,320,279)*.78)
            col=blend(col,ink,part)
            col=shift(col,6*gauss(x+60,40)*gauss(z-970,65))
            col=dark(col,.17*fade(Y,168,136)+.11*fade(m,64,86)*gauss(Y-182,32))
            grain*=.4
        if k.startswith('ear'):
            col=blend(skin,[239,127,66],.4*gauss(v-82,21))
            col=dark(col,.36*gauss(v-116,16)+.26*gauss(v-135,21))
            col=shift(col,24*gauss(v-84,18)*fade(z,908,966))
            s=-1 if k=='ear-1' else 1
            col=shift(col,21*gauss(z-918,15)*gauss(x*s-145,17))
            col=shift(col,23*gauss(v-112,10)*gauss(x*s-173,12))
            col=blend(col,[168,57,29],.57*fade(v,69,117)*gauss(z-949,24))
            col=shift(col,20*gauss(x*s-146,10)*gauss(z-936,13))
            # helix and the small returning fold of the ear
            ex=x*s-161;ez=z-941
            bowl=fade(v,81,105)
            crescent=sqrt((ex-7-.24*ez)**2+(ez+1)**2*.77)
            col=dark(col,bowl*(.53*gauss(ex+.2*ez+4,10)*gauss(ez-4,15)+.14*gauss(crescent-13,4)))
            col=shift(col,38*gauss(crescent-15,5)*bowl*fade(ex,-11,8))
            col=shift(col,43*gauss(ex+11,7)*gauss(ez+1,9)*bowl)
            col=shift(col,25*gauss(v-85,9)*fade(ez,-5,31))
        if k.startswith(('palm','wrist','thumb','digit','stocking')):
            col=shift(col,13*gauss(z-535,35))
            col=blend(col,shade*[246,146,88],.26*fade(z,531,460))
            if k.startswith('digit'):
                col=dark(col,.18*gauss(v-.42,.08)*fade(a*(-1 if 'L' in k else 1),.3,-.2))
                nail=gauss(v-.68,.13)*gauss(u-.48,.116)
                col=dark(col,.14*gauss(v-.8,.045))
                col=shift(col,42*nail)
                col=dark(col,.07*gauss(v,.22))
            if k.startswith('wrist'):
                col=dark(col,.44*gauss(v-27,20)+.05*gauss(v-154,3))
                col=shift(col,7*gauss(v-96,39)*cos(t))
        if k.startswith(('curl','cap')) or k=='nape':
            val=clip(.32-.29*a-.32*b+.58*c,0,1)
            hair=blend(np.array([27,18,24]),[79,59,57],val**1.57)
            hair=dark(hair,ao*.52)
            if k.startswith('curl'):
                n=int(k[4:])
                f=v/v.max()
                q=u*2*pi+.29*sin(f*4+n)+.14*f
                clumps=.63*cos(3*q)+.43*sin(5*q+.4)+.27*sin(7*q)
                brush=1.9*sin(q*22+sin(11*q))+.9*sin(q*32)
                shine=gauss(f-.53-.087*cos(2*q),.16)
                hair=shift(hair,(12*clumps+1.3*brush+19*shine+.86*grain)*(.4+.6*val))
                hair=dark(hair,.30*gauss(f,.22)+.23*gauss(clumps+1,.34))
                hair=shift(hair,gauss(f-.64,.31)*(4*sin(11*q)+3*sin(17*q+.6)))
            else:
                hair=shift(hair,4*sin(.08*x+z*.033+y*.11))
                hair=dark(hair,.29*gauss(z-1172,43))
            col=blend(col,hair,fade(z,882,944)) if k=='nape' else hair
            grain*=.43
        if k.startswith(('stamp','letter')):
            col=shade*[248,216,165]
            if k=='stamp-1':col=sample(art,u,v)
            if k=='stamp1':col=blend(col,sample(art,u,v),.5*(1-gauss(u-411,24)*gauss(v-91,23)))
            if k.startswith('letter') and 'edge' not in k:
                col=blend(np.array([255,246,213]),[235,156,78],fade(u-30+.42*(v-22),-11,4))
                col=shift(col,31*gauss(u-30-.72*(v-22),2))
                col=dark(col,.41*gauss(u-30+.28*(v-22),1.4))
                col=blend(col,[203,68,27],.71*gauss(sqrt((u-26)**2+(v-35)**2)-5,1.45))
        if k=='shirt':
            col=cloth(x,y,z,t,v,shade)
            if np.any(y>0):col=blend(col,pocket(col,x,y,z,shade),fade(y,18,49))
        if k.startswith('sleeve'):
            col=shade*[255,228,186]
            q=v+6*sin(t*3+v*.04+.56)
            col=dark(col,.20*gauss(q-96,14)+.26*gauss(q-154,9)+.42*gauss(v-210,9))
            col=shift(col,15*gauss(q-125,11)+21*gauss(q-181,14)+8*sin(t*6+q*.05)*gauss(v-73,41))
            col=seam(col,q-199,u*415,[255,245,199],12)
        if k.startswith(('tail','scarf','knot')):
            teal=shade*[20,156,149]
            col=teal
            if k=='scarf':
                q=v+4*sin(t*4+v*.036)+3*sin(t*7+v*.01)
                col=dark(col,.52*gauss(q-89,11)+.31*gauss(q-155,27)+.42*gauss(q-18,11))
                col=shift(col,12*gauss(v-113,12)+12*gauss(q-60,13))
                col=seam(col,32-q,u*726,[237,177,71],13)
            if k=='knot':
                d=v+8*sin(t+.22)
                col=dark(col,.54*gauss(d-66,7)+.54*gauss(d-17,6))
                col=shift(col,26*gauss(d-43,15)+8*cos(v*.25+sin(t)))
            if k.startswith('tail'):
                col=dark(col,.4*gauss(v,23)+.25*gauss(u-.51,.06))
                col=shift(col,12*sin(4*t+.03*v)+6*sin(6*t-.014*v))
                col=seam(col,abs(sin(t*1.0+.28))*39-38+9*fade(v,100,130),v,[255,185,71],13)
            grain*=1.13
        if k.startswith('pants'):
            col=pants(x,y,z,t,v,shade)
            if k=='pantsL':
                col=blend(col,patchwork(col,x,y,z,shade),fade(y,-30,-58))
                col=blend(col,pocket(col,x,y,z,shade),fade(y,14,31))
        if k.startswith('stocking'):
            sock=shade*[251,223,175]
            if k.endswith('L'):
                for r in (59,83,105):sock=blend(sock,shade*[95,124,126],band(v-r,5.6))
                sock=dark(sock,.23*gauss(v-48,2.5))
                col=blend(col,sock,fade(v,42,45))
            else:
                sock=dark(sock,.29*gauss(v-107,4))
                sock=shift(sock,23*gauss(v-91,8))
                col=blend(col,sock,fade(v,73,76))
        if k.startswith('shoe'):col=shoes(x,y,z,u,v,1 if k.endswith('R') else -1,shade)
        if k.startswith('sole'):col=shade*[63,36,27]
        rgb[ix]=shift(col,grain)
    atlas=np.zeros((1024,1024,3),'f');atlas[mask]=rgb
    return expand(atlas,mask.copy(),10)
