# separate atlas rectangles. all coordinates in master pixels, Y downward
import numpy as np
from form import parts
parts['bridge']=(0,0,0,0,0,4,0,1)
rect={'face':(16,16,4064,3704),'crown':(16,3752,328,328),'coat':(16,16,2376,1568),'roll':(2424,2144,1104,896)}
for i,s in enumerate('LR'):
    rect.update({'leg'+s:(16+i*1204,1616,1172,2464),
                 'arm'+s:(2424,16+i*1064,1656,1032),
                 'disk'+s:(3560,2144+i*464,448,432),
                 'hand'+s:(2424+i*844,3072,812,352),
                 'fing'+s:(2424,3456+i*216,928,184),
                 'thumb'+s:(3384,3456+i*216,200,184),
                 'sole'+s:(3616,3456+i*320,464,288),
                 'bridge'+s:(2424+i*608,3888,556,192)})
names=list(rect)
def base(n):return n.rstrip('RL')
def ishead(n):return n in ['face','crown']
def mapuv(n,u,v):
    x,y,w,h=rect[n]
    a,b,c,d=parts[base(n)][4:]
    if base(n)=='fing':
        mid=6*np.floor(u.mean()/6)+3
        u=mid+(u-mid)*.875
    if base(n) in ['fing','thumb']:v=np.where(v<=.861 if base(n)=='fing' else v<=.801,v*.835,v)
    if n=='face':
        u=np.interp(u,[-16,-6,0,6,16],[-16,-7.6,0,7.6,16])
        v=np.interp(v,[0,117,216,386,673,800],[0,150,277,469,740,800])
    return (x+(u-a)*w/(b-a))/4096,(y+(v-c)*h/(d-c))/4096
def local(n,X,Y):
    x,y,w,h=rect[n];a,b,c,d=parts[base(n)][4:]
    u=a+(X-x)*(b-a)/w;v=c+(Y-y)*(d-c)/h
    if n=='face':
        u=np.interp(u,[-16,-7.6,0,7.6,16],[-16,-6,0,6,16])
        v=np.interp(v,[0,150,277,469,740,800],[0,117,216,386,673,800])
    if base(n) in ['fing','thumb']:v=np.where(v<.79,v/.835,v)
    if base(n)=='fing':
        mid=6*np.floor(u/6)+3
        u=mid+(u-mid)/.875
    return u,v
