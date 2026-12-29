import numpy as np, os
import layout,paint,surface
from surface import ramp,inside,band,wrap,bell,clamp
from paint import mix,mod,plate,sample,write

# colour, linear roughness, metallic, grain strength
inks={'canvas':(44,50,66,199,0,.58),'web':(54,58,69,193,0,.71),
      'tan':(110,87,67,183,0,.85),'white':(197,193,185,177,0,1.26),
      'leather':(53,46,43,164,0,.71),'rubber':(46,44,44,178,0,.44),
      'gun':(62,61,63,154,60,.81),'metal':(100,96,90,129,174,.89),
      'brass':(134,112,86,140,184,1.04),'black':(15,14,13,190,0,.21),
      'lace':(93,78,63,191,0,.72)}
def tile(image,x,y):
    h,w=image.shape[:2]
    return image[(h-1-abs((y.astype(int)%(2*h))-h)).clip(0,h-1),(w-1-abs((x.astype(int)%(2*w))-w)).clip(0,w-1)]
def noise(x,y,scale):
    x=x/scale+85;y=y/scale+99
    i=x.astype(int);j=y.astype(int);x=x-i;y=y-j
    x=x*x*(3-2*x);y=y*y*(3-2*y)
    return (random[j,i]*(1-x)+random[j,i+1]*x)*(1-y)+(random[j+1,i]*(1-x)+random[j+1,i+1]*x)*y
class Paint:
    def __init__(self,name,x,y,u,v):
        n=layout.base(name)
        x=x.astype('f');y=y.astype('f')
        fine=noise(x,y,2.28);grain=noise(x,y,7.3)
        big=noise(x,y,46);mottle=noise(x,y,114)
        self.rough=x*0+193
        self.metal=x*0
        self.shade=x*0+1
        self.wear=x*0
        self.white=x*0
        self.base=n
        self.neps=np.clip(.35*grain+.27*fine+.24*big+.18*mottle,-1.4,1.5).astype('f')
        self.dust=np.maximum(.0,big*.13+grain*.12+fine*.13+mottle*.15-.24).astype('f')
        twill=tile(navy,x,y)
        hides=tile(leather,x+700,y+124)
        iron=tile(steel,x+227,y+73)
        self.steel=iron[:,:,1]-44
        self.fabric=twill[:,:,1]-36+2.3*np.sin(1.98*x+1.61*y)
        self.hides=hides[:,:,1]-34
        self.mud=self.dust*35+self.neps*8
        self.weather=clamp(self.neps*.72+.09+.005*self.hides+.006*self.steel)
        self.tex={'canvas':self.fabric,'leather':self.hides,'gun':self.steel}
        self.bump=self.fabric*.007
        tone=self.mud
        if n in ['face','crown']:
            c=getattr(paint,n)(u,v)
            self.rough[:]=146
            hat=ramp(v,211,203) if n=='face' else u*0+1
            # diffuse steel scuffs & residual patina, darkened inside rim
            if n=='face':
                j=abs(u)
                # lower side of rim
                plate=band(v,9,184,8)*ramp(abs(j-8),1,2.2)
                skin=ramp(v,210,221)*ramp(c[...,0]-c[...,2],13,56)
                hair=ramp(v,210,221)*(1-skin)
                self.rough+=hair*49+skin*15
                self.metal+=hat*(84+95*ramp(self.steel,10,64))
                self.bump=(.0055*self.steel+.0014*self.hides)*hat+hair*((c[...,1]-40)*.006+.00175*self.hides)+skin*(.0023*self.hides+.0026*(c[...,1]-105))
                c=mod(c,1+.064*self.neps+.09*self.dust)
                c+=((.85*self.steel+tone*.46)*hat+.14*self.hides*skin+.17*self.hides*hair)[...,None]
                c+=mod(np.array([.2,1.2,4.4]),hat)
                c+=mod(np.array([3,2,1]),skin)
            else:
                self.bump=self.steel*.005
                c=iron+np.array([9,4,4])
                self.metal+=76
            # no skin color from the temple comes through the helmet shell
            m=ramp(c[:,:,0]-c[:,:,2],8,24)*hat
            c=mix(c,iron*.74,m*.98)
            if n=='face':
                c=mix(c,iron+np.array([10,5,6]),ramp(v,38,11))
                c=mix(c,iron*.6+np.array([11,9,12]),ramp(v,200,212)*ramp(v,232,213)*ramp(abs(u),2,4))
            self.rgb=c.astype('f')
        elif n in ['roll','disk']:
            self.rgb=getattr(paint,n)(u,v).astype('f')
            if n=='roll':
                q=band(abs(v),.435,.651,.035)
                self.rgb=mix(self.rgb,getattr(paint,n)(u,v*.58),q)
            else:
                self.rgb=mix(self.rgb, np.array([99,70,48])+tone[...,None], .72)
            self.rgb+=((self.fabric*.65+self.hides*.52)+tone*1.33)[...,None]
            self.bump=.005*self.fabric+.004*self.hides
        elif n in ['bridge','sole']:
            self.rgb=np.array([43,36,33],dtype='f')+(tone*.8+self.hides*.53)[...,None]
            self.bump=self.hides*.005
        else:
            c=getattr(paint,n)(u,v)
            spill=ramp(c.min(-1),83,153)*ramp(c.max(-1)-c.min(-1),24,4)
            if n=='coat':spill*=1-band(v,256,313,5)
            c=mix(c,np.array([41,44,55]),spill)
            glove=n in ['thumb','fing','hand']
            hide=(band(v,437,490,3) if n=='coat' else ramp(v,998,1003) if n=='leg' else u*0+float(glove))
            if n=='coat':
                c=mix(c,np.array([43,46,61]),.95*band(v,199,427,6))
                c=mix(c,np.array([36,33,32]),.86*hide)
            if n=='leg':
                c=mix(c,np.array([39,43,54]),.85*band(v,755,866,7))
                c=mix(c,np.array([46,41,39]),.43*hide)
            if n=='arm':
                c=mix(c,np.array([39,43,56]),.78*band(v,243,349,9)*band(u,1.5,4.8,.2))
            # retains broad contour shadows from the original drawing. All cloth,
            # dye variation, boot grain, patches and topstitching are repainted.
            self.rough-=hide*35
            self.bump=self.bump*(1-hide)+self.hides*.007*hide
            dye=mod(np.array([33,40,59]),1-hide)+mod(np.array([49,42,39]),hide)
            c=c*np.array([.97,1.016,1.088])
            c=c*.69+dye*.31
            c+=(self.fabric*.44*(1-hide)+self.hides*.63*hide+tone*.84)[...,None]
            c+=mod(np.array([14,10,6]),self.dust+.44*hide*self.dust)
            if n in ('coat','leg'):
                m=ramp(v,583,609) if n=='coat' else ramp(v,601,579)
                c=mix(c,np.array([37,42,58])+(self.fabric*.49+self.mud*.78)[...,None],m)
            self.rgb=c.astype('f')
    def gloss(self,m,r):
        self.rough+=(r-self.rough)*m
    def rim(self,d,m,amt=1.):
        # inset edge, polished welt and recessed shadow
        if not np.any(abs(d)<4):return
        q=m*amt;lip=bell(d+.79,.56)*q
        gap=bell(d-.12,.52)*q
        self.shade*=1-.41*gap-.17*bell(d-.61,1.1)*q
        self.wear+=lip*(.64+.63*self.neps)
        self.bump+=.39*lip-.28*gap
    def line(self,d,t,m,leather=False,double=False):
        if not np.any(abs(d)<4):return
        stitch=bell(abs(d)-.46 if double else d,.27)*ramp(abs(wrap(t,2.42)),1.02,.64)*m
        self.wear+=stitch*(1.49+.33*self.neps)
        self.shade*=1-.39*m*bell(d,.73)
        self.bump+=.37*stitch-.21*bell(d,.66)*m
    def fill(self,m,ink):
        if not np.any(m>.001):return
        color=inks[ink]
        tex='canvas' if ink in ('web','canvas','white','tan','lace') else 'leather' if ink in ('rubber','leather') else 'gun'
        noise=self.tex[tex]
        c=np.array(color[:3],dtype='f')+((noise+self.mud)*color[5])[...,None]
        if ink=='white':
            self.white+=m
            c-=np.maximum(self.hides-9,0)[...,None]*np.array([1.21,1.38,1.56])
        c+=mod(np.array([26,19,11]),self.weather*.54)
        if ink=='gun':
            scuff=clamp(self.hides*.025+self.steel*.014+self.neps*.77-.36)
            c+=scuff[...,None]*np.array([102,73,41])
            c+=np.maximum(self.hides-16,0)[...,None]*np.array([.59,.47,.33])
        self.rgb+=(c-self.rgb)*m[...,None]
        self.gloss(m,color[3])
        self.metal+=(color[4]-self.metal)*m
        self.shade+=(1-self.shade)*m
        self.bump+=(noise*.006-self.bump)*m
        self.wear*=1-m
    def edge(self,d,ink,m,wear=1.):
        if not np.any(d<4):return
        self.fill(inside(d,.32)*m,ink)
        self.rim(d,m,wear)
        self.shade*=1-.34*bell(d-1,1.75)*m
        self.wear+=bell(d+1.35,.36)*wear*m
        self.wear+=bell(d+2.55,2.25)*wear*m*(self.weather*.85)
    def patch(self,d,x,y,ink,m=1,strength=1):
        if not np.any(d<6):return
        self.fill(inside(d,.36)*m*strength,ink)
        self.shade*=1-.33*bell(d-.65,1.73)*m
        self.rim(d,m,1.45)
        self.line(d+1.87,x+y,m)
        self.wear+=bell(d+3.2,.49)*m*.22
        self.wear+=bell(d+1.92,2.85)*m*(self.weather*.63)
    def finish(self,h):
        # contact, edge burnishing, roughness break-up
        t=self.shade
        c=mod(self.rgb,t)
        c+=mod(np.array([45,39,32]),self.wear)
        # account for very small recesses in addition to cast occlusion
        self.rough+=-self.bump*31+self.neps*17-self.wear*10
        self.metal+=(220-self.metal)*ramp(self.wear,.45,1.55)*ramp(self.metal,16,68)
        return c,self.rough,self.metal,self.bump,t
def getbake(i,j):
    return np.memmap('hd/bake%d%d.bin'%(i,j),dtype='uint8',mode='r',shape=(4096,4096,5))
def micro(baked,field):
    a=baked[...,:3].astype('f')-127.5
    dy,dx=np.gradient(field)
    a[:,:,0]-=dx*98;a[:,:,1]+=dy*98
    return 127.5+127.5*a/np.maximum(np.linalg.norm(a,axis=2,keepdims=True),1e-5)
def init():
    global navy,steel,leather,random
    paint.A=plate('concept.png')
    paint.H=plate('portrait.png')
    paint.zoom=plate('art/face.png')
    navy,steel,leather=[plate('art/'+f+'.png') for f in ('navy','steel','leather')]
    random=np.random.default_rng(7876).normal(size=(2200,2200)).astype('f')
def expand(dst,mask,count):
    # horizontal then vertical extension into the gutters only
    for axis in (0,1):
        for j in range(count):
            a=np.roll(mask,1,axis)&~mask
            b=np.roll(mask,-1,axis)&~mask&~a
            for m,s in [(a,1),(b,-1)]:
                y,x=np.nonzero(m)
                dst[y,x]=dst[(y-s)%len(mask) if axis==0 else y,(x-s)%mask.shape[1] if axis==1 else x]
            mask=mask|a|b
    return dst
def image(head):
    b=getbake(head,0);bl=getbake(head,1)
    atlas=np.zeros((4096,4096,12),np.uint8)
    atlas[:]=[36,37,40,128,128,255,255,183,0,128,128,255]
    for name,(x,y,w,h) in layout.rect.items():
        if layout.ishead(name)!=head:continue
        print('painting',name,flush=True)
        for j in range(y,y+h,126):
            k=min(y+h,j+126)
            Y,X=np.mgrid[j-2:k+2,x:x+w]
            u,v=layout.local(name,X+.5,Y+.5)
            u=u.astype('f');v=v.astype('f')
            p=Paint(name,X,Y,u,v)
            d=surface.detail(name,u,v,p)
            c,r,m,height,oc=p.finish(d)
            cut=np.s_[j-2:k+2,x:x+w]
            light=b[cut];ao=light[...,3].astype('f')/255
            bend=light[...,4].astype('f')/127.5-1.
            amount=.39 if head else .72
            c=mod(c,1-amount*(1-ao)+.31*np.minimum(0,bend))
            if not head:
                c+=mod(np.array([11,9,6]),p.weather*clamp(r/155))
            if name=='face':
                c+=mod(np.array([11,10,8]),band(v,292,346,8)*band(abs(u),1.65,4.35,.25))
            c+=mod(np.array([30,26,23]),np.maximum(bend-.07,0)*(.9+p.neps*.3))
            orm=np.stack([255*ao*(.53+.47*oc),r-19*bend,m],2)
            a=np.concatenate([c,micro(light,height),orm,micro(bl[cut],height)],2)
            atlas[j:k,x:x+w]=np.clip(a[2:-2],0,255).astype('uint8')
    atlas=expand(atlas,b[...,3]>0,13)
    for k,label in enumerate(['color','normal','orm']):
        write('hd/%d-%s.jpg'%(head,label),atlas[:,:,3*k:3*k+3],True)
    # one atlas for the distance file, with the normal field of that actual cage
    atlas[:,:,3:6]=atlas[:,:,9:12]
    small=atlas[:,:,:9].reshape(1024,4,1024,4,9).mean((1,3),dtype='f')
    if head:small=small.reshape(256,4,1024,9).mean(1)
    else:
        aa=small.reshape(256,4,1024,9)
        small=((aa[:,:3]*np.array([.75,.50,.25])[None,:,None,None])+(aa[:,1:]*np.array([.25,.5,.75])[None,:,None,None])).reshape(768,1024,9)
    np.save('hd/small%d'%head,small)
def maps(passes=(0,1)):
    init()
    for i in passes:image(i)
    small=np.concatenate([np.load('hd/small%d.npy'%i) for i in [0,1]])
    n=small[:,:,3:6]-127.5;small[:,:,3:6]=127.5+127.5*n/np.maximum(1,np.linalg.norm(n,axis=-1,keepdims=True))
    for i,k in enumerate(['color','normal','orm']):write('hd/2-%s.jpg'%k,small[:,:,3*i:3*i+3],True)
if __name__=='__main__':maps()
