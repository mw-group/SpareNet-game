"""Pack the four original full bleed paintings and bake the trim layouts.
Coordinates in the trim book are measured from the JPEG's upper left corner.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import json
ROOT=Path(__file__).resolve().parent
T=ROOT/'tmp'
T.mkdir(exist_ok=True)
source={n:Image.open(ROOT/'paint'/(n+'.png')).convert('RGB') for n in ('door','glass','lead','timber')}
book={}
atlas=np.full((1024,1024,3),[52,48,45],np.uint8)
taken=np.zeros((1024,1024),bool)
def patch(n,crop,w,h,lum=1.0,chrome=.65,flip=False,rot=False):
    o=source[n].crop(crop)
    if rot: o=o.transpose(Image.Transpose.ROTATE_270)
    a=np.array(o.resize((w,h),Image.Resampling.LANCZOS),np.float32)
    v=a.mean(axis=2,keepdims=True)
    a=26+(v-26)*lum+(a-v)*chrome
    a=np.maximum([29,27,25],a)
    if flip:a=a[:,::-1]
    return a
def put(n,x,y,a):
    h,w,_=a.shape
    assert not taken[y-8:y+h+8,x-8:x+w+8].any(),n
    taken[y-8:y+h+8,x-8:x+w+8]=True
    atlas[y-8:y+h+8,x-8:x+w+8]=np.pad(np.clip(a,0,255).astype('uint8'),((8,8),(8,8),(0,0)),mode='edge')
    book[n]=[x,y,w,h]
    print(n, w,h, round(a.mean(),1))
put('casts',8,8,patch('lead',(0,395,1024,1536),432,432,1.02))
put('door',456,8,patch('door',(0,0,1254,1254),356,320,1.084))
def slates(w,cap,edge):
    return np.vstack([patch('timber',(3,628,1251,931),w,cap,1.18),
                      patch('timber',(3,791,1251,950),w,edge,.75)])
put('slate',456,344,slates(356,54,42))
bars=[(0,0,1024,198),(0,198,1024,392)]
for i,crop in enumerate([(0,0,1254,324),(0,324,1254,625)]):
    pole=patch('timber',crop,86,473,[1.21,.96][i],.53,rot=True)
    metal=patch('lead',(35+170*i,0,518+170*i,198),86,23,1.1,.55,flip=i)
    put('split' if not i else 'post',828+i*102,8,np.vstack((pole,metal)))
# Trim strips of lead cames preserve corner heads even where the jambs change width.
def glass(i,w,h,dx,dy,light=1,sat=.91):
    a=np.empty((h,w,3),float)
    S=[0,52,972,1024]
    V=[0,48,464,512]
    X=[0,dx,w-dx,w]
    Y=[0,dy,h-dy,h]
    for j in range(3):
        for k in range(3):
            cell= j==k==1
            a[Y[j]:Y[j+1],X[k]:X[k+1]]=patch('glass',(S[k],V[j]+512*i,S[k+1],V[j+1]+512*i),
                X[k+1]-X[k],Y[j+1]-Y[j],light if cell else .99, sat if cell else .42)
    return a
for i,n in enumerate(('clean','dust','dead')):
    put(n,8+273*i,456,glass(i,257,172,13,13,[1.045,1.14,.59][i],[.89,.98,.26][i]))
board=patch('timber',(0,945,1254,1254),180,63,.965)
gap=patch('timber',(2,210,1251,321),180,20,.55)
for x in (0,140):
    gap[:,x:x+40]=patch('timber',(107,952,184,1047),40,20,1)
put('sign',836,520,np.vstack((patch('timber',(0,324,1254,625),180,25,.9),gap,board)))
# The end grain of the nine castings is sampled both by the long and the reduced profile.
face=np.zeros((192,384,3),float)
for j in range(3):
    for k in range(5):
        x,y=round(k*76.8),64*j
        f=(k+2*j)%2
        start=(k*411+j*215)%704
        lo,hi=bars[f][1::2]
        p=patch('lead',(start,lo,start+320,hi),round((k+1)*76.8)-x,64,1.02+.08*np.sin(j*4+k*12),.46,flip=(j+k)%3==1)
        # Feather the cast shadow from the neighbouring bars into the painted iron.
        v,u=np.mgrid[0:64,0:p.shape[1]]
        d=np.minimum(u,p.shape[1]-1-u)
        occl=np.minimum(1,.12+d/8+.075*np.sin(v*.24))
        if abs(k-2)<j: occl=occl*np.minimum(1,.31+v/25)
        face[y:y+64,x:x+p.shape[1]]=27+(p-27)*occl[...,None]
put('ends',8,644,face)
put('ingot',8,852,np.vstack([patch('lead',c,384,82,l,.45) for c,l in zip(bars,(1.14,.83))]))
# Keep the wipe unique to the clean pavement light.
light=glass(0,344,225,32,29,.99,.77)
light[29:196,223:312]=patch('glass',(64,54,345,450),89,167,.95,.77)[::-1,::-1]
put('window',408,644,np.vstack((patch('timber',(3,791,1251,950),344,32,.75),light)))
put('oak',408,917,patch('timber',(0,324,1254,627),344,99,1.08,.6))
metal=[]
for i in range(3):
    s=(i*189)%391
    p=patch('lead',(s,0 if i%2 else 198,s+630,198 if i%2 else 392),248,68,[1.12,.88,.835][i],.52,flip=i==1)
    metal.append(p)
    if i!=2:
        d=patch('lead',(110,10,917,157),248,78,1.31,.4,flip=i==1)
        d=27+(d-27)*np.linspace(.45,1,78)[:,None,None]
        metal.append(d)
put('steps',768,644,np.vstack(metal))
# 360px for step profile. The hardware takes its colour from the already painted straps.
Image.fromarray(atlas).save(T/'set.jpg',quality=97,subsampling=0,optimize=True)
(T/'book.json').write_text(json.dumps(book,indent=1))
print('Packed',sum(v[2]*v[3] for v in book.values())/1024**2)
