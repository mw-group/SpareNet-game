"""Form-following projections of the studio paintings. Linear positions, sRGB values."""
from form import *
from examine import sample,raster
def sat(x):return np.clip(x,0.,1.)
def ramp(x,a,b):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def noise(x,y):
    a,b=np.floor(x),np.floor(y)
    def n(u,v):return np.mod(np.sin(u*32.473+v*111.717)*12497.518,1.)-.5
    return mix(mix(n(a,b),n(a+1,b),x-a),mix(n(a,b+1),n(a+1,b+1),x-a),y-b)
def brush(x,y):
    a=x*.71+y*.7;b=y*.71-x*.7
    return 19*noise(a*.021,b*.074)+12*noise(a*.048,b*.21)+6*noise(a*.2,b*.51)+3.5*noise(a,b)
def rim(c,dist,length,limit=1,width=21,seed=12):
    n=brush(length+seed,dist*1.2);r=noise(length*.014,seed)
    weight=sat(.81+r*1.5+n*.027)*sat((width*.54-abs(dist+n*.66)+n*.44)/4)*limit
    return mix(c,242+n*1.4,weight)
def interp(u,points):
    return np.interp(u,np.linspace(0,1,len(points)),points)

def paint(name,u,v,p,N):
    x,y,z=p.T;nx,ny,nz=N.T
    s=-1 if name.endswith('R') else 1
    def C(a,b):return sample(con,a,b)
    def H(a,b):return sample(port,a,b)
    if name=='rock':
        c=H(898+854*u,17+842*v)
        d=np.minimum.reduce([u,v,1-u,1-v])*1190
        b=brush(x*.8,y*.6)
        c=mix(c*.95+7,54+b*3,.57*sat(1-(d+b)/25))
        c=rim(c,d-20,x+.72*y,.83,18)
        return c
    if name=='sole':
        return H(913+798*u,42+735*v)*(.3+.27*(nx**2+ny**2+sat((u-.5)**2+(v-.5)**2)))+brush(x,y)
    if name=='edge':
        b=brush(u*2452,v*116)
        t=np.mod(4*u,1)
        a=215+181*(1-abs(1-np.mod(u*9,2)))
        a+=24*noise(u*16,11)
        cut=H(985+625*np.mod(u*2.35,1),753+v*94+noise(u*39,73)*43)
        c=C(a,165+v*35+b*.28)*.86+b*.88
        c=mix(c,cut*.61+b*.44,sat(.52+1.32*noise(u*13,42)))
        c=mix(c,H(940+t*750,35+v*130)*.85,sat((.45-v)*3))
        c*=.65+.35*ramp(v,1,.48)
        return rim(c,v*160-11,u*4800,.97,19)
    if name=='face':
        vv=interp(v,[45,160,275,370,432,490,558,612,693,777,843])
        sp=interp(v,[221,359,385,344,347,352,341,299,278,240,149])
        offset=interp(v,[-15,-15,-5,0,0,-4,-2,0,0,-3,-4])
        r=abs(u-.5)*2
        a=np.interp(r,[0,.25,.5,.75,1],[0,79,139,223,223])+sat((r-.75)*4)*(sp-223)
        a=mix(r*sp,a,ramp(v,.2,.29)*ramp(v,.94,.79))
        c=H(463+(a*np.sign(u-.5))+offset*1.5,vv)
        return (c*1.065-5)*(.8+.20*ramp(v,1,.92))
    if name=='hair':
        q=-np.cos(2*pi*u)
        b=brush(x+y,z)
        f=ramp(q,-.19,.19)
        # directional clumps from the temples, over a darkened neck
        wave=brush((y+.3*z)*.8,(z-.52*y)*.86)
        side=63+wave*.94+24*nx+14*noise(y*.026,z*.015)
        side-=30*ramp(abs(z-1355+y*.07),60,7)
        side-=17*ramp(abs(y-481-z*.02),51,3)
        arc=y+.24*(z-1550)
        edge=1510-.54*(515-y)+noise(arc*.04,14)*60+wave*.65
        tuft=H(700+(y-555)*.64,107+(1635-z)*.71+.43*(556-y))
        dark=23+wave*.55+sat((z-1500)*.01)*(tuft*.41)+noise(arc*.065,z*.008)*21
        c=mix(side,dark,ramp(z-edge,-4,10))
        c=mix(c,31+wave*.51,ramp(v,.58,.99))
        c=rim(c,z-1698,x+.21*y,ramp(v,.66,.3)*.65,16)
        c=rim(c,z-1658,y+x*.4,ramp(x,-130,-195)*ramp(y,449,517)*.77,16)
        return c
    if name=='torso':
        a=(u-.5)*2*pi;q=np.cos(a);t=abs(np.sin(a))
        f=sat(1-abs(q))
        br=brush(x+z*.2,y-z*.58)
        # shirt front, low scooped opening, long curved hem
        vc=np.interp(v,[0,.07,.15,.24,.36,.51,.64,.75,.84,.91,1],[345,369,384,404,432,470,520,562,580,590,598])
        tx=np.sin(a)
        cx=295+tx*np.interp(v,[0,.07,.24,.36,.51,.64,1],[64,82,138,164,167,156,142])
        cy=vc-t**1.85*np.interp(v,[0,.07,.24,.36,.51,.64,.75,1],[43,51,119,104,64,85,102,117])
        cy=np.maximum(cy,348-36*t)
        raw=C(cx,cy)
        # taper shirt straps into neck
        front=raw
        width=np.interp(v,[0,.07,.15,.24,.36,.51,1],[.91,.8,.66,.42,.06,0,0])
        neck=ramp(.32-((v-.02)**2+(t*.47)**2)**.5+.002*br,-.019,.0)
        front=mix(front,54+br*1.6+12*t,neck*.91)
        collar=((v-.02)**2+(t*.5)**2)**.5+.0009*br
        front+=29*ramp(abs(collar-.338),.024,.003)-22*ramp(abs(collar-.311),.024,.003)
        front=mix(front,177+br+12*noise(x*.006,z*.017),ramp(v,.33,.43)*ramp(v,.73,.54)*ramp(t,.66,.14)*.51)
        # shirt folds on side
        side=C(1020+76*np.sin(y*.005+z*.003),np.clip(340+.24*(1140-z)-y*.16,315,418))
        side=(side*.75+br)*(.57+.43*ramp(z,1500,970))
        # back impression: flat iron-grey compressed facet and border
        bx=1480-np.sin(a)*np.interp(v,[0,.18,.5,1],[95,142,166,186])
        by=211+228*v+54*t*t
        back=C(bx,by)*.79+br*.4
        printD=np.maximum(abs(x+6)-280,1370-z)
        boundary=printD+br*1.11+16*noise(x*.013,z*.018)
        imprint=78+br*1.2+22*nz+21*noise(x*.01,z*.009)+13*nx
        imprint+=24*ramp(abs(z-1460-np.abs(x)*.33),78,9)
        imprint-=28*ramp(abs(x+9+br*.6),57,6)
        imprint+=18*ramp(abs(x-31-br*.6),24,6)
        imprint-=39*ramp(abs(boundary),22,2)
        imprint+=39*ramp(abs(boundary-19),17,0)
        back=mix(back,imprint,ramp(z,1280,1340))
        c=mix(side,np.where(q>0,front,back),ramp(abs(q),.05,.54))
        c*=1-.38*ramp(t,.64,1)*ramp(v,.66,.43)
        # ragged unstitched bottom of shirt
        hem=(v-.963+.013*np.sin(39*u)+.002*br+.006*noise(x,z))*780
        c=mix(c,53+br*1.65,ramp(hem,-2,4))
        c+=21*ramp(abs(hem+6),8,1)
        c*=.91+.09*sat(.55-nx)+.07*ramp(v,.5,.7)
        c=rim(c,q*442,z+x*.5,ramp(v,.53,.61)*ramp(v,.93,.82)*sat(.69+.67*np.sin(z*.048+x*.03)),26)
        c=rim(c,(t-.976)*913,z+x,ramp(v,.06,.14)*ramp(v,.41,.24)*ramp(-q,-.18,.1)*.74,22)
        return c+br*.34
    if name.startswith('leg'):
        a=(u*14+9.9)*pi/7
        q=np.cos(a);l=np.sin(a)
        t=np.interp(v,[0,.118,.183,.217,.29,.37,.46,.58,.67,.78,.89,1],[1,.9,.82,.78,.68,.6,.5,.41,.32,.24,.13,0])
        # front and rear views, side folded into the outseam
        def curve(seq):return interp(t,seq)
        fx=curve([134,145,149,147,145,139,132,128,122,121,126])
        fw=curve([36,48,56,62,65,68,64,52,39,32,31])
        fy=curve([540,556,580,607,630,650,680,711,744,763,793])-l*curve([37,46,44,24,3,4,5,10,16,4,0])
        a1=C(295+s*(fx+l*fw),fy)
        bx=curve([126,139,148,156,151,138,134,128,127,128,133])
        by=curve([459,485,519,556,599,633,684,713,747,768,789])-l*curve([-34,-15,-7,7,0,2,4,0,10,5,0])
        a2=C(1480-s*(bx+l*fw),by)
        side=C(960-q*103-48*t,curve([479,507,559,595,625,650,680,711,743,768,790])+q*8)
        b=brush(x*.7+y,z*.63-s*20)
        c=mix(side,np.where(q>0,a1,a2),ramp(abs(q),.19,.74))
        dark=ramp(c,99,140)*ramp(t,.88,.74)*(.55+.45*ramp(t,.37,.15))
        c=mix(c,51+b*.87,dark)
        c=mix(c,46+b*1.2,ramp(t,.16,.01)*.87)
        c=(c-35)*1.12+30
        c*=.67+.33*ramp(l,-1,-.22)
        c+=b*.54
        # curled cuff, undercut, ankle
        worn=sat((v-.18)*50)
        c=mix(111+17*ny-19*nx+b*1.5+9*noise(x*.08,y*.04),c,worn)
        c-=34*ramp(abs(v-.186+noise(y*.13,x*.08)*.013),.05,0)
        # Isolated catches at the outer knee, cuff and ankle, alternately turning away.
        j=u*14-2
        target=np.interp(v,[0,.05,.118,.18,.27,.37,.47,.59,.69,.8,.94,1],[5.0,5.0,5.97,6.1,6,5.92,4.94,4.99,5.98,6.04,5.97,5.87])
        brk=sat(.73+np.sin(t*32+s*2)*.86+noise(x*.03,y*.03))
        brk=np.maximum(brk,.87*ramp(t,.8,.91))
        brk*=1-.76*ramp(t,.31,.4)*ramp(t,.66,.47)
        dist=(j-target)*np.interp(t,[0,.51,.81,.88,1],[92,88,68,52,44])
        c=rim(c,dist,z+y*.15,brk*ramp(t,.03,.1)*ramp(t,1,.96),27,19*s)
        return c
    if name.startswith('foot'):
        if len(u)==0:return u
        a=(u*14+9.9)*pi/7
        q=np.cos(a);l=np.sin(a)
        b=brush(x+y,z*1.7)
        h=sat((y-s*34+30)/349)
        # projected barefoot study and heel
        sx=960-h*178
        sy=840-z*.41
        c=C(969-167*h,np.minimum(834,sy-5))
        tx=(x*s-332-(y+32-34*s)*(.45-.084*s))/145
        front=C(295+s*(173+np.clip(tx,-1,1)*57),843-z*.44-8*tx)
        c=mix(c,front,ramp(q,.3,.87))
        c=mix(c,106+ny*20-nx*18+b+32*h,ramp(v,.45,0)*.92)
        c*=.7+.3*ramp(z,0,49)
        c+=14*noise(y*.035-z*.02,x*.009)
        c-=14*ramp(abs(z-63+np.sin(y*.022)*5),12,1)*ramp(h,.35,0)
        c+=13*ramp(abs(z-75+np.sin(y*.022)*5),14,1)*ramp(h,.35,0)
        c=rim(c,z-108+y*.11,y+x,ramp(h,.24,.76)*ramp(l,.18,.6)*.64,15)
        c-=ramp(z,27,17)*19
        return np.where(v>.85,45+b,c+b*.76)
    if name.startswith('arm'):
        b=brush(u*580+s*28,v*790)
        a=radians(173)-u*pi*2
        l=np.cos(a);q=np.sin(a)
        # broad cut strokes along the muscle groups
        c=C(948-99*v+q*35,260+64*np.sin(pi*v)-l*18)
        f=C(295+s*(163+np.sin(pi*v*.79)*70+26*l),256+101*np.sin(pi*(v-.04)*1.43)+12*q)
        c=mix(c,f,sat(ny*.85)*ramp(v,.85,.46))
        c=(c-116)*.92+111+ny*20+nz*35-nx*16+b
        c+=noise(u*14+v*3,v*5)*28-16*ramp(abs(q+.3),.44,.0)
        c+=11*noise(u*26+v*7+np.sin(11*v),v*9)
        c+=18*ramp(abs(q-.2+.35*np.sin(7*v)),.5,.0)
        c-=35*ramp(z,1550,1720)
        c+=17*noise(y*.016,z*.016)+9*noise(x*.041+.023*z,y*.018)
        c-=27*ramp(abs(z-1275-y*.42+brush(x,y)),42,7)*ramp(v,.5,.39)*ramp(v,.09,.23)
        c*=.66+.34*ramp(q,-1,-.36)
        c*=.58+.42*ramp(v,.0,.22)
        c+=12*noise(u*9,v*13)
        ink=ramp(v+b*.004+q*.041,.64,.983)
        c=mix(c,32+4*ny+4*nz+b,ink)
        # light catches just the outward ridge
        # The narrow outer facets change across the elbow and wrist rings.
        j=1+12*u
        fall=np.interp(v,[0,.09,.16,.23,.32,.406,.5,.594,.68,.755,.84,.92,1],[7,7,7,7.2,7,6.7,6,5,5,5,6,7,8])
        arc=(j-fall)*np.interp(v,[.1,.42,.79,1],[89,70,62,39])
        broken=sat(.62+.79*np.sin(37*v+s*1.8)+noise(arc*.01,z*.045))
        broken=np.maximum(broken,.88*ramp(v,.85,1))*ramp(v,.18,.36)
        c=rim(c,arc,z+.5*y,broken,25,s*20)
        c=rim(c,z-1611,x+.3*y,ramp(v,.34,.1)*ramp(nx*s,.48,.88)*.63,17)
        c=rim(c,ny*178,z+x*.2,ramp(v,.1,.13)*ramp(v,.56,.43)*ramp(nz,.42,.85)*.47,16)
        c=rim(c,z-1704,y+x*.5,ramp(v,.31,.04),16)
        return c
    if name.startswith('hand'):
        b=brush(y*.9+x,z)
        a=(p-slabC)@slabR
        xx,yy,zz=a.T;yy-=grip(s)
        raw=C(np.clip(816-yy*.37,774,859),np.clip(168-zz*.42,125,224))
        c=26+.61*(raw-28)+nx*s*4+nz*23-ny*6+b*.44
        # pads and knuckles
        d=abs((yy+26.5+26.5)%53-26.5)
        c+=ramp(abs(zz-51),20,5)*18-9*ramp(abs(zz-25),11,0)
        c+=ramp(abs(zz-102),24,0)*19
        c-=ramp(d,16,26)*17
        c+=ramp(abs(xx*s-575),19,5)*sat(nz)*24
        c=rim(c,xx*s-693,zz+yy*.27,ramp(zz,-79,-44)*ramp(zz,41,3)*ramp(abs(yy),61,94)*.75,11)
        c=rim(c,zz-119,yy*3+xx*.5,.82,13)
        return c
    raise KeyError(name)
def atlas(paintings,meshes):
    global con,port
    con,port=paintings
    out=np.zeros((1024,1024),float)
    for m in meshes:
        T=m.v[m.f]
        N=-np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
        N/=np.linalg.norm(N,axis=1)[:,None]
        normal=np.zeros_like(m.v)
        for i in range(3):np.add.at(normal,m.f[:,i],N)
        normal/=np.linalg.norm(normal,axis=1)[:,None]
        for name in np.unique(m.zone):
            i=m.zone==name
            xy,info=raster(m.uv[i]-.5,1024,1024,np.concatenate([T[i],normal[m.f[i]]],2))
            a,b,w,h=charts[name]
            u=(xy%1024+.5-a)/w;v=(xy//1024+.5-b)/h
            n=info[:,3:];n/=np.linalg.norm(n,axis=1)[:,None]
            col=paint(name,u,v,info[:,:3],n)
            out.ravel()[xy]=np.clip(col,6,254)
    for _ in range(13):
        p=np.pad(out,1)
        sides=p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]
        out=np.where(out>0,out,sum(sides)/np.maximum(1,sum((q>0).astype(float) for q in sides)))
    return out
if __name__=='__main__':
    from PIL import Image
    from examine import preview
    tex=atlas([np.asarray(Image.open(n+'.png').convert('L'),float) for n in ('concept','portrait')],[body(),stone()])
    Image.fromarray(tex.astype('uint8')).save('tmp/color.jpg',quality=97)
    preview(tex)
