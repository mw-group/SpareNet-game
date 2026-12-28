"""Bake the hand placed projections and local detail to a single UV set."""
import numpy as np
def clamp(t):return np.clip(t,0.,1.)
def smooth(a,b,x):
    t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def mul(c,x):return c*np.asarray(x)[...,None]
def mix(a,b,x):return a+mul(np.asarray(b)-a,x)
def grow(img,mask,it):
    for k in range(it):
        old=mask.copy()
        for j in [0,1]:
            for d in [-1,1]:
                new=~mask & np.roll(old,d,j)
                y,x=np.nonzero(new)
                img[y,x]=img[(y-(j==0)*d)%img.shape[0],(x-(j==1)*d)%img.shape[1]]
                mask[new]=True
    return img
def sample(x,y,sel=0):
    x=np.clip(x-.5,1,1533);y=np.clip(y-.5,1,1021)
    X=x.astype(int);Y=y.astype(int)
    f=x-X;g=y-Y
    a=art[sel]
    return mix(mix(a[Y,X],a[Y,X+1],f),mix(a[Y+1,X],a[Y+1,X+1],f),g)
def shade(tag,params,no,pt,ao):
    x,t,d,u,f,k=params.T
    X,Y,Z=pt.T
    nx,ny,nz=no.T
    S=np.sign(X)
    if tag in ['head','eye','neck']:
        # Face and hair use the frontal contours up to the edge of the temple.
        a=abs(x);xx=x+299.7
        cf=sample(xx,t)
        cb=sample(1236-x-smooth(105,61,t)*3,t+smooth(102,69,t)*3)
        cs=sample(746+d+smooth(112,76,t)*12,t)
        front=smooth(19,47,d)
        rear=smooth(-12,-40,d)
        fr=smooth(20,41,d)*smooth(54,25,a)
        c=mix(mix(cs,cb,rear),cf,np.maximum(fr,front))
        c=mix(c,mix(cb,cf,smooth(-6,24,d)),smooth(122,85,t))
        if tag=='neck':
            c=mix(sample(300+x,t),sample(1235-x,t),smooth(14,-12,d))
            c=mul(c,.97)
        if tag=='eye':
            r=np.sqrt(((abs(x)-17.25)/5.6)**2+((t-154.3)/6.2)**2)
            c=mix(mix(np.array([255.,255,201]),[255,189,42],smooth(.19,.72,r)),[245,97,8],smooth(.69,1,r))
            return c
        glow=np.exp(-(((abs(x)-17.25)/9.)**2+((t-154.3)/9.)**2))*smooth(40,53,d)
        c+=mul([38.,12.,1.],glow)
        # warm bounce from below
        c=mul(c,1+.085*nz-.025*nx)+mul([15.,4.,1.],clamp(-nz))
    elif tag=='rim':
        c=mix(np.array([98.,44.,16.]),[255.,226.,145.],smooth(4,16,f))
        c+=mul([12.,17.,26.],smooth(14,20,f))
    elif tag=='wick':
        c=mix(np.array([56.,30.,24.]),[160.,88.,32.],smooth(25,12,t))
    elif tag in ['torso','yoke']:
        if tag=='yoke':
            x=X/.00242;d=-Y/.00226
            t=np.interp(Z,[1.151,1.3974,1.468],[390,274,245])
            f=np.clip(d/32.,-1,1);k=np.full_like(t,2.)
        a=np.abs(x)
        # fit to the mantle and stop the projections short of the arm
        cap=np.interp(a,[0,45,68,82,91,101,112,124],[231,228,242,248,254,264,282,302])
        t=np.maximum(t,cap)
        if tag=='torso':
            end=np.interp(t,[250,278,312,340,381,412,455,485,530,600,661],[78,95,81,70,58,55,58,66,75,92,107])
            x=np.clip(x,-end,end)
        a=np.abs(x)
        # fall of the coat, tailor the projection to the alternating scallops
        hf=np.interp(a,[0,27,39,59,79,87,96,110],[595,662,642,632,648,663,648,661])
        hb=np.interp(a,[0,23,42,58,75,89,110],[601,674,649,638,643,658,665])
        hem=smooth(11.6,13,k)
        tf=t*(1-hem)+(hf-8)*hem
        tb=t*(1-hem)+(hb-8)*hem
        xx=x*.985
        xx=np.where((t>458)&(xx>25),-xx,xx)
        xx=np.where(t>458,xx*.98,xx)
        xf=np.where(t<455,299.8,296.)+xx
        xb=np.where(t<455,1235.,1237.)-x*.98
        cf=sample(xf,tf)
        cb=sample(xb,tb)
        c=mix(cb,cf,smooth(-.32,.34,f))
        if tag=='torso':
            # moss wool shielded from light under each arm
            shadow=smooth(.65,.04,abs(f))*smooth(297,355,t)*smooth(448,410,t)
            c=mix(c,sample(263+u*6,390+(t-375)*.31),shadow*.76)
            c=mul(c,1-.22*shadow)
            # side pleat follows the side seam. Crossfade into the front panels
            pleat=smooth(.56,.13,abs(f))*smooth(455,473,t)*smooth(12.92,12.55,k)
            cloth=sample(1237.+d*.61+3*np.sin(t*.03),np.minimum(t,613))
            c=mix(c,cloth,pleat*.91)
            c=mul(c,1+pleat*(.14*np.cos(d*.177+.8)-.07))
            # coat split, dark recess and antique golden braid
            dist=a-(t-459)*.136
            ed=smooth(462,494,t)*smooth(.53,.8,f)
            brown=sample(295+(x*.35),np.maximum(t,535))
            c=mix(c,brown,ed*smooth(1,-3,dist))
            c=mix(c,[197,134,60],ed*.69*np.exp(-((dist-2)/2.1)**2))
            # picked out hem, deep shadow under the pouch
            c=mix(c,sample(252+(a-50)*.42,597+(t-608)*.5),smooth(12.42,12.75,k)*.8)
            c=mix(c,[194,125,46],smooth(12.75,12.93,k)*.8)
            c=mix(c,[255,210,118],smooth(12.89,12.99,k)*.92)
            c=mul(c,1-.44*smooth(30,48,x)*smooth(87,65,x)*smooth(453,477,t)*smooth(587,552,t)*smooth(10,36,d))
        c=mul(c,.993+.14*nz-.018*nx)
        if tag=='yoke':
            # round the crest of the golden shoulder yoke
            c=mix(c,sample(743+d*.96,267+(t-252)*.85),smooth(39,10,abs(d))*smooth(82,110,a)*smooth(310,270,t)*.82)
    elif tag=='sleeve':
        u,T,f,k,s,_=params.T
        mid=np.interp(T,[298,320,363,379,390,405,438,449,451,481,484,499],[91,103,128,140,146,155,177,184,183,198,199,206])
        rad=np.interp(k,np.arange(11),[30,28,24,26,23,24,21,22,28,27,25])
        t=T-u*rad*.536
        dx=mid+u*rad*.798
        w=smooth(325,298,T)
        dx=(1-w)*dx+w*np.abs(X)/.00242
        t=(1-w)*t+w*np.interp(Z,[1.151,1.3974,1.468],[390,274,245])
        t=np.maximum(t,np.interp(dx,[0,45,68,82,91,101,112,124],[231,228,242,248,254,264,282,302]))
        # wrap a narrower projection over outside sleeve
        dx=np.minimum(dx,np.interp(t,[292,315,340,368,384,414,434,453,460,486,502],[114,118,129,146,158,174,188,206,214,220,227]))
        dx=np.where((t>325)&(t<438),np.maximum(dx,97+.68*(t-355)),dx)
        cf=sample(298+s*dx,t)
        cb=sample(1234-s*dx,t)
        c=mix(cb,cf,smooth(-.55,.55,f))
        c=mix(c,sample(425+(t-355)*.58+f*8,t),smooth(.5,.97,u)*smooth(301,337,T)*smooth(453,426,T)*.85)
        c=mix(c,sample(741+f*29,288+(T-298)*.92),smooth(.54,.99,u)*smooth(390,334,T)*.86)
        c=mul(c,.94+.13*u+.066*np.abs(f))
        # piping, close clean line around the turned cuff
        c=mix(c,[235,164,67],.73*np.maximum(np.exp(-((T-452)/2.1)**2),np.exp(-((T-481)/1.85)**2)))
    elif tag in ['wrist','palm','digit']:
        L=np.clip(nx*S*.27-ny*.61+nz*.78,-1,1)
        l=(abs(X)-.542)*.566+(.9211-Z)*.824
        thickness=clamp(.55+L*.51)
        c=mix(np.array([144.,64.,18.]),[255,194,86],thickness)
        c=mix(c,[255,242,176],.67*smooth(.6,1,L))
        c+=mul([8.,7.,3.],np.sin(X*143+Y*188+Z*62))
        c=mul(c,.7+.30*smooth(-.013,.024,l))
        c+=mul([47.,31.,16.],smooth(.0,.8,ny))
        if tag=='palm':
            ridges=np.cos((t-.004*np.sin(x*53.))*226.)
            c+=mul([9.,15.,11.],ridges*smooth(.022,.065,x)*abs(ny))
        wid=(abs(X)-.542)*.824-(.9211-Z)*.566
        ph=sample(504+236*l+295*wid,473+430*l-181*wid)
        c=mix(c,ph,.73*smooth(-.009,.015,l)*smooth(.114,.093,l)*smooth(.9,.09,ny)*smooth(.055,.035,abs(wid)))
        c=mul(c,.96+.09*np.cos(l*77.))
        if tag=='digit':
            crease=np.exp(-((x-.14-.038*t)/.0028)**2)
            c=mul(c,1-.13*crease)
    elif tag=='leg':
        a=abs(u)
        # rear seam, profile vamp and toe
        rad=np.interp(t,[646,710,729,760,799,819,822,865,887,900,922,943,961,974],[30,25,22,26,22,22,27,21,22,18,20,26,30,29])
        xx=u*rad
        cf=sample(253.-xx,np.maximum(t,696))
        cb=sample(1191.-xx*(.83+.17*smooth(716,760,t)),np.maximum(t,707))
        cs=sample(729.5+d*1.19+smooth(932,954,t)*2,np.maximum(718,t))
        c=mix(cb,cf,smooth(-.36,.41,f))
        c=mix(c,cs,smooth(.43,.99,a)*smooth(662,691,t))
        c=mul(c,.99+.16*nz-.034*nx)
        c=mul(c,.44+.56*smooth(650,704,t))
        c=mul(c,1-.35*smooth(967,974,t))
    elif tag=='sole':c=np.tile([64.,31.,19.],(len(X),1))
    elif tag=='lining':
        c=mix(np.array([40.,22.,24.]),[126.,81.,32.],smooth(.106,.18,abs(Y)))
    elif tag=='drop':
        light=clamp(.62+nz*.57-ny*.41-.21*nx)
        c=mix(np.array([171.,77.,18.]),[255,188,63],light)
        c+=mul([12.,78.,122.],clamp(-ny*.72+nz*.34-nx*.5)**3)
    elif tag=='leather':
        c=mul(sample(350+nx*4,527+nz*8),.71+.37*nz)
    elif tag=='bag':
        u,t,f,k,*_=params.T
        cf=sample(356.+u*23.+(t-463)*.083,np.maximum(t,465))
        c=mix(sample(350+u*8,532+f*9),cf,smooth(.18,.87,f))
        c=mul(c,.72+.27*f+.09*nz)
    else:raise ValueError(tag)
    if tag in ['sleeve','yoke']:
        # one common projection across the seam of the shoulder and sleeve
        xx=abs(X)/.00242
        relief=-Y/.00226
        level=np.interp(Z,[1.15,1.3974,1.47],[390,274,243])
        far=np.interp(level,[245,259,272,289,305,335,364],[76,89,97,108,116,124,145])
        xx=xx-smooth(72,122,xx)*8
        xx=np.minimum(xx,far)
        front=sample(299+S*xx,level)
        rear=sample(1235-S*xx,level)
        cap=mix(rear,front,smooth(-17,17,relief))
        side=sample(741+1.43*relief,260+.906*(level-260))
        cap=mix(cap,side,smooth(34,11,abs(relief))*smooth(75,103,abs(X)/.00242))
        cap=mul(cap,.991+.139*nz-.018*nx)
        c=mix(c,cap,smooth(347,293,level) if tag=='sleeve' else 1.0)
    c=mul(c,1-.46*ao)
    # final painted contrast, warm highlights and cool bounce on the cloth
    c=np.maximum(0.,c*1.07-5)
    c+=mul([0.,5.,8.],(1-smooth(74,184,c[:,0]))*smooth(0,20,c[:,1]))
    return c
def raster(geo,img,ss=2):
    import geom as g
    global art
    src=img.astype(float)
    mask=src[:,:,0]>src[:,:,2]*.99
    margin=mask.copy()
    for ax in [0,1]:
        for dr in [-1,1]:margin &= np.roll(mask,dr*2,ax)
    art=[grow(src.copy(),margin,20)]
    tri=geo['tri'];labs=geo['labs'];uv=geo['uv']
    n=1024*ss
    face=np.full((n,n),-1,dtype=np.int32)
    bary=np.zeros((n,n,3),np.float32)
    overlaps=0
    for i,p in enumerate(uv*n-.5):
        x0,y0=np.ceil(np.min(p,axis=0)).astype(int)
        x1,y1=np.floor(np.max(p,axis=0)).astype(int)+1
        y,x=np.mgrid[y0:y1,x0:x1]
        q,r=p[1:]-p[0]
        det=q[0]*r[1]-q[1]*r[0]
        X=x-p[0,0];Y=y-p[0,1]
        b=(X*r[1]-Y*r[0])/det;c=(Y*q[0]-X*q[1])/det;a=1-b-c
        mask=(a>=0)&(b>=0)&(c>=0)
        y=y[mask];x=x[mask]
        overlaps+=np.sum(face[y,x]>=0)
        face[y,x]=i
        bary[y,x]=np.stack((a[mask],b[mask],c[mask]),-1)
    print('UV overlaps',overlaps,'coverage',np.mean(face>=0))
    out=np.zeros((n,n,3),dtype=np.float32)
    data=np.column_stack([np.array(g.P)[geo['index']],geo['norms'],np.array(g.V)[geo['index']],geo['ao'] if 'ao' in geo else np.zeros(len(geo['index']))])
    for name in set(labs):
        y,x=np.nonzero(np.append(labs==name,False)[face])
        v=tri[face[y,x]]
        props=np.einsum('ij,ijk->ik',bary[y,x],data[v])
        norm=props[:,6:9]
        norm/=np.maximum(.001,np.linalg.norm(norm,axis=1)[:,None])
        out[y,x]=shade(name,props[:,:6],norm,props[:,9:12],props[:,12])
    def down(a):return a.reshape(1024,ss,1024,ss,-1).sum(axis=(1,3))
    weight=down(face>=0);img=down(out)/np.maximum(1,weight)
    img=grow(img,weight[:,:,0]>0,14)
    return np.clip(img,0,255)
