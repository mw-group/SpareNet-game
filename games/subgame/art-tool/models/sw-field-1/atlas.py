"""Bake the swatch layout from the five orthographic paintings. Coordinates in art pixels, top down."""
import numpy as np
from PIL import Image
import json
src={}
def load(n):
    src[n]=Image.open('paint/'+n+'.png').convert('L')
for n in ['joinery','fall','wall','linen','rope']: load(n)
out=np.zeros((1024,1024),np.float32)
trims={}
def patch(k,box,n,crop=None,low=28,high=222,rim=0,shade=0):
    x,y,X,Y=box
    w,h=X-x-10,Y-y-10
    trims[k]=(x+5.5,y+5.5,X-5.5,Y-5.5)
    pic=src[n]
    if k=='dial':
        # Turn the short hand to 10 o'clock by using the lower-left sector mirrored vertically.
        pic=pic.copy()
        pic.paste(pic.crop((1079,72,1259,475)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),(1079,72))
    if crop:
        if len(crop)==8: pic=pic.transform((w*3,h*3),Image.Transform.QUAD,crop,Image.Resampling.BICUBIC)
        else: pic=pic.crop(crop)
    a=np.asarray(pic.resize((w,h),Image.Resampling.LANCZOS),dtype=float)
    v,u=np.mgrid[0:h,0:w]
    d=np.minimum.reduce([u,w-1-u,v,h-1-v])
    a=low+(high-low)*np.clip((a-27)/215,0,1)
    if k=='fall': a+=.00285*(a-26)*(222-a)
    if k=='seat': a+=np.sin(np.pi*v/h)*np.sin(np.pi*u/w)*56
    if shade: a-=(a-29)*shade*(v/(h-1))**2
    if rim:
        # Occlusion at the meeting edges of adjacent timbers
        a-=(a-26)*np.clip(1-(d+.15)/rim,0,1)**1.45
    out[y:Y,x:X]=np.pad(a,5,mode='edge')
    return a
fall=patch('fall',(0,0,480,360),'fall',None,26,213,8)
print('mass luma',fall.mean())
patch('leaf',(480,0,640,360),'joinery',(0,0,508,1024),25,221,4,.27)
patch('cup',(640,0,816,360),'joinery',(510,0,1027,1024),26,227,3,.15)
patch('dial',(816,0,920,104),'wall',(1025,4,1536,527),25,228,2)
patch('case',(816,104,920,278),'wall',(1052,523,1509,1014),27,206,3,.16)
patch('ball',(158,880,226,944),'rope',(384,248,631,450),27,233)
patch('knob',(158,944,226,1001),'wall',(1370,718,1411,761),50,229)
patch('ink',(158,1001,226,1024),'fall',(472,490,582,511),24,45)

patch('leg',(977,0,1024,202),'rope',(404,451,619,1251),26,189,2,.24)
patch('seat',(920,202,1024,296),'joinery',(1034,285,1194,607),33,217,12,.05)
patch('seatlip',(920,296,1024,330),'joinery',(157,574,397,636),20,200,3)
patch('sill',(920,330,1024,360),'joinery',(541,50,734,97),27,208,1)
patch('blanket',(0,360,226,680),'linen',(2,0,717,540),46,229,3,.04)
patch('hang',(226,360,534,454),'linen',(0,545,719,1084),36,216,2,.12)
patch('pillow',(226,454,402,552),'linen',(733,545,1447,1080),33,233,2)
patch('crest',(402,454,534,552),'fall',(873,386,1003,815,1445,682,1397,208),24,194,3,.14)
patch('arch',(226,552,534,680),'fall',(770,0,691,362,1292,301,1353,1),25,215,3,.15)
patch('paper',(534,360,694,680),'wall',(516,0,1017,1024),36,207)
patch('lime',(694,360,854,680),'wall',(0,0,506,1024),26,212)
patch('rope',(854,360,1024,680),'rope',(0,0,348,1254),25,222)
patch('quilt',(0,680,226,800),'linen',(725,0,1446,540),35,224,2)

patch('stone',(226,680,386,830),'rope',(675,12,1235,657),29,196,4)
patch('rock',(226,830,386,923),'rope',(671,690,1241,1249),27,196,2,.24)
patch('band',(226,923,386,972),'joinery',(516,699,759,790),24,195,2)
patch('rail',(226,972,386,1024),'joinery',(526,0,765,82),26,214,2)
patch('wide',(386,680,536,880),'joinery',(1031,0,1532,1024),29,200,4,.12)
patch('tilt',(386,880,536,1024),'fall',(206,20,120,439,525,523,646,123),27,217,3)
patch('boards',(536,680,749,1024),'joinery',(1031,0,1532,1024),27,157,5,.16)
patch('dark',(749,680,842,1024),'joinery',(1198,0,1370,1024),25,162,3,.25)
patch('rim',(842,680,924,1024),'joinery',(1368,0,1536,1024),26,214,3,.16)
patch('oak',(924,680,1024,1024),'joinery',(1030,0,1199,1024),27,188,3,.19)
# Combined front for the distant clock, matching the cornices of the profile
def strip(k):
    x,y,X,Y=map(int,trims[k])
    return Image.fromarray(out[y:Y+1,x:X+1].astype('uint8'))
def inset(k,entries):
    x,y,X,Y=map(int,trims[k])
    for tex,top,bottom in entries:
        a=y+round(top*(Y+1-y)); b=y+round(bottom*(Y+1-y))
        out[a:b,x:X+1]=np.array(strip(tex).resize((X+1-x,b-a),Image.Resampling.LANCZOS))
    out[y-5:Y+6,x-5:X+6]=np.pad(out[y:Y+1,x:X+1],5,mode='edge')
patch('post',(920,0,977,202),'rope',(382,0,645,1254),26,203,2,.17)
trims['farclock']=(821.5,5.5,914.5,354.5)
dial,case=strip('dial'),strip('case')
inset('farclock',[('rail',0,.08),('band',.32,.387),('rail',.86,.93),('dark',.93,1)])
out[30:122,821:915]=np.array(dial.resize((94,92),Image.Resampling.LANCZOS))
out[138:306,821:915]=np.array(case.resize((94,168),Image.Resampling.LANCZOS))
out[:360,816:920]=np.pad(out[5:355,821:915],5,mode='edge')
trims['dial']=(821.5,30.5,914.5,121.5)
trims['case']=(821.5,138.5,914.5,305.5)
# Build the short stone riser and turned leg as a single reusable strip for the row.
patch('step',(0,880,48,1024),'rope',(395,11,610,1254),26,199,2,.22)
inset('step',[('rock',.688,1)])
patch('lathe',(48,880,96,1024),'rope',(380,0,640,1254),26,203,2,.22)
patch('side',(96,880,158,1024),'joinery',(1030,127,1536,896),27,154,4,.21)
# The jamb, dial and case can be sampled individually or as complete uprights.
trims['farleaf']=trims['leaf']
inlay=strip('leaf').resize((120,317),Image.Resampling.LANCZOS)
out[5:355,485:635]=np.array(strip('dark').resize((150,350),Image.Resampling.LANCZOS))
out[5:23,485:635]=np.array(strip('rail').resize((150,18),Image.Resampling.LANCZOS))
out[24:341,500:620]=np.array(inlay)
out[:360,480:640]=np.pad(out[5:355,485:635],5,mode='edge')
trims['leaf']=(500.5,24.5,619.5,340.5)
patch('mattress',(0,800,146,880),'linen',(5,542,716,1078),31,180,3,.23)
patch('roll',(146,800,226,880),'linen',(728,550,1432,1066),30,204,3)
# Cylindrical UVs follow the exposed edge of the linen.
v,u=np.mgrid[-1:1:70j,-1:1:70j]
r=(1.45*np.hypot(u,v)+np.arctan2(u,v)/(2*np.pi))%1
out[800:880,146:226]=np.pad(out[805+(r*69).astype(int),5+((u+1)*67).astype(int)],5,mode='edge')
assert out.min()>0
# A single warm ramp keeps every swatch in the same ink and paper gamut.
rgb=np.array([np.interp(out,[26,80,150,222],tones) for tones in
    ([29,83,155,225],[27,80,150,219],[25,75,140,203])]).transpose((1,2,0))
Image.fromarray(np.rint(rgb).astype('uint8')).save('paint/set.jpg',quality=96,subsampling=0,optimize=True)
json.dump(trims,open('paint/layout.json','w'),indent=2)
