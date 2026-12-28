"""UV-space painting and directional occlusion. Colour calculations in artist's sRGB."""
import numpy as np
from numpy import sin,cos,pi,exp,sqrt,abs,maximum as mx,minimum as mn,arctan2 as atan,min as amin
def sat(x):return np.clip(x,0,1)
def sm(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def mix(a,b,x):return a+(b-np.array(a))*np.asarray(x)[...,None]
def tint(c,x):return c*np.asarray(x)[...,None]
def dot(x,y):return (x*y).sum(-1)
def norm(x):return x/mx(1e-15,np.linalg.norm(x,axis=-1))[...,None]
def sample(im,u,v):
    u=np.clip(u,0,im.shape[1]-1.01)
    v=np.clip(v,0,im.shape[0]-1.01)
    i=u.astype(int);j=v.astype(int)
    return mix(mix(im[j,i],im[j,i+1],u-i),mix(im[j+1,i],im[j+1,i+1],u-i),v-j)
def hash2(x,y):
    a=np.sin(x*57.13+y*83.87)*43758.543
    return (a-np.floor(a))-.5
def noise(x,y):
    i=np.floor(x);j=np.floor(y)
    t=sm(0,1,x-i);u=sm(0,1,y-j)
    return (1-u)*((1-t)*hash2(i,j)+t*hash2(i+1,j))+u*((1-t)*hash2(i,j+1)+t*hash2(i+1,j+1))
def read_concept():
    import bpy
    im=bpy.data.images.load(str(__import__('pathlib').Path('concept.png').resolve()))
    im.colorspace_settings.name='Non-Color'
    pix=np.zeros(im.size[0]*im.size[1]*4,dtype=np.float32)
    im.pixels.foreach_get(pix)
    return pix.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255.
def ambient(v,f,n):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    tree=BVHTree.FromPolygons(v,f,all_triangles=True)
    count=300
    i=np.arange(count)
    z=i*(2./count)-1;w=sqrt(1-z*z)
    dirs=np.stack([w*sin(2.4*i),w*cos(2.4*i),z],axis=1)
    rays=[Vector(d) for d in dirs]
    ao=[]
    for p,nr in zip(v,n):
        origin=Vector(p+nr*.9)
        weights=mx(0,dirs@nr)*(.83+.17*z)
        total=0
        for d in np.nonzero(weights>0)[0]:
            dist=tree.ray_cast(origin,rays[d],145.)[3]
            if dist!=None:total+=weights[d]*(1.-dist/145.)**2
        ao.append(total/weights.sum())
    return np.asarray(ao)
def raster(uv,size):
    # triangle index and barycentric coordinates per texel
    uv=uv*(size/1024.)-.5
    idx=np.full((size,size),-1)
    wgt=np.zeros((size,size,3))
    overlaps=[]
    for i,t in enumerate(uv):
        x0,y0=np.ceil(t.min(0)).astype(int)
        x1,y1=np.floor(t.max(0)).astype(int)
        y,x=np.mgrid[y0:y1+1,x0:x1+1]
        x=x.ravel();y=y.ravel()
        a,b,c=t
        ab=b-a;ac=c-a
        denom=ab[0]*ac[1]-ab[1]*ac[0]
        s=((x-a[0])*ac[1]-(y-a[1])*ac[0])/denom
        h=((y-a[1])*ab[0]-(x-a[0])*ab[1])/denom
        keep=(s>=0)&(h>=0)&(s+h<=1)
        x=x[keep];y=y[keep];s=s[keep];h=h[keep]
        occ=idx[y,x]
        if np.any(occ!=-1):overlaps.extend([(i,k) for k in occ[occ!=-1]])
        idx[y,x]=i
        wgt[y,x]=np.stack([1-s-h,s,h],axis=-1)
    from collections import Counter
    print('overlap',len(overlaps),Counter((labels[i],labels[j]) for i,j in overlaps).most_common(10))
    return idx,wgt
def dilate(pic,full,steps=9):
    for step in range(steps):
        hits=np.zeros(full.shape,np.float32)
        sums=np.zeros_like(pic)
        for ax,d in [(0,1),(1,1),(0,-1),(1,-1)]:
            hits+=np.roll(full,d,axis=ax)
            sums+=np.roll(pic,d,axis=ax)
        grow=(hits>0)&~full
        pic[grow]=sums[grow]/hits[grow,None]
        full|=grow
    pic[~full]=[41,56,76]
    return pic
def tex(part,pos,n,ao,aux):
    x,y,z=pos.T
    X=abs(x)
    nx,ny,nz=n.T
    u,v,w=aux.T
    phi=atan(x,-y)
    t=phi*165
    # a broad cream skylight, honey-coloured key, and bounced cool fill
    light=n@np.array([-.34,-.53,.775])
    half=sat(.5+.5*light)
    env=sat(.49+.42*nz-.17*ny-.10*nx)
    fleck=noise(x*.52+y*.42,z*.6)*6+noise(x*1.8-y*.8,z*1.16)*4
    grain=noise((t+6*sin(z/24+t/37))*.44,z*.08)*6+noise(t*.19,z*.05)*5+fleck*.7
    g=grain
    shade=1-.53*ao
    ocean=mix([3,92,120],[45,222,229],env)+tint(np.array([14,16,9]),half**4)
    if part in ['body','head','arm','tail','leg','curl','thumb','digit0','digit1','digit2','chin','skull']:
        # inky plum reflected into the shadow side of blue feathers
        c=mix([30,26,46],[72,79,120],env**1.55)
        c+=tint([10,8,13],half**5)
        c+=tint([4,4,6],(1-abs(ny))**3)
        if part=='head':
            # the painted feather mantle and cheek masks wrap around the sculpt
            back=sample(ref,1434+x*.80,846-(z-528)*.66-528)
            bk=sat((back[:,2]-back[:,0]-4)/16)
            c=mix(c,back,.94*bk*sm(-65,105,y)*sm(678,573,z)*sm(391,469,z))
            u0=310+x;v0=846-z
            # compress the turning edge of the mask, clearing plate silhouette
            h=np.interp(z,[395,413,425,447,469,502,532,560,590,620,645,667,690,720],[80,110,129,166,181,196,199,196,189,173,151,127,82,55])
            front=sm(8,-45,y)
            xx=mn(X-(sm(133,198,X)*7),h-12)
            fc=sample(ref,310+np.sign(x)*xx,v0)
            keep=sm(h,h-10,X)*front*sm(700,648,z)*sm(400,436,z)
            # exclude orange of beak and hair silhouette
            keep*=1-sm(84,119,fc[:,0]-fc[:,2])*sm(61,55,X)
            keep*=1-sm(620,639,z)*sm(77,48,X)
            fc*=((.91+.1*env)+.08*exp(-((z-561)/50)**2-((X-92)/46)**2))[:,None]
            c=mix(c,fc,keep)
            c+=tint([6,7,7],keep*sm(127,188,fc[:,1]))
            c+=tint([9,12,8],exp(-((X-91)/19)**2-((z-544)/8)**2)*front)
            shade=1-.42*ao
            # short feather shadow under the rim of the beak
            bd=np.interp(z,[435,441,452,460,480,503,525,544,570,593,599],[0,5,25,34,45,55,59,49,37,7,0])
            c=tint(c,1-.18*sm(425,446,z)*sm(561,526,z)*exp(-mx(0,X-bd)/8)*front)
            g*=.43
        if part in ['arm','thumb','digit0','digit1','digit2']:
            s=X*.92+z*.40+y*.32+3*sin(y*.07+z*.05)
            g=5*noise(s*.5,z*.09)+7*noise(s*.19,z*.056)+fleck*.55
            c+=tint([3,3,6],sm(139,341,z))
            # painted feather groups follow the forearm
            flow=X+.35*z+.40*y
            bb=sample(ref,1437+98*sin(.012*flow-3.9),324+49*cos(.014*z+.2*sin(flow*.06)))
            c+=(bb.mean(1)-51).clip(-16,16)[:,None]*sm(125,241,z)[:,None]*.8
            c+=tint([8,10,15],exp(-((z-238)/90)**2)*sm(.45,.98,env))
            if part.startswith('digit') or part=='thumb':
                c+=tint([8,7,12],sm(154,119,z))
                c=tint(c,1-.26*exp(-((z-129)/19)**2)*sm(.2,.7,abs(ny))*(.6+.4*nx*np.sign(x)))
                c+=tint([8,9,12],sm(.25,.97,abs(nx))*sm(162,101,z))
                g+=4*noise(y*.56,z*.105)
                c+=tint([9,10,16],sm(.15,.96,-ny))
                shade=1-.72*ao
        if part=='curl':
            t0=atan(u,v)*34
            c=mix([29,26,51],[91,102,151],env*.59+.37*exp(-((w-1.75)/.87)**2))
            c=tint(c,1-.18*exp(-((u+.22*cos(w)-.35)/.14)**2)-.16*exp(-((u+.55+.14*sin(w))/.16)**2))
            g=5*noise(t0*.6,w*3)+12*noise(t0*.17,w*1.45)+6*cos(t0*.57+.7*w)+5*cos(t0*.26+.35*w)
        if part=='tail':
            g=noise((x+sin(y*.08)*2)*.3,y*.064)*9+fleck
            tie=mn(mn(14-abs(X-.66*(224-z)),z-165+.22*X),222-z)
            c=tint(c,1-.38*exp(-abs(tie+1)*.12))
            c=mix(c,tint(ocean,1-.22*exp(-tie.clip(0)/3)-.09*(1+sin(X*.15+z*.10))),sm(-1,1,tie))
            c+=tint([7,8,12],exp(-((z-152)/15)**2)*sm(173,211,y))
        if part=='body':
            # folded twill bib, lightly padded piped hem and back tapes
            L=abs(phi)*159
            zz=z-3*sin(phi*2.2)
            bib=(1-((L/(146-.138*(zz-215)))**3.65+abs((zz-218)/107)**3.25)**(1/3.6))*124
            strap=12-abs(L-(88+(.12*(z-303))))
            strap=mn(strap,z-284)
            band=11.7-abs(z-(224+3*cos(phi*3)))
            d=mx(band,mx(strap,bib))
            bowend=mn(mn(14-abs(X-.66*(224-z)),z-165+.22*X),222-z)
            bowend=mn(bowend,y-87)
            d=mx(d,bowend)
            c=tint(c,1-.48*exp(-abs(d+2)*.103))
            cloth=ocean.copy()
            cloth=tint(cloth,1-.09*sm(1,6,bowend)*(1+sin(X*.15+.1*z)))
            cloth+=tint([12,19,16],exp(-((band-4)/2.7)**2)*sm(-8,30,y))
            cloth+=tint([0,9,6],sin(zz*.043+t*.02))
            cloth+=tint([8,10,16],noise(t*.055,z*.025))
            cloth=tint(cloth,1-.30*exp(-abs(d)*.49)+.132*exp(-((d-4.1)/2.4)**2))
            # seam relief
            theta=atan((zz-200)/125,phi*157/139)
            stitch=(sm(.22,.69,sin(76*theta))*.64+.17)*exp(-((bib-10)/1.38)**2)*sm(0,3,bib)
            cloth=tint(cloth,1-.14*exp(-((bib-8)/1.6)**2))
            cloth=mix(cloth,[177,255,247],stitch)
            # pocket with anchor illustration
            px=313+x*1.01
            py=846-z
            pocket=sample(ref,px,py)
            warm=sm(10,80,pocket[:,0]-pocket[:,2]+68)
            warm*=sm(-26,-110,y)*sm(98,87,X)*sm(130,140,z)*sm(262,248,z)
            po=(1-((X/90)**3.5+abs((z-198)/57)**3.8)**(1/3.6)) *60
            cloth=tint(cloth,1-.35*exp(-abs(po)*.12))
            cloth=mix(cloth,pocket,warm)
            c=mix(c,cloth,sm(-.8,.8,d))
            g=g*(1-sm(0,1,d)*.65)+1.7*cos(t*2)*cos(z*2)
    elif part in ['cere','lip','bill','inside']:
        g=fleck*.45
        c=mix([197,49,11],[255,166,20],env)
        c+=tint([27,16,4],half**4)
        c+=tint([13,26,7],sm(548,576,z))
        c=mix(c,mix([225,121,12],[255,222,57],env),sm(1.25,.43,u))
        c+=tint([18,24,12],exp(-((u-.8)/.35)**2))
        c=tint(c,1-.065*exp(-((u-.07)/.37)**2)-.17*exp(-((u-3.5)/.7)**2-((v-4.5)/2.2)**2))
        c=mix(c,mix([163,55,22],[251,142,16],env),sm(526,486,z)*sm(5,1,u)*.77)
        c+=tint([6,18,19],exp(-((z-474)/9)**2-((y+238)/12)**2))
        # golden cere at the root and a curved, darker lower mandible
        roll=sm(540,522,z)*sm(5,2,u)
        c=mix(c,mix([147,39,14],[253,124,15],sm(437,519,z)),roll*.54)
        c+=tint([18,27,12],exp(-((z-475)/11)**2-((y+228)/14)**2))
        c+=tint([4,8,10],exp(-((u-1.22)/.21)**2)*sm(518,568,z))
        c=tint(c,1-.18*exp(-((X-42)/9)**2-((z-515)/6)**2))
        c+=tint([14,25,13],exp(-((u-2.9)/.52)**2-((z-553)/21)**2))
        # nostrils
        hole=exp(-((X-26+(z-551)*.55)/2.25)**2-((z-551)/3.5)**2)
        c=tint(c,1-.40*hole*sm(-209,-228,y))
        c+=tint([12,37,42],exp(-((X-7)/5)**2-((z-544)/15)**2)*sm(-230,-252,y))
        if part=='inside':
            mouth=mix([63,9,19],[171,45,27],sm(519,473,z))
            mouth=mix(mouth,[244,89,84],sm(1,.73,(x/22)**2+((z-487-1.4*sin(X*.25))/18)**2))
            mouth=tint(mouth,.93+.06*sin(.15*X)-.095*exp(-((z-503)/6)**2))
            mouth+=tint([13,20,8],exp(-((z-490)/7)**2-((X-9)/7)**2))
            c=mix(c,mouth,sm(4.01,4.33,u))
            shade=1-.26*ao
    elif part in ['feet','sole']:
        g=fleck*.64
        c=mix([197,67,21],[255,169,22],env)
        # deep warm light from the deck, turning into tangerine
        c+=tint([14,22,8],half**3)
        c+=tint([18,29,8],exp(-((z-25)/16)**2)*sm(-66,12,v))
        c=tint(c,1-.17*exp(-((z-3)/6)**2))
        c+=tint([17,26,11],sm(.5,1,nz)*sm(51,26,z))
        stripe=mn(abs(u+17-.18*(v+88)),abs(u-40+.13*(v+85)))
        c=tint(c,1-(.29*exp(-(stripe/4)**2)+.10*exp(-(stripe/8)**2))*sm(-39,-94,v))
        c+=tint([11,22,17],exp(-((z-31)/12)**2)*sm(-50,-92,v)*sm(4,18,stripe))
    elif part in ['scarf','knot','pennant','bow','ribbon','pom','band','hat','roll']:
        c=ocean.copy()
        g=fleck*.71+2*noise(x*.41,z*.17+y*.18)
        if part=='scarf':
            c=tint(c,1-.17*exp(-((v-3.)/.47)**2)+.074*sin(v*2.72+.9*sin(t*.035)))
            c=tint(c,1-.09*exp(-((v-3.0-.3*sin(t*.017))/.58)**2))
            c+=tint([2,19,20],exp(-((v-4.0-.33*cos(t*.024))/.55)**2))
            g+=4*noise(t*.038,z*.44)
            c+=tint([6,22,21],exp(-((v-1.88-.29*cos(t*.036))/.56)**2))
            c=tint(c,1-.12*exp(-((v-5.55)/.3)**2))
        if part=='pennant':
            c=tint(c,1-.28*exp(-((u-.1*sin(w*1.3))/.21)**2)+.13*sin(u*6+w*.7))
            c+=tint([4,16,23],sm(1,3,w))
        if part=='knot':
            crease=sin(atan(u,v)*3-w*1.5)
            c=tint(c,1+.145*crease-.25*sm(-.83,-1,crease))
        if part=='ribbon':
            c=tint(c,1-.71*exp(-((v+.33)/.35)**2-((u-1.49)/1.33)**4)*sm(.1,-.55,w))
            c+=tint([2,28,29],sm(.19,.8,v))
        if part=='bow':
            c+=tint([7,14,19],exp(-((z-238)/6)**2))
            c=tint(c,1-.16*(.5+.5*cos(x*.28+.045*z)))
        if part=='pom':
            a=atan(u,v)
            r=sqrt(u*u+v*v+(w-145)**2)
            g=grain+noise(a*10,w*.19)*12+noise(a*5,w*.09)*16
        if part=='band':
            stripe=sm(.19,.12,abs(w-1.48))
            c=tint(c,1-.3*exp(-((w-1.38)/.21)**2))
            c=mix(c,mix([226,106,9],[255,212,64],env),stripe)
        if part in ['hat','roll']:
            theta=atan(u,-v)
            p=cos(theta*9+.4+w*.20)
            c=mix([181,132,106],[255,249,236],sm(.0,.82,env))
            c+=tint([8,14,14],half**2)
            c+=tint([4,14,14],exp(-((w-4)/.58)**2))
            c=tint(c,1+.036*p-.1*sm(-.26,-.99,p)**2)
            g=noise(theta*42,w*1.9)*7+fleck*.64
            shade=1-.54*ao
    else:raise ValueError(part)
    return np.clip(tint(c,shade)+g[:,None],0,255)
def bake(mesh,im,ao,ss=1):
    global ref,labels
    ref=im
    vs,ns,a,tri,uv,labels=[mesh[k] for k in ('v','n','a','f','uv','p')]
    size=1024*ss
    idx,weight=raster(uv,size)
    pic=np.zeros((size,size,3),dtype='f')
    values=np.column_stack([vs,ns,ao,a])
    for label in sorted(set(labels)):
        m=(labels[idx]==label)&(idx>=0)
        q=np.einsum('ni,nij->nj',weight[m],values[tri[idx[m]]])
        pic[m]=tex(label,q[:,:3],norm(q[:,3:6]),q[:,6],q[:,7:])
    if ss==1:return dilate(pic,idx>=0)
    area=(idx>=0).reshape(1024,ss,1024,ss).sum(axis=(1,3))
    c=pic.reshape(1024,ss,1024,ss,3).sum(axis=(1,3))/mx(1,area)[:,:,None]
    return dilate(c.astype('f'),area>0)
