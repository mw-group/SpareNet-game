"""Crop the four original paintings into edge-padded trims. Run by make.py."""
from PIL import Image
import numpy as np
import json

tiles={}
out=np.zeros((1024,1024,3), np.uint8)
src={name:Image.open('paint/'+name+'.png').convert('RGB') for name in ['plate','home','rails','cloth']}
def tile(name,source,crop,rect,mean,contrast=1,chroma=.78,heat=0):
    x,y,w,h=rect
    b=6
    tiles[name]=[x+b+.5,y+b+.5,w-2*b-1,h-2*b-1]
    im=src[source].crop(crop).resize((w-2*b,h-2*b),Image.Resampling.LANCZOS)
    rgb=np.array(im,dtype=float)
    val=rgb.mean(axis=2,keepdims=True)
    ink=(val-val.mean())*contrast+mean
    result=ink+(rgb-val)*chroma
    if heat: result+=[heat,0,-heat]
    padded=np.pad(np.clip(result,20,241).round().astype(np.uint8),((b,b),(b,b),(0,0)),mode='edge')
    assert not out[y:y+h,x:x+w].any(),name
    out[y:y+h,x:x+w]=padded

tile('lid','plate',(2,2,625,625),(0,0,256,256),86,1.17)
tile('gasket','plate',(630,2,1252,625),(256,0,256,256),84,1.1)
for i,(a,b) in enumerate([(3,195),(205,399),(407,602)]):
    tile('step'+str(i),'rails',(4,a,1250,b),(0,256+i*96,512,96),95,1.12)
for i,(name,a,b,mean) in enumerate([
    ('stud',613,697,83),('rust',704,789,89),('rail',797,871,98),
    ('rail2',882,964,90),('black',974,1058,70),
    ('tear',1066,1151,115),('flake',1158,1247,83)]):
    tile(name,'rails',(6,a,1247,b),(0,544+i*48,512,48),mean,1.14,1 if name=='rust' else .81)
tile('iron','plate',(634,634,1241,990),(0,880,256,144),161,.92)
tile('oxide','plate',(10,673,620,1040),(256,880,256,144),71,1.14,1)
tile('bed','home',(2,1,1252,416),(512,0,512,224),123,1.02)
tile('straw','home',(2,417,1252,830),(512,224,512,208),122,1.08)
tile('rug','home',(2,832,1252,1251),(512,432,368,256),72,1.03,.48)
tile('wood','home',(191,8,346,139),(880,432,144,112),90,1.13)
tile('leaf','plate',(830,934,1160,1100),(880,544,144,72),87,.88,.28,1)
tile('petal','cloth',(672,873,1207,1120),(880,616,144,72),213,1.18,.8,6)
for n,x,y,w,h,crop,mean,con in [
    ('rag',512,688,224,112,(1,3,625,416),169,1.02),
    ('coat',736,688,224,112,(628,0,1253,416),166,1.09),
    ('quilt',512,800,224,112,(1,419,625,833),169,1.18),
    ('roll',736,800,112,112,(630,419,1253,833),170,1),
    ('sleeve',848,800,112,224,(109,836,485,1254),172,1.04),
    ('linen',512,912,224,112,(630,836,1253,1253),170,1.18),
    ('fold',736,912,112,112,(9,62,314,390),166,1.04),
    ('hem',960,688,64,336,(649,840,732,1252),168,1.07)]:
    tile(n,'cloth',crop,(x,y,w,h),mean,con,0)
assert out.min()>0
Image.fromarray(out).save('paint/set.jpg',quality=97,subsampling=0,optimize=True)
json.dump(tiles,open('paint/trims.json','w'),indent=2)

