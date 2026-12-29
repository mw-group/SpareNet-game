"""Bake the dense surface into the tangent frames of the game cage.
Material painting is evaluated in pattern and anatomical space at final resolution."""
from PIL import Image
import ctypes as ct, json,numpy as np,time,sys,os
from numpy import sin,cos,pi,exp,abs,maximum as mx,minimum as mn,sqrt
lib=ct.CDLL(os.path.abspath('tmp/raster.so'))
def ptr(a):return ct.c_void_p(a.ctypes.data)
page=json.load(open('tmp/pages.json'))
def loadmesh(name):
    g=dict(np.load('tmp/'+name+'.npz'))
    i=g['ids']
    if name=='high':att=np.c_[g['vert'],g['n'],g['ao'],g['curve']][i]
    else:att=np.c_[g['n'][i],g['tang'],g['bs']]
    uv=g['uv']*4096
    tri=g['tri'];p=uv[tri[:,0]];mat=g['mat']
    buckets=[]
    for j,(_,_,_,m) in enumerate(page['charts']):
        x,y,w,h=page['box'][str(j)]
        buckets.append(tri[(p[:,0]>=x-.02)&(p[:,0]<=x+w+.02)&(p[:,1]>=y-.02)&(p[:,1]<=y+h+.02)&(mat==m)])
    return uv,np.ascontiguousarray(att,'f'),buckets
high,low=map(loadmesh,['high','low'])
def render(mesh,idx,x,y,w,h):
    uv,data,tri=mesh;tri=tri[idx]
    unique,ii=np.unique(tri.ravel(),return_inverse=True)
    ii=ii.astype('i')
    tex=uv[unique]-np.array([x,y],'f');d=data[unique];n=data.shape[1]
    res=np.zeros((h,w,n),'f')
    lib.fill(w,h,len(tri),n,ptr(tex),ptr(d),ptr(ii),ptr(res))
    return res
def read(s):return np.asarray(Image.open('paint/'+s+'.png').convert('RGB'),np.float32)
portrait=read('portrait')
tiles=[]
for source in ['cloth','detail']:
    im=read(source)
    for j in [0,1]:
        for i in [0,1]:
            t=im[7+j*627:620+j*627,7+i*627:620+i*627]
            tiles.append(t-t.mean((0,1)))
def G(u):return exp(-u*u)
def S(f):return np.clip(f,0.,1.)
def mix(c,d,w):return c+(d-c)*w[...,None]
def tile(i,u,v):
    a=u.astype('i');b=v.astype('i')
    return tiles[i][abs((b+613)%1226-613).clip(0,612),abs((a+613)%1226-613).clip(0,612)]
def unit(q):return q/mx(.0001,np.linalg.norm(q,axis=2,keepdims=True))
def dp(a,b):return (a*b).sum(2)
def project(px,py):
    i=np.clip(px.astype('i'),0,1252);j=np.clip(py.astype('i'),0,1252)
    a=(px-i).astype('f')[...,None];b=(py-j).astype('f')[...,None]
    return (portrait[j,i]*(1-a)+portrait[j,i+1]*a)*(1-b)+(portrait[j+1,i]*(1-a)+portrait[j+1,i+1]*a)*b
def rgb(*c):return np.array(c,'f')
# average reflectance in sRGB, roughness, metal, substrate, grain scale
types={
 'trousers':((43,44,55),.81,0,0,.65),'shirt':((108,123,146),.78,0,1,.7),
 'vest':((36,44,61),.82,0,2,.8),'web':((46,54,70),.77,0,2,.77),
 'leather':((45,39,38),.54,0,3,.83),'pouch':((49,44,43),.58,0,3,.82),
 'lace':((192,173,147),.79,0,6,.64),'band':((194,187,177),.78,0,6,.84),
 'tie':((82,36,39),.59,0,0,.69),'sneaker':((44,39,41),.8,0,7,.64),
 'rubber':((153,138,117),.68,0,6,.64),'sole':((183,166,142),.67,0,6,.7),
 'steel':((137,137,129),.33,.92,3,.83),'blued':((75,77,80),.4,.8,3,.56),
 'brass':((137,119,98),.38,.86,3,.9),'dial':((27,28,34),.19,.08,3,.14),
 'skin':((187,128,95),.54,0,5,.72),'hair':((42,28,24),.5,0,4,.96)}
aliases={'waist':'trousers','pocket':'trousers','cuff':'shirt','yoke':'shirt','tuck':'shirt','collar':'shirt','strap':'web','sideweb':'web','belt':'leather','keeper':'leather','watchband':'leather','flap':'pouch','knot':'tie','face':'skin','crown':'skin','neck':'skin','arm':'skin','jaw':'skin','hand':'skin','finger':'skin','ear':'skin','bun':'hair','lock':'hair'}
def paint(idx,tag,wmm,hmm,hi,lo,U,V):
    key=aliases.get(tag,tag)
    base,rough,metal,ti,strength=types[key]
    u=U*wmm;v=V*hmm
    x,y,z=[hi[:,:,i] for i in range(3)]
    X=abs(x)
    a=hi[:,:,6].copy();cv=hi[:,:,7].copy()
    tu=u*3.7+idx*249;tv=v*3.6+idx*143
    t=tile(ti,tu,tv)
    noise=tile(7,u*1.14+idx*300,v*1.14+idx*490)[:,:,1]
    fuzz=tile(6,tu*.38,tv*.38)[:,:,1]
    # fine disorder in the thread and hue
    c=rgb(*base)+t*strength
    grain=t[:,:,1]
    height=grain*.0053
    shine=rough+noise*.0018-grain*.002
    stain=S(-fuzz*.022-.09)
    thread=np.zeros_like(a);groove=thread.copy()
    if key=='skin':
        tu=u*6.8;tv=v*6.7
        pore=tile(5,tu+idx*269,tv)
        c=rgb(*base)+.68*pore
        height=pore[:,:,1]*.00185
        if tag in ('face','crown'):
            # Source scan measured in pixels at the brow, pupils, alae, philtrum and jaw.
            px=633+(x-.45)*6.23
            py=1167-(z-1519)*6.36
            px+=4*G((z-1590)/20)
            pic=project(np.clip(px,0,1252),np.clip(py,0,1252))
            blend=S((-y-26)/38)*S((64-X)/13)*S((1.12-(X/71)**2-(np.maximum(0,1603-z)/98)**2)*5)*S((z-1514)/10)*S((1715-z)/16)
            c=mix(c,pic,blend)+pore*.18
            eye=G(((X-31)/13.5)**4)*G(((z-1628-.08*(X-31))/4.8)**4)*S(-y/60)
            shine=.53+.04*G((z-1607)/27)-.018*eye-.1*G(x/17)*G((z-1594)/23)-.09*G(x/20)*G((z-1560)/8)
            # use cylindrical head angle to groom hair growth, around from the nape
            ang=np.arctan2(x/73,-(y+2)/99);p=abs(ang)
            limit=np.interp(p,[0,.4,.73,1.,1.19,1.4,1.62,1.88,2.32,3.15],[1704,1706,1691,1670,1646,1624,1606,1568,1543,1536]).astype('f')+1.9*sin(ang*13)
            tu=(ang+.14*sin(z*.051+2*ang)*sin(ang)+.08*sin(ang*4+z*.016))*454+sin(z/11+ang*4)*5+11*sin(z*.084+ang*5)
            hair=tile(4,tu,z*6.8)
            f=S(.48+(z-limit+.057*hair[:,:,0])/6)
            c=mix(c,rgb(44,30,24)+hair*1.07+rgb(9,7,6)*sin(.041*tu)[...,None],f)
            height=height*(1-f)+f*(hair[:,:,0]*.011+sin(tu*.12)*.21)
            a=1-(1-a)*(.6+.29*f)
            shine+=.21*f+.08*eye
            # blend temple and beard-free jaw to surrounding skin
            c+=rgb(-8,-9,-6)*(1-blend)[...,None]*(1-f)[...,None]
        if tag in ('neck','jaw','ear'):
            c-=rgb(15,15,12)
            if tag=='neck':
                c+=G((abs(x)-25)/10)[...,None]*8-3*G((z-1511)/18)[...,None]
            if tag=='ear':
                c+=rgb(6,-4,-5);a*=.92
        if tag in ('arm','hand','finger'):
            c+=noise[...,None]*.29
            c+=rgb(5,-5,-6)*G((z-858)/19)[...,None]
            if tag=='hand':
                knuckles=sin(.295*(y+80)+.4*sin(z*.03))
                c+=rgb(6,5,3)*(knuckles*G((z-877)/40))[...,None]
                c-=G((z-952)/5)[...,None]*12
                height+=.53*knuckles*G((z-880)/33)
            if tag=='arm':
                c-=G((z-991)/9)[...,None]*8
                c+=rgb(5,4,3)*(cos(u*.17+v*.032)*G((z-1012)/111))[...,None]
            vein=G((u-45-sin(v*.057)*6)/1.35)*S(1-abs(z-1000)/93)
            c+=vein[...,None]*rgb(-13,-2,2)
            c-=G((z-1110)/22)[...,None]*21
            if tag=='finger':
                nail=G(((U-.28)*6)**4)*G(((V-.864)*12)**4)
                c=mix(c,rgb(199,147,127)+pore*.36,nail)
                groove+=G((V-.445)*79)*.42+G((V-.75)*70)*.37
                c+=rgb(3,-6,-6)*G((V-.45)*13)[...,None]
    elif key=='hair':
        tu=u*7.4+sin(V*6+idx)*8+idx*201
        tv=v*6.7
        if tag=='bun':tu+=v*6+25*sin(U*23+V*4)
        t=tile(4,tu,tv)
        c=rgb(46,31,25)+t*.96+rgb(6,4,3)*sin(tu*.079)[...,None]
        height=t[:,:,0]*.005+cos(.081*tu)*.14
        shine=.74-t[:,:,0]*.0014
    elif key=='dial':
        r=sqrt((U-.5)**2+(V-.5)**2)
        tick=G(sin(np.arctan2(V-.5,U-.5)*6)*8)*S((r-.34)*30)
        hand=G((U-.5+(V-.5)*.81)/.023)*S((V-.485)*45)*S((.32-r)*25)+G((U-.5-(V-.5)*.68)/.036)*S((V-.47)*20)*S((.25-r)*40)
        c+=rgb(174,158,117)*(tick+hand)[...,None]
    else:
        c+=noise[...,None]*.42
        c+=rgb(11,6,3)*stain[...,None]
        # hand-finished raised edge and rows of short backstitches at true millimetre pitch
        def seam(d,l,double=False):
            nonlocal groove,thread
            groove+=G(d/1.2)*.74+G(d/3.1)*.18
            thread+=G((d-2.2)/.56)*S(.45+2*sin(1.88*l))
            if double:thread+=G((d+2.3)/.55)*S(.45+2*sin(1.88*l))
        du=mn(u,wmm-u);dv=mn(v,hmm-v)
        if tag in ('strap','web','sideweb','pocket','flap','keeper','band','collar'):
            d=mn(du,dv)
            if tag=='strap':d=mn(du-8,dv)
            if tag=='collar':d=mn(du-6,dv)
            seam(d-3.4,np.where(du<dv,v,u))
            c+=G((d-2)/3)[...,None]*12
            if tag=='web':
                bars=abs((u+wmm*.5+22)%44-22)
                seam(bars-.3,v);height+=.35*G((bars-11)/11)
            if tag=='strap':
                seam(abs(v-44)-1,u,True)
                seam(abs(abs(u-wmm*.5)-abs(v-31)*1.25),u)
        if tag in ('pouch','belt','watchband','cuff'):
            seam(dv-6,u)
            if tag=='pouch':seam(abs(U-.5)*wmm-33,v)
        if tag=='trousers':
            seam((U-.75)*wmm,v,True);seam((U-.25)*wmm,v);seam(z-124+11*(y-16)/68,u)
            fade=.28*G((z-542)/106)*S(-y/60)
            dust1=tile(7,tu*.165,tv*.165)[:,:,0]
            scuff=S((dust1-6.)*.041+stain*.76+noise*.016)
            c+=rgb(36,30,22)*fade[...,None]+rgb(42,27,17)*(S((295-z)/164)*scuff)[...,None]
            c+=rgb(35,23,15)*(G((z-540)/65)*S(-y/68)*scuff)[...,None]
            c+=rgb(12,10,8)*G((U-.5)*13)[...,None]
        if tag=='waist':
            seam(X-14,z,True);seam(977-z,u)
            seam((X-96-(980-z)*.78),z,True)
        if tag=='shirt':
            seam((U-.5)*wmm,v,True);seam(dv-12,u,True)
        if tag in ('vest','yoke'):
            seam(mn(du,abs(X-139))-1,z,True);seam(dv-9,u,True)
            c+=G((X-134)/5)[...,None]*10
        if tag in ('trousers','shirt','cuff','tuck','vest','waist'):
            folds=0
            if tag=='trousers':
                for i,f in enumerate((157,191,242,431,478,505,550,592,720,760,793)):
                    d=(z-f-34*sin(U*6.28+i*.85)-9*sin(U*12+z*.015))/6
                    folds+=(G(d)-.72*G(d-1.7))*(.5+.47*sin(U*8.2+i*2.15))
            elif tag=='shirt' or tag=='cuff':
                for i,f in enumerate((1135,1170,1195,1219,1260,1293,1320)):
                    d=(z-f-29*cos(U*6.28+i*.84)-9*sin(U*12+z*.015))/4
                    folds+=(G(d)-.63*G(d-2.1))*(.6+.47*sin(U*6.28+i*2.15))
            folds+=.11*sin(.15*u+sin(.086*v)*1.78+cos(.032*u))*sin(u*.056-v*.018)
            height+=folds*.96
            c+=(folds*14)[...,None]
        if tag=='tie':
            height+=.10*sin(u*1.6+v*1.6)
            c+=rgb(6,5,4)*(sin((u+v)*.63)+sin((u-v)*.67))[...,None]
        if tag=='belt':
            eyelets=G((mn(abs(abs(x)-49),abs(abs(x)-70)))/2.1)*G((z-1012)/2.2)
            height-=eyelets*.9
            c-=eyelets[...,None]*31
        if tag=='sole':
            stripe=G((V-.62)*20)+G((V-.27)*25)*.68
            c-=rgb(119,114,96)*stripe[...,None];c-=rgb(50,48,41)*G(V*4)[...,None]
            height+=.12*cos(u*2.6)
        if tag=='sneaker':
            toe=S((-y-130)*2)
            c=mix(c,rgb(186,170,143)+t,toe)
            seam(y+130,x,True);seam(z-41,u)
            seam(z-60-(y+110)*.39,u,True)
            height+=.16*sin(u*.98)*toe
    c+=thread[...,None]*rgb(74,61,46)-groove[...,None]*c*.47
    height+=thread*.29-groove*.41
    # Transfer curvature, edge abrasion and contact shade into diffuse and ORM
    wear=S((cv-.042)*3.4)
    soft=mx(.26,1-(1-a)*.92)
    if key not in ('skin','hair'):
        c+=rgb(35,30,24)*(wear*(.85+.018*fuzz))[...,None]
        soft*=1+np.clip(cv*1.8,-.38,.17)
        shine-=wear*.14
    c*=soft[...,None]
    highn=unit(hi[:,:,3:6]);n=unit(lo[:,:,:3]);tang=unit(lo[:,:,3:6])
    bit=np.cross(n,tang)*lo[:,:,6:]
    gy,gx=np.gradient(height)
    sc=1.0 if key in ('hair','skin') else 1.25
    nx=dp(highn,tang)-gx*sc
    ny=dp(highn,bit)-gy*sc
    nz=mx(.37,dp(highn,n))
    norm=unit(np.stack([nx,ny,nz],axis=2))
    orm=np.stack([S(a-groove*.2),S(shine),np.full_like(a,metal)],axis=2)
    return np.clip(np.concatenate([c,norm*127.5+127.5,orm*255],axis=2),0,255).astype('u1')
def create(m):
    start=time.time()
    if m:from complexion import paint as headpaint
    res=np.zeros((4096,4096,10),'u1')
    res[:]=[49,39,34,128,128,255,255,193,0,0]
    for idx,(tag,wmm,hmm,mat) in enumerate(page['charts']):
        if m!=mat:continue
        x,y,w,h=page['box'][str(idx)]
        hi=render(high,idx,x,y,w,h)
        lo=render(low,idx,x,y,w,h)
        area=res[y:y+h,x:x+w]
        for j in range(0,h,128):
            k=mn(j+128,h)
            s=slice(max(0,j-1),min(h,k+1))
            V,U=np.mgrid[s,0:w].astype('f')
            col=(headpaint if m else paint)(idx,tag,wmm,hmm,hi[s],lo[s],(U+.5)/w,(V+.5)/h)
            area[j:k,:,:9]=col[j-s.start:k-s.start]
        mask=(np.linalg.norm(lo[:,:,:3],axis=2)>.1)&(np.linalg.norm(hi[:,:,3:6],axis=2)>.1)
        area[:,:,9]=mask
        area[~mask]=[49,39,34,128,128,255,255,193,0,0]
        if w*h>380000:print(idx,tag,round(time.time()-start,1),flush=True)
        del hi,lo
    lib.bleed(4096,4096,22,ptr(res))
    for i in range(3):
        im=Image.fromarray(res[::-1,:,i*3:i*3+3])
        im.save('tmp/'+str(m)+'_'+str(i)+'.jpg',quality=95,subsampling=0)
        im.resize((1024,1024),Image.Resampling.LANCZOS).save('tmp/small'+str(m)+'_'+str(i)+'.png')
    print(m,'done',time.time()-start)
if __name__=='__main__':
    for m in sys.argv[1:] or ['1','0']:create(int(m))
