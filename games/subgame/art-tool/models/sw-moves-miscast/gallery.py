"""Flat sRGB inspection. Sample the embedded JPEG directly on the published skin."""
from inspectclip import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
def eyeview(P):
    # Optical centre six metres down the approach, above and behind a
    # 1.8 m traveller whose footpoint is at Y = -2.5.
    eye=v(.26,-6,3.48)
    u=unit(eye-v(0,0,1.09))
    r=unit(np.cross(Z,u));basis=np.array([r,np.cross(u,r),u])
    q=(P-eye)@basis.T
    q[:,:2]*=-6.46/q[:,2,None]
    return q@eyes(0,0)
def clipset(seq,a,e,w,h,fill=183,aa=2,hero=False,auto=False):
    if hero:seq=[eyeview(P) for P in seq];a=e=0
    Q=eyes(a,e)
    views=[P@Q.T for P in seq]
    low=np.min(views,axis=(0,1));high=np.max(views,axis=(0,1))
    ctr=Q.T@((low+high)/2)
    out=[]
    for P in seq:
        if auto:
            v0=P@Q.T
            low=v0.min(0);high=v0.max(0);ctr=Q.T@((low+high)/2)
        ppm=min((w-9)/(high[0]-low[0]),(h-10)/(high[1]-low[1]))
        out.append(flat(P,*data[2:],book.tex,(w,h),a,e,ctr,ppm,bg=fill,aa=aa,return_mask=True))
    return out
def gallery(work,ns,tag):
    # Separate strips for three inspection angles, twelve equally timed poses.
    for n in ns:
        poses=[work.points(n,t*30) for t in np.linspace(0,TIMES[n],12)]
        rows=[]
        for j,(a,e) in enumerate([(0,2),(90,3),(0,0)]):
            pictures=clipset(poses,a,e,240,246,195 if j!=1 else 178,hero=j==2)
            rows.append(np.hstack([p for p,m in pictures]))
        im=Image.fromarray(np.vstack(rows))
        im.save('tmp/'+tag+'-'+n+'.png')
def mini(ns,tag,fn):
    rows=[]
    for n in ns:
        with Image.open('tmp/'+tag+'-'+n+'.png') as im:
            rows.append(np.asarray(im.resize((1560,400),Image.Resampling.LANCZOS)))
    Image.fromarray(np.vstack(rows)).save('tmp/'+fn+'.png')
if __name__=='__main__':
    work=playback();ns=sys.argv[2:] or list(TIMES)
    gallery(work,ns,sys.argv[1])
    for i in range(0,len(ns),4):mini(ns[i:i+4],sys.argv[1],sys.argv[1]+str(i))
