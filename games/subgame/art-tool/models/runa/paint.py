import numpy as np
from math import pi
import bpy,os
import sculpt as s
from bake import expand,surface_bake
from numpy import sin,cos,sqrt,abs,exp
boxes={'face':(6,6,414,310),'hair':(426,6,1018,110),'hood':(426,122,1018,310),
    'earL':(763,322,861,420),'earR':(873,322,971,420)}
def load(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    v=np.empty(h*w*4,'f');im.pixels.foreach_get(v);bpy.data.images.remove(im)
    return v.reshape(h,w,4)[::-1,:,:3].copy()*255
def sample(data,x,y):
    h,w=data.shape[:2]
    x=np.clip(x-.5,0,w-1.001);y=np.clip(y-.5,0,h-1.001)
    j=y.astype(int);i=x.astype(int)
    a=(x-i)[...,None];b=(y-j)[...,None]
    return (data[j,i]*(1-a)+data[j,i+1]*a)*(1-b)+(data[j+1,i]*(1-a)+data[j+1,i+1]*a)*b
def mix(a,b,t):
    k=np.clip(t,0,1)[...,None]
    return a*(1-k)+b*k
def S(x,lo,hi):
    t=np.clip((x-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)
def ga(x):return exp(-x*x)
def B(x,c,w):return ga((x-c)/w)
def col(p,f):return p*np.asarray(f)[...,None]
def lum(c):return c@np.array([.27,.58,.15])
def lookup(tag,u,v):
    # Rasterise the two sets of portrait landmarks.
    yy,xx=np.mgrid[:u.shape[0],:u.shape[1]]
    field=np.zeros((*u.shape,6))
    for t,q,a in zip(s.T,s.U,s.A):
        if t!=tag:continue
        uv=np.array(q);minp,maxp=uv.min(0),uv.max(0)
        j,i=np.maximum((minp*u.shape[::-1]).astype(int),0)
        h,w=np.ceil(maxp*u.shape[::-1]).astype(int)
        block=np.s_[i:w,j:h]
        x=u[block];y=v[block]
        m=np.linalg.inv(np.column_stack((uv,np.ones(3))))
        p=np.stack((x,y,np.ones_like(x)),axis=-1)@m
        mask=np.min(p,axis=-1)>-1e-6
        field[block][mask,:len(a[0])]=p[mask]@np.asarray(a)
    return field.transpose(2,0,1)
def woolcolor(g):
    return np.clip(np.array([116,140,65])+(g[...,None]-113)*[1.07,1,.55], [29,42,24],[255,251,167])
def facepaint(tag,u,v):
    x,y,d,k,*_=lookup(tag,u,v)
    # Rectify the very slight perspective and lift the far pupil.
    fx=413+x-6*S(y,380,215)-4*S(y,430,565)*S(abs(x),50,190)
    fy=y+np.sign(-x)*S(abs(x),0,90)*1.3
    main=sample(portrait,fx+np.sign(x)*B(abs(x),91,34)*B(y,418,24)*1.65,fy)
    # Stop profile blend outside the socket. Map side light and laugh lines along the cheek.
    edge=np.interp(y,[230,290,340,400,433,460,490,524,563,612,680],[918,952,978,1019,1020,1026,1040,1078,1105,1070,1020])
    edge=np.minimum(edge,np.interp(y,[430,502,540,562,582,624],[1020,1040,1072,1053,1048,1067]))
    side_x=np.minimum(d,edge-4)
    side_x-=np.maximum(0,d-side_x)*.19
    prof=sample(portrait,side_x,y)
    prof=mix(prof,sample(portrait,998+22*sin(y*.02),y),S(y,526,564)*S(prof[:,:,2]-prof[:,:,1],-25,-7))
    side=S(k,4.78,6.79)*S(y,340,395)
    c=mix(main,prof,side)
    glaze=sample(portrait,930+(d-935)*.54+6*sin(.09*y),535+(y-535)*.77)
    c=mix(c,glaze,S(y,519,581)*S(k,4.7,6.8)*.63)
    # Broader rosy planes and cataract highlights readable at half size.
    eyes=B(abs(x),91,30)*B(y,420,24)
    c=c+col([3,10,14],eyes)
    c=c+col([1,-12,-9],B(abs(x),147,55)*B(y,497,49))
    return col(c,1.032-.059*x/212-.19*S(k,6,7)-.12*S(y,630,668))
def hairpaint(tag,u,v):
    x,y,d,z,j,k=lookup(tag,u,v)
    # Shore up both edges with a continuous lock of white hair.
    vertices=np.arange(11)
    ex=np.interp(j,vertices,[414,452,483,502,520,554,583,606,616,624,647])
    ey=np.interp(j,vertices,[234,224,226,244,272,306,321,333,356,376,397])
    tx=np.interp(j,vertices,[415,456,500,533,561,597,643,672,692,703,696])
    ty=np.interp(j,vertices,[158,153,165,190,231,254,259,275,301,333,357])
    f=np.interp(k,[0,1,2,3],[.018,.59,.93,.69])
    top=sample(portrait,ex+f*(tx-ex),ey+f*(ty-ey))
    # Use side reference for the broad part of the wave.
    bx=np.interp(j,[3,4,5,6,7,8,9,10,11,12],[956,972,993,1010,1038,1075,1105,1134,1172,1220])
    by=np.interp(j,[3,4,5,6,7,8,9,10,11,12],[226,279,315,327,337,336,323,321,334,373])
    ridge=sample(portrait,bx+(f-.45)*36,by-58*f)
    top=mix(top,ridge,S(k,1.12,2.8)*S(j,1.5,6.0))
    # Sideburns turn the corner at the brow. Place the edges along painted tufts.
    bound=np.interp(z,[284,350,390,428,449,478,514,548,578],[918,997,1028,1024,1036,1065,1115,1118,1099])
    end=np.interp(z,[300,345,390,413,445,475,510,530,560,580],[1165,1200,1255,1228,1173,1160,1164,1152,1135,1117])
    sx=bound+(end-bound)*np.minimum(k/(1+2*S(z,455,394)),1)
    side=sample(portrait,sx,np.minimum(z,583))
    c=mix(top,side,S(j,7.5,9.4))
    c=mix(c,[122,76,45],.75*S(j,17.8,19)+.29*S(k,1.68,3))
    return col(c,(1-.36*S(k,2,3))*(.91+.13*B(k,1,.91))*(1-.09*(u-.5)))
def ear(tag,u,v):
    c=sample(portrait,1220+(u-.5)*145,495+(v-.5)*162)
    return col(c,(1-.37*S(sqrt((u-.5)**2+(v-.5)**2),.374,.52))*(1.03 if tag=='earL' else .946))
def hood(tag,u,v):
    # Cable stitches over hand painted olive stockinette.
    g=knit(u,v,63,19)
    cable=sample(trims,(u*3%1)*982+54,np.clip(317+(v-.105)*950,216,411))
    c=mix(woolcolor(g),woolcolor(lum(cable)*.92+2),S(v,.21,.187))
    return col(c,.44+.56*S(v,-.03,.08)+.08*B(v,.115,.065)-.2*B(v,.21,.025)-.2*S(v,.85,1))
def knit(u,v,n,m):
    x=u*n;y=v*m
    g=lum(sample(trims,17+(x%21)*56.6,19+(y%3)*50.9))
    return 111+(g-117)*.51+6*sin(4*x+1.6*y)+3*cos(y*7-x)
def coords(tag):
    x,y,r,b=boxes[tag]
    v,u=np.mgrid[y:b,x:r]
    return (u-x+.5)/(r-x),(v-y+.5)/(b-y)
def paint(o):
    global portrait,concept,trims
    trims=load("trims.png")
    portrait=load('portrait.png');concept=load('runa-concept.png')
    p=np.zeros((1024,1024,3),'f')
    attr=surface_bake(o,o.data,96)
    for tag in set(s.T):
        x,y,r,b=boxes[tag];u,v=coords(tag)
        buf=p[y:b,x:r]
        stuff=attr[y:b,x:r]
        X,Y,Z,nx,ny,nz,ao,mask=stuff.transpose(2,0,1)
        if tag=='face':c=facepaint(tag,u,v)
        elif tag=='hair':c=hairpaint(tag,u,v)
        elif tag.startswith('ear'):c=ear(tag,u,v)
        elif tag=='hood':c=hood(tag,u,v)
        else:c=fabric(tag,u,v,X,Y,Z)
        if tag in ['hood','shawl']:
            # Continuous stitched fabric over the change in course direction at the nape.
            a=X*3.25+.05*sin(Z*18)
            k=knit(a,(-Z+.041*cos(X*14)),20,61)
            back=woolcolor(k)
            arch=Z-.183*(X/.25)**2
            back=col(back,1-.19*B(arch,1.015,.030))
            f=S(Y,.081,.143)*S(Z,.998,1.075)
            c=mix(c,back,f)
        if tag in ['shawl','braid']:
            # Register both sides of the plait's parting in object space.
            tx=1000*X+154
            ty=1000*Y+206
            tz=1000*Z-940
            lock_x=tx*.82-ty*.53+.09*tz
            lock_y=tz-.22*ty
            size=abs(lock_x-3)/47
            hair=sample(portrait,165+36*np.sin(lock_x*.022+.28),636-18*np.tanh(lock_y*.026))
            hair=col(hair,.9+.11*cos(.16*lock_x+.07*lock_y)-.14*S(size,.68,1.3))
            if tag=='shawl':
                part=S(abs(u-.376),.054,.032)*S(v,.22,.165)
                c=mix(c,hair,part)
            else:
                c=mix(c,hair,S(v,.16,.04))
                c=mix(c,woolcolor(knit(X*2,Z*3,33,22)),S(v,.136,.014)*S(Z,.943,.917))
        key=np.clip(.81*nz-.37*nx-.44*ny,-1,1)
        fill=.42*nz+.58*ny
        light=.95+.232*key+.095*fill+.062*key*key-.8*ao
        if tag in ['face','hair','earL','earR']:light=1+(light-1)*.21
        c=col(c,light)+col([-1,-3,3],1-light)
        buf[:]=c
    m=attr[:,:,7].astype(bool)
    # Kiln-warm shadows and a little reflected skylight.
    return expand(p,m,13)
def savepic(p,path):
    h,w=p.shape[:2]
    im=bpy.data.images.new('Paint',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    arr=np.ones((h,w,4),dtype='f')
    arr[:,:,:3]=np.clip(p[::-1]/255,0,1)
    im.pixels.foreach_set(arr.ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def apply(o):
    p=paint(o)
    savepic(p,'tmp/atlas.png')
    im=bpy.data.images.load(os.path.abspath('tmp/atlas.png'),check_existing=False)
    mat=bpy.data.materials.new('body');mat.use_nodes=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
    tree.links.new(tex.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    tree.nodes.active=tex
    o.data.materials.append(mat)

boxes.update(shawl=(6,322,751,508),dress=(6,520,705,803),braid=(717,520,855,803),staff=(867,520,930,1018),
    palmL=(763,432,879,508),palmR=(891,432,1018,508),sleeveL=(6,815,220,1018),sleeveR=(232,815,446,1018),
    bootL=(458,815,651,1018),bootR=(663,815,855,1018))
for k,key in enumerate(['L','R']):
    boxes['thumb'+key]=(942,520+k*54,1018,563+k*54)
    for i in range(4):
        a=628+(4*k+i)*49
        boxes['digit'+key+str(i)]=(942,a,1018,a+38)
def purple(u,v):
    dye=sample(trims,19+1213*(u%1),670+155*(v%1))
    g=lum(dye)
    # Painted wool fibres
    p=sample(trims,(u*2867)%1245,1046+(v*789)%112)
    return np.array([127,51,99])+(lum(p)[...,None]-67)*.48
def seamthread(c,u,v,n,k,h):
    a=((u*n+.5)%1-.5)/.4
    d=(v-k)/h
    b=a*a+(d+a*.37)**2
    c=mix(c,[51,20,18],.77*ga(b*.67))
    return mix(c,col([255,186,81],.91-.18*d),S(b,1.36,.45))
def fabric(tag,u,v,X,Y,Z):
    if tag=='shawl':
        g=knit(u,v,85,21)
        f=abs(u-.5)
        w=v+.036*sin(4*pi*u+.7)+.043*cos(9*u)
        fold=.08*sin(w*30)-.18*B(w,.48,.056)-.19*B(w,.205,.042)+.13*B(w,.29,.08)
        # Several overlapping, diagonally wrapped rolls of knitted wool
        front=S(abs(u-.5),.231,.102)
        gather=v+.091*sin(12.57*u+.84)+.039*sin(25.13*u)
        fold+=.24*B(gather,.332,.051)-.28*B(gather,.242,.029)
        fold+=.18*B(gather,.531,.066)-.27*B(gather,.458,.034)
        c=col(woolcolor(g),1+fold-.31*B(v,.149,.047))
        # Crossing cable around throat
        t=v+.123*cos((u-.483)*17)*ga((u-.5)*3.9)-.044
        trim=sample(trims,(u*5%1)*980+45,np.clip(319+1390*(t-.461),216,411))
        c=mix(c,woolcolor(lum(trim)*.81+13),S(abs(t-.461),.089,.057))
        # Tassels centred on the scallops
        tu=u*24;tv=(v-.698)/.225
        gold=sample(trims,12+(tu%12)*94.53,435+np.clip(tv,0,1)*167)
        c=mix(c,gold,S(v,.687,.714))
        c=col(c,1-.62*S(v,.90,1)-.17*B(v,.684,.025))
        # Sunflower fastening
        x=(X-.077)*1060;y=(.846-Z)*1000+5000*S(Y,-.13,-.06)
        radius=sqrt(x*x+y*y)
        c=col(c,1-.6*B(sqrt((x-4)**2+(y-7)**2),22,24))
        badge=sample(concept,299+x*.646,519+y*.646)
        c=mix(c,badge*1.22,S(radius,40,36))
        # The plait starts inside the hood, directly under the ear.
        b=(u-.375)/.042
        lock=sample(portrait,161+47*b+17*sin(v*23),599+v*355)
        c=mix(c,col(lock,.93-.52*S(v,.136,0)),S(abs(b+.07),1,.81)*S(v,.19,.153))
        c=col(c,1-.18*B(v,.074,.066))
        return c
    if tag=='dress':
        t=u*9
        fold=u*2*pi
        c=purple(u,v)
        cv=v-rampcloth(v)*(.038*cos(fold*6))
        fl=sin(fold*9-.1+.48*(1-v))
        pleat=.064*cos(fold*9+.51)+.055*sin(fold*6+2.1)-.18*B(fl,.9,.26)*S(v,.88,.27)
        h=sample(trims,36+(104+4*264*u*9/4)%1056,np.clip(627+(v-.62)*694,628,834))
        h=h+col([22,12,42],S(lum(h),130,70))
        ridge=cos(fold*9+.35+1.2*B(v,.06,.28))
        c+=col([21,10,14],ridge*B(v,.346,.329))
        c=col(c,1-.29*B(v,.18,.08)+.09*B(v,.44,.173))
        c=mix(c,h,S(v,.594,.636)*S(v,.944,.918))
        return col(c,.98+pleat+.058*sin(v*16+u*17)-.46*S(v,.401,.06)-.53*S(v,.91,1))
    if tag=='braid':
        t=np.interp(v,[0,.08,.16,.249,.334,.416,.5,.573,.614,.706,.78,.844,.916,.956,1],[586,631,662,698,745,782,812,830,842,881,909,938,969,984,1002])
        x=np.interp(t,[588,626,673,714,740,775,798,821,845,881,920,965,998],[168,186,214,210,212,207,219,210,220,220,218,218,215])
        width=np.interp(t,[587,636,665,695,730,766,800,836,845,879,918,944,973,1002],[47,59,64,66,65,66,63,45,39,36,58,65,49,9])
        c=sample(portrait,x-width*(.768+.205*S(t,818,842))*sin(2*pi*(u+.025)),t)
        c=mix(c,[166,115,79],S(lum(c),89,62)*S(t,850,820))
        return col(c,.94+.06*B(v,.43,.3)-.17*B(v,0,.135))
    if tag=='staff':
        a=(v*3.85+.22)%1
        c=sample(trims,a*1233,842+u*189)
        c=col(c*[1.09,1.14,1.22],1-.32*S(v,.07,0)-.19*B(v,.28,.036))
        return c
    if tag.startswith('boot'):
        c=sample(trims,12+1198*u,1045+((v*231)%122))
        c=c*1.14+[10,9,7]
        c=col(c,1-.46*S(v,.14,.03)+.21*B(v,.329,.054)-.32*B(v,.454,.033)+.23*B(v,.643,.155))
        c=col(c,1+.12*B(v+.065*cos(u*6.28),.555,.048)-.18*B(v+.065*cos(u*6.28),.516,.023))
        c=seamthread(c,u,v,23,.365,.009)
        c=seamthread(c,u,v,28,.775,.008)
        c=mix(c,col([71,38,34],1+.36*B(v,.85,.02)-.3*B(v,.92,.021)),S(v,.795,.813))
        return c
    if tag.startswith('sleeve'):
        c=purple(u,v)
        c=col(c,.97-.26*B(v,0,.085)+.09*cos((u+.046*sin(15*v))*2*pi*6)-.15*B(v+.03*cos(12*u),.364,.04)-.26*B(v,.754,.021))
        c=col(c,1+.14*B(v+.05*cos(12*u),.533,.053)-.19*B(v+.06*sin(12*u),.446,.024))
        c=seamthread(c,u,v,16,.796,.010)
        c=seamthread(c,u,v,16,.906,.010)
        a=(u*13)%1-.5
        flower=B(abs(a),.17,.092)*B(v-.84-.097*abs(a),0,.015)+B(a,0,.08)*B(v,.836,.02)
        return mix(c,[254,180,78],flower*1.69)
    if tag.startswith(('palm','thumb','digit')):
        base=sample(portrait,348+u*112,598+48*v)
        c=col(base*[1,.91,.84],.98+.065*cos(u*2*pi)-.063*B(v,.57,.036)-.031*B(v,.67,.015))
        if tag.startswith('palm'):
            return col(c,1-.21*B(v,.01,.15)+.08*cos(8*pi*u)*B(v,.78,.24))
        if tag.startswith('digit'):
            c=mix(c,[255,185,140],.59*S(((u-.123)/.113)**2+((v-.79)/.156)**2,1.13,.83))
        return col(c,1+.065*B(v,.07,.11)+.045*B(v,.42,.1))
def rampcloth(v):return S(v,.5,.9)
