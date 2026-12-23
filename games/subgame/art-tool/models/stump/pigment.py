"""Bake the hand painted studies, warm directional light and short-range occlusion to one colour atlas."""
import bpy, os, bmesh
import numpy as np
from numpy import pi,sin,cos,exp,sqrt,maximum,minimum,abs
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import form,bake

def read(file):
    im=bpy.data.images.load(os.path.abspath(file),check_existing=False)
    w,h=im.size
    a=np.empty(h*w*4,'f')
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1,:,:3].copy()*255
def clamp(a):return np.clip(a,0,1)
def fade(x,a=0,b=1):
    t=clamp((x-a)/(b-a))
    return t*t*(3-2*t)
def mix(x,y,a):return x+(y-x)*a[:,None]
def mul(x,y):return x*y[:,None]
def sample(i,u,v):
    a=art[i];h,w=a.shape[:2]
    x=clamp(u)*(w-1.001);y=clamp(v)*(h-1.001)
    l=x.astype(int);j=y.astype(int)
    return mix(mix(a[j,l],a[j,l+1],x-l),mix(a[j+1,l],a[j+1,l+1],x-l),y-j)
def moss(u,v):
    return sample(4,.015+.457*u,.516+.47*v)*[.82,1,.95]
def wood(u,v):
    return sample(4,.51+.48*u,.509+.48*v)

def leafstamp(base,u,v,x,y,r,angle,aspect=1):
    c=cos(angle*pi/180);s=sin(angle*pi/180)
    a=(u-x)*aspect;b=v-y
    l=(c*a+s*b)/r+.5
    h=(-s*a+c*b)/r+.5
    patch=sample(4,.75+(l-.5)*.457,.25+(h-.5)*.462)
    dist=np.abs(l-.5)+.43*abs((h-.5)*2)**1.5
    alpha=fade(dist,.402,.332)*fade(h,.99,.88)*fade(h,.01,.12)
    shade=fade(dist,.498,.32)
    return mix(mul(base,1-.52*shade),patch*[.97,1.08,.83],alpha)
def color(t,u,v,p):
    x,y,z,nx,ny,nz,ao=p[:,:7].T
    # Wrap diffuse light around the darker side, violet reflected light along lower edges.
    sun=clamp(.48-.25*nx-.155*ny+.38*nz)
    lit=1+.34*(sun-.65)-.67*ao
    light=np.array([1,.985,1.025])
    r=np.hypot(u-.5,v-.5)*2
    if t in ('face','back'):
        f=t=='face'
        seam=minimum(u,1-u)
        paint=sample(1 if f else 2,u,v)
        other=sample(2 if f else 1,1-u,v)
        paint=mix(paint,other,.5*fade(seam,.066,0))
        # Break the upper edge with creeping moss
        s=(u if f else u+1)
        noise=.008*sin(137*s+5*cos(43*v))+.006*sin(195*s+v*100)
        border=(.006+.056*sin(s*4*pi+.9)**2+.043*cos(s*10*pi)**4+.045*sin(s*3*pi+.32)**4+noise)
        if f:
            border+=.047*sin(9*pi*s)**4
            border*=fade(abs(u-.5),.10,.28)
        grow=fade(v,border+.013,border-.005)
        grass=moss((s*2.0)%1,(.214+v*2.32)%1)
        paint=mix(mul(paint,1-.32*fade(v,border+.045,border)),grass,grow)
        lit*=.715+.298*fade(z,.42,1.50)
        if not f:lit*=.92+.09*fade(z,.57,1.12)
        lit*=1-.20*exp(-((abs(x)-.505)/.115)**2-((z-1.38)/.25)**2-(y/.39)**4)
        # A bark ridge curls round each socket where the cane emerges.
        collar=np.hypot(y/.23,(z-1.36)/.217)
        blend=fade(abs(x),.286,.431)
        lit*=1+blend*(.14*exp(-((collar-1.32)/.15)**2)-.35*fade(collar,1.22,.94))
        if f:
            eye=exp(-(((abs(u-.5)-.149)/.065)**2+((v-.295)/.058)**2)**2)
            lit=lit+(1.23-lit)*eye
            paint=paint*[.98,.94,.95]+[0,3,6]
            paint+=mul(np.array([[24.,18.,14.]]),eye)
        else:paint=paint*[.97,.974,1]+[1,2,5]
        # Preserve the continuation of the grain where both root bundles separate.
        lit*=1-.21*fade(v,.94,1)
        paint=mix(paint,[102.,45.,25.],.92*fade(v,.942,1))
    elif t=='rim':
        w=wood((u*4)%1,.12+.81*v)
        paint=mul(w,.48+.76*fade(.48-v,.0,.12))
        glow=fade(v,.006,.16)*fade(v,.43,.32)*(.82+.18*sin(47*u+4))
        paint=mix(paint,w*.52+[160,117,54],glow)
        grain=sin(v*70+sin(u*119)*1.5+sin(37*u))
        paint*=1+(.062*grain*glow)[:,None]
        paint=mix(paint, w*.12+[22,7,11],fade(v,.398,.86))
        patch=fade(.4+.41*sin(u*31)+.27*sin(73*u)+.065*sin(u*270+7*v)-v*1.29,.32,.56)
        paint=mix(paint,moss((u*5)%1,.2+.64*v),patch)
        lit=1-.21*ao+.19*(sun-.6)
    elif t=='pit' or t.startswith('sole'):
        paint=wood(u,v)*.19+[18,7,13]
        if t=='pit':paint*=.60
        else:paint+=np.cos(44*r+cos(v*12))[:,None]*4
    elif t.startswith('cane'):
        # Leave the crease of the continuous weave on the inside of each bend.
        a=(u+.054*sin(v*10)-.216*fade(v,.135,.05)+(.22 if t[-1]=='L' else .693))%1
        b=(v*1.47+.02*sin(2*pi*u)+(.145 if t[-1]=='R' else .01))%1
        paint=sample(3,a,b)
        # A balance of plum shadows and wine-red ridges, painted leaves at the turn of the wrist
        paint=paint*[.987,1.02,.90]+[29,13,19]
        paint=leafstamp(paint,u,v,.31,.576,.117,61,.70)
        paint=leafstamp(paint,u,v,.24,.544,.101,-13,.72)
        paint=leafstamp(paint,u,v,.743,.458,.088,40,.72)
        paint=leafstamp(paint,u,v,.678,.47,.076,-38,.72)
        lit=(.663+.49*sun-.70*ao)*(.58+.42*fade(v,0,.19))*(1-.23*fade(v,.78,1))
        # warmer strands on the knuckles
        paint+=mul(np.array([[6.,3.,3.]]),fade(v,.39,.76))
    elif t.startswith('thorn'):
        paint=wood(u,v)
        ang=np.arctan2(v-.5,u-.5)
        high=cos(ang+pi*.78)
        glow=.61+.235*sun+.171*high+.035*sin(14*ang+4*r)+.114*fade(high,.76,.98)
        honey=mul(np.array([[245.,157.,48.]])+paint*.09,glow)
        honey+=mul(np.array([[56.,65.,65.]]),fade(r,.62,.12))
        honey=mul(honey,1-.205*fade(r,.42,.67))
        base=color('cane'+('L' if int(t[5:])<5 else 'R'),p[:,7],p[:,8],p[:,:7])
        paint=mix(mul(base,1-.37*exp(-((r-.64)/.14)**2)),honey,fade(r,.626,.554))
        lit=1-.18*ao
    elif t.startswith('foot'):
        # Root flutes follow the spurs of the planted foot.
        a=5*u-.235+.28*(1-v)**2
        grooves=cos(2*pi*a)
        paint=wood((u+.29*(1-v)+.021*sin(v*8))%1,v)
        paint=mix(paint,wood((u+.5+.21*(1-v)+.04*sin(v*5))%1,v),.56*fade(grooves,0.,-1.))
        paint=paint*[1.1,1.075,1.12]+[5,4,5]
        lit=(.63+.52*sun-.65*ao)*(.75+.25*fade(v,.11,.68))*(1-.30*fade(v,.91,1))
        lit*=1-(.59*fade(grooves,-.3,-.97)-.17*fade(grooves,-.1,1))*fade(v,.21,.76)
        lit+=.055*fade(v,.74,.86)*fade(v,.95,.85)*fade(grooves,-.3,.96)
        lit*=.8+.27*fade(v,.28,.68)
        paint=mix(paint,[102.,45.,25.],.92*fade(v,.21,0))
        lit=lit+(.594-lit)*fade(v,.175,0)
    elif t.startswith('leaf'):
        paint=sample(4,.75+(u-.5)*.525,.25+(v-.5)*.505)
        lit=.85+.30*sun-.73*ao
    elif t=='door':
        paint=sample(0,(199+309*u)/1773,(360+287*v)/886)
        patina=fade(paint[:,1]-paint[:,0],-12,8)*fade(paint[:,2]-paint[:,0],-11,9)
        paint=paint*[1.06,1.12,1.18]+[1,1,2]+patina[:,None]*[-12.,15.,16.]
        lit=.99+.16*(sun-.64)
    elif t=='inside':
        a=(np.arctan2(v-.5,u-.5)/pi)%1
        edge=fade(r,.748,.78)
        paint=wood((.4+u*1.3)%1,v)*[.58,.66,.79]
        grain=abs(((u+.002*sin(21*v))*8)%1-.5)
        paint=mul(paint,1-.53*fade(grain,.064,.0))
        sides=wood((a*2)%1,clamp(3.8*(r-.74)))
        paint=mix(paint,sides*[.8,.9,.97],edge)
        lit*=.73+.32*fade(r,.77,.98)
    elif t.startswith('rose'):
        paint=sample(4,.25+(u-.5)*.56,.233+(v-.5)*.558)
        lit=1.065+.28*(sun-.55)-.36*ao
    elif t.startswith('calyx'):
        paint=sample(4,.25+(u-.5)*.37,.233+(v-.5)*.374)
        paint=mix(moss(u,v)*.81,paint,fade(r,.44,.73))
        lit=.87+.28*(sun-.5)-.46*ao
    else:raise ValueError(t)
    return mul(paint,lit)*light+mul(np.array([[3.,3.,8.]]),1-sun)

def atlas(objects,ss=1):
    global art
    art=[read(p) for p in ['gatepost.png']+['paint/%d.png'%i for i in range(1,5)]]
    size=1024*ss
    paint=np.zeros((size,size,3),dtype='f')
    mask=np.zeros((size,size),bool)
    for ob in objects:
        m=ob.data
        bm=bmesh.new();bm.from_mesh(m)
        tree=BVHTree.FromBMesh(bm)
        dirs=[]
        for k in range(56):
            ang=2*pi*.61803399*k;z=(k+.5)/28-1;r=sqrt(1-z*z)
            dirs.append(Vector((cos(ang)*r,sin(ang)*r,z)))
        pts=[]
        for v in m.vertices:
            n=v.normal;pos=v.co+n*.004;occ=0;total=0
            for d in dirs:
                c=d.dot(n)
                if c<=0:continue
                total+=c
                hit,nn,i,dist=tree.ray_cast(pos,d,.28)
                if hit:occ+=c*(1-dist/.28)**1.7
            pts.append((*v.co,*n,occ/total))
        bm.free()
        pts=np.array(pts)
        tri=np.array([l.vertex_index for l in m.loops]).reshape(-1,3)
        tex=(np.array([l.uv[:] for l in m.uv_layers.active.data])*[size,-size]+[0,size]).reshape(-1,3,2)
        tags=np.array([t.value for t in m.attributes['cloth'].data])
        for k in np.unique(tags):
            t=list(form.rect)[k]
            ix=np.where(tags==k)[0]
            # Continue the painted braid through the roots of the inset thorns.
            if t.startswith('thorn'):
                n=int(t[5:])
                cane='cane'+('L' if n<5 else 'R')
                a,b,c,d=form.rect[cane]
                mapping={}
                for j in np.where(tags==list(form.rect).index(cane))[0]:
                    for ind,tuv in zip(tri[j],tex[j]):
                        mapping[ind]=(tuv/ss-[a,b])/[c-a,d-b]
                outer=[i for i in np.unique(tri[ix]) if i in mapping]
                assert len(outer)==6
                patch=np.array([mapping[i] for i in outer])
                center=patch.mean(0)
                if np.ptp(patch[:,0])>.5:
                    for i in outer:
                        if mapping[i][0]<.5:mapping[i][0]+=1
                    center=np.mean([mapping[i] for i in outer],0)
                caneuv=np.array([mapping.get(i,center) for i in range(len(pts))])
                attributes=np.hstack([pts,caneuv])
            else:attributes=pts
            for start in range(0,len(ix),80):
                sub=ix[start:start+80]
                uv=tex[sub]
                lo=np.floor(uv.min(1)).astype(int)
                wh=np.ceil(uv.max(1)).astype(int)-lo
                count=wh[:,0]*wh[:,1]
                ind=np.repeat(np.arange(len(uv)),count)
                ij=np.arange(len(ind))-np.repeat(count.cumsum()-count,count)
                x=lo[ind,0]+ij%wh[ind,0];y=lo[ind,1]+ij//wh[ind,0]
                d1=uv[:,1]-uv[:,0];d2=uv[:,2]-uv[:,0]
                dx=x+.5-uv[ind,0,0];dy=y+.5-uv[ind,0,1]
                det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[ind]
                a=(dx*d2[ind,1]-dy*d2[ind,0])/det
                b=(dy*d1[ind,0]-dx*d1[ind,1])/det
                ok=(a>=-1e-7)&(b>=-1e-7)&(a+b<=1.0000001)
                idx=tri[sub[ind[ok]]];a=a[ok,None];b=b[ok,None]
                x=x[ok];y=y[ok]
                p=attributes[idx[:,0]]*(1-a-b)+a*attributes[idx[:,1]]+b*attributes[idx[:,2]]
                l,h,g,d=form.rect[t]
                u=((x+.5)/ss-l)/(g-l);v=((y+.5)/ss-h)/(d-h)
                paint[y,x]=color(t,u,v,p)
                mask[y,x]=True
    print('UV area',mask.mean())
    if ss>1:
        n=mask.reshape(1024,ss,1024,ss).sum((1,3))
        paint=paint.reshape(1024,ss,1024,ss,3).sum((1,3))/np.maximum(1,n[:,:,None])
        mask=n>0
    paint=bake.expand(paint,mask,10)
    paint[~mask]=[63,30,28]
    return np.clip(paint,0,255).astype('f')
def material(body,door,ss=1):
    p=atlas([body,door],ss)
    mat=bake.material(body,p)
    mat.name='body'
    for tex in mat.node_tree.nodes:
        if tex.type=='TEX_IMAGE':im=tex.image
    im.name='Gatepost'
    im.unpack(method='REMOVE')
    im.reload();im.pixels[0]
    im.file_format='JPEG';im.filepath_raw=os.path.abspath('tmp/paint.jpg')
    for quality in [96,94,92,90,88,86,84]:
        im.save(quality=quality)
        sz=os.stat('tmp/paint.jpg').st_size
        print('JPEG',quality,sz)
        if sz<=259500:break
    im.reload()
    eye=mat.copy();eye.name='eyes_shine'
    body.data.materials.append(eye);door.data.materials.append(mat)
    return im
