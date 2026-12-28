import numpy as np
from surface import V,W,F,sizes,borders,st
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi
def clip(t):return np.clip(t,0.,1.)
def smooth(t):
    t=clip(t)
    return t*t*(3.-2.*t)
def band(t,a,b,d=.03):
    return smooth((t-a)/d+.5)*smooth((b-t)/d+.5)
def ink(d,w=.025):
    return smooth(.5-d/w)
def gauss(t,w=1):return np.exp(-(t/w)**2)
def color(c):
    if isinstance(c,str):return np.array(bytes2(c),float)
    return np.asarray(c)
def bytes2(c):return list(bytes.fromhex(c))
def blend(c,t,q):
    return c+(color(t)-c)*clip(q)[:,None]
def poly(x,y,pts,soft=.04):
    sd=np.full_like(x,1.e4)
    sign=np.ones_like(x)
    for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
        dx=c-a;dy=d-b
        u=x-a;v=y-b
        t=clip((u*dx+v*dy)/max(dx*dx+dy*dy,1e-10))
        sd=np.minimum(sd,(u-t*dx)**2+(v-t*dy)**2)
        if dy:sign=np.where(((y>=b)!=(y>=d))&(x<a+dx*(y-b)/dy),-sign,sign)
    return ink(np.sqrt(sd)*sign,soft)
def path(x,y,pts,width,soft=.035):
    sd=np.full_like(x,1.e4)
    for (a,b),(c,d) in zip(pts,pts[1:]):
        dx=c-a;dy=d-b
        u=x-a;v=y-b
        t=clip((u*dx+v*dy)/max(dx*dx+dy*dy,1e-10))
        sd=np.minimum(sd,(u-t*dx)**2+(v-t*dy)**2)
    return ink(np.sqrt(sd)-width,soft)
def bake(layout,portrait,quality=1):
    global face
    face=portrait[:,:,:3]*255
    n=1024*quality
    atlas=np.zeros((n,n,3),'f')
    mask=np.zeros((n,n),bool)
    pos=np.array(V)
    tris=np.array([f[1] for f in F])
    ts=pos[tris]
    normals=np.cross(ts[:,1]-ts[:,0],ts[:,2]-ts[:,0])
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-12)
    vn=np.zeros_like(pos)
    for j in range(3):
        a=ts[:,(j+1)%3]-ts[:,j]
        b=ts[:,j-1]-ts[:,j]
        angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),(a*b).sum(axis=1))
        np.add.at(vn,tris[:,j],normals*angle[:,None])
    vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
    ao=np.ones(len(pos))
    tree=BVHTree.FromPolygons(V,tris.tolist(),all_triangles=True)
    for j,(p,nn) in enumerate(zip(V,vn)):
        normal=Vector(nn)
        if normal.length<.1:continue
        q=normal.to_track_quat('Z','Y')
        nR=36
        for i in range(nR):
            r=((i+.5)/nR)**.5
            d=q@Vector((r*cos(i*2.39996),r*sin(i*2.39996),(1-r*r)**.5))
            hit=tree.ray_cast(p+normal*.004,d,.33)
            if hit[0]!=None:ao[j]-=.79*(1-hit[3]/.33)**1.5/nR
    by={}
    for i,(k,idx,uv,l) in enumerate(F):
        p=st(k,uv,layout)*quality
        a,b=np.floor(p.min(axis=0)).astype(int);c,d=np.ceil(p.max(axis=0)).astype(int)
        yy,xx=np.mgrid[b:d,a:c]
        Q=np.column_stack((xx.ravel()+.5,yy.ravel()+.5,np.ones(xx.size)))
        M=np.column_stack((p,np.ones(3)))
        if abs(np.linalg.det(M))<1e-6:continue
        bary=Q@np.linalg.inv(M)
        sel=bary.min(axis=1)>=-1e-7
        if not np.any(sel):continue
        L=bary[sel]
        attrs=L@np.column_stack((uv,pos[idx],vn[idx],ao[idx]))
        attrs[:,5:8]=attrs[:,5:8]*.78+normals[i]*.22
        by.setdefault(k,[]).append(np.column_stack((Q[sel,:2],attrs)))
    for k,parts in by.items():
        data=np.vstack(parts)
        y,x=data[:,1].astype(int),data[:,0].astype(int)
        N=data[:,7:10]
        N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-8)
        atlas[y,x]=shade(k,data[:,2],data[:,3],data[:,4:7],N,data[:,10])
        mask[y,x]=True
    # Flood padding in linear pixel steps, then downsample.
    for _ in range(8*quality):
        old=mask.copy()
        for axis,step in [(0,1),(0,-1),(1,1),(1,-1)]:
            sel=(~mask)&np.roll(old,step,axis)
            atlas[sel]=np.roll(atlas,step,axis)[sel]
            mask|=sel
    return np.clip(atlas.reshape(1024,quality,1024,quality,3).mean(axis=(1,3))/255,0,1)
def shade(k,u,v,p,N,ao):
    X,Y,Z=p.T; nx,ny,nz=N.T
    x=np.abs(X)
    t=nx*-.33+ny*-.24+nz*.84
    l=clip(.61+t*.50)
    dark=clip(1.-np.abs(nz)*1.7)
    spec=gauss(t-.85,.10)
    edge=gauss(nz-.28,.14)
    sky=clip(.45+nz*.62)
    t2=nx*.24+ny*.42+nz*.8
    ice=gauss(t2-.846,.084)
    hot=gauss(t-.924,.055)
    rim=gauss(nz-.32,.056)
    glint=(.45*gauss(t-.80,.14)+hot*.95+.68*ice+.18*rim)
    gold=blend(color('913109'),'ffa800',clip(.90+t*.70))
    gold=blend(gold,'ffe01e',smooth(-.29+1.19*l))
    gold+=glint[:,None]*[37,46,101]+(edge*.63)[:,None]*[21,18,28]
    cloth=blend(color('0b0d22'),'283c77',l)+glint[:,None]*[12,19,30]+edge[:,None]*[5,8,12]
    black=blend(color('0d0c1b'),'3c425b',l)
    blue=blend(color('101544'),'1047b4',clip(.71+.83*t))
    blue=blend(blue,'258aff',l**3*.83)+edge[:,None]*[6,12,19]+glint[:,None]*[31,55,73]
    metal=blend(color('2a293d'),'8ea1bb',sky)+gauss(nz-.32,.20)[:,None]*[103,103,96]+gauss(nz+.44,.21)[:,None]*[55,49,48]+hot[:,None]*[75,70,64]
    white=blend(color('ac9ea1'),'fffcf1',l)+glint[:,None]*11
    def seam(c,d,w=.048):
        c=blend(c,'7c9bde',gauss(d-w,w*.72)*.55)
        return blend(c,'06091c',gauss(d,w)*.92)
    def shell(c,mat,d,w=.048):
        c=blend(c,'080b22',ink(d-w*2.8,w)*.77)
        c=blend(c,'9d470b',ink(d-w*.74,w))
        c=blend(c,mat,ink(d+w*.15,w))
        c=blend(c,'ffc44a',gauss(d+w*.66,w*.58)*.67)
        c=blend(c,'fffada',gauss(d+w*1.64,.53*w)*.86)
        c=blend(c,'843500',gauss(d+w*2.65,w*.64)*.36)
        return c
    def piping(c,d,w=.04):
        c=blend(c,'0b122d',ink(abs(d)-w*2.9,w))
        c=blend(c,gold,ink(abs(d)-w*1.36,w*.63))
        return blend(c,'fff9ed',gauss(d+w,w*.44))
    def button(c,r):
        c=blend(c,'0b0d1a',ink(r-1.13,.09))
        c=blend(c,'dad9d4',ink(r-1,.06))
        c=blend(c,'4d5671',ink(r-.81,.07))
        c=blend(c,'abbccf',ink(r-.55,.08))
        c=blend(c,'25243a',ink(r-.31,.08))
        return c
    def creases(c,first,last,amount,skew,phase=0,freq=11):
        t=v+skew*np.sin(2.05*u+phase)+.11*np.sin(2.3*v+u*3.2)
        q=np.cos(t*freq)
        f=band(v,first,last,.56)*amount*clip(.74+.45*np.cos(u*4.+v*3.1+phase))
        return c*(1+f*(.25*np.sin(t*freq)-.48*clip(q)**2))[:,None]+(gauss(q-.54,.43)*f)[:,None]*[4,6,10]
    c=cloth
    if k in ['portrait','helm','crown','rim']:
        # paint across the side seam in model space
        y=(Y+.18)*1000;z=(Z-1.6)*1000
        gold=blend(gold,'fff785',gauss(z-.3*y-74,11)*gauss(y+10,104)*.39)
        c=blend(gold,'ab590e',ink(x-.026,.0015))
        c=blend(c,white,ink(x-.023,.0016))
        c=blend(c,'fffde9',gauss(x-.020,.0017)*.89)
        c=blend(c,'944119',gauss(z+94-13*np.sin(y*.014),2.0)*.76)
        c=blend(c,'fff498',gauss(z+90-13*np.sin(y*.014),2.1)*.67)
        if k=='portrait':
            front=face[v.astype(int),u.astype(int)]
            alpha=clip((abs(u-627)-394)/55.)*clip((v-120)/90)*clip((920-v)/70)
            alpha=np.maximum(alpha,clip((y+64.)/49.))
            alpha=np.maximum(alpha,clip((x-.080)/.019)*band(v,870,1240,50.))
            c=blend(front,c,alpha)
        if k=='rim':
            return blend(black,'0a0916',clip(v-.6))*ao[:,None]
        # collar gasket and swept cheek louver
        a=poly(y,z,[(-124,-109),(-72,-62),(7,-36),(100,-23),(132,-23),(104,-54),(-13,-72)],2.6)
        a*=clip((x-.088)/.022)
        c=blend(c,'793209',a)
        c=blend(c,'131527',a*poly(y,z,[(-89,-87),(-64,-63),(6,-39),(123,-20),(103,-49),(-21,-66)],2.7))
        c=blend(c,'536381',a*path(y,z,[(-58,-65),(22,-47),(104,-32)],2.5,2.5)*.78)
        c=blend(c,'fff9c4',path(y,z,[(-84,-63),(7,-32),(112,-19)],1.65,2.2)*clip((x-.094)/.019))
        d=np.hypot((y+34)/24,(z-19)/24)
        c=button(c,d)
        c=blend(c,'fcf2dc',gauss(d-.64,.09)*clip((z-19)*.08))
        c=blend(c,'fffcc9',path(y,z,[(3,48),(60,74),(110,76)],2,2.5)*clip((x-.056)/.025))
        # twin intakes at rear, rim highlight
        a=poly(x,z*.001,[(.037,.02),(.105,.042),(.080,.018),(.050,.010)],.0028)*clip((y-78)/30)
        c=blend(c,'8b4204',a)
        c=blend(c,'191a2d',a*band(z,17,39,4.))
        c=blend(c,'fffac3',gauss(z-9-225*x,2.15)*clip((y-90)/30)*band(x,.035,.106,.006))
        if k=='portrait':return c
        return c*(.65+.35*ao[:,None])
    if k=='jacket':
        a=abs(u-6);b=6-a
        c=creases(c,1.4,4.7,.90,.21,1.45,9.)
        c=creases(c,5.2,8.7,.76,.23,.65,9.)
        # navy stretch sides, stitched waist and gussets
        side=a+.45*np.cos(v*.82+.43)
        c=blend(c,black*.81,band(side,2.09,4.09,.08))
        c=seam(c,abs(side-3.09)-1.)
        c=blend(c,'50679d',gauss(abs(side-3.09)-.79,.026)*.73)
        c=blend(c,black,ink(v-1.11,.08))
        c=seam(c,v-1.23+.28*np.cos(a*1.38),.06)
        c=blend(c,'9aa9de',gauss(v-.73,.047)*band(a,.5,2.43)*.73)
        bandline=v-2.27-.24*np.cos(a*1.53)
        c=blend(c,cloth*.79,ink(bandline,.09))
        c=seam(c,bandline,.082)
        c=seam(c,bandline+.30,.036)
        c=blend(c,'96b4ee',gauss(bandline+.37,.027)*clip(np.sin(58*a))*.74)
        # Reinforced lower jacket panels
        belt=v-1.39+.17*np.cos(a*1.63)
        c=blend(c,cloth*1.16,band(belt,-.49,.39)*ink(a-2.7))
        c=seam(c,abs(belt+.04)-.465,.065)
        c=blend(c,'89a4cd',gauss(belt-.29,.046)*.72)
        c=blend(c,'0d142e',ink(v-.88+.37*a,.118))
        c=blend(c,'415899',gauss(a-1.14+.35*v,.066)*ink(v-.98,.12))
        c=blend(c,'182343',band(a,.09,.88,.06)*band(belt,-.31,.12))
        c=blend(c,gold,poly(a,belt,[(.065,-.15),(.19,.14),(.92,.14),(.55,-.09)],.045))
        c=blend(c,white,poly(a,belt,[(1.04,.15),(1.57,.15),(1.08,.024),(.86,.024)],.046))
        c=blend(c,black,ink(b-.16,.036))
        c=seam(c,b-.16,.034)
        c=blend(c,'bdc9d5',gauss(b,.044)*(.43+.23*np.sin(v*51)))
        c=blend(c,'fff7ec',poly(b,v,[(.42,6.1),(2.7,7.6),(1.8,6.12),(.68,5.5)])*.95)
        c=blend(c,gold,poly(b,v,[(.53,5.35),(1.85,5.95),(1.73,5.73),(.46,5.16)]))
        c=blend(c,black,band(v,9.2,11.9,.23))
        c=seam(c,v-9.4,.095)
        c=piping(c,v-9.94,.037)
        c=creases(c,10,12,.77,.17)
        # swallow graphic, mapped across the leather back
        xx=(6-u)*.94;yy=(v-4.9)*.59
        pts=[(-1.67,-.16),(-1.18,.41),(-1.,.50),(-.84,.51),(-.67,.478),(-.47,.35),(-.25,.29),(.43,.64),(1.88,1.02),(1.21,.54),(.65,.30),(1.61,.43),(.98,.14),(.56,.02),(1.10,-.04),(.51,-.16),(-.27,-.12),(-.43,-.44),(-.93,-1.03),(-.71,-.44),(-.70,-.08),(-.90,.05),(-1.16,.04)]
        c=blend(c,'0a1029',poly(xx,yy+.065,pts,.043))
        c=blend(c,gold,poly(xx,yy+.034,pts,.037))
        c=blend(c,white,poly(xx,yy,pts,.041))
        c=blend(c,'1a2034',gauss(xx+1.04,.085)*gauss(yy-.297,.042))
        c=blend(c,'fff4eb',poly(xx,yy,[(.10,-.78),(1.62,-.13),(.90,-.60),(-.5,-.98)],.045))
        c=blend(c,gold,poly(xx,yy,[(-.74,-1.17),(1.5,-.31),(.58,-.82)],.038))
        d=((a/1.06)**3+(abs(v-8.04)/1.37)**3)**.333-1
        c=shell(c,gold,d,.045)
        c=blend(c,'fffa9e',gauss(v-8.74,.063)*band(a,-1,.59)*.83)
    if k.startswith('leg'):
        c=creases(c,0.,2.36,.51,.14)
        c=creases(c,4.43,6.36,.86,.16)
        c=creases(c,7.49,11.14,.86,.26)
        line=u-4.41-.41*np.sin(v*.93-1.18)
        c=blend(c,cloth*.59,band(line,.1,2.62))
        c=seam(c,line+.19,.06)
        c=piping(c,line,.059)
        c=seam(c,line-2.4,.08)
        c=seam(c,v-5.34-.21*np.sin(u*1.52),.073)
        c=blend(c,black,band(v,5.42,8.93,.16)*band(u,1.04,6.06))
        a=u-3.56+.19*np.sin(v*1.21)
        d=((abs(a)/1.73)**3+(abs(v-7.06)/1.51)**3)**.333-1
        c=shell(c,gold,d,.049)
        c=blend(c,'b65806',gauss(d+.29,.039)*.8)
        c=blend(c,'fff485',gauss(d+.37,.031))
        c=blend(c,black*.82,band(v,9.84,20.9,.13))
        c=seam(c,v-10,.12)
        c=seam(c,v-10.47,.047)
        c=creases(c,10.36,15.34,.8,.16,1.35)
        d=abs(u-3.35)-1.69+.22*np.sin(v*1.65)
        c=blend(c,cloth,ink(d,.11)*band(v,10.44,14.14))
        c=seam(c,np.maximum.reduce([d,10.44-v,v-14.14]),.079)
        c=blend(c,'7082ac',poly(u,v,[(3,10.53),(3.22,10.54),(3.25,13.88),(2.89,12.18)]))
        c=blend(c,gold,band(v,10.74,10.96)*band(u,6.64,9.3))
        c=blend(c,cloth,band(v,15.5,18.28,.2))
        c=seam(c,abs(v-15.15)-.36,.072)
        c=blend(c,metal*.64,band(v,15.13,15.34)*band(u,6.86,9.93))
        c=seam(c,v-17.21-.62*np.sin(u*1.18),.056)
        c=blend(c,'11142c',band(v,15.4,18.07)*band(u,6.75,9.77))
        c=seam(c,abs(u-8.26)-.94,.047)
        c=blend(c,'8395bc',gauss(v-17.86,.053)*band(u,5.78,9.86))
        c=blend(c,'171429',band(v,18.06,23))
        c=seam(c,v-18.12,.091)
        c=button(c,np.hypot((u-5.47)/.36,(v-14.24)/.57))
    if k.startswith('sleeve'):
        # u=2 posterior seam, 4 outer elbow
        c=creases(c,1,9.8,1.03,.26,1.84)
        d=abs(u-4.4)-1.22+.26*np.cos(v*1.33)
        c=seam(c,d,.072)
        c=blend(c,'7795cb',gauss(d+.16,.039)*.61)
        c=seam(c,v-4.47-.36*np.sin(u*1.5),.087)
        d=((abs(u-4.22)/1.68)**3+(abs(v-2.26)/1.73)**3)**.333-1
        c=shell(c,gold,d,.05)
        c=blend(c,'a95c0e',gauss(d+.30,.039)*.73)
        c=blend(c,'fffcad',gauss(d+.38,.046))
        a=(np.minimum(abs(u-2.63),8-abs(u-2.63))/1.34)**2+((v-7.26)/1.16)**2
        c=blend(c,black,ink(a-1.3,.19))
        c=seam(c,a-.89,.14)
        c=blend(c,black,band(v,9.,17.))
        d=np.maximum(9.42-v+.31*np.cos(u*.785),v-12.32+.18*np.cos(u*.785))
        c=shell(c,gold,d,.076)
        c=blend(c,'ad560c',gauss(abs(u-4.37)-1.15+.28*np.cos(v*1.5),.072)*ink(d+.25)*.76)
        c=blend(c,'fff5a3',gauss(abs(u-4.37)-1.05+.28*np.cos(v*1.5),.062)*ink(d+.25))
        c=seam(c,v-12.99,.11)
    if k.startswith('glove'):
        # curled fingers, pads and creases
        a=abs(u-4.)
        c=black*.81
        c=blend(c,cloth,band(a,1.71,4.3)*band(v,.2,4.96))
        dd=(X*np.sign(X)-.339)*32.8+.08*np.sin(v*1.7)
        q=abs((dd+.5)%1-.5)
        t=band(v,1.12+.3*abs(dd),5.8,.39)
        c=blend(c,'0b0a17',t*ink(q-.12,.09))
        c+=((gauss(q-.26,.088)+gauss(q-.39,.12))*t*band(v,1.8,3.9))[:,None]*[25,28,39]
        c=seam(c,v-2.25-.12*np.cos(dd*6.28),.091)
        c=seam(c,v-3.27-.14*np.cos(dd*6.28),.071)
        c=blend(c,'ffcf48',band(v,.4,.63)*band(a,2.73,4.5))
    if k=='bikeBody':
        a=abs(u-7)
        c=blue
        # saddle pocket and upturned tail
        c=seam(c,a-2.42+.22*np.cos(v*1.8),.045)
        c=blend(c,'91dfff',gauss(a-2.24+.22*np.cos(v*1.8),.049)*.91)
        c=blend(c,'0d1c62',band(a,3.29,4.58)*band(v,9.4,18)*.74)
        c=blend(c,gold,poly(v,a,[(12.44,3.32),(16.47,2.57),(15.89,2.96),(13.29,3.41)],.068))
        c=blend(c,white,poly(v,a,[(13.01,.0),(16.34,.41),(15.76,.59),(14.85,.54)],.056))
        c=blend(c,'13152b',band(a,5.1,7.1)*band(v,9.1,18))
        d=np.maximum.reduce([a-2.8+.34*np.cos(v*1.13),6.68-v+.24*a,v-13.59+.27*a])
        c=blend(c,'0b0c17',ink(d-.18,.04))
        leather=black*.91+gauss(a-1.6,.47)[:,None]*[9,9,9]
        c=blend(c,leather,ink(d,.055))
        c=blend(c,'a99786',gauss(d+.29,.037)*clip(np.sin(v*37)))
        c=blend(c,'404160',gauss(d+.11,.044))
        # enamel tank stripe, rim and gas cap
        c=blend(c,white,ink(x-.026,.002)*band(v,-1,6.32)*ink(a-1.9))
        c=blend(c,gold,band(x,.031,.039,.002)*band(v,-1,6.27)*ink(a-1.9))
        c=button(c,np.hypot(X/.044,(Y+.129)/.044)+clip((.95-Z)*100.)*4)
        # recessed engine, inset crank covers and machined radial rings
        d=np.maximum(3.12-a,v-9.34)
        m=black*.85+gauss(nz-.12,.32)[:,None]*[16,18,29]
        m=blend(m,'191b2d',band(v,1.74,6.16))
        m=blend(m,metal,band(v,2.1,5.95)*band(a,3.8,5.82)*band((Z*13.8)%1,.30,.63,.088))
        dy=(Y-.036)/.108;dz=(Z-.53)/.127
        r=np.maximum.reduce([abs(dy),abs(dz),.701*(abs(dy)+abs(dz))])
        m=blend(m,'1b1a27',ink(r-1.19,.025))
        m=blend(m,metal*.78,band(r,.82,1.05,.073))
        m=blend(m,black*1.21,ink(r-.88))
        m=blend(m,'101328',gauss(r-.71,.032))
        m=blend(m,'818698',gauss(r-.78,.025))
        m=blend(m,'0b101e',band((dz-.42*dy+.5)% .34,.02,.21,.046)*ink(r-.65))
        m=blend(m,'606778',band((dz-.42*dy+.5)% .34,.23,.30,.046)*ink(r-.65))
        m=blend(m,'71798b',gauss(Z-.375,.006)*band(Y,-.18,.11))
        m=blend(m,'202338',gauss(Z-.42,.016))
        c=blend(c,m,ink(d,.067))
        c=seam(c,d,.052)
    if k=='bikeCowl':
        a=abs(u-5)
        c=blue
        c=blend(c,'0c205f',band(a,3.65,5.1)*.74)
        c=blend(c,'599fff',gauss(a-1.07-.15*np.cos(v),.11)*.72)
        c=blend(c,'d9fcff',gauss(a-1.05-.15*np.cos(v),.039)*.90)
        c=blend(c,'090e34',poly(v,a,[(1.08,3.47),(2.11,3.51),(4.21,3.10),(3.47,3.92),(2.42,4.02)])*.75)
        c=blend(c,'2772db',path(v,a,[(1.01,3.50),(2.15,3.54),(4.11,3.13)],.04))
        c=seam(c,a-2.11-.32*np.cos(v*.8),.035)
        c=blend(c,'0a1643',poly(v,a,[(.49,2.61),(4.3,2.15),(2.95,2.66),(1.3,2.87)])*.80)
        c=blend(c,'4ecbff',poly(v,a,[(.72,2.43),(3.61,2.01),(2.73,2.31)]))
        c=blend(c,black,ink(3.99-v+.45*a)*ink(2.01-a))
        c=blend(c,'0b112b',ink(v-.47+.09*a,.065))
        c=blend(c,'77bdfa',gauss(v-.52+.09*a,.047))
        c=blend(c,'ffffff',poly(v,a,[(1.04,.0),(1.96,.62),(1.53,.0)])*.93)
        c=blend(c,gold,poly(v,a,[(1.89,.0),(2.46,.54),(2.21,.0)]))
    if k.startswith('trim'):c=blend(blue*.46,'59cfff',gauss(v-.87,.089))
    if k.startswith('inner'):c=blue*.36
    if k.startswith('fin'):
        # paint along the swept diagonal of the fairing
        y=(Y+.6)*10;z=(Z-.4)*10
        c=blue
        d=z-4.79-.74*y+.144*y*y
        c=blend(c,'378eff',gauss(d,.43)*.86)
        c=blend(c,'b2eeff',gauss(d+.14,.052)*.81)
        c=blend(c,'122781',poly(y,z,[(.27,4.56),(2.77,2.52),(5.8,1.8),(3.85,1.19),(2.61,.62),(2.5,1.58)])*.75)
        c=blend(c,'063994',poly(y,z,[(1.16,4.56),(3.43,3.04),(5.9,1.77),(4.35,3.17)])*.86)
        c=blend(c,'2097ff',poly(y,z,[(2.88,.42),(3.47,1.72),(5.53,1.86),(4.04,1.55)])*.82)
        c=blend(c,'80e7ff',path(y,z,[(2.93,.53),(3.52,1.65),(5.61,1.85)],.022,.026))
        pts=[(.73,4.68),(3.63,4.21),(4.87,3.55),(4.01,3.49),(5.47,2.11),(2.73,3.32),(3.28,3.38)]
        c=blend(c,'0b1833',poly(y,z+.074,pts,.052))
        c=blend(c,'a8520e',poly(y,z+.039,pts,.053))
        c=blend(c,'ffedab',poly(y-.014,z-.037,pts,.039))
        c=blend(c,gold,poly(y,z,pts,.044))
        c=blend(c,'fffbd9',path(y,z,[(1.17,4.58),(3.53,4.14),(4.54,3.67)],.013,.035))
        c=blend(c,'fff8ec',poly(y,z,[(2.35,4.61),(3.99,4.42),(4.45,4.22)],.048))
        c=blend(c,'fff8ec',poly(y,z,[(2.96,4.73),(4.04,4.61),(4.32,4.46)],.048))
    if k in ('lamp','stop'):
        if k=='lamp':
            d=((x/.072)**5+(abs(Z-.947)/.033)**5)**.2
            c=blend(color('141b33'),'6eb1f6',ink(d-1.05,.10))
            c=blend(c,'edffff',ink(d-.91,.067))
            c=blend(c,'ffffff',gauss(Z-.948,.013))
        else:
            d=((x/.071)**4+(abs(Z-1.009)/.026)**4)**.25
            c=blend(color('460b26'),'ff3034',ink(d-1.03,.085))
            c=blend(c,'ff7048',ink(d-.82,.073))
            c=blend(c,'eb1433',ink(d-.63,.13))
            c=blend(c,'ffedbe',gauss(Z-1.019,.0031)*ink(x-.058,.006))
        return c
    if k=='screen':
        c=blend(color('286498'),'98e5ff',clip(.19+.27*v-.38*x))
        c=blend(c,'ddf9ff',gauss(x-.070,.009)*.65)
        c=blend(c,'358ac0',gauss(x-.063,.003)*.54)
        c=blend(c,'e6fbff',gauss(v-2.96,.088)+gauss(x-.109,.005))
        c=blend(c,'153367',ink(v-.44-np.abs(X)*3,.14))
        c=blend(c,'76c7f7',gauss(v-.52-np.abs(X)*3,.048))
    if k=='fender':
        c=gold
        c=blend(c,'fff9b9',gauss(x-.046,.0027))
        c=blend(c,'8c460c',gauss(x-.057,.0031))
        c=blend(c,'462a24',band(u,4.2,7.88))
        c=blend(c,white,band(v,.47,.56,.06))
        c=blend(c,blue,band(v,.67,.86,.06))
    if k.startswith('fork'):
        m=metal+gauss(u-1.6,.22)[:,None]*[74,73,71]
        c=blend(m,black,band(v,-1,1.53))
        c=blend(c,metal*.63,band(v,3.56,5.83))
        c=blend(c,'112032',band(v,3.46,3.68)+band(v,1.5,1.71))
        c=blend(c,gold,band(v,3.72,4.52))
        c=button(c,np.hypot((Y+.74)/.023,(Z-.33)/.025))
    if k.startswith('bar'):
        c=black
        c=blend(c,metal*.81,band(v,1.08,2.36)+band(v,4.29,5.5))
        c=blend(c,'0c0c1c',band(v,2.67,3.98))
        c=blend(c,'cead68',band(v,2.76,2.91)+band(v,4.11,4.23))
    if k.startswith('mirror'):
        c=blend(black,blue,band(v,2.63,6.5,.21))
        d=((abs(u-1.5)/1.35)**3+(abs(v-4.02)/.89)**3)**.333
        c=blend(c,'0a1443',ink(d-1.14,.082))
        glass=blend(color('ecfbff'),'6096d9',clip((Z-1.129)/.066))
        c=blend(c,glass,ink(d-.91,.08))
        c=blend(c,'ffffff',ink(d-.84)*gauss(u-v+2.53,.14)*.71)
        c=blend(c,'89d5ff',path(u,v,[(4.01,2.93),(4.91,4.87)],.062,.072)*.88)
    if k.startswith("peg"):c=blend(black,metal,band(v,.87,1.4))
    if k.startswith('swing'):
        c=metal*.83
        c=blend(c,'1a2030',band(u,1.17,1.92)*band(v,.75,2.82))
        c=blend(c,metal,band(u,1.03,1.26))
        c=button(c,np.hypot((Y-.7)/.031,(Z-.33)/.031))
    if k=='pipe':
        c=metal
        f=.6+.34*np.cos(3*u+1.7)
        c=blend(c,'686177',band(v,2.34,3.69)*.55)
        c=blend(c,'2c2b41',band(v,3.48,4.41))
        c=blend(c,'fff9e7',gauss(u-1.47,.23)*.85)
        c=blend(c,'9c8474',gauss(u-2.68,.54)*.72)
        c=blend(c,'252434',band(v,6.54,6.71)+band(v,7.31,8.22))
        c=blend(c,'e3dfd8',gauss(v-6.50,.077)*.85)
        c=blend(c,black,band(v,8.76,11))
        c=blend(c,'100f19',band(v,9.17,11))
        for a in [4.92,5.19,5.46]:
            c=blend(c,'181223',band(v+.18*u,a,a+.15)*band(u,1.51,2.73))
    if k=='tag':
        c=black*.69
        d=np.maximum(x-.061,abs(Z-.662)-.066)
        c=blend(c,metal,ink(d-.005,.002))
        c=blend(c,'eee8cf',ink(d,.002))
        c=blend(c,'234692',band(Z,.683,.709,.003)*ink(x-.059,.003))
        c=blend(c,'212647',poly(x,Z,[(0.,.613),(.056,.677),(.013,.663),(0.,.648)],.003))
        c=blend(c,'f6b000',poly(x,Z,[(.018,.61),(.054,.656),(.05,.625)],.003))
        c=blend(c,metal*.65,band(x,.011,.019,.003)*band(Z,.757,.95))
    grain=(np.sin(X*867+Z*377)*np.sin(Y*831-Z*525))[:,None]
    return (c+grain*2.75)*(.12+.88*ao[:,None])
