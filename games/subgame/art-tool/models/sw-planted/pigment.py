"""A single unlit colour bake. Brush washes are sampled lengthwise, in strand coordinates."""
from form import *
from audit import normals
from draw import sample,view,raster,coverage,board
from PIL import Image
import hashlib,os
def atlas(m):
    def pack(rate,order):
        rect=[(0,0,1024,1024)]
        panels={}
        for name in sorted(m.sizes,key=lambda k:-order(*m.sizes[k])):
            w,h=[round(rate*p)+10 for p in m.sizes[name]]
            options=[(min(u-i,v-j),max(u-i,v-j),x,y,i,j,r) for x,y,u,v in rect for i,j,r in [(w,h,False),(h,w,True)] if u>=i and v>=j]
            if not options:return
            _,_,x,y,i,j,r=min(options)
            panels[name]=(a(x+5,y+5),a(i-10,j-10),r)
            todo=[]
            for q,l,u,v in rect:
                if x>=q+u or q>=x+i or y>=l+v or l>=y+j:todo.append((q,l,u,v));continue
                if q<x:todo.append((q,l,x-q,v))
                if l<y:todo.append((q,l,u,y-l))
                if q+u>x+i:todo.append((x+i,l,q+u-x-i,v))
                if l+v>y+j:todo.append((q,y+j,u,l+v-y-j))
            rect=[]
            for b in sorted(set(todo),key=lambda v:-v[2]*v[3]):
                q,l,u,v=b
                if not any(c<=q and d<=l and c+e>=q+u and d+f>=l+v for c,d,e,f in rect):rect.append(b)
        return panels
    for rate in range(228,130,-2):
        for key in [max,lambda w,h:w*h,lambda w,h:w+h]:
            d=pack(rate,key)
            if d:break
        if d:break
    uv=[]
    for tag,q in zip(m.tags,m.uv):
        offset,size,rot=d[tag]
        uv.append(offset+size*np.array(q)[:,::-1 if rot else 1])
    uv=np.array(uv)
    print('UV linear rate',rate,'usable pixels',int(sum(abs(np.linalg.det((uv[:,1:]-uv[:,:1]))))*.5))
    return uv/1024
def normalize(x):return x/np.maximum(1e-7,np.linalg.norm(x,axis=1)[:,None])
def sat(x):return np.clip(x,0.,1.)
def S(l,h,x):
    f=sat((x-l)/(h-l))
    return f*f*(3.-2*f)
def ambient(p,f,pt,n,steps=48):
    # visibility integral over a Fibonacci sphere, with an ink falloff in crevices
    key='tmp/'+hashlib.sha1(p.tobytes()+f.tobytes()+pt[:1000].tobytes()+str((len(pt),steps)).encode()).hexdigest()[:10]+'.npy'
    if os.path.isfile(key):return np.load(key)
    result=np.zeros(len(pt))
    for i in range(steps):
        basis=view(i*137.508,np.degrees(np.arcsin(2*(i+.5)/steps-1)))
        scale=229.
        q=p@basis*scale
        mini=q.min(0)-3.;q-=mini
        W,H,_=(np.ceil(q.max(0))+4).astype(int)
        _,_,_,z=raster(q,f,W,H)
        direction=basis[:,2]
        w=np.sum(n*direction,axis=1)
        mask=np.where(w>0)[0]
        proj=pt[mask]@basis*scale-mini
        x,y,depth=proj.T
        hit=z[np.round(x).astype(int)+W*np.round(y).astype(int)]-depth
        result[mask]+=w[mask]*S(1.3,3.1,hit)*(1-.38*S(.25,.9,hit/scale))
    result=sat(result*(4/steps))
    np.save(key,result)
    return result
def skyline(p,f,pt):
    # Distance down from the high contour at phone height. Two shallow viewing angles.
    x=(p[:,0]+3)*800
    result=[]
    edges=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
    for side in [-.04,0,.045]:
        z=p[:,2]+p[:,1]*side
        line=np.zeros(4900)-10
        for i,j in edges:
            if x[i]>x[j]:i,j=j,i
            l=int(x[i]);h=int(x[j])+2
            val=z[i]+(z[j]-z[i])*sat((np.arange(l,h)-x[i])/max(x[j]-x[i],.0001))
            line[l:h]=np.maximum(line[l:h],val)
        result.append(line[np.rint((pt[:,0]+3)*800).astype(int)]-pt[:,2]-side*pt[:,1])
    return np.min(result,axis=0)
def paint(m,steps=52):
    p=np.array(m.p);f=np.array(m.f);uv=atlas(m)
    vn,fn=normals(p,f)
    pix=[];faces=[];bc=[]
    for idx,i,w in coverage(uv*1024-.5,1024,1024):pix.append(idx);faces.append(i);bc.append(w)
    idx=np.concatenate(pix);i=np.concatenate(faces);w=np.concatenate(bc)[:,:,None]
    pt=(p[f[i]]*w).sum(1)
    n=normalize((vn[f[i]]*w).sum(1))
    st=(np.array(m.uv)[i]*w).sum(1)
    tag=np.array(m.tags)[i]
    vn=normalize(n*.84+.16*fn[i])
    oc=ambient(p,f,pt,vn,steps)
    sheet=np.asarray(Image.open('washes.png').convert('L'),float)
    def brush(strip,u,v):
        # mirror on wrap
        u=1-abs(u%2-1);v=1-abs(v%2-1)
        return sample(sheet,np.column_stack([u,(strip+.024+.952*v)/4.]))
    dist=skyline(p,f,pt)
    col=np.zeros((len(idx),3))
    rng=np.random.default_rng(22)
    for k in m.sizes:
        ids=np.where(tag==k)[0]
        u,v=st[ids].T
        x,y,z=pt[ids].T
        d=vn[ids];nx,ny,nz=d.T
        ao=oc[ids]
        paper=rng.normal(0,1.65,len(ids))
        val=brush(3,1.13*x+.54*y,.72*y-2.92*z+.12*x)
        dry=brush(3,3.7*x-1.24*z+2.08*y,4.52*y+8.6*z-.9*x)
        grain=(dry-96)*.134+(val-96)*.114+paper
        edge=noedge=np.zeros(len(ids));tint=a(1.055,.97,.882)
        L=sat(.14+.84*nz-.27*nx-.139*ny)
        light=.25*L+.46*S(.15,.77,L+grain*.006)+.29*S(.68,.98,L+grain*.004)
        cloud=(dry-99)/60.
        if k.startswith('bough'):
            side=sides[k[-1]]
            arc=(v*2.56-.075)
            phase=v*12+side
            wave=u+.014*np.sin(v*25+u*9)+.012*np.cos(phase+u*17)
            # Deep winding forms in the fibre follow the bend of the limb
            fiber=brush(0,v*(1 if side==1 else -.97)+.04,wave*2.48-.09+side*.13)
            fiber2=brush(0,.93*v+.27,1.87*wave+.36)
            top=np.cos(2*pi*(u-.55))
            value=62+68*light+21*top+.43*(fiber-102)+.147*(fiber2-115)+grain
            value-=20*S(82,39,fiber)*S(102,54,fiber2)
            value+=11*np.cos(phase+wave*19)
            value-=15*S(.085,.005,z)
            # black callused ends with feathery cut-in and a soft crease
            start=1.99+.084*np.sin(31*wave+side)+.064*np.sin(55*wave)+.025*np.sin(149*wave)+.00069*(fiber-110)
            ink=S(-.066,.045,arc-start)
            line=brush(0,v*2.21+.3,u*3.)
            hand=26+33*light+.19*(line-80)+.74*grain
            hand+=S(2.32,2.42,arc)*(11*top-12*S(.08,.0,abs(wave-.56)))
            hand-=13*np.exp(-((arc-2.38-.034*np.sin(17*wave))/.013)**2)
            # Thenar pad and two bent palm creases. Stop them short of the webbing.
            palm=S(2.245,2.323,arc)*S(.32,.42,u)*S(.79,.72,u)
            curl=(u-.55)*5
            line1=arc-2.394-.043*curl-.05*curl**2+.005*cloud
            line2=arc-2.43+.049*curl-.025*curl**2+.004*cloud
            hand+=palm*(22*np.exp(-((curl-.4)/.32)**2-((arc-2.35)/.067)**2)
                 +12*np.exp(-((line1+.021)/.02)**2)-31*np.exp(-(line1/.009)**2)
                 -24*np.exp(-(line2/.008)**2)*S(-.54,.4,curl))
            hand-=17*S(2.406,2.495,arc+.008*cloud)
            value=mix(value,hand,ink)
            edge=0*edge
            tint=a(1.078,.977,.894)
        elif k.startswith('digit'):
            slot=int(k[-1])
            D=brush(0,.4*v+.35*slot,u*1.5)
            folds=v+.047*np.sin(7*u+slot)+.016*cloud
            value=25+38*light+.16*(D-99)+grain+13*S(.45,.99,v)
            value-=16*(np.exp(-((folds-.33)/.025)**2)+np.exp(-((folds-.62)/.026)**2))
            value+=5*np.sin(v*9-1.8)+15*S(.45,.95,nz)*S(.63,.91,v)
            value-=16*np.exp(-((folds-.57)/.022)**2)*S(.30,.91,nz)
            edge=.46*S(.88,.96,v)*S(.3,.83,nz-.28*nx)*S(72,138,dry)
        elif k=='earth':
            fold=brush(0,.72*v+.03,5*u+.14*np.sin(v*6+u*19))
            root=brush(0,.7*v,9*u+.092*np.sin(15*v+57*u))
            value=60+38*light+.39*(fold-117)+.24*(root-119)+grain
            value+=8*np.sin(6*v+99*u)-19*S(.11,0,z)
            value-=20*S(.7,.86,z)
            edge=S(.9,.99,nz)*S(.80,.40,abs(x))*S(.82,.91,z)*S(154,209,root+grain)
            # sod around the standing part
            green=S(.19,.039,z+.024*cloud+.047*np.sin(43*u))
            tint=a(1.069,.973,.883)+green[:,None]*a(-.102,.042,.018)
        elif k=='crown':
            flow=brush(1,v*.54,3.9*u+np.sin(v*7)*.072)
            value=63+70*light+.56*(flow-127)+grain
            face=S(.174,.095,abs(x+.058))*S(-.332,-.428,y)*S(.952,.873,z+.012*cloud)
            # shadowed muzzle, shallow cleft, folded lower lip and worn chin
            xx=(x+.056)/.115
            chin=29+grain+78*np.exp(-xx**2*2.2-((z-.784)/.024)**2)
            lip=z-(.821-.008*xx**2+.003*np.sin(4*xx)+.0009*cloud)
            chin+=np.exp(-xx**4*3.1)*(39*np.exp(-((lip+.009)/.006)**2)-27*np.exp(-(lip/.004)**2)-12*np.exp(-((lip+.019)/.0037)**2))
            chin+=24*np.exp(-xx**2*15-((z-.862)/.016)**2)
            value=mix(value,chin,face)
            edge=S(1.128,1.146,z)*S(72,178,flow)
            tint=a(.982,1.014,.932)+face[:,None]*a(.13,-.057,-.04)
        elif k.startswith('hair') or k.startswith('tuft'):
            turf=k.startswith('tuft')
            id=int(k[4:])
            drift=.026*np.sin(v*11+u*17+id)
            grain2=brush(1,v*(.22 if turf else .57)+id*.271,(u+drift)*(.84 if turf else .33)+id*.342)
            vein=np.cos(2*pi*(u*2.47+v*.33+drift+.12*id))
            value=102+45*light+17*nz+grain+.44*(grain2-128)+11*vein
            value+=15*np.sin(id*2.41)
            value-=23*S(.74,1,v)-11*np.sin(6*v+id)
            value-=35*S(.089,-.01,np.minimum(u,1-u)+.028*cloud)
            if not turf:
                # Tapered brush splits in the long sedge
                line=u-.29-.112*np.sin(v*6.2+id*2)-.024*cloud
                value-=33*S(.058,.001,abs(line))*S(.21,.68,v)
                value+=27*S(.064,.008,abs(line-.078))*S(.02,.3,v)
                value+=22*S(.07,.012,abs(u-.79+.015*cloud+.12*np.cos(v*5+id)))
            if turf:value=value*.85-22+75*v+6*cloud
            else:value-=25*S(.93,.43,z)
            edge=S(.117,.017,u+.045*cloud)*S(.15,.69,nz-.42*nx)*S(70,153,grain2)
            if not turf:edge=np.maximum(edge,S(1.11,1.146,z+.002*cloud)*S(50,164,grain2))
            if turf:edge=.55*S(.82,1,v)*S(80,180,dry)
            tint=a(.977,1.007,.928)
        elif k.startswith('band'):
            wav=u+.042*np.sin(17*v+u*8)+.023*cloud
            fibre=brush(2,v*.69+int(k[4:])*.17,wav*.27+.33)
            value=142+46*light+grain*.74+.47*(fibre-127)-29*S(.1,.0,np.minimum(u,1-u))
            value+=8*np.sin(u*19+v*9)-26*np.exp(-((wav-.156)/.041)**2)
            value-=14*np.exp(-((wav-.872)/.045)**2)
            value-=22*(1-S(0,.08,v)*S(1,.91,v))
            value-=20*S(.096,.0,u)+39*S(.915,1.,u)
            if k=='band0':edge=.63*S(.09,.025,abs(u-.9)+.023*cloud)*S(.63,.95,nz)*S(80,140,dry)
            tint=a(1.053,1.,.913)
        else:
            r=np.hypot(u-.5,v-.5)*2
            g=brush(3,.5*u+.183*int(k[-1]),v-.28*u+.18)
            value=70+52*light+grain*.6+.41*(g-90)+10*np.sin(nz*6+nx)-23*S(.69,.98,r)
            value+=26*S(136,175,g)
            edge=.24*S(.14,.04,abs(r-.64)+.022*cloud)*S(.26,.72,nz)*S(67,133,dry)

            tint=a(1.022,.997,.97)
        # subtract warm grey in occluded pockets, leaving ink black in the deepest recesses
        value=value*(1-.88*ao)-11*ao
        rgb=np.maximum(12,value[:,None]*tint)
        edge=sat(edge*(1.18-ao*1.41))
        # Dry contour painted only where the profile actually breaks sky.
        hit=dist[ids]
        cut=.008+.002*np.sin(x*71+z*15)+.0027*cloud
        broken=S(-.54,.39,np.sin(18*x+2.7*z)+.62*np.cos(35*x+16*y)+.43*cloud+.37)
        strength=sat(.97+.12*cloud+.046*paper+.15*np.sin(112*u+37*v))
        if k.startswith("bough"):
            cut*=1.14
            strength*=.35+.65*S(.066,.019,abs(u-.55+.021*np.sin(v*26)))
            strength*=.4+.6*S(.19,.33,v)
        if k.startswith('stone'):strength*=S(.55,.88,nz)*.81
        edge=np.maximum(edge,S(cut+.004,cut-.004,hit)*broken*S(-.33,.31,nz+.2)*strength)
        if k.startswith('digit'):
            edge=np.maximum(edge,S(.014,.004,hit)*S(.08,.58,nz)*.65)
            edge*=S(.09,.25,v)*(.22+.78*S(.57,.85,v+.032*cloud))
            if k.endswith('4'):edge*=.74+.26*S(.72,.9,v)
        if k.startswith('tuft'):
            edge=np.maximum(edge,S(.88,1,v)*S(76,150,dry)*.89)
        rgb=mix(rgb,a(248,243,230),edge[:,None])
        col[ids]=rgb
    canvas=np.zeros((1024,1024,3),np.uint8);mask=np.zeros((1024,1024),bool)
    canvas.reshape(-1,3)[idx]=np.clip(col,7,249);mask.flat[idx]=True
    for _ in range(13):
        new=mask.copy()
        for k,l in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
            gap=np.roll(mask,(k,l),(0,1))&~new
            yy,xx=np.where(gap);canvas[gap]=canvas[(yy-k)%1024,(xx-l)%1024];new[gap]=True
        mask=new
    canvas[~mask]=(51,46,41)
    Image.fromarray(canvas).save('tmp/sedge.jpg',quality=97,subsampling=0)
    return p,f,uv,np.array(Image.open('tmp/sedge.jpg'))
if __name__=='__main__':
    m=build();mesh=paint(m);board(mesh,'tmp/brush.jpg')
