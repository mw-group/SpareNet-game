"""Build the shared PBR library at native resolution. Keep coordinates in plate pixels."""
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
from math import *
import numpy as np, json,sys
rng=np.random.default_rng(7109)
def arr(im):return np.asarray(im,dtype='f').copy()
def bitmap(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def noise(w,h,s=1):
    return arr(Image.fromarray(rng.standard_normal((max(2,round(h/s)),max(2,round(w/s))),dtype='f').astype('float32')).resize((w,h),3))
def openplate(k):return Image.open('art/'+k+'.png').convert('RGB')
V,T,C,P,B,R=map(openplate,('armor','recovery','saloon','yard','security','strata'))
swatches={}
def sw(k,src,box,domain=None,rate=.5,metal=.1):
    swatches[k]=[src.crop(box) if box else src,domain or [0,0,1,1],rate,metal]
sw('vs',V,(176,42,1409,409),(425,35,1145,296),.47,.17)
sw('vf',V,(240,571,432,893),(46,43,194,292),.45,.25)
sw('vb',V,(904,571,1101,893),(1206,43,1358,292),.49,.16)
sw('ty',V,(242,295,474,523),(460,226,602,368),.79,.035)
sw('tt',T,(269,283,497,511),(460,226,602,368),.79,.035)
sw('ts',T,(117,10,1461,403),(392,387,1181,635),.56,.09)
sw('tf',T,(210,520,422,889),(44,390,192,642),.50,.17)
sw('tb',T,(879,520,1101,854),(1210,390,1365,624),.59,.14)
sw('cs',C,(18,11,1517,434),(382,749,1158,967),.71,.17)
sw('cf',C,(33,481,391,947),(19,750,185,966),.59,.32)
sw('cb',C,(780,481,1140,947),(1184,750,1350,966),.64,.27)
sw('bo',B,(67,17,1094,1344),(39,11,393,437),.58,.16)
sw('op',P,(445,463,628,746),(450,473,629,750),.53,.14)
sw('ga',P,(487,204,1459,245),(505,211,775,248),.56,.19)
sw('post',P,(436,12,466,428),(456,26,486,430),.54,.23)
sw('ribs',P,(491,46,965,201),None,.57,.2)
sw('gate',P,(489,251,1460,407),None,.59,.19)
sw('fl',P,(53,463,373,697),(62,477,376,697),.39,.53)
sw('bush',P,(942,439,1505,754),None,.87,.0)
sw('rock',R,None,None,.86,0)
sw('vr',P,(4,766,381,1018),None,.5,.15)
sw('tr',P,(394,765,755,1018),None,.55,.09)
sw('cloth',P,(773,766,1141,1022),None,.82,0)
sw('wood',P,(1149,765,1533,1019),None,.71,0)
sw('cr',C,(494,235,763,344),None,.71,.16)
# Full density CNC trims and pressed sheet details
for k,w,h,r,m in [
('tread',454,560,.8,.01),('trim',780,90,.41,.70),('iron',598,322,.52,.65),('tar',540,262,.72,.05),('amber',600,261,.48,.13),('petrol',520,375,.55,.27),('blue',402,184,.25,.12),('red',268,186,.31,.12),('chrome',544,192,.35,.79),('lit',266,176,.27,.1),('mesh',594,346,.59,.61),('barb',1300,536,.65,.55),('navy',870,410,.51,.17),('rubber',354,252,.78,.02),('leather',342,321,.68,0),('burlap',710,448,.79,0),('patina',688,470,.7,.14),('galv',768,248,.48,.66),('gasket',226,140,.71,0),('cable',460,255,.57,.58),('vent',324,235,.67,.51),('lamp',256,256,.29,.39),('bolt',164,164,.44,.7),('sand',966,608,.9,0),('stitch',114,458,.76,0),('grip',344,208,.76,.05)]:
    sw(k,Image.new('RGB',(w,h)),None,None,r,m)
F=openplate('finishes')
for k,x,y,r,m in [('vr',0,0,.46,.18),('tr',628,0,.55,.14),('cr',0,628,.69,.15),('cloth',628,628,.85,0)]:
    sw(k,F,(x+3,y+3,x+622,y+623),None,r,m)
sw('sand',R,(50,0,1460,648),None,.87,0)
sw('ribs',P,(490,47,1458,202),None,.58,.16)
sw('corrugation',openplate('pressed'),(13,0,1363,1024),None,.56,.21)
sw('hazard',Image.new('RGB',(1160,304)),None,None,.56,.16)
def pack():
    # Maximal empty rectangles, no rotation. Bilinear apron is extended below.
    free=[(0,0,4096,4096)];out={}
    for k,(im,box,_,_) in sorted(swatches.items(),key=lambda item:-max(item[1][0].size)):
        W,H=im.size;w,h=W+20,H+20
        def score(r):
            dx=r[2]-w;dy=r[3]-h
            return (min(dx,dy),max(dx,dy))
        fits=[r for r in free if r[2]>=w and r[3]>=h]
        if not fits:raise ValueError(k)
        x,y,*_=min(fits,key=score)
        out[k]=[x+10,y+10,W,H,box]
        nf=[]
        for a,b,c,d in free:
            if a+c<=x or b+d<=y or a>=x+w or b>=y+h:nf.append((a,b,c,d));continue
            if a<x:nf.append((a,b,x-a,d))
            if b<y:nf.append((a,b,c,y-b))
            if a+c>x+w:nf.append((x+w,b,a+c-x-w,d))
            if b+d>y+h:nf.append((a,y+h,c,b+d-y-h))
        free=[r for r in nf if not any(a<=r[0] and b<=r[1] and a+c>=r[0]+r[2] and b+d>=r[1]+r[3] and r!=(a,b,c,d) for a,b,c,d in nf)]
    print('filled',sum(w*h for x,y,w,h,box in out.values())/4096**2)
    return out
if __name__=='__main__':
    layout=pack()
    json.dump(layout,open('tmp/uv.json','w'))
    if 'layout' in sys.argv:sys.exit()
def expand(a,mask,steps=6):
    for i in range(steps):
        for sign,axis in [(1,1),(-1,1),(-1,0),(1,0)]:
            m=mask&~np.roll(mask,sign,axis)
            m[(0 if sign==1 else -1,slice(None)) if axis==0 else (slice(None),0 if sign==1 else -1)]=False
            a[m]=np.roll(a,sign,axis)[m];mask[m]=False
    return mask
def clip(a):return np.clip(a,0,1)
def filt(a,r):return arr(bitmap(a).filter(ImageFilter.GaussianBlur(r)))
def plate(k,im,rough,met):
    w,h=im.size
    a=arr(im);y,x=np.indices((h,w),dtype='f');u=x/w;v=y/h
    alpha=0*x+255;Z=x*0
    grain=noise(w,h);n=noise(w,h,4);stain=noise(w,h,22);dust=noise(w,h,1.7)
    M=x*0+met;R=x*0+rough
    border=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))
    if k in 'vs vf vb cs cf cb ts tf tb bo ty tt fl op'.split():
        mask=(a.min(2)>178)&((a.max(2)-a.min(2))<29)
        if k=='bo':mask[:,96:-96]=False
        if k=='vf':mask[148:184]=False
        if k=='vb':mask[144:183]=False
        if k=='vs':mask[176:204]=False
        if k=='ts':
            a[34:114,367:429]=arr(T.crop((584,182,646,262)))
            mask[34:114,367:429]=False
        if k=='ts':
            # remove painted straps where actual webbing crosses the headboard
            for X in [838,965,1133]:
                g=X-117
                a[155:273,g-13:g+13]=a[155:273,g+17:g+43]
        if k in ('ty','tt'):
            M[np.hypot(u-.5,v-.5)<.264]=.5
            R[np.hypot(u-.5,v-.5)<.264]=.55
        a[expand(a,mask)]=[39,32,27]
        # dust trapped along the lower rolled seam
        if k in ('vs','cs','ts','bo','op','vb','tb','cb','vf','tf','cf'):
            a*=np.interp(v,[0,.13,.7,.91,.988,1],[1.02,1,1,.93,.76,.64])[:,:,None]
        if k=='bo':
            win=(x>110)&(x<917)&(abs(x-513)>28)&(y>150)&(y<604)
            M[win]=.22;R[win]=.265;M[y>1238]=0;R[y>1238]=.89
        if k=='ts':
            R[:120,455:574]=.31;R[:164,642:992]=.83;R[157:253,640:]=.73
            M[:250,640:]=.02
        if k=='vs':
            R[75:114,394:496]=.3
        if k in ['cf','cb','cs','cr']:
            R[a[:,:,0]>a[:,:,2]*1.4]=.79
    if k in ('rock','sand'):
        if k=='rock':
            l=57;t=np.linspace(0,1,l)[None,:,None];mid=(a[:,:l]+a[:,-l:][:,::-1])*.5
            a[:,:l]=a[:,:l]*t+mid*(1-t)
            a[:,-l:]=a[:,-l:]*(1-t)+mid[:,::-1]*t
            a*=np.interp(v,[0,.16,.24,.33,.57,.69,.78,.91,1],[1,1.02,.93,.81,1,.84,.89,.72,.41])[:,:,None]
    if k=='bush':
        a[:110,:42]=255;a[:2]=255;alpha=clip((252-a[:,:,2])/72)*255
        a[expand(a,alpha<104,7)]=[114,81,54]
        a*=np.interp(v,[0,.4,.9,1],[1.05,1,.68,.31])[:,:,None]
    cols={'navy':[40,49,64],'patina':[98,68,49],'burlap':[111,97,71],'petrol':[47,70,77],'amber':[203,138,43],'iron':[78,70,64],'galv':[114,107,98],'tar':[28,25,24],'rubber':[51,45,40],'chrome':[153,147,136],'gasket':[32,29,28],'leather':[72,50,37],'grip':[36,33,31],'stitch':[152,110,65],'red':[155,38,19],'blue':[20,55,142],'bolt':[116,96,72],'trim':[87,78,69],'cable':[143,127,109],'lamp':[186,169,139],'vent':[26,25,23]}
    if k in cols:
        a=(1+.036*grain+.045*n+.056*stain+.053*dust)[:,:,None]*cols[k]
        if k in ('trim','chrome','iron','galv','petrol','amber','navy','patina','bolt'):
            # planar scrapes and localized corrosion islands
            scratches=Image.new('L',(w,h));pen=ImageDraw.Draw(scratches)
            for i in range(w*h//1800):
                X,Y=rng.random(2)*[w,h];D=rng.uniform(3,61);t=rng.normal(.08,.42)
                pen.line((X,Y,X+D,Y+D*t),int(rng.integers(25,171)),width=1)
            cut=clip(arr(scratches)/170-.08*n-.01)
            chip=clip((.46*dust+.25*grain+.39*n+.33*stain+1.05*np.exp(-border/8)-(1.26 if k!='patina' else .62))*2)
            a=a*(1-chip[:,:,None])+((1+.26*n+.18*grain)[:,:,None]*[138,85,51])*chip[:,:,None]+cut[:,:,None]*65
            M=M*(1-chip)+cut*.28;R+=chip*.17-cut*.16
            Z-=.56*chip+.28*cut
        if k in ('chrome','trim','galv','gasket','grip','stitch'):
            a*=np.interp(v,[0,.03,.063,.14,.44,.72,.88,.94,1],[.6,.82,1.52,1.12,1.01,.9,.72,1.12,.53])[:,:,None]
        if k in ('stitch','burlap','leather'):
            Z+=.19*(np.sin(x*1.8)+np.cos(y*1.69+(x//2)*pi))
            if k=='stitch':
                stitch=np.exp(-((abs(u-.5)-.4)*47)**2)*clip(1+2*np.sin(y*.308))
                Z+=stitch*1.7;a+=stitch[:,:,None]*53
                a*=clip(.5+np.minimum(x,w-x)/11)[:,:,None]
        if k in ('grip','gasket'):
            Z+=np.sin(x*.54)*.46
        if k=='cable':
            t=(x+.07*y)%(w/19)/(w/19);q=clip(np.sin(t*pi))**.46
            Z+=q*4+.47*np.sin(.61*(x-y));a*=((.45+.63*q)+.14*np.sin(.61*(x-y)))[:,:,None]
        if k in ('red','blue','lamp','bolt'):
            rad=np.hypot(u-.5,v-.5)*2
            q=np.interp(rad,[0,.4,.7,.78,.85,.90,.942,1],[1.4,1.08,.84,.64,1.13,.7,.94,.35])
            if k=='bolt':q=np.interp(rad,[0,.29,.32,.58,.64,.73,.77,.9,1],[.53,.6,1.33,1.01,1.51,.54,.82,1.19,.3]);Z+=2*q
            if k=='blue':q=np.interp(v,[0,.08,.12,.21,.73,.88,.93,1],[.5,.8,1.35,.9,.82,1.12,.56,.23])+np.sin(x*.64)*.08
            if k=='lamp':Z=np.cos(139*u)*.32+np.sin(84*v)*.32+.53*np.cos(109*rad)
            a*=q[:,:,None]
        if k=='vent':
            holes=np.hypot((x+(y//14%2)*8)%16-8,y%14-7)
            Z+=clip((holes-4)*.75)*1.5;a*=np.interp(holes,[0,4,6,7],[.29,.33,1.65,1.1])[:,:,None]
    if k=='mesh':
        L=(5*u+3*v+.5)%1-.5;Q=(5*u-3*v+.5)%1-.5
        d=np.minimum(abs(L),abs(Q));alpha=clip((.063-d)*88)*255
        Z+=np.sqrt(clip(1-(d/.065)**2))*3
        c=(76+10*n+6*grain+11*stain+18*np.cos((L+Q)*tau))*(.56+.22*Z)
        a=c[:,:,None]*[1.10,.99,.89]
    if k=='barb':
        im=Image.new('RGBA',(w,h),(77,57,41,0));pen=ImageDraw.Draw(im)
        def wire(points,r):
            for col,j,d in [((42,33,26,255),0,0),((126,98,76,255),-1,3),((179,148,111,255),-2,6)]:
                pen.line([(int(i),int(l+j)) for i,l in points],col,width=max(1,r-d))
        for row in [77,267,455]:
            for s in [-1,1]:wire([(i,row+4.2*sin(i*tau/65)*s+8*sin(tau*i/w)) for i in range(w)],9)
            for i in range(6):
                xx=w*(i+.5)/6+rng.uniform(-27,27);yy=row+8*sin(tau*xx/w)
                for j in range(-2,3):
                    d=41 if abs(j)==2 else 14
                    wire([(xx+10*j-d*.62,yy-d),(xx+10*j+d*.62,yy+d)],8)
                wire([(xx-21,yy+42),(xx+16,yy-45)],8)
        a=arr(im)[:,:,:3];alpha=arr(im)[:,:,3];a+=(n*11+grain*7)[:,:,None]
    if k=='lit':
        a=arr(P.crop((80,497,346,673)))
        q=np.hypot((u-.5)*1.25,v-.5)
        a=a*.38+clip(1.39-q*1.49)[:,:,None]*[378,263,143]
        a[(abs(u-.5)<.31)&(abs(v-.5)<.058)]=[255,255,242]
    if k=='tread':
        t=(6*v+.17*np.sin(u*8)+.14*(u>.49))%1
        q=(4*u+.09*np.cos(t*tau))%1
        d=np.minimum(np.minimum(q,1-q),np.minimum(t,1-t)*1.07)
        d+=.0024*grain+.003*n
        Z+=np.interp(d,[0,.035,.068,.099,.3],[0,.52,4.1,5.2,5.7])
        a=(np.interp(d,[0,.035,.067,.109,.17,.27],[26,29,51,72,59,53])+4*grain+3*dust+5*stain)[:,:,None]*[1.09,.98,.88]
    if k=='corrugation':
        a=a*.86+[9,7,9]
        rust=clip((.53*stain+.52*n+.28*grain+.33*dust-1.89+1.16*v**13+.5*np.exp(-y/51))*3)
        a=a*(1-rust[:,:,None])+rust[:,:,None]*((.89+.16*grain+.19*dust)[:,:,None]*[164,103,57])
        a*=(.78+.23*clip(np.minimum(v,1-v)*14))[:,:,None]
        Z-=rust*.62;R+=.21*rust;M*=1-rust
    if k=='hazard':
        margin=np.minimum(y,h-y)
        stripe=((3*u+v*.564+.002*grain+.003*n+.002*stain)%1)<.5
        a=np.where(stripe[:,:,None],arr(F)[y.astype(int)+123,628+(x%616).astype(int)],arr(F)[y.astype(int)+60,(x%620).astype(int)]).astype('f')
        a[~stripe]*=[1.06,.83,.69]
        wear=clip((.55*dust+.32*grain+.45*n+.48*stain-1.61+1.25*np.exp(-margin/21))*2.7)
        edge=np.interp(margin,[0,3,5,8,11,14,20],[.27,.58,1.4,1.12,.69,.86,1])
        a=(a*(1-wear[:,:,None])+(1+.27*grain+.17*n)[:,:,None]*[126,89,62]*wear[:,:,None])*edge[:,:,None]
        Z-=.62*wear;Z+=np.minimum(margin,7)*.54
    if k=='tr':a*=[.92,.86,.78]
    if k=='vr':a=a*.76+[9,8,7]
    if k=='cloth':a=a*.76+[20,11,9]
    if k=='cr':a=a*.79+[13,9,9]
    if k in ('rock','sand','ga','gate','ribs','post','vr','tr','cr','cloth','wood'):
        a+=grain[:,:,None]*2
    luma=a.mean(2).astype('f');low=filt(luma,3.5);mid=filt(luma,1)
    amp=(2.45 if k in ('sand','rock') else 1.37 if k in ('cs','cr','cf','cb','bo','ty','tt','wood','gate','ribs') else .86)
    # displacement sculpt in each surface's parameter plane, heights measured in texels
    Z+=(.0026*(luma-mid)+.0072*(mid-low)+.011*(low-97))*amp
    Z+=.045*grain+.076*dust+.15*n+.23*stain
    if k in ('rock','sand'):
        Z+=.14*grain+.24*n+.06*low+3.4*stain
    if k in ('bo','ts','vs','tf','vf'):Z*=np.where(R<.33,.29,1)
    if k=='bush':Z*=.43
    # tangent normal and signed curvature, horizon slope occlusion in eight directions
    Z=Z.astype('f');ty,tx=np.gradient(Z);norm=1/np.sqrt(1+tx*tx+ty*ty)
    curve=-(np.gradient(ty,axis=0)+np.gradient(tx,axis=1))
    occ=0
    for dx,dy in [(1,0),(0,1),(1,1),(1,-1)]:
        for s in (-1,1):
            horizon=0
            for j in [2,5,12,24]:
                horizon=np.maximum(horizon,(np.roll(Z,(s*j*dy,s*j*dx),(0,1))-Z)/(hypot(dx,dy)*j))
            occ+=np.arctan(horizon)
    oc=clip(1-occ*.106)
    a*=(.66+.34*oc+np.clip(curve,-.9,.9)*.082)[:,:,None]
    R+=.024*grain+.03*n+.03*stain+.1*(1-oc)+.00062*(low-luma)
    normRGB=np.stack([127.5-127.5*tx*norm,127.5+127.5*ty*norm,127.5+127.5*norm],2)
    return [bitmap(np.dstack([a,alpha])),bitmap(normRGB+.5),bitmap(np.stack([oc,clip(R),clip(M)],2)*255)],Z
def add(im,t,x,y):
    im.paste(Image.fromarray(np.pad(np.asarray(t),((10,10),(10,10),(0,0)),'edge')),(x-10,y-10))
if __name__=='__main__':
    # Preserve the established sandstone silhouette. This first swatch is
    # the registered displacement driver used by both high and game cages.
    x,y,w,h,_=layout['rock']
    _,z=plate('rock',swatches['rock'][0],*swatches['rock'][2:])
    Z=np.zeros((4096,4096),'f')
    Z[y:y+h,x:x+w]=z
    np.save('tmp/sculpt',Z)
