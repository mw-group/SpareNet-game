"""Bakes the set trims, pigment values, contact shadows and edge wear from
the four source paintings. Run with local Python and Pillow."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from layout import T,bowls,B
from math import *
def grid(w,h):
    y,x=np.mgrid[0:h,0:w]
    return (x+.5)/w,(y+.5)/h
def clamp(a):
    return np.clip(a,0,1)
def paper(a):
    k=clamp((a-22)/155)
    return np.stack([a+2+k*4,a-3*k,a-2-10*k],2)
def gray(im):
    return np.asarray(im.convert('L'),float)
def img(a):
    return Image.fromarray(np.clip(np.rint(a),0,255).astype('uint8'))
def scale(im,w,h):
    return im.resize((w,h),Image.Resampling.LANCZOS)
def get(key):
    x,y,r,b=T[key]
    return r-x,b-y
tex=Image.new('RGB',(1024,1024),(148,140,131))
def save(key,a):
    x,y,r,b=T[key]
    if type(a)==np.ndarray:
        if a.ndim==2:a=paper(a)
        a=img(a)
    a=scale(a,r-x,b-y)
    tex.paste(Image.fromarray(np.pad(np.asarray(a),((5,5),(5,5),(0,0)),mode='edge')),(x-5,y-5))
def src(key):
    return Image.open('paint/'+key+'.png').convert('RGB')
W,P,F,I=map(src,['wall','pale','wood','iron'])
pale=P.crop((2,1,1252,671))
rivet=P.crop((0,1145,1254,1253))
lead=P.crop((0,936,1254,1038))
cord=P.crop((0,840,1254,933))
indigo=P.crop((0,1042,1254,1140))
ash=P.crop((0,679,1254,838))
def band(i):
    a=[0,212,418,628,838,1046,1254]
    return F.crop((6,a[i],1247,a[i+1]))
# Soften repetitive light patches a little with a second offset wash.
w,h=get('wall')
wall=gray(W)
st=np.zeros_like(wall)
for i,(a,b) in enumerate(zip([0,250,500,750,1002],[250,500,750,1002,1254])):
    layer=wall[a:b].copy()
    layer[:4]=np.minimum(layer[:4],58)
    layer[:,-4:]=np.minimum(layer[:,-4:],68)
    if i in (1,3):layer=np.roll(layer,[0,201,0,-171,0][i],1)
    # avoid a vertical seam at the tile join
    shift=[178,105,-347,298,416][i]
    layer=np.roll(layer,shift,1)
    low=gray(scale(scale(img(np.roll(layer,180,1)),22,11),1254,len(layer)))
    layer=layer*.80+low*.2-19
    layer=np.maximum(layer,65)
    layer[:5]=np.minimum(layer[:5],57)
    layer[:,0:26]=layer[:,0:26]*(np.arange(26)/26)+layer[:, -1:]*(1-np.arange(26)/26)
    st[a:b]=layer
# Under the shallow horizontal return, an ink pool and a scraped rim
st[209:244]=gray(scale(lead,1254,35))*.64+72
st[244:255]*=.55
st[255:286]*=np.linspace(.65,1,31)[:,None]
save('wall',st)
print('wall mean',st.mean())
w,h=get('infill')
x,y=grid(w,h)
a=gray(scale(W.crop((4,0,619,1001)),w,h))
a=a*.72-6
a-=40*clamp(1-y*6)+22*clamp(1-x*8)+10*clamp(10*x-9)
a+=16*clamp(y*14-13)
save('infill',np.maximum(a,62))
for key in ('lit','dressed'):
    w,h=get(key)
    a=np.zeros((h,w))
    for j in range(8):
        u=[40,449,79,712,213,871,448,12][j]
        l=[0,750,500,0,1001,250,751,500][j]
        stone=gray(scale(W.crop((u,l,u+364,l+250)),h,114))
        stone[:4]*=.61
        stone[-2:]*=.73
        if j%2:stone=stone[:,::-1]
        a[:,114*j:114*(j+1)]=stone.T
    a[:,912:]=a[:,908:912]
    xx,yy=grid(w,h)
    if key=='lit': a=126+.54*a+yy*14
    else:
        a=a*1.03-18
        a[:4]*=.60
        a[3:7]+=30
        a[-6:]*=.53
    save(key,a)
save('ledge',gray(scale(pale,(344),66))*.90-6)
save('lead',gray(lead))
save('rivet',gray(rivet))
save('line',gray(cord.rotate(90,expand=1))*.84-4)
# Forge pigment. Match the two ends of the vertical wash for stacking.
w,h=get('steel')
a=gray(scale(I.transpose(Image.Transpose.TRANSPOSE),w,h))
x,y=grid(w,h)
blend=clamp(1-x*18)
a=a*(1-blend)+a[:,-1:]*blend
a=a*.92+6
a[0:6]=a[0:6]*.5+54
scratch=gray(scale(band(4),w,6))
a[0:6]+=np.minimum(scratch,scratch[:,::-1])*.30-20
a[7:13]=a[7:13]*.92+8
a[14:23]=a[14:23]*.8
save('steel',a)
def fit(k,R):
    return gray(scale(R,*get(k)))
def insert(a,r,s,o,src):
    a[:,r:s]=gray(scale(src,s-r,len(a)))*o
def ironband(a,pos,width):
    t=int(pos*a.shape[1]-width*.5)
    metal=gray(scale(rivet.crop((2,2,160,107)).transpose(Image.Transpose.TRANSPOSE),width,len(a)))
    a[:,t-3:t+width+4]*=.47
    a[:,t:t+width]=metal
    a[:,t]+=46
    a[:,t+width-1]+=18
    a[:3,t:t+width]+=60
a=fit('lintel',band(0))
for t in (.056,.944):ironband(a,t,23)
# Shallow carved whippletree with tapered cheeks, lozenge pivot and ferrules
q=4; mask=Image.new('L',(520*q,52*q))
def shape(poly,n):
    ImageDraw.Draw(mask).polygon([(int(u*q),int(v*q)) for u,v in poly],n)
for d in (-1,1):
    def detail(p,n):
        shape([(260+d*u,26+v) for u,v in p],n)
    detail([(3,-7),(22,-6),(76,-3),(92,0),(76,4),(23,6),(3,8)],115)
    detail([(4,-6),(22,-5),(76,-2),(90,0),(3,1)],217)
    detail([(58,-7),(65,-6),(65,5),(61,8),(57,4)],147)
    detail([(59,-6),(63,-6),(63,1),(59,4)],237)
    detail([(0,-15),(14,0),(0,16)],150 if d==1 else 103)
    detail([(0,-15),(14,0),(0,2)],244 if d==1 else 211)
shadow=np.array(mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4)).resize((520,52)))
a*=1-.75*clamp(np.roll(shadow,3,0)/92)
m=gray(scale(mask,520,52))
a=np.where(m>22,m*.93+a*.17,a)
save('lintel',a)
for key,i,k,c in [('post',2,.93,5),('sun',1,1.04,33),('shade',3,.57,9)]:
    a=fit(key,band(i))*k+c
    if key=='post':
        a[:,:50]*=.6
        a[:,49:52]+=61
        a[:,-25:]*=np.linspace(1,.46,25)
        a[:,52:56]*=.42
    save(key,a)
for key,i in [('push',4),('pushup',5)]:
    w,h=get(key)
    a=fit(key,band(i))
    a[:,int(w*.73):]+=np.linspace(0,33,w-int(w*.73))
    if i==5:a=a*.97+27
    s=int(w*.094)
    insert(a,0,s,1,rivet.crop((0,0,165,106)))
    a[:,s:s+4]*=.4
    a[:,s-3:s]+=61
    r=round(w*.322)
    t=round(w*.488)
    a[:,r-4:t+5]*=.49
    # Bias-cut wraps with a broad folded selvedge and a thin ragged lip
    a=paper(a)
    v=gray(scale(indigo.crop((60,0,642,98)),h*2,t-r))
    v=(v-60)*.85+(64 if i==5 else 53)
    for j in range(t-r):
        k=j*3//5
        a[:,j+r]=np.stack([v[j,k:k+h]+1,v[j,k:k+h]+10,v[j,k:k+h]+25],1)*(.65 if j in (0,11,30,t-r-1) else 1)
    save(key,a)
w,h=get('desk')
x,y=grid(w,h)
top=np.vstack([gray(scale(band(i).crop((40,6,1200,200)),w,j)) for i,j in [(0,39),(2,42),(3,44),(1,41),(0,42)]])*.7+43
for u,v,r in bowls:
    d=np.hypot((x-.5)*2.8-u,(.5-y)*2-v)/r
    top*=1-.8*clamp(1.35-d)**1.5
u,v,l,k,t=B
X=(x-.5)*2.8-u; Y=(.5-y)*2-v
top*=1-.74*clamp(2.2-np.maximum(abs(X*cos(t)+Y*sin(t))*2/l,abs(-X*sin(t)+Y*cos(t))*2/k)*1.8)
top[:4]+=42;top[-4:]+=30;top[:,0:4]+=25;top[:,-4:]+=24
save('desk',top)
overlay=top.copy()
def blit(a,mask,u,v):
    overlay[mask]=a[(clamp(v[mask])*(a.shape[0]-1)).astype(int),(clamp(u[mask])*(a.shape[1]-1)).astype(int)]
blit(fit('book',pale),(abs(X*cos(t)+Y*sin(t))<l*.5)&(abs(-X*sin(t)+Y*cos(t))<k*.5),.5+(X*cos(t)+Y*sin(t))/l,.5+(-X*sin(t)+Y*cos(t))/k)
for u,v,r in bowls:
    X=((x-.5)*2.8-u)/r;Y=((y-.5)*2+v)/r
    overlay=np.where(X*X+Y*Y<.96,np.where(X*X+Y*Y>.55,212,137+Y*55),overlay)
save('distant',overlay)
save('ironboot',gray(rivet.crop((9,0,151,106))))
save('pearl',gray(pale.transpose(Image.Transpose.TRANSPOSE))*.93)
def rr(k):
    w,h=get(k)
    x,y=grid(w,h)
    a=fit(k,pale)
    return a,x*2-1,y*2-1,np.hypot(x-.5,y-.5)*2
a,x,y,r=rr('disk')
r2=r+(a-210)*.00023
s=a*.94+5
s-=clamp((r2-.887)*15)*47
s+=clamp(1-abs(r2-.912)*97)*42
s-=clamp(1-abs(r2-.88)*90)*55
s-=clamp(1-abs(r2-.39)*44)*28
s+=clamp(1-abs(r2-.37)*93)*31
s=np.where(r2<.355,26+a*.057,s)
s=np.where(r2<.295,58+70*clamp(.35+y*2.9)+.46*(a-150),s)
s+=clamp(1-abs(r2-.268)*55)*clamp(x*6+y*7)*135
save('disk',s)
for k in ['bowl','well','fresh']:
    a,x,y,r=rr(k)
    if k=='bowl':
        z=a*.66+21+y*46
        z-=41*clamp(1-abs(r-.5)*4)
        z=np.where(r>.73,a+8,z)
        z=np.where(r>.92,43,z)
    else:
        z=29+(a-170)*.18+clamp(.1+y)*42
        z=np.where((r>.68)&(y>.24),a,z)
        if k=='fresh':z=np.where(r>.69,a*1.1,z)
        else:z=np.where(r>.835,94+.4*(a-165)+y*42,z)
    save(k,z)
save('paper',gray(pale)*1.08)
chip=gray(ash.crop((420,0,710,162)))*.94+21
save('spall',chip)
dust=gray(scale(img(chip),82,69))
x,y=grid(82,69)
edge=abs((y-.53)+(x-.5)*.26)
dust=np.where((edge<.073)&(x>.245)&(x<.79),np.where(x<.37,127,54),dust)
save('tailings',dust)
for k in ['cut','old']:
    a=fit(k,band(0).transpose(Image.Transpose.TRANSPOSE))*.15+21
    a[:,:4]*=.7
    if k=='cut':
        a[:,15:]=fit(k,pale)[:,15:]*1.12
        a[-7:]=213
    save(k,a)
a=fit('crock',lead)
x,y=grid(*get('crock'))
a=a*.86+5-40*y
a[:4]+=68
a[4:10]+=29
save('crock',a)
a=fit('book',pale)
x,y=grid(*get('book'))
a+=np.sin(2*pi*x)**2*20-94*clamp(1-abs(x-.5)*12)
a[np.minimum.reduce([x,y,1-x,1-y])<.045]*=.32
save('book',a)
tex.save('paint/set.jpg',quality=97,subsampling=0)
