"""Bake in rest space. Per-triangle interpolation keeps detail aligned across cuts."""
import bpy,numpy as np,os
from form import P,faces,charts,UV
from numpy import exp,cos,sin,sqrt,pi,maximum,minimum,abs
def sat(a):return np.clip(a,0.,1.)
def s(a,b,x):
    z=sat((x-a)/(b-a))
    return z*z*(3-2*z)
def col(c):
    if isinstance(c,str):return np.array(list(bytes.fromhex(c)),dtype=np.float32)
    return np.asarray(c)
def mix(a,b,f):
    t=np.asarray(f)[...,None]
    return col(a)*(1-t)+col(b)*t
def scale(a,f):return a*np.asarray(f)[...,None]
def add(a,c,f):return a+scale(col(c),f)
def g(x):return exp(-x*x)
def spot(x,y,rx,ry):return g(x/rx)*g(y/ry)
def circle(x,y,rad):return sqrt(x*x+y*y)-rad
def noise(x,y):
    def seed(u,v):
        t=np.sin(u*43.937+v*76.269)*30846.238
        return t-np.floor(t)-.5
    ix=np.floor(x);iy=np.floor(y)
    a=s(0,1,x-ix);b=s(0,1,y-iy)
    return (seed(ix,iy)*(1-a)+seed(ix+1,iy)*a)*(1-b)+(seed(ix,iy+1)*(1-a)+seed(ix+1,iy+1)*a)*b
def grain(x,y):
    # irregular scumbled marks of several lengths
    return (noise((x+.55*y)/6,y/2)*5+noise((x-.66*y)/8,y/4)*5+
            noise(x/2,y/1.5)*6+noise((x+y)/18,y/11)*5+noise(x/43,y/36)*4)
def normalize(x):return x/np.sqrt(np.sum(x*x,axis=1,keepdims=True)+1e-12)
def illumination(me):
    norm=np.array([v.normal[:] for v in me.vertices])
    fi=np.array(faces)
    q=P[fi]
    centers=q.mean(axis=1)
    ar=.5*np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)
    fo=normalize(norm[fi].mean(axis=1))
    ao=np.zeros(len(P))
    # Integrate solid angles of the other surface elements over the local hemisphere.
    for start in range(0,len(P),64):
        ix=slice(start,start+64)
        r=centers[None,:,:]-P[ix,None,:]
        ds=(r*r).sum(axis=2)+.4*ar+20
        n1=(norm[ix,None,:]*r).sum(axis=2)
        n2=-(fo[None,:,:]*r).sum(axis=2)
        ao[ix]=np.sum(maximum(n1,0)*maximum(n2,0)*ar/(ds*ds*pi)*exp(-ds/94000),axis=1)
    def filt(vals):
        vals=vals.reshape(len(P),-1)
        a=np.zeros_like(vals);w=np.zeros((len(P),1))
        for i in range(3):
            x,y=fi[:,i],fi[:,(i+1)%3]
            weight=(1/(np.linalg.norm(P[x]-P[y],axis=1)+12))[:,None]
            for j,k in ((x,y),(y,x)):
                np.add.at(a,j,weight*vals[k])
                np.add.at(w,j,weight)
        return a/w
    ao=np.minimum(1,ao*.73+filt(ao)[:,0]*.27)
    norm=normalize(.73*norm+.27*filt(norm))
    return np.column_stack((P,norm,ao))
def raster(data,dim=1024):
    UV2=UV*(dim/1024.)
    img=np.zeros((dim,dim,data.shape[1]),dtype='f')
    part=np.full((dim,dim),-1)
    keys=sorted(set(charts))
    for tri,uv,name in zip(faces,UV2,charts):
        ax,ay=np.floor(uv.min(axis=0)).astype(int)
        bx,by=np.ceil(uv.max(axis=0)).astype(int)
        ty,tx=np.mgrid[ay:by,ax:bx]
        a,b,c=uv
        i,j,k,l=np.linalg.inv(np.array([b-a,c-a]).T).ravel()
        x=tx+.5-a[0];y=ty+.5-a[1]
        u=x*i+y*j;w=x*k+y*l;v=1-u-w
        ok=(u>=-1e-6)&(w>=-1e-6)&(v>=-1e-6)
        r,t=ty[ok],tx[ok]
        img[r,t]=np.stack((v[ok],u[ok],w[ok]),axis=1)@data[list(tri)]
        part[r,t]=keys.index(name)
    return img,part,keys

# Facial features are painted over the shaped cheeks and recessed oral plane.
def smile(C,X,Z):
    x=abs(X); z=Z-511
    # Velvet peach cheek bloom and freckles
    C=mix(C,'ffac42',.48*spot(x-146,z+49,68,58))
    C=mix(C,'ff625d',.93*spot(x-150,z+50,49,36))
    for dx,dz,r in [(134,-41,4.6),(148,-28,6),(161,-43,5),(172,-30,3)]:
        a=circle(x-dx,z-dz+10,r)
        C=mix(C,'ef6952',.53*s(3,0,a+1)*s(0,4,dz-z))
        C=mix(C,'fff4ad',s(1.1,-1.1,a)*.94)
    # Sockets. The top lid thickens over the iris.
    f=(z-38)/63
    h=(x-91+6*f)/(56*(1-.095*np.clip(f,-1.4,1.5)))
    d=(sqrt(h*h+(f*(1+.06*sat(-f)))**2)-1)*61
    top=s(-.55,.7,f)
    C=mix(C,'617331',.55*g((d-2)/14)*(.46+.54*top))
    C=mix(C,'f4ff97',.62*g((d-6)/3.7)*(1-top))
    C=mix(C,'56652d',.41*g((d-2)/5))
    edge=mix('90552a','301e26',top)
    C=mix(C,edge,s(3+6*top,.2+6*top,d))
    C=mix(C,'50342a',.72*g((d-5)/2)*top)
    C=mix(C,'241625',s(1.6+4*top,-1+4*top,d))
    D=mix('fff6da','efb674',.67*sat(1+d/23)**2+.2*sat(-f))
    D=mix(D,'965142',.48*sat(1+d/16)*top)
    D=mix(D,'ffffff',.72*spot(x-113,z-50,35,40))
    # Iris, amber striations, limbal ring and deep pupil
    u=(x-77+4*f)/39;v=(z-31)/48
    r=sqrt(u*u+v*v)
    ang=np.arctan2(v,u)
    I=mix('36171a','a34819',s(.6,-.88,v))
    streak=(sin(ang*28+4*r)+.54*sin(ang*55+r)+.33*cos(ang*76-3*r))
    I=add(I,(51,38,8),g((r-.80)/.17)*s(.4,-.75,v)*(.78+.22*streak))
    I=mix(I,'39181b',s(.88,.99,r))
    I=mix(I,'23131b',s(.20,.95,v)*.86)
    I=mix(I,'1a1020',s(.72,.63,sqrt((u+.045)**2+((v-.09)*.94)**2)))
    I=mix(I,'593347',.28*g((v-.50)/.29))
    I=mix(I,'fff0b3',.10*spot(u-.05,v-.55,.96,.37))
    D=mix(D,'b86940',.6*g((r-1)/.072))
    D=mix(D,I,s(1.023,.974,r))
    # A large skylight and a small bounce, aligned across both eyes
    for cx,cy,rx,ry,alpha in [(-10,21,10.3,11.8,1),(11,6,3.8,4.3,.87),(14,-31,3,2,.53)]:
        ks=((u*40*np.sign(X)-cx)/rx)**2+((v*51-cy)/ry)**2
        D=add(D,(66,48,19),exp(-ks*.3)*alpha)
        D=mix(D,'fffbdc',s(1.3,.72,ks)*alpha)
    C=mix(C,D,s(1,-1,d))
    # Raised arcing brows
    a=(x-49)/77
    b=126+16*sin(pi*np.clip(a,0,1)**.81) - 14*a
    b+=np.sign(X)*3.0
    thick=8.6*sat(sin(pi*sat(a)))**.56*(1.25-.66*a)
    db=abs(z-b)-thick
    end=s(-.02,.028,a)*s(1.01,.945,a)
    C=mix(C,'4c6422',.62*g((z-b+5)/12)*s(-.13,.13,a)*s(1.14,.80,a))
    C=mix(C,'eaff8a',.56*g((z-b-10)/7)*s(-.13,.13,a)*s(1.14,.80,a))
    C=mix(C,mix('23371e','64702a',.88*g((z-b-2)/3.4)),s(1.5,-1.5,db)*end)
    # Dimples and smile. The tongue is lit from the lower rim.
    z=z+19
    u=x/61
    upper=-34+15*u*u
    lower=-111+93*(u**2.45)
    dm=maximum(z-upper,lower-z)/sqrt(1+(1.19*u)**4)
    C=mix(C,'778328',.7*g((dm-1)/9))
    C=mix(C,'e9f678',.94*g((dm-5)/4)*s(-37,-80,z))
    C=mix(C,'82502a',.6*spot(x-61,z+19,10,10))
    M=mix('401322','8c2b24',s(-24,-115,z))
    M=mix(M,'2d1020',.78*sat(1+dm/16))
    tongue=(sqrt(((x-11)/30)**2+((z+101-3*g((x-10)/10))/32)**2)-1)*30
    tongue+=1*g(x/5)
    T=mix('d74643','ff9380',s(-72,-111,z))
    T=mix(T,'f96355',.55*g(x/6)*g((z+83)/14))
    T=add(T,(34,26,18),spot(x-14,z+88,10,7))
    M=mix(M,T,s(1.7,-1.7,tongue))
    M=mix(M,'481624',.55*s(-8,0,dm))
    C=mix(C,M,s(1.2,-1.2,dm))
    C=add(C,(31,24,10),spot(x,z-5,34,13))
    return C

def headpaint(X,Y,Z,lx,ly,lz,light):
    C=mix('337935','93d637',s(-.88,.25,light))
    C=mix(C,'cef656',.95*s(.05,1.05,light))
    C=mix(C,'ffeb76',.27*s(.1,.95,lz))
    C=add(C,(35,22,10),spot(X+55,Z-634,93,55)*s(-700,-840,Y))
    C=mix(C,'fae16c',.49*spot(X,Z-411,159,115)*s(-726,-850,Y))
    C=mix(C,'538c28',.52*s(360,310,Z))
    C=add(C,(24,16,5),g((Z-390)/36)*s(.43,.99,-ly))
    C=add(C,(9,11,0),spot(X+68,Y+620,65,82)*s(628,690,Z))
    # faint broken halo at base of feelers
    D=sqrt((abs(X)-56)**2+(Y+700)**2)
    C=mix(C,'3f711e',.72*g(D/31)*s(640,680,Z))
    C=add(C,(30,19,10),g((D-27)/6)*s(640,680,Z)*.55)
    return C
def trunk(C,t,a,light,lz):
    # Cool occlusion breaks between the four rounded pads
    pl=abs(a)
    green=mix('0d5b49','4ead35',s(-.7,.21,light))
    green=mix(green,'98e635',.93*s(.12,1.08,light))
    green=mix(green,'b8e73b',.73*s(546,760,t))
    green=add(green,(0,14,16),g((pl-1.67)/.4))
    # Butter yellow belly wrapping up to a scalloped side line
    height=1.98+.108*cos((t-217)*pi/80)-.09*s(560,730,t)
    belly=mix('b47520','fff275',s(-.95,.32,light))
    belly=add(belly,(24,18,9),g((pl-height-.15)/.22))
    belly=mix(belly,'ffd651',.61*g((pl-2.6)/.51))
    belly=add(belly,(26,22,8),spot(t-235,pl-pi,61,.54))
    green=mix(green,belly,s(-.03,.05,pl-height))
    green=mix(green,'fff687',.44*g((pl-height-.06)/.027))
    for x0,width in [(150,19),(294,16),(458,16),(602,15)]:
        da=(t-x0)/width
        shade=.28+.15*g(a/1.6)
        green=scale(green,1-shade*(.68*g(da)+.32*g(da*2.6)))
        green=add(green,(26,21,7),g((da-1.81)/1.15)*s(.25,1,lz))
        green=add(green,(29,18,8),g((da-1.7)/1.21)*s(1.87,2.85,pl))
        green=add(green,(17,12,0),g((da+2.6)/1.42)*s(2.14,2.81,pl))
    # Lemon drops on the spine, each with a soft lip, warm core and cool glint
    for k,(x0,w,r) in enumerate([(218,43,.364),(370,43,.36),(524,41,.39),(664,38,.42)]):
        u=(t-x0)/w;v=a/r
        rad=sqrt(u*u+v*v)
        green=add(green,(45,32,10),spot(u+.62,pl-.59,.42,.17))
        green=add(green,(17,24,5),spot(u+.58,pl-.73,.87,.5))
        green=mix(green,'24521e',.52*g((rad-1.08)/.21))
        disk=mix('ec8913','ffcc24',s(1.02,.79,rad))
        disk=mix(disk,'ffef57',.86*g((rad-.24)/.44))
        disk=add(disk,(17,32,68),spot(u+.4,v+.29,.39,.45))
        disk=mix(disk,'fffbac',.85*spot(u+.43,v+.35,.16,.17))
        disk=add(disk,(20,18,31),spot(u+.42,v+.1,.18,.51))
        disk=scale(disk,.90+.13*s(0,1,light))
        green=mix(green,disk,s(1.03,.973,rad))
        # Pointed splash on each flank
        if k>0:
            xx=(pl-1.19)/.322;yy=(t-x0+xx*13)/(24*(1-.51*sat(-xx)))
            ds=sqrt(xx*xx+yy*yy)
            green=mix(green,'477d19',.45*g((ds-1)/.094))
            leaf=mix('a4d936','edf457',s(1,-1,xx))
            leaf=add(leaf,(26,21,9),g((ds-.88)/.11))
            green=mix(green,leaf,s(1.05,.94,ds))
            dot=sqrt(((pl-1.50)/.082)**2+((t-x0-25)/7)**2)
            green=mix(green,'def264',.84*s(1.13,.82,dot))
    green=scale(green,1-.17*s(270,173,t)*g((pl-.3)/1.42))
    return mix(C,green,s(108,160,t))

def stem(t,a,light,nx,ny,nz):
    C=mix('1f5833','74ac30',s(-.88,.88,light))
    C=add(C,(40,24,8),g((light-.85)/.18))
    C=scale(C,.64+.36*s(0,38,t))
    # glossy lacquer red bulbs
    R=mix('a30e28','f33121',s(-.67,.42,light))
    R=mix(R,'ff702c',s(.49,1,light))
    R=add(R,(54,17,2),g((nz+.89)/.17))
    # glints follow the curve of the fat tip
    def wrap(rad):return np.arctan2(sin(rad),cos(rad))
    phase=wrap(a+pi+pi/3)
    S=spot(wrap(phase-1.04+.005*(t-139)),t-139,.255,11.5)
    back=spot(wrap(phase+1.15+.006*(t-134)),t-134,.255,9.4)
    R=add(R,(72,55,26),S**.25+back**.24)
    R=mix(R,'fff6b0',s(.28,.64,S))
    R=mix(R,'ffdf80',s(.29,.68,back))
    R=add(R,(33,16,6),g((t-190)/7))
    return mix(C,R,s(111,117,t+sin(3*a+.33)*1.6))
def grasp(t,a,light):
    base=mix('1a573a','5ba730',s(-.79,.27,light))
    base=mix(base,'94d73a',s(.09,1.07,light))
    base=scale(base,.94+.06*s(0,34,t))
    base=scale(base,1-.12*g((t-63-6*cos(a)) /6))
    # Four curved pads, the thumb turned across the first finger
    base=scale(base,1-.18*s(81,108,t))
    for k in range(3):
        x0=98+k*29
        ang=np.arctan2(sin(a+1.97),cos(a+1.97))
        y=(ang-.06*k)/1.42
        u=(t-x0-10*sin(ang*1.55)+3*y*y)/(17-k*1.35)
        dist=(abs(u)**2.4+abs(y)**3.5)**.37
        finger=mix('215e2a','9fd337',s(-.98,.97,light))
        finger=add(finger,(39,29,3),g((u-.12)/.54)*g((y-.37)/.68))
        finger=scale(finger,1-.29*s(.56,1.11,dist))
        base=mix(base,'214a27',.75*s(1.23,.9,dist))
        base=mix(base,finger,s(1.06,.92,dist))
    thumb=sqrt(((t-101+24*sin(a)) /26)**2+((a-.18)/1.02)**2)
    base=mix(base,'214a27',.7*g((thumb-1)/.14))
    thumbcolor=mix('367526','a1d93a',s(-.8,1,light))
    thumbcolor=scale(thumbcolor,1-.28*s(.62,1,thumb))
    thumbcolor=add(thumbcolor,(26,24,8),spot(t-101,a+.06,14,.36))
    base=mix(base,thumbcolor,s(1.07,.93,thumb))
    base=add(base,(39,35,4),spot(t-133,a-1.57,31,1.3))
    base=mix(base,'234325',.60*g((t-151-13*cos(1.9*a))/3.7)*g((a-1.76)/1.16))
    base=add(base,(21,18,0),g((t-140-13*cos(1.9*a))/7)*g((a-1.76)/1.16))
    base=add(base,(27,18,4),spot(t-56,a+.2,21,.91))
    return scale(base,1-.42*s(164,184,t))

def wood(t,a):
    k=cos(a-.14)
    f=a*16+.56*sin(t*.049+3*a)+.28*sin(t*.16-4*a)
    C=mix('713521','eea54a',s(-1,1,k))
    C=add(C,(28,19,5),g((k-.75)/.18))
    C=add(C,(24,16,7),sin(f)*.49+cos(2*f+2*a)*.29+.46*noise(a*22,t*.08))
    C=scale(C,(.63+.37*s(0,10,t))*(1-.21*s(204,208,t)))
    # Painted brass ferrules
    for center in [13,193]:
        d=abs(t-center)
        C=mix(C,'522622',s(5,3.8,d))
        B=mix('ad5523','ffcf5b',s(-.91,.67,k))
        B=add(B,(57,43,55),g((k-.88)/.14))
        B=add(B,(30,27,13),g((t-center+1.9)/.82))
        B=scale(B,1-.22*g((t-center-2.4)/.98))
        C=mix(C,B,s(3.7,2.65,d))
    return C
def blade(t,a,X,Y,Z,lz,light):
    b=Y+460-(abs(X)-300)*.029
    h=abs(b)
    u=t/252
    k=abs(sin(a))
    C=mix('11633a','63b32c',s(-1.05,.8,lz))
    C=mix(C,'a0d637',.57*s(-.17,.94,light)*s(0,112,t))
    C=mix(C,'c9e744',.55*g((k-1)/.074))
    C=add(C,(31,24,2),sin(t*.145-h*.107+sin(t*.025))*.29+sin(t*.32-h*.158)*.21)
    # broad side veins arc to the cut edge
    for i,x0 in enumerate((26,74,121,161,191)):
        v=t-x0-h*(.34+.0026*h+.068*i)-4*np.sign(b)
        f=s(5,26,h)*(1-.54*k)
        C=scale(C,1-.23*f*g((v-4)/6))
        C=add(C,(35,31,3),f*g((v+4)/13))
        C=mix(C,'dded68',f*.86*g(v/(3.8-1.74*k)))
    # midrib taper
    width=10-8.5*u
    C=scale(C,1-.25*g((h-width)/7))
    vein=mix('84b625','e2ee69',.34+.65*s(-.54,1,lz))
    vein=add(vein,(27,23,9),g((b+width*.4)/3))
    C=mix(C,vein,s(width+1,width-2,h))
    C=mix(C,wood(t+207,a),s(8,0,t))
    return C

def paint(pts,idx,names):
    img=np.zeros((*idx.shape,3),dtype='f')
    print('UV coverage',np.mean(idx>=0))
    for key,name in enumerate(names):
        j,i=np.where(idx==key)
        F=pts[j,i]
        X,Y,Z=F[:,:3].T
        nx,ny,nz=normalize(F[:,3:6]).T
        ao=F[:,6]
        light=.83*nz-.34*ny-.34*nx
        u=i+.5;v=j+.5
        side=name.endswith('+')
        if name in ('body','face'):
            C=headpaint(X,Y,Z,nx,ny,nz,light)
            if name=='body':
                C=trunk(C,1015-v,(u-774)*pi/241,light,nz)
            else:
                C=mix(C,smile(C,X,Z),s(-743,-819,Y))
                ao*=s(-865,-758,Y)
        if name.startswith('arm'):
            C=grasp(v-9,(u-652-242*side)*pi/114,light)
        if name.startswith('wood'):
            C=wood(v-807,(u-322-131*side)*pi/58)
        if name.startswith('stem'):
            C=stem(v-807,(u-63-127*side)*pi/55,light,nx,ny,nz)
            C=mix(headpaint(X,Y,Z,nx,ny,nz,light),C,s(1,22,v-807))
        if name.startswith('leaf'):
            C=blade(v-534,(u-130-260*side)*pi/121,X,Y,Z,nz,light)
        C=mix(C,scale(C,.23)+np.array([7,6,23]),1-np.exp(-ao*2.42))
        if name.startswith("arm") or name=="body":
            shoulder=spot(Y+474,Z-453,76,86)*g((abs(X)-155)/57)
            shoulder=s(.23,.45,shoulder)*s(-598,-535,Y)
            C=mix(C,mix("237537","75bb37",s(-.56,.83,light)),shoulder)
        C=add(C,(1,.94,.71),grain(u,v)*1.15)
        img[j,i]=C
    return img
def bleed(img,hit,n):
    # iterative pulls from the nearest occupied neighbours
    for _ in range(n):
        total=np.zeros_like(img)
        num=np.zeros_like(hit,dtype='f')
        for d in (0,1):
            for step in (1,-1):
                total+=np.roll(img,step,d)
                num+=np.roll(hit,step,d)
        take=(num>0)&(~hit)
        img[take]=total[take]/num[take,None]
        hit|=take
    return img
def bake(me,mat):
    data=illumination(me)
    pts,idx,names=raster(data)
    img=bleed(paint(pts,idx,names),idx>=0,10)
    rgba=np.ones((1024,1024,4),dtype='f')
    rgba[:,:,:3]=np.clip(img/255,0,1)
    im=bpy.data.images.new('Pond',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    im.filepath_raw=os.path.abspath('tmp/paint.png')
    im.file_format='PNG'
    im.save()
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=97
    im.save_render(os.path.abspath('pond.jpg'),scene=sc)
    sc.render.image_settings.file_format='PNG'
    tex=bpy.data.images.load(os.path.abspath('pond.jpg'),check_existing=False)
    nodes=mat.node_tree.nodes
    nodes.clear()
    output=nodes.new('ShaderNodeOutputMaterial')
    bsdf=nodes.new('ShaderNodeBsdfPrincipled')
    texture=nodes.new('ShaderNodeTexImage')
    texture.image=tex
    mat.node_tree.links.new(texture.outputs[0],bsdf.inputs[0])
    mat.node_tree.links.new(bsdf.outputs[0],output.inputs[0])
    nodes.active=texture
