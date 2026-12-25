import os,math,bpy
import numpy as np
import sculpture as S
from mathutils import Vector
from mathutils.bvhtree import BVHTree
pi=np.pi
def sat(x):return np.clip(x,0,1)
def fade(x,a,b):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def mix(a,b,f):
    return np.asarray(a)+(np.asarray(b)-np.asarray(a))*np.asarray(f)[...,None]
def times(a,f):return np.asarray(a)*np.asarray(f)[...,None]
def art():
    im=bpy.data.images.load(os.path.abspath('turnaround.png'),check_existing=False)
    w,h=im.size
    a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1,:,:3].copy()*255
def sample(img,x,y):
    a=np.clip(x-.5,0,img.shape[1]-1.01)
    b=np.clip(y-.5,0,img.shape[0]-1.01)
    i,j=a.astype(int),b.astype(int)
    return mix(mix(img[j,i],img[j,i+1],a-i),mix(img[j+1,i],img[j+1,i+1],a-i),b-j)
def exposure(p,n,tree):
    # precompute diffuse accessibility on the continuous sculpture
    vec=[]
    N=60
    for k in range(N):
        t=2*pi*k*.6180339887;z=2*(k+.5)/N-1;r=math.sqrt(1-z*z)
        vec.append(Vector((r*math.cos(t),r*math.sin(t),z)))
    def probe(co,no):
        d=Vector(co)+Vector(no)*.004
        occ=0
        for v in vec:
            f=v.dot(no)
            if f<=0:continue
            q,_,_,r=tree.ray_cast(d,v,.25)
            if q:occ+=f*(1-r/.25)**1.7
        return occ/(N*.25)
    return np.array([probe(x,y) for x,y in zip(p,n)])
def length(x,y):return np.hypot(x,y)
def crease(u,v,a,b,width=1.,amt=1.0):
    x,y=b[0]-a[0],b[1]-a[1]
    t=sat(((u-a[0])*x+(v-a[1])*y)/(x*x+y*y))
    h=(u-a[0])-t*x;k=(v-a[1])-t*y
    d=np.hypot(h,k)/width
    e=np.sign(k*x-h*y)
    return amt*((22+9*e)*np.exp(-((d-1.45)/1.04)**2)-44*np.exp(-(d/.9)**2)-26*(e>0)*np.exp(-d/6.4))
def paint(tag,params,im):
    x,y,z,nx,ny,nz,oc,u,v,a,b,c,d,e=params.T
    s=-1 if tag.endswith('L') else 1
    light=(-.39*nx-.46*ny+.79*nz)
    key=sat(light*.62+.50)
    col=mix([142,96,116],[255,226,182],key**.74)
    col+=times([21,22,27],sat(.62+.57*nz))
    val=1.
    if tag=='mask':
        col=sample(im,a,b)
        # warm paper above the brow, away from the separate crown
        cloud=fade(b,174,151)*fade(abs(a-610),168,85)
        col=mix(col,[255,223,182],cloud)
        col=times(col,1.005+.036*light-.08*fade(nx,.60,1.))
        col+=times([5,9,7],np.exp(-((b-330)/70)**2)*fade(col[:,0]-col[:,2],50,134))
        # brighten honey irises and glints
        r=length(abs(a-607)-117,b-308)
        col+=times([8,13,12],fade(r,74,65))
        # separate ivory catch light on each pupil
        hi=np.minimum(length(a-484,b-270),length(a-681,b-273))
        col=mix(col,[255,254,232],fade(hi,11,6)*.96)
        d=length((a-618)*1.44,b-374)
        col-=times([47,45,39],np.exp(-d*d/3000)*fade(r,77,104)*fade(abs(a-610),28,45))
        val=.17
    elif tag.startswith('temple'):
        # triangular valley where the page corner turns over
        col=mix([115,59,75],[255,213,162],key**.67)
        col+=times([22,23,29],key)
        g=crease(a,b,(4,3.99),(6,1.05),.092,1.21)+crease(a,b,(6,1.05),(8.25,3.94),.074,1.08)
        g+=crease(a,b,(7,2),(9,3),.087)+crease(a,b,(9,3),(10.8,2.14),.083)
        g+=crease(a,b,(9,3),(9,.97),.065,.82)+crease(a,b,(8,2),(10,2.06),.095,1.5)
        g-=52*fade(a,6.79,8.25)*fade(a,10.6,9.4)*fade(b,2.01,1.81)
        g+=19*fade(a,7.4,8.4)*fade(a,10.4,9.6)*fade(b,2.03,2.36)
        g-=27*fade(b,.32,1.1)*fade(b,1.99,1.13)
        col+=times([1,.95,.8],g)
        col+=times([23,29,28],fade(b,1,.125))
        edge=mix([124,76,87],[255,213,161],fade(z,.88,1.32)*.71+.225*key)
        col=mix(col,edge,fade(b,3.32,4)*.92)
    elif tag=='nape':
        xx=abs(u-.5)*2
        warmth=fade(v,.88,.29)*.68+key*.46
        col=mix([136,87,114],[255,221,175],warmth**.65)
        col+=times([20,19,19],(.5-.5*nx))
        g=crease(xx,v,(.0,.755),(.91,.287),.014,1.82)+crease(xx,v,(.0,.756),(.826,.795),.014,.91)
        g+=crease(xx,v,(.0,.755),(.0,.03),.011,.53)+crease(xx,v,(.70,.394),(.37,.11),.011,.99)
        g+=17*fade(.755-xx*.514-v,.01,.085)-28*fade(v,.78,.984)
        g+=9*np.sin(13*xx+6*v)*fade(v,.74,.44)
        col+=times([1,.95,.84],g)
        edge=mix([124,76,87],[255,213,161],fade(z,.88,1.32)*.71+.225*key)
        col=mix(col,edge,fade(a,.49,0)*.95)
    elif tag=='bib':
        col=sample(im,a,b)
        col-=times([47,45,38],np.exp(-((length(a-617,b-549)-54)/13)**2)*fade(length(a-612,b-540),54,60))
        # soft shadow from the mask, plummy side feathers
        col=times(col,1+.10*light-.048*c-.13*fade(d,2,0))
        col=mix(col,mix([113,69,114],[220,198,237],key),fade(c,2.62,4.51)*.78)
        col=mix(col,[104,62,64],.44*fade(b,707,752))
        p=0.
        for i in [2.4,4.88,7.2,9.53]:
            p+=crease(c,d,(4.03,i),(5,i-1.18),.102,1.22)+crease(c,d,(4.03,i),(3.09,i-1.28),.093,1)
        col+=times([1,.89,.8],p*fade(c,2.72,3.55))
        side=mix([97,55,101],[226,195,239],key*.83+.16)
        col=mix(col,side,fade(c,4.34,5))
        val=.55
    elif tag=='coat':
        span=abs(a)
        # Each envelope has a worn light lip, dark occlusion and a
        # midtone gradient on its face. The outer plumes stay lilac.
        lavender=mix([88,51,96],[223,194,245],key*.88+.22)
        lavender+=times([35,30,38],np.cos(span*5+b*1.7)*.23)
        paper=mix([144,72,69],[255,221,177],key*.84+.42)
        bd=1.66+.34*np.sin(b*2.62-.35)
        col=mix(paper,lavender,fade(span,bd-.045,bd+.045))
        col+=times([15,16,14],fade(span,2.1,0))
        p=-48*np.exp(-((span-bd-.052)/.235)**2)
        for i in [1.75,4.57,7.12,9.34]:
            d=b-(i-.81*span)
            p+=crease(span,b,(0,i),(1.99,i-1.61),.084,1.54)
            p+=crease(span,b,(0,i),(0,i-2.3),.046,.54)
            p-=36*fade(d,0,.19)*fade(d,1.13,.19)*fade(span,2.28,1.44)
            p+=17*fade(d,-1.68,-.42)*fade(d,0,-.12)*fade(span,1.8,.45)
        for i in [2.1,4.5,7.5,9.6]:
            p+=crease(span,b,(2.57,i),(4.04,i-1.1),.10,1.06)+crease(span,b,(2.57,i),(1.7,i-1.8),.084,1)
        col+=times([1,.89,.8],p)
        side=mix([97,55,101],[226,195,239],key*.83+.16)
        col=mix(col,side,fade(span,3.47,4))
    elif tag.startswith(('wing','lining')):
        upper=tag.startswith('wing')
        col=sample(im,a,b)
        # extend the shoulder fold in from the edge of the concept
        col=mix(col,mix([154,103,124],[255,219,173],key),fade(a,858,789)*.89)
        col=mix(col,mix([112,63,97],[215,182,234],key),fade(a,892,801)*fade(b,462,540)*.85)
        col=times(col,(.984+.08*light+.03*fade(a,780,1080)) if upper else (.88+.05*light+.035*fade(a,870,1110)))
        col+=times([1,.95,.76],crease(a,b,(806,481),(887,357),2,.62))
        col+=times([1,.95,.76],crease(a,b,(789,534),(867,454),2.1,.77)+crease(a,b,(781,580),(853,523),2.2,.82))
        col+=times([15,12,10],fade(d,.90,1))
        # sunlit bias along the upper edge, rich pigments in the airmail bands
        teal=fade(col[:,1]-col[:,0],4,48)
        vermilion=fade(col[:,0]-col[:,1],66,155)
        col=mix(col,[9,150,159],teal*.47)
        col=mix(col,[245,65,49],vermilion*.55)
        val=.49
    elif tag.startswith('edge'):
        col=mix([158,95,94],[255,206,144],fade(v,.98,.17))
        col+=times([17,17,19],fade(v,.48,0))
        t=fade(abs(x),.56,.485)
        cuff=mix([148,87,123],[255,216,165],fade(v,.89,.08))
        cuff+=times([1,.96,.87],crease(abs(x),z,(.349,.68),(.487,.858),.012,1.16))
        cuff+=times([16,19,18],np.sin(v*3.14))
        col=mix(col,cuff,t)
        val=.46
    else:col=detail(tag,params,col,key)
    col=times(col,1-val*sat(oc)*.69)
    # gentle reflected warmth under each fold
    col+=times([9,3,6],fade(nz,-.48,-.98))
    # Chromatic brush grain in model space, continuous at chart boundaries
    t=x*117+y*88+np.sin(z*62)*1.4
    g=(np.sin(t*1.66+3*z)+.75*np.sin(t*.43+z*127)+.6*np.cos(244*z+x*72))*1.76
    col+=times([1.1,1,.89],g)
    col=mix(times([1,1,1],col@[.299,.587,.114]),col,1.13)
    return col
def detail(tag,params,col,key):
    x,y,z,nx,ny,nz,oc,u,v,a,b,c,d,e=params.T
    if tag.startswith('train'):
        p=abs(a)
        col=mix([145,93,117],[255,213,170],key)
        col+=times([1,.84,.66],crease(p,b,(.65,3.97),(.28,.05),.038)+crease(p,b,(0,2.76),(.88,.45),.043))
        color=mix([18,149,151],[247,79,53],(np.sin(4*pi*a+1.6*b)>0).astype(float))
        alpha=fade(abs(b-3.41),.55,.34)*fade(abs(np.sin(4*pi*a+1.6*b)),.1,.49)
        col=mix(col,color,.92*alpha)
        col=mix(col,[166,106,75],c*.76)
    if tag.startswith(('stock','toe','briar')):
        if tag=='briar':
            cut=(v*2-u*8+.24)%1
            deep=0
        elif tag.startswith('stock'):
            cut=(u*3.03+v*1.61+.21)%1
            deep=fade(v,.26,0.)
        else:
            cut=(v*2.74+.153*np.sin(2*pi*u)+.15)%1
            deep=fade(v,.10,0.)*.33
        roll=np.sin(cut*pi)**.75
        val=(.34+.66*roll)*(.56+.6*key)
        col=mix([52,18,47],[162,49,76],val)
        col+=times([45,23,14],np.exp(-((cut-.31)/.102)**2)*key)
        col-=times([41,21,18],np.exp(-((cut-.95)/.076)**2))
        col=mix(col,[75,29,67],deep*.91)
        if tag.startswith('stock'):
            p=fade(v,.217,.15)
            col=mix(col,mix([90,48,64],[210,153,109],key),p)
        if tag=='briar' or tag.startswith('toe'):
            horn=mix([169,60,5],[255,168,17],key)
            horn+=times([38,49,39],key**5)
            if tag=='briar':
                horn+=times([27,21,12],a)
                col=mix(col,horn,fade(a,.16,.44))
            else:
                horn+=times([33,41,32],fade(v,.49,.55)*fade(v,.67,.52))
                col=mix(col,horn,fade(v,.344,.397))
    if tag.startswith('blade'):
        col=mix([35,75,43],[137,187,43],key)
        roll=np.abs(np.sin(2*pi*(u+.25)))
        col+=times([45,46,9],fade(v,0,.77)*(.6+.4*roll))
        col-=times([32,31,0],fade(roll,.46,0))
        col+=times([21,26,14],np.cos(2*pi*(v*3.5-roll*.34))**7)
    return col

def bake(o,scale=3):
    im=art()
    h=512*scale
    me=o.data
    p=np.array(S.P);nv=np.array([v.normal[:] for v in me.vertices])
    no=np.array([v.normal[:] for v in me.polygons])
    tr=BVHTree.FromPolygons(p,[tuple(f.vertices) for f in me.polygons],all_triangles=True)
    occ=exposure(p,nv,tr)
    fi=np.array(S.F)
    output=np.zeros((h,h,3),np.float32)
    known=np.zeros((h,h),bool)
    for tag,box in S.charts.items():
        sel=np.where(np.array(S.tags)==tag)[0]
        if not len(sel):continue
        uv=np.array(S.T)[sel]*scale
        vals=np.array(S.A)[sel]
        ix=fi[sel]
        blend=.18 if tag.startswith(('wing','lining','mask')) else .28
        normal=nv[ix]*(1-blend)+no[sel,None,:]*blend
        vv=(uv/scale-box[:2])/box[2:]
        attr=np.concatenate([p[ix],normal,occ[ix,None],vv,vals],axis=2).astype(np.float32)
        loc=np.floor(uv.min(1)).astype(int);wh=np.ceil(uv.max(1)).astype(int)-loc
        size=wh[:,0]*wh[:,1]
        k=np.repeat(np.arange(len(uv)),size)
        offset=np.arange(len(k))-np.repeat(size.cumsum()-size,size)
        x=offset%wh[k,0]+loc[k,0];y=offset//wh[k,0]+loc[k,1]
        d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
        det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[k]
        dx=x+.5-uv[k,0,0];dy=y+.5-uv[k,0,1]
        a=(dx*d2[k,1]-dy*d2[k,0])/det
        b=(dy*d1[k,0]-dx*d1[k,1])/det
        ok=(a>=-1e-7)&(b>=-1e-7)&(a+b<=1.0000001)
        k=k[ok];x=x[ok];y=y[ok]
        a=a[ok,None];b=b[ok,None]
        params=attr[k,0]*(1-a-b)+attr[k,1]*a+attr[k,2]*b
        col=paint(tag,params,im)
        output[y,x]=col;known[y,x]=True
    print('occupied UV',round(known.mean()*100,2))
    # Outward colour dilation, then downsample
    w=known.reshape(512,scale,512,scale).sum((1,3))
    output=output.reshape(512,scale,512,scale,3).sum((1,3))/np.maximum(w,1)[:,:,None]
    from bake import expand
    output=expand(output.astype('f'),w>0,11)
    output[output.sum(2)==0]=[157,106,103]
    return sat(output/255)
def save(rgb,file):
    h,w=rgb.shape[:2]
    im=bpy.data.images.new('proof',width=w,height=h,alpha=False,float_buffer=True)
    val=np.ones((h,w,4),np.float32)
    rgb=sat(rgb)
    val[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    im.pixels.foreach_set(np.ascontiguousarray(val[::-1]).ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG' if file.endswith('jpg') else 'PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    sc.render.dither_intensity=0
    im.save_render(os.path.abspath(file));bpy.data.images.remove(im)
def materials(o):
    im=bpy.data.images.load(os.path.abspath('tmp/paint.jpg'),check_existing=False)
    for name in ['body','eyes_shine']:
        if name in bpy.data.materials:bpy.data.materials.remove(bpy.data.materials[name],do_unlink=True)
        m=bpy.data.materials.new(name);m.use_nodes=True
        m.use_backface_culling=True
        tree=m.node_tree
        tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
        tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
        tree.nodes.active=tex
        o.data.materials.append(m)
