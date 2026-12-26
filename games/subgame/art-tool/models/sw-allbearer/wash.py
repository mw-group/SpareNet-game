"""UV packing and projection painting for the emission/flat colour atlas."""
from form import *
from rims import Contour
def pack(meshes):
    sizes={k:(w,h) for m in meshes for k,(w,h,_) in m.charts.items()}
    def trial(scale):
        free=[(0,0,1024,1024)]
        result={}
        for k,(w,h) in sorted(sizes.items(),key=lambda it:-max(it[1])-.001*min(it[1])):
            w,h=math.ceil(w*scale)+10,math.ceil(h*scale)+10
            opts=[]
            for x,y,a,b in free:
                for c,d,turn in [(w,h,False),(h,w,True)]:
                    if c<=a and d<=b:opts.append((min(a-c,b-d),max(a-c,b-d),y,x,c,d,turn))
            if not opts:return
            _,_,y,x,w,h,turn=min(opts)
            result[k]=(v(x+5,y+5),v(w-10,h-10),turn)
            cuts=[]
            for u,z,c,d in free:
                if x>=u+c or x+w<=u or y>=z+d or y+h<=z:cuts.append((u,z,c,d));continue
                if x>u:cuts.append((u,z,x-u,d))
                if x+w<u+c:cuts.append((x+w,z,c+u-x-w,d))
                if y>z:cuts.append((u,z,c,y-z))
                if y+h<z+d:cuts.append((u,y+h,c,z+d-y-h))
            free=[f for f in set(cuts) if not any(f!=g and f[0]>=g[0] and f[1]>=g[1] and f[0]+f[2]<=g[0]+g[2] and f[1]+f[3]<=g[1]+g[3] for g in cuts)]
        return result
    for scale in np.arange(1.25,.4,-.01):
        rect=trial(scale)
        if rect:break
    for m in meshes:
        m.UV=np.array([rect[k][0]+(u[:,::-1] if rect[k][2] else u)*rect[k][1] for k,u in zip(m.tags,m.U)])
    print('packing scale',round(scale,2),'uv fill',round(sum(abs(np.linalg.det(m.UV[:,1:]-m.UV[:,0,None])).sum() for m in meshes)/2097152,3))
def sat(x):return np.clip(x,0,1)
def S(x):
    t=sat(x);return t*t*(3-2*t)
def ga(x,c,b):return np.exp(-((x-c)/b)**2)
def lerp(a,b,t):return a+(b-a)*t
def sample(img,x,y):
    y,x=np.clip(y,.01,img.shape[0]-1.01),np.clip(x,.01,img.shape[1]-1.01)
    a=x.astype(int);b=y.astype(int)
    return lerp(lerp(img[b,a],img[b,a+1],x-a),lerp(img[b+1,a],img[b+1,a+1],x-a),y-b)
def fold(a):return abs((a%2)-1)
def paint(name,shader,D,contours):
    coords=D[:,11:]
    D=D[:,:11]
    u,t,x,y,z,nx,ny,nz,fx,fy,fz=D.T
    n=np.maximum(.0001,np.sqrt(nx**2+ny**2+nz**2));nx/=n;ny/=n;nz/=n
    l=-.49*nx-.345*ny+.81*nz;f=-.46*fx-.29*fy+.76*fz
    p=x+.446*y;q=z-.61*y
    gr=sample(brush,10+592*fold(.96*p+.33*q),643+587*fold(q*.866-.64*p))-164
    ink=sample(brush,654+556*fold(.82*p+.23*y),668+565*fold(q*.72+p*.08))-187
    detail=sample(brush,34+549*fold(2.1*p-.71*q),667+545*fold(q*2.67+p*.55))-164
    noise=(gr*.75+detail*.25)
    dry=S(.66+detail*.026+ink*.014+.24*np.sin(63*p-21*q))
    light=.8*l+.2*f
    if shader=='cloth':
        h=np.interp(t,[0,.105,.119,.29,.36,.377,.454,.478,.52,.7,.9,1],[618,614,602,424,365,351,289,276,223,100,9,4])
        a=5+(617 if name=='front' else 618)*u+(0 if name=='front' else 627)
        val=sample(brush,a,h)*(.87+.28*light)+.156*gr
        val*=.32+.68*S((t-.11)/.028)
        val*=1-.41*S((t-.76)/.22)
        if name=='back':
            r=np.sqrt((x/.683)**2+((z-3.054)/.629)**2)
            b=r+detail*.00151+.017*np.sin(x*21+2*z)
            g=167+51*light-83*nz+ink*.44+7*np.cos(12*r-2.7*x)
            g-=91*ga(r,.807,.185)+7*ga(r,.575,.12)
            g+=91*ga(b,.923,.028)*dry
            val=lerp(val,g,S((.974-b)/.16))
        val=lerp(val,59+gr*.25,S((.019-abs(y-.007))/.009)*S(.92+detail*.016)*S((2.4-z)*15))
    elif shader=='portrait':
        a0=2*u-1;h=516-468*t
        val=sample(face,423+(203-9*a0)*a0,h)
        val=lerp(val,38+.52*noise,S((abs(a0)-.51)/.27)*S((194-h)/63))
        val=lerp(val,36+.5*noise,S((abs(a0)-.24)/.55)*S((115-h)/39))
        val=lerp(val,36+.51*noise,S((abs(a0)-.49)/.22)*S((h-427)/71))
        val=lerp(val,val*.68,S((abs(a0)-.79)/.21))
        val=val*(.974+.108*light)
        val+=S((t-.81)/.19)*dry*85*ga(t,.982,.023)
    elif shader=='hair':
        val=sample(face,1251+86*fold(u*2.15+.5*t),183+309*(1-t))
        val=lerp(val,39+noise*.51,S((val-96)/25))
        val=val*(.82+.21*light)+.38*detail
        val=lerp(val,112,dry*S((nz-.59)/.24)*ga(z,4.375,.018))
    elif shader=='beard':
        h=516+430*t
        wid=np.interp(t,[0,.13,.33,.558,.808,1],[175,201,199,155,125,61])
        val=sample(face,415+wid*(2*u-1),h)*(.94+.13*light)
        val*=1-.49*abs(2*u-1)**5
        # Maintain the individual moustache locks as they cross the jaw
        idx=np.interp(u,np.linspace(0,1,13),[-.759,-.588,-.416,-.277,-.185,-.111,0,.111,.185,.277,.416,.588,.759])
        edge=sample(face,423+(203-9*idx)*idx,516+405*t)
        edge=lerp(edge,36+.51*noise,S((abs(idx)-.49)/.22))
        val=lerp(edge,val,S(t*5))
        val*=.73+.27*S((1-t)/.162)
    elif shader=='chin':
        val=39+noise*.45+10*l
        v0=np.minimum(u,1-u)
        grey=sample(face,956+v0*650+66*t,495+393*t)
        val=lerp(val,grey*.82+13*light,S((.25-v0)/.11)*S(t/.16)*S((1-t)/.142))
        val*=.83+.17*S((1-t)*6)
    elif shader=='arm':
        # bands of sinew and compressed elbow shadow
        a=(u-.25)*2*pi
        val=133+48*light+noise*.78+detail*.16+10*np.sin(3*a+5*t)
        val+=19*ga(t,.688,.115)*np.cos(4*a-7*t)
        val-=26*ga(t,.494+.027*np.sin(3*a),.013)*(ny<0)
        val-=31*ga(t,.28,.052)+18*ga(t,.372,.026)*(ny>0)
        val*=.71+.29*S((t-.23)/.22)
        edge=.864+.043*np.sin(a*3+5*t)+.019*np.sin(7*a)+noise*.00122
        val=lerp(val,41+16*light+.31*gr,S((t-edge+.063)/.116))
        hem=.213+.008*np.sin(5*a)+.001*detail
        pad=(103+30*light+.499*gr+detail*.24)*(1-.54*ga(t,.211,.015))
        pad-=28*ga(t,.013,.03)+15*ga(t,.174,.004)
        pad+=22*ga(t,.181,.004)
        for cent in [.307,.526,.711]:
            b=(u-cent)*1.88;d=(t-.139)*2.36
            for dr in [1,-1]:
                dl=abs(b+dr*d*.82);g=S((.081-abs(d))/.015)
                pad=lerp(pad,30,g*S((.032-dl)/.017))
                pad=lerp(pad,190+gr*.52,g*S((.016-dl)/.011))
        val=lerp(val,pad,S((hem-t)/.008))
        val=lerp(val,128+detail*.22,S(.88+detail*.018+ink*.009)*S((.012-abs(u-.5-.011*np.sin(t*14)))/.006)*S((.9-t)*23))
    elif shader=='leg':
        val=124+noise*.64+42*light+detail*.23
        val+=14*np.cos(6*pi*u+t*7)
        val*=.28+.72*S((1.66-z)/.51)
        val-=23*ga(t,.445+.021*np.sin(u*11),.014)+26*ga(t,.739+.009*np.sin(16*u),.009)
        # toes, creases and flattened nails wrap over the front
        footx=abs(x)-.424
        h=footx+.064*(y+.56)
        cut=0
        for j,(c,r,e) in enumerate([(-.179,.074,-.652),(-.042,.06,-.693),(.071,.049,-.674),(.164,.043,-.636),(.237,.036,-.592)]):
            r0=(h-c)/r
            g=S((-.395-y)/.15)*S((z-.022)/.065)
            nail=(abs(r0*1.48)**3+abs((y-e+.02)/.055)**3)**.333
            val=val-57*ga(r0,-.97,.156)*g+18*ga(r0,-.25,.54)*g
            val=lerp(val,51,g*S((1.3-nail)/.23))
            val=lerp(val,167+gr*.26,g*S((1.02-nail)/.29))
        val*=.58+.42*S(z/.108)
        val=lerp(val,135,S(.82+detail*.016+ink*.009)*S((.012-abs(u-.5-.009*np.sin(z*6)))/.005)*S((1.46-z)/.21)*S((z-.138)/.16))
    elif shader=='sole':val=49+gr*.45
    elif shader in ('hand','digit','tip'):
        val=55+29*light+.55*gr+detail*.25
        if shader=='hand':
            # Thumb pad and metacarpals share the same projection on either side
            # of the thumb opening
            u=u-.139
            val+=10*np.cos(25*u+t+.87*np.sin(t*9))
            for i in [0,1,2]:
                b=.278+i*.206+.084*np.sin(u*8+i*.97)
                val+=(-17*ga(t,b,.028)+12*ga(t,b+.028,.025))*S((.35-abs(u-.128))/.117)
            val+=17*ga(t,.787,.09)*np.cos(51*u+2*t)
            val+=26*ga(u,.123,.174)*ga(t,.53,.42)
            val+=23*ga(u,.033,.046)*ga(t,.471,.288)+20*ga(u,.191,.061)*ga(t,.56,.238)
            # dark palm creases and a second, dry stroke on their upper lips
            for e in [.396+.17*np.sin(13*u+1),.629+.118*np.sin(8*u+.32),.78-.115*np.sin(21*u)]:
                val+=(-29*ga(t,e,.019)+21*ga(t,e-.028,.023))*ga(u,.107,.118)
            val-=15*ga(u,.234+.059*np.cos(3*t),.012)*ga(t,.561,.34)
        if shader=='digit':
            val+=16*ga(u,.76,.163)*ga(t,.623,.328)+12*ga(u,.733,.118)*ga(t,.282,.129)
            val+=-14*ga(t,.57,.037)+8*ga(t,.625,.031)-8*ga(t,.21,.018)
            c=((abs((u-.26)/.122))**3+abs((t-.824)/.133)**3)**.333
            val=lerp(val,9,S((1.28-c)/.19))
            val=lerp(val,78+18*light+noise*.41,S((1.0-c)/.245))
            val+=54*ga(t,.934,.029)*ga(u,.264,.097)
        if shader=='hand' or name.startswith('thumb'):
            thenar=ga(y,-.274,.128)*ga(z,1.106,.161)
            val=lerp(val,58+light*23+gr*.63+19*ga(y,-.248,.064),thenar*.93)
        val+=40*dry*ga(u,.61 if shader=="hand" else .366,.017)
    elif shader=='bar':
        l0=.92*f+.08*light
        val=129+92*l0+ink*.67+detail*.18
        val-=51*(1-S(t/.257))+16*ga(t,.22,.026)
        val+=50*ga(t,.827,.124)*(.61+.51*dry)
        val+=62*ga(t,.768+.021*np.sin(x*19),.028)*S(.53+noise*.028)
        val-=15*ga(t,.364+.124*np.sin((x+y)*10),.022)*(ink<12)
        if name!='lump':val-=34*sat((1.21-z)*1.23)
    elif shader in ('metal','base'):
        val=(210+ink*.52 if shader=='metal' else 53+ink*.48)+11*f
    elif shader=='footing':
        val=76+33*l+ink*.56+detail*.24
        # Soft impressions of the layers follow the two slumped courses.
        level=t-.033*np.sin(8*pi*u)-.018*np.sin(14*pi*u)-.00055*detail
        gap=abs(level-.607)
        meander=.013*np.sin(12*t+4*pi*u)
        seam=abs(((u+meander)*8-.17+S((level-.59)*26)*.5)%1-.5)
        dist=np.minimum(gap,.58*seam)
        val+=29*ga(level,.511,.059)+29*ga(t,.894,.082)
        val+=14*np.sin(16*pi*u+sin(.44))*S((t-.3)*5)
        val-=59*ga(dist,0,.041)*S((t-.283)*4)
        val+=16*ga(dist,.069,.022)*dry
    elif shader=='window':
        d=np.minimum(abs(u-.5)*1.23,abs(t-.5))
        val=lerp(28+ink*.37+12*np.cos((u+t)*22),187+noise*.33,S((.069-d)/.018))
        val+=33*ga(d,.044,.012)
    elif shader=='sash':val=144+ink*.61+56*f-36*ga(t,.47,.09)
    elif shader=='umbrella':
        a=np.cos(10*pi*u+.35*t)
        val=73+31*light+noise*.5+47*a+22*ga(a,.91,.11)
        val=lerp(val,153+ink*.55,ga(t,.539,.044))
        val-=32*ga(t,.593,.021)
    elif shader=='kettle':
        val=119+75*light+ink*.62+detail*.24+66*ga(t,.642,.029)-56*ga(t,.541,.047)
    else:val=107+65*light+ink*.53
    if shader in ('hair','portrait'):
        ear=sample(face,1210+(y+.221)*692,320+(4.012-z)*687)
        g=S((y+.415)/.144)*S((-.035-y)/.128)*S((z-3.813)/.11)*S((4.255-z)/.131)*S((abs(x)-.23)/.069)
        val=lerp(val,ear*(.96+.13*light),g)
    if contours:val=contours.apply(name,val,coords,detail,dry)
    return np.clip(val,7,251)

def atlas(meshes,load):
    global face,brush
    face,brush=[load(p+'.png').astype(float) for p in ['face','brush']]
    pack(meshes);res=2
    canvas=np.zeros([1024*res]*2)
    for m in meshes:
        contours=Contour(m) if m.name=="body" else None
        groups=defaultdict(list)
        for i,k in enumerate(m.tags):groups[k].append(i)
        for k,idx in groups.items():
            collected=[];xx=[];yy=[]
            for i in idx:
                a,b,c=m.UV[i]*res-.5
                lo=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int);hi=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
                j,h=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
                ba=np.linalg.inv(np.stack((a-c,b-c),1))@np.array([h-c[0],j-c[1]])
                weights=np.array([*ba,1-ba.sum(0)]).T;ok=(weights>=-1e-6).all(1)
                tri=m.F[i];w0=weights[ok];yy.append(j[ok]);xx.append(h[ok])
                collected.append(np.column_stack((w0@m.U[i],w0@m.V[tri],w0@m.N[tri],np.tile(m.NF[i],(len(w0),1)),w0@contours.pos[tri] if contours else w0)))
            canvas[np.concatenate(yy),np.concatenate(xx)]=paint(k,m.charts[k][2],np.concatenate(collected),contours)
    for i in range(2):
        for axis in range(2):
            for s in (1,-1):canvas=np.where(canvas>0,canvas,np.roll(canvas,s,axis))
    canvas=canvas.reshape(1024,res,1024,res).mean((1,3))
    for i in range(5):
        a=canvas.copy()
        for axis in range(2):
            for s in (1,-1):canvas=np.where(canvas>0,canvas,np.roll(a,s,axis))
    return np.where(canvas>0,canvas,71).astype('uint8')
if __name__=='__main__':
    from lead import *
    from PIL import Image
    import pickle
    meshes=[body(),hill(),lump()]
    col=atlas(meshes,lambda p:np.array(Image.open(p).convert('L')))
    Image.fromarray(col).save('tmp/wash.jpg',quality=97)
    pickle.dump(meshes,open('tmp/skin','wb'))
