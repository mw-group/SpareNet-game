"""Paint and gutter the common yard texture. Coordinates in the two source plates are also the registration marks for the meshes."""
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
import json, numpy as np
from math import *
rng=np.random.default_rng(770)
def arr(im):return np.asarray(im).astype(float)
def bitmap(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def noise(w,h,s=1):
    return arr(Image.fromarray(rng.normal(size=(max(2,round(h/s)),max(2,round(w/s)))).astype('float32')).resize((w,h),3))
def fill(a,mask,n=20):
    for i in range(n):
        if not mask.any():break
        for d,axis in [(1,1),(-1,1),(-1,0),(1,0)]:
            m=mask&~np.roll(mask,d,axis)
            m[(0 if d==1 else -1,slice(None)) if axis==0 else (slice(None),0 if d==1 else -1)]=False
            a[m]=np.roll(a,d,axis)[m];mask[m]=False
    return a
C,P=[Image.open(f+'.png').convert('RGB') for f in ('concept','surfaces')]
out=Image.new('RGBA',(1024,1024),(45,39,36,255))
layout={}
def put(k,x,y,w,h,im,box=None,sharp=True):
    im=im.resize((w,h),Image.Resampling.LANCZOS)
    if sharp and im.mode=='RGB':im=im.filter(ImageFilter.UnsharpMask(1.05,89,3))
    out.paste(Image.fromarray(np.pad(np.asarray(im.convert('RGBA')),((5,5),(5,5),(0,0)),'edge')),(x-5,y-5))
    layout[k]=[x,y,w,h,box or [0,0,1,1]]
def art(k,x,y,w,h,box,src=C,bg=True):
    a=arr(src.crop(box));H,W=a.shape[:2]
    if bg:
        # isolate studio backdrop, preserve ivory reflective belt
        if src==C:
            mask=(a[:,:,2]>156)&(a[:,:,1]>165)&(a[:,:,0]>170)&((a[:,:,0]-a[:,:,2])<53)
            if k in ['vs','vf','vb']:mask[159-box[1]:189-box[1]]=False
            if k in ['cs','cf','cb']: # hollow car
                mask[764-box[1]:828-box[1]] = False
                m=(a[:,:,2]>135)&(a[:,:,0]>169)&(np.arange(H)[:,None]+box[1]<829)&(np.arange(H)[:,None]+box[1]>765)
                a[m]=[28,25,23]
            if k=='tf':mask[28:78,73:]=False
            if k=='ts':mask[25:80,240:329]=False
        else:mask=a.min(2)>231
        a=fill(a,mask,12)
        a[mask]=[37,32,30]
    if k=='ts':
        # extend painted A-pillar around glass
        a[414-386:460-386,596-397:630-397]=arr(C.crop((675,506,709,552)))
    if k=='ty':
        iy,ix=np.indices((H,W))
        r=np.hypot(ix-71,iy-71)
        a[r>69]=[42,37,34]
        a*=np.clip(1.-(iy-60)*.003,.72,1.06)[:,:,None]
    if k=='ts':
        # Replace the cab's cast of the outside white world with cool glass.
        m=(np.arange(H)[:,None]+386<467)&(np.arange(H)[:,None]+386>416)&(np.arange(W)[None,:]+397>632)&(np.arange(W)[None,:]+397<724)&(a[:,:,2]>100)
        a[m]=a[m]*[.49,.63,.75]
    if k=='tf':
        m=(np.arange(H)[:,None]+388<464)&(np.arange(H)[:,None]+388>416)&(np.arange(W)[None,:]+34>110)&(a[:,:,2]>97)
        a[m]=a[m]*[.61,.75,.84]
    put(k,x,y,w,h,bitmap(a),box)
art('vs',5,5,524,188,(424,32,1146,296))
art('vf',539,5,103,188,(56,37,194,291))
art('vb',652,5,105,188,(1210,37,1358,293))
art('ty',767,5,142,142,(460,227,602,369))
art('ts',5,203,548,181,(397,386,1180,645))
art('tf',563,203,112,181,(34,388,192,645))
art('tb',685,203,108,181,(1210,390,1365,644))
art('op',803,203,116,181,(450,473,629,750),P)
art('cs',5,394,520,147,(377,748,1163,968))
art('cf',535,394,118,147,(14,748,185,966))
art('cb',663,394,114,147,(1186,748,1350,966))
art('bo',5,551,226,300,(43,11,388,437),P)
art('ga',241,809,206,42,(505,210,775,250),P)
# Three complete flutes in the common pressed-sheet panel.
a=arr(P.crop((549,265,641,382)).resize((206,248),1))
# Keep the oxidation discontinuous instead of making a horizontal bar at each mirrored edge.
a[:18]=a[36:18:-1]
a[-18:]=a[-38:-20]
a+=(noise(206,248)*4+noise(206,248,3)*3)[:,:,None]
put('ribs',241,551,206,248,bitmap(a))
art('post',101,10,20,62,(456,26,486,430),P)
art('fl',457,551,210,170,(62,462,376,714),P)
# open sage, bleed twig colour well into transparent pixels for mip maps
a=arr(P.crop((952,441,1516,760)))
a[:117,:24]=255
al=np.clip((249-a[:,:,2])/100,0,1)
a=fill(a,al<.54,10)
a[a.min(2)>209]=[123,93,61]
a=np.concatenate([a,255*al[:,:,None]],2)
im=bitmap(a)
a=np.stack([arr(c.resize((342,170),1)) for c in im.split()],2)
a[:,:,3]=np.clip(a[:,:,3]*1.74,0,255)
put('bush',677,551,342,170,bitmap(a))
# stratum photographic swath, grade the shadow under the undercut
a=arr(P.crop((275,767,1317,984)))
top=np.argmax(a.min(2)<213,axis=0)+4
y,x=np.indices((158,545));x=(x*1042/545).astype(int)
a=a[(top[x]+(216-top[x])*y/158).astype(int),x]
a*=np.interp(y,[0,15,92,132,157],[1.06,1,.88,.72,.37])[:,:,None]
# crossfade the rock swath at the fracture on the narrow end
edge=48
left=a[:,:edge].copy();right=a[:,-edge:].copy()
t=np.linspace(0,1,edge)[None,:,None]
mix=left*t+right*(1-t)
a=np.concatenate([mix,a[:,edge:-edge]],1)
a=np.roll(a,-edge//2,axis=1)
put('rock',5,861,545,158,bitmap(a))
# alternating tread blocks with warm sand in grooves
y,x=np.indices((142,100))
t=(y+4*np.sin((x-50)/12)+np.where(x>50,6,0))%23.66
u=(x+np.cos(t*.27)*3+12.5)%25
s=np.minimum(np.minimum(u,25-u),np.minimum(t,23.66-t)*.8)
v=np.interp(s,[0,1,2,3,5,12],[19,25,74,64,55,46])+noise(100,142)*5+noise(100,142,8)*5
v*=np.interp(x,[0,10,50,90,99],[.67,1,.85,1,.67])
put('tread',919,5,100,142,bitmap(v[:,:,None]*[1.1,.94,.83]))
# chamfered gunmetal trim
y,x=np.indices((36,252))
v=np.interp(y,[0,2,4,5,8,29,31,33,35],[39,119,146,91,65,49,36,72,32])+noise(252,36)*6+noise(252,36,12)*6
sn=noise(252,36,1.8)
v[sn>1.64]+=61
put('trim',767,157,252,36,bitmap(v[:,:,None]*[1.11,.99,.93]))
# narrow gradients for turned or rolled stock. u spans circumference, v along its axis
def strip(k,y,col,axis=False):
    w,h=90,22
    z,x=np.indices((h,w))
    q=np.interp(x/w,[0,.18,.23,.36,.6,.83,.95,1],[.66,.92,1.38,1.08,.87,.56,.64,.66])
    if axis:q=np.interp(z/h,[0,.09,.16,.27,.83,1],[.48,1.28,1.08,.91,.56,.37])
    a=q[:,:,None]*col+(noise(w,h,1)*4+noise(w,h,6)*4)[:,:,None]
    if k=='tar':a=a*.38+np.array([11,10,9])
    elif k=='iron':a=a*.84+np.array([14,14,14])
    else:a[noise(w,h,1.6)>1.75]=[154,109,74]
    put(k,929,y,w,h,bitmap(a))
strip('iron',203,[87,78,72]);strip('tar',235,[32,28,27]);strip('amber',267,[214,149,51])
strip('petrol',299,[62,78,82]);strip('blue',331,[41,66,147]);strip('red',363,[160,44,23],True)
def roof(k,x,y,w,h,base):
    v,u=np.indices((h,w))
    a=arr(C.crop(base).resize((w,h),3))
    if k=='cr':
        # car roof also stained and flaked through
        a=np.where((noise(w,h,14)+noise(w,h,3)*.48>.16)[:,:,None],a*.71+[44,9,0],a)
    a+=(noise(w,h)*6+noise(w,h,4)*4+noise(w,h,22)*5)[:,:,None]
    d=np.minimum(np.minimum(v,h-1-v),np.minimum(u,w-1-u))
    a*=np.interp(d,[0,1,2,3,6,16,55],[.73,1.24,1,.68,.92,1,1.03])[:,:,None]
    if k=='vr':
        for yy in range(18,h-14,28):
            a[yy:yy+6,24:-24]*=np.array([.65,1.38,1.12,1.11,1.02,.64])[:,None,None]
    m=(noise(w,h,1.7)*.77+noise(w,h,6)*.36-d*.032>.94)
    a[m]=a[m]*.35+[85,57,41]
    put(k,x,y,w,h,bitmap(a))
roof('vr',787,394,232,147,(758,61,889,157))
roof('tr',560,861,218,158,(656,503,720,577))
roof('cr',788,861,231,158,(657,843,733,914))
def mask_image(a):
    a=np.stack([arr(c.resize((W,H),1)) for c in a.split()],2)
    return bitmap(a)
# alternating unders and overs in the chain link
W,H=212,120
f=4;yy,xx=np.indices((H*f,W*f))
l=(xx/W/f*5+yy/H/f*3)%1;r=(xx/W/f*5-yy/H/f*3)%1
d=np.minimum(np.minimum(l,1-l),np.minimum(r,1-r))
c=96+42*np.sin((l+r)*pi*2)+noise(W*f,H*f,6)*12
rgba=np.dstack([c*1.06,c,c*.94,np.clip((.080-d)*86,0,1)*255])
put('mesh',457,731,W,H,mask_image(bitmap(rgba)))
# bent two-strand armoured wire
W,H=340,120
im=Image.new('RGBA',(W*f,H*f),(81,67,57,0));draw=ImageDraw.Draw(im)
def wire(path,w,color):
    draw.line([(round(x*f),round(y*f)) for x,y in path],fill=(*color,255),width=round(w*f))
for base in [21,61,100]:
    for sign in (-1,1):
        path=[(x,base+sin(x*pi/9)*1.2*sign+sin(x*pi/170)*2.4) for x in range(W+1)]
        wire(path,2.9,(47,39,33));wire([(x,y-.8) for x,y in path],.95,(169,133,96))
    for i in range(5):
        x=25+i*68+rng.uniform(-13,13);y=base+sin(x*pi/170)*2.4
        for j in range(-2,3):
            d=11 if abs(j)==2 else 4
            path=[(x+j*2.2-d*.59,y-d),(x+j*2.2+d*.59,y+d)]
            wire(path,2.5,(51,37,27));wire([(a+.6,b) for a,b in path],.7,(159,114,73))
        wire([(x+4,y-13),(x-4,y+13)],2.3,(44,34,29))
put('barb',679,731,W,H,mask_image(im))
# reserve the empty sky over the armoured hood for a glowing fluted Fresnel
a=arr(P.crop((85,503,353,675)).resize((79,51),1))
y,x=np.indices((51,79));v=np.hypot((x-39)/48,(y-25)/29)
a=a*.42+np.array([372,271,172])*np.clip((1.28-v*.79),.13,1.35)[:,:,None]
a[22:29,15:-15]=[255,255,248]
put('lit',11,11,79,51,bitmap(a))
out.save('tmp/yard.png' ,compress_level=7)
json.dump(layout,open('tmp/uv.json','w'))
