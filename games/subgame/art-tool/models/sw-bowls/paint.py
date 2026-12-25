"""Bake brush paintings over the fitted surfaces into a single UV page.
The source views have different proportions. These maps follow anatomical landmarks
rather than tracing silhouette pixels into the UV seams."""
from sculpt import *
import bpy,os
def source(path):
    im=bpy.data.images.load(os.path.abspath(path+'.png'));w,h=im.size
    q=np.empty(4*w*h,'f');im.pixels.foreach_get(q)
    return q.reshape(h,w,4)[::-1,...,1].astype(float)*255
def sample(im,x,y):
    x=np.clip(x,0,im.shape[1]-2);y=np.clip(y,0,im.shape[0]-2)
    a=x.astype(int);b=y.astype(int)
    return mix(mix(im[b,a],im[b,a+1],x-a),mix(im[b+1,a],im[b+1,a+1],x-a),y-b)
def C(x,y):return sample(concept,x,y)
def S(x,y):return sample(detail,x,y)
def M(x,y):return sample(still,x,y)
def interp(t,arr):return np.interp(t,np.arange(len(arr)),arr)
def sat(t):return np.clip(t,0,1)
def line(a,b,t):return sat((t-a)/(b-a))
def ridge(x,d):return sat(1-abs(x)/d)
def noise(x,y,dx,dy):
    return sample(randomGrid,(x/dx+180)%500,(y/dy+180)%500)
def brush(name,P,N,uv):
    x,y,z=P.T;nx,ny,nz=N.T;t,h=uv.T
    # mottling at three scales and longer broken strokes, continuous across the cuts
    u=x+.48*y;v=z+.4*y-.31*x
    grit=noise(u,v,1.7,1.7)
    blot=noise(u,v,24,20)
    dry=noise(u,v,3,19)
    fiber=blot*.52+dry*.34+grit*.14
    light=nx*.48+ny*.18+nz*.75
    rim=0;occ=1;amount=1
    cs=np.cos(t*np.pi/12);sn=np.sin(t*np.pi/12)
    if name=='face':
        a,b,d=(P-headBase).T
        row=interp(h,[962]+[r[-1] for r in faceRows])
        # progressively wrap the planes at the temples into the other two views
        Xp=398-a*3.19
        # lift the inner brow, drop its arch, soften the downturned corners
        row=row+13*np.exp(-((row-437)/31)**2)*np.exp(-(a/24)**2)-10*np.exp(-((row-422)/28)**2)*np.exp(-((abs(a)-44)/17)**2)
        row+=6*np.exp(-((row-714)/23)**2)*np.exp(-((abs(a)-24)/9)**2)
        front=S(Xp,row)
        rear=C(1287-a*(-.80),interp(h,[255,237,230,224,219,213,204,197,190,180,171,161,149,136,117,102,86,75,63,55,51]))
        sy=interp(h,[268,260,256,248,245,234,225,216,207,199,190,179,167,154,137,117,98,82,71,60,53])
        side=C(816-b*.87,sy)
        # hair tucked behind ear
        frontWeight=line(30,73,b)*line(84,56,abs(a))
        base=mix(mix(rear,side,line(-69,-17,b)),front,frontWeight)
        base=mix(84+fiber*19-17*abs(cs),base,line(.15,1.1,h))
        base*=1+.08*light-.19*line(1,0,frontWeight)*line(65,0,h)
        rim=np.maximum(line(137,192,d)*line(.65,.965,nz),line(.79,.99,abs(nx))*line(-8,60,d)*line(92,25,b))
        rim*=.83+.17*nx
        amount=.45
    elif name=='ear':
        base=C(818-(y-headBase[1]-16)*.64,195-(z-headBase[2]-40)*.74)
        base*=.81+.16*nz;rim=line(.6,1,nz)
    elif name.startswith('knot'):
        side=name[-1]
        base=S(620+h*46+(t-3)*8, (246-h*67 if side=='1' else 287+h*44 if side=='2' else 230+t*7))
        base=np.minimum(89,base)*(.85+.34*light);rim=line(.43,.85,nz)
    elif name=='coat':
        fy=interp(h,[576,537,525,497,452,416,360,318,292,271,265,250])
        fy+=np.minimum(29,18*cs*cs)*line(4,8,h)
        fx=249-cs*interp(h,[110,108,108,110,115,120,128,130,85,69,56,46])
        by=interp(h,[585,548,540,514,466,423,361,317,290,266,254,238])
        bx=1287+cs*interp(h,[132,122,124,132,133,137,140,123,89,69,55,43])
        base=mix(C(bx,by),C(fx,fy),line(-.26,.27,sn))
        if len(base):base=np.where((h<1.08)&(sn<-.6),C(1287+cs*104,589-h*46),base)
        neck=line(9.65,10.6,h)
        base=mix(base,82+fiber*16+22*ridge(abs(cs)-.58,.24)-12*abs(cs),neck)
        # sunken diagonal seams in the padded jacket
        yoke=line(1,2,h)*line(9,7,h)*(1-line(.12,.95,sn)*line(174,68,abs(x)))
        for stitch in (t*46+z+4*blot, t*46-z+3*blot):
            base+=yoke*(-12*ridge(stitch%89-45,6)+7*ridge(stitch%89-52,6))
        base*=.92+.26*light
        rim=np.maximum(line(.58,.92,nz)*line(105,156,abs(x)),line(.92,.99,abs(cs))*line(5,7,h))
        occ=1-.35*line(.5,1,abs(cs))*ridge(h-5,2)
        rim*=line(9.8,8.5,h)
    elif name=='apron':
        # the stain and reflected light run over the bend of the knee
        fy=interp(h,[91,152,215,263,322,377,432,479,528])
        fx=1175-cs*interp(h,[159,192,213,231,245,263,264,253,230])
        front=S(fx,fy)
        rear=C(1287+cs*interp(h,[112,141,154,174,186,198,211,212,188]),
               interp(h,[584,608,657,705,758,808,854,892,908]))
        side=C(844-sn*250,interp(h,[606,646,688,725,776,826,867,901,910]))
        base=mix(rear,side,line(-.49,-.08,sn))
        base=mix(base,front,line(.09,.33,sn))
        base*=.85+.23*light
        base*=1-.42*line(7,7.7,h)
        rim=line(.95,1,abs(cs))*line(.5,2.5,h)*.82
        occ=1-.36*ridge(h,1)
    elif name[:4]=='pant':
        base=C(247-x*.78,920-14*np.cos(t*.79)+h*12)
        base=np.minimum(base,81)*(.7+.3*light)
        rim=line(.85,1,abs(nx))*.78
    elif name[:4]=='stra':
        base=C(1234+np.sin((t-2)*pi/6)*39,902+h*8-16*np.cos((t-2)*pi/6))
        base+=19*np.sin(11*h+3*np.cos(t*pi/3))*np.cos(4*t)
        base=mix(41+fiber*23,base,line(.4,1.6,h))*(.93+.36*light)
        rim=line(.83,.97,nz)*line(1,3,h)*.7
    elif name.startswith('sleeve'):
        s=1 if name[-1]=='R' else -1
        a=(t-2)*pi/6
        outer=-np.cos(a);face=np.sin(a)
        fac=line(-.44,.35,face)
        cx=interp(h,[132,147,156,161,165,166,167,166,161,155,146,133,115,106,101])
        w=interp(h,[34,39,44,51,47,53,58,55,27,30,31,29,24,20,18])
        fy=interp(h,[337,357,397,440,465,479,506,531,541,554,576,605,636,657,672])
        fy+=outer*line(3,8,h)*line(14,9,h)*15
        fore=C(250-s*(cx+outer*w),fy)
        rear=C(1287+s*(cx+13+outer*w),fy+8)
        rear=np.where(h>=7.7,fore*(.77+.22*nz),rear)
        base=mix(rear,fore,fac)
        base=np.where((h>=7.9)&(base<76),114+fiber*26,base)
        base*=.96+.21*light
        for seam in (a*84+h*39+blot*4,a*84-h*39+blot*4):
            base+=line(4.3,3.7,h)*(-14*ridge(seam%85-41,6)+7*ridge(seam%85-49,7))
        # follow the back of the elbow instead of printing a band around it
        base=mix(base,148+fiber*29+light*25,line(12,14,h)*.72)
        occ=1-.41*ridge(h-7.62,1.25)-.36*ridge(h-4,1.2)-.36*line(-.38,-.98,outer)
        rim=np.maximum(line(.922,1.016,outer),line(.65,.98,outer)*ridge(h-1,1.2))
        rim*=np.where(h<7,.97,.72)
    elif name.startswith(('palm','digit','thumb')):
        s=1 if name[-1]=='R' else -1
        A,D,T,U=armBasis(s)
        l,b,w=((P-A)@np.stack([D,T,U],axis=1)).T;l-=512
        dorsal=line(-.64,.44,N@U)
        if name.startswith('palm'):
            base=S(786+4.15*l,809-3.63*b-6*np.sin(b*.21))
            palm=137+fiber*31+16*light-29*ridge(l-56-b*.32+blot*3,5)-25*ridge(l-36+.01*(b-12)**2,5)
            base=mix(palm,base,dorsal)
            base=mix(base,148+fiber*30+light*20,.83*ridge(l,26))
            base+=16*dorsal*line(56,83,l)
            scald=np.hypot((l-38-4*s)/13,(b-3-9*s)/10)-blot*.27-dry*.18-grit*.10
            fleck=np.hypot((l-49)/6,(b+12*s)/5)-dry*.21
            base=mix(base,215+fiber*23,line(1.08,.86,np.minimum(scald,fleck))*dorsal)
        else:
            finger=int(name[5]) if name.startswith('digit') else 4
            r=[1258,1420,1456,1416,1312][finger]
            y0=[973,900,797,712,649][finger]
            center=[-30,-10,10,30,58][finger]
            yy=y0-(b-center*(1 if finger==4 else 1.11))*2.3
            if finger==0:yy-=10*(3-h)
            if finger==4:yy=644+(N@T)*14
            base=S(r-(3-h)*[50,92,99,90,64][finger],yy)
            base=mix(139+fiber*26+22*light,base,dorsal)
            base*=.83+.17*abs(N@U)
            base=mix(base,149+fiber*23+12*light,ridge(h,.85)*.52)
        rim=.68*line(.63,.98,N@U)*line(30,42,abs(b))
        base*=1.015+.13*light
    elif name=='corner':
        base=S(1240+x*2.2,231+y*1.7)*(.99+.24*nz)
        base*=1-.58*ridge(h-4.42,.22)
        rim=line(.62,1,nz)*line(2,4,h)
    elif name=='wood':
        top=M(770-x*.974,217+y*.788-620*.788)
        edge=M(768-x*.98+11*np.cos(y/43),interp(h,[497,491,455,446]))
        edge=np.where(abs(x)>715,M(740+(y-620)*2,interp(h,[498,489,454,447])),edge)
        base=np.where(z>359.59,top,np.where(z<278.41,top*.35,edge))
        base*=.78+.19*light
        base+=line(335,352,z)*line(351,342,z)*line(.15,.83,ny)*line(-.46,.28,blot+dry)*99
        base-=line(300,285,z)*15
        base+=line(341,360,z)*line(.7,1,abs(ny))*76
        for i,(cx,cy) in enumerate(zip(dishes+[588],rowY+[628])):
            dist=np.hypot(x-cx+14,y-cy+9)/(66 if i<7 else 145)
            base*=1-(.38 if i==handled else .76)*line(1.3,.4,dist)*line(344,359,z)
    elif name=='stone':
        a=np.cos(t*2*pi/9)
        base=M(249-195*a*np.sign(x),interp(h,[932,840,708,612]))
        base=np.where(x>0,M(254+201*np.cos(t*2*pi/9+1.48),interp(h,[948,866,771,624])+blot*10),base)
        base*=.77+.27*light-.56*ridge(z-278,84)-.39*ridge(z,72)
        rim=.62*line(.41,.85,nz)*line(.4,.98,abs(nx))
    elif name=='bowl':
        tx=np.cos(t*pi/5)
        base=M(1313-tx*interp(h,[75,119,196,175,100]),interp(h,[944,880,741,693,692]))
        base=np.where(h>2,32+dry*20+20*ridge(h-3,.64),base*(.92+.26*light))
        base=mix(base,243+fiber*12,line(1.89,2,h)*line(3.07,2.94,h))
        base*=1-.47*ridge(h,.69)-.29*ridge(h-.35,.15)
    elif name=='iron':
        base=M(811-(x-588)*1.61,interp(h,[942,891,774,700,648,597,576,573]))
        base=np.where(h>5,17+fiber*11,base*(.85+.29*light))
        base=mix(base,184+fiber*46,line(4.9,5,h)*line(6,5.6,h))
        rim=line(.5,.89,nz)*line(.12,.86,nx)*line(.35,1.6,h)
    else:
        base=35+fiber*21+26*light;rim=line(.63,.9,nz)
    value=(base*occ+amount*(fiber*17+grit*6))*.988
    # dry edge, broken by the paper tooth and a longer sweeping dark mark
    exposed=line(.5,.77,rim+.27*blot+.28*dry+.13*grit)
    return np.clip(mix(value,241+fiber*22,exposed),10,249)

def bake(skins,D):
    global concept,detail,still,randomGrid
    concept,detail,still=map(source,['concept','study','materials'])
    randomGrid=np.random.default_rng(21).uniform(-1,1,(512,512))
    print('scan',concept[0,1],detail.max())
    size=2048
    ink=np.zeros((size,size))
    for m in skins:
        P=np.asarray(m.V)
        F,tag,st,uv,N=D[m.name]
        # Register boundaries shared by different source projections. Feather in
        # surface space to keep a hard UV cut out of the cheek, wrist and shoulder.
        edges={};boundary={}
        if m.name=='body':
            for tri,name,coord in zip(F,tag,st):
                for i in range(3):
                    j=(i+1)%3
                    a,b=sorted((i,j),key=lambda j:tri[j])
                    pair=(tri[a],tri[b])
                    if pair in edges:
                        old,op=edges[pair]
                        if old!=name and not ('apron' in (name,old)):
                            for k in (name,old):
                                boundary.setdefault(k,[]).append((pair,name,coord[[a,b]],old,op))
                    else:edges[pair]=name,coord[[a,b]]
        for key in sorted(set(tag)):
            chunks=[]
            for tri,coord,pattern in zip(F[tag==key],uv[tag==key],st[tag==key]):
                pts=coord*size-.5
                a,b,c=pts
                lo=np.ceil(pts.min(0)).astype(int);hi=np.floor(pts.max(0)).astype(int)
                j,i=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
                ab=np.linalg.inv(np.stack((a-c,b-c),axis=1))@(np.stack([i,j])-c[:,None])
                w=np.vstack([ab,1-ab.sum(0)]).T
                ok=(w>=-1e-6).all(1)
                if not ok.any():continue
                chunks.append(np.c_[j[ok],i[ok],w[ok]@P[tri],w[ok]@N[tri],w[ok]@pattern])
            q=np.concatenate(chunks)
            n=q[:,5:8];n/=np.maximum(.00001,np.linalg.norm(n,axis=1,keepdims=True))
            pos=q[:,2:5]
            val=brush(key,pos,n,q[:,8:])
            if key in boundary:
                radius=23 if key.startswith(('sleeve','coat')) else 8 if key.startswith(('face','ear','palm','knot')) else 5
                best=np.full(len(q),float(radius));blend=val.copy()
                for (a,b),name,coord,old,op in boundary[key]:
                    A=P[a];B=P[b];u=B-A
                    if {name,old}=={'coat','face'}:r=radius
                    r=radius
                    sel=np.where((abs(pos[:,2]-(A[2]+B[2])*.5)<r+abs(u[2])*.5)&
                                 (abs(pos[:,0]-(A[0]+B[0])*.5)<r+abs(u[0])*.5))[0]
                    if not len(sel):continue
                    t=sat(((pos[sel]-A)*u).sum(1)/(u@u))
                    p=A+t[:,None]*u
                    d=np.linalg.norm(pos[sel]-p,axis=1)
                    mask=d<best[sel]
                    if not mask.any():continue
                    i=sel[mask];best[i]=d[mask]
                    t=t[mask,None];norm=mix(N[a],N[b],t);p=p[mask]
                    c1=brush(name,p,norm,mix(coord[0],coord[1],t))
                    c2=brush(old,p,norm,mix(op[0],op[1],t))
                    blend[i]=(c1+c2)*.5
                val=mix(blend,val,line(0,radius,best))
            ink[q[:,0].astype(int),q[:,1].astype(int)]=val
    q=ink.reshape(1024,2,1024,2)
    mask=q.sum((1,3))>0
    ink=q.sum((1,3))/np.maximum(1,(q>0).sum((1,3)))
    for j in range(10):
        old=mask.copy()
        for ax in (0,1):
            for sign in (1,-1):
                use=~mask & np.roll(old,sign,ax)
                ink[use]=np.roll(ink,sign,ax)[use];mask[use]=True
    ink[~mask]=60
    pixels=np.stack([ink*1.016,ink,ink*.968,np.full_like(ink,255)],axis=2)
    img=bpy.data.images.new('Wash',width=1024,height=1024,alpha=False)
    img.pixels.foreach_set(np.clip(pixels/255,0,1).astype('f').ravel())
    img.filepath_raw=os.path.abspath('tmp/ink.jpg');img.file_format='JPEG';img.save(quality=98)

