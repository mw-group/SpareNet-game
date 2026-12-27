from proof import *
from check import check,intersect,coverage
import time
paper=(231,227,218)
ink=(53,46,42)
dark=(42,38,36)
def room_maps():
    for name,src,tone in [('paving','whitestone',222),('wall','white',229),('return','white',207),('high','whitestone',178),('beyond','white',167),('shade','white',151)]:
        original=np.array(Image.open('refs/'+src+'.jpg').convert('RGB')).astype('f')
        col=(original-original.mean())*.79+[tone+3,tone,tone-3]
        mip(name,Image.fromarray(np.clip(col,0,255).astype('uint8')))
def quad(r,p,key,u=1,v=1,uv=None):
    r.draw((p,np.array(uv if uv is not None else [(0,0),(u,0),(u,v),(0,v)]),np.array([[0,1,2],[2,3,0]]),key))
def plane(r,x,y,end,back,z,name):
    quad(r,[(x,y,z),(end,y,z),(end,back,z),(x,back,z)],name,(end-x)/4,(back-y)/3)
def wall(r,x,y,X,Y,z,h,key):
    quad(r,[(x,y,z),(X,Y,z),(X,Y,h),(x,y,h)],key,math.hypot(X-x,Y-y)/3,(h-z)/3)
def shadow(r,x,y,rx,ry,s=.24,z=.003):
    # Contact wash on the example floor only
    ang=np.arange(18)*pi/9
    v=(np.array([x+rx*np.cos(ang),y+ry*np.sin(ang),ang*0+z]).T-r.org)@r.R
    p=v[:,:2]*r.scale/v[:,2:]+r.center
    lo=np.maximum(p.min(0),0).astype(int);hi=np.minimum(p.max(0),[r.w,r.h]).astype(int)
    x0,y0=lo;x1,y1=hi
    if x0>=x1 or y0>=y1:return
    i,j=np.ogrid[y0:y1,x0:x1]
    a,b=(j-r.center[0])/r.scale,(i-r.center[1])/r.scale
    dd=(z-r.org[2])/(r.R[2,0]*a+r.R[2,1]*b+r.R[2,2])
    dx=r.org[0]-x+dd*(a*r.R[0,0]+b*r.R[0,1]+r.R[0,2])
    dy=r.org[1]-y+dd*(a*r.R[1,0]+b*r.R[1,1]+r.R[1,2])
    f=np.clip(1-(dx/rx)**2-(dy/ry)**2,0,1)**1.8
    c=r.col[y0:y1,x0:x1]
    c[:]=c*(1-s*f[...,None])
def figure(r,x,y):
    # Plain dark scale silhouette. Modelled as rings in the plane of the view.
    # Stance is quiet, rear facing. Height from soles to crown is 1.8 m.
    right=r.R[:,0]*.91
    def part(path,tone):
        levels=[]
        for z,offset,w,d in path:
            row=[]
            for i in range(10):
                a=i*pi*.2
                row.append(np.array([x,y,z])+right*(offset+cos(a)*w)+np.array([-right[1],right[0],0])*d*sin(a))
            levels.append(row)
        idx=[]
        for j in range(len(path)-1):
            for i in range(10):
                a=j*10+i;b=j*10+(i+1)%10
                idx.extend([(a,b,b+10),(b+10,a+10,a)])
        for j in [0,len(path)-1]:
            for i in range(1,9):idx.append((j*10,j*10+i,j*10+i+1))
        r.draw((np.vstack(levels),np.empty((len(path)*10,2)),np.array(idx),tone))
    for sign in (-1,1):
        def limb(path,col):part([(z,a*sign,w,d) for z,a,w,d in path],col)
        limb([(0,.177,.071,.132),(.05,.18,.081,.14),(.106,.17,.061,.078),(.18,.168,.047,.064),(.37,.147,.071,.081),(.406,.147,.079,.09),(.425,.145,.06,.075),(.49,.139,.065,.079),(.555,.142,.083,.095),(.8,.098,.097,.108),(.95,.094,.10,.11)],dark)
        limb([(.789,.284,.024,.035),(.814,.288,.039,.043),(.884,.295,.037,.046),(.903,.287,.028,.039),(1.044,.287,.052,.067),(1.115,.276,.052,.068),(1.14,.27,.076,.086),(1.31,.227,.085,.093),(1.394,.178,.092,.106),(1.438,.163,.045,.061)],(48,43,41))
    part([(.734,-.03,.245,.164),(.81,-.008,.238,.159),(.977,0,.18,.125),(1.08,0,.157,.106),(1.283,0,.208,.137),(1.408,0,.223,.155),(1.485,0,.102,.113),(1.588,0,.07,.079)],(46,41,39))
    part([(1.456,0,.081,.10),(1.565,0,.094,.1),(1.65,0,.116,.128),(1.733,0,.106,.119),(1.787,-.008,.063,.072),(1.8,-.014,.023,.027)],(36,33,31))
    part([(1.22,-.037,.148,.133),(1.382,-.019,.272,.17),(1.464,0,.191,.162),(1.522,0,.131,.114)],(54,49,46))
def tie(r,x,y):
    # Scene-only 4 cm vertical line from the apex to the ceiling.
    for i in range(5):
        a,b=i*tau/5,(i+1)*tau/5
        def p(t,z):return (x+.02*cos(t),y+.02*sin(t),z)
        for j in range(7):
            z=.5+.5*j
            quad(r,[p(a,z),p(b,z),p(b,z+.5),p(a,z+.5)],'set',uv=np.array([[769+i*7,417],[776+i*7,417],[776+i*7,617],[769+i*7,617]])/1024)
tau=pi*2
def room(ss):
    r=Render(1600,842,ss,(226,220,212))
    r.camera((0,-1.70,1.715),(0,5,1.29),77)
    plane(r,-4,.71,4,6,0,'paving')
    plane(r,-4,.71,4,6,4,'high')
    for x in [-4,4]:wall(r,x,.85,x,6,0,4,'return')
    dx=.95
    for a,b in [(-4,dx-.8),(dx+.8,4)]:wall(r,a,6,b,6,0,4,'wall')
    wall(r,dx-.8,6,dx+.8,6,2.60,4,'wall')
    wall(r,-4,8.1,4,8.1,0,4,'beyond')
    plane(r,-4,6,4,8.1,0,'return')
    for x in [dx-.8,dx+.8]:wall(r,x,6,x,6.4,0,2.62,'shade')
    for x in [-3,-1,1,3]:shadow(r,x,5.89,2.28,.48,.15)
    items=[(-2.80,3.25,.29),(-.353,5.08,-.12),(2.52,3.06,.13)]
    hampers=[(-3.25,5.24,.22),(-2.24,5.08,-.56)]
    for x,y,ang in items:shadow(r,x,y,.65,.53,.26)
    for x,y,ang in hampers:shadow(r,x,y,.79,.72,.32)
    shadow(r,2.95,5.60,.94,.34,.27)
    hero=(-.76,2.82)
    shadow(r,*hero,.63,.38,.4)
    r.draw('high-door',(dx,5.831,0))
    for x,y,ang in items:
        r.draw('ring',(x,y,0),ang);tie(r,x,y)
    for x,y,ang in hampers:r.draw('basket',(x,y,0),ang)
    r.draw('broom',(2.91,5.625,0),.08)
    figure(r,*hero)
    return r.image()
def rim(ss):
    r=Render(1600,768,ss,(241,236,229))
    r.camera((4.28,-9.28,3.18),(-.38,-.64,.48),73)
    plane(r,-17,-3,14,0,0,'paving')
    for x in [-8,-6,-4,-2,2,4]:
        shadow(r,x,-.16,1.76,.43,.185)
    hero=(1.90,-1.89)
    shadow(r,*hero,.56,.38,.45)
    for x in [-8,-6,-4,-2,2,4]:r.draw('rimrail',(x,-.15,0))
    r.draw('rimgap',(0,-.15,0))
    figure(r,*hero)
    return r.image()
if __name__=='__main__':
    read();room_maps()
    for fn in (room,rim):
        start=time.time()
        fn(1).save('tmp/'+fn.__name__+'.png')
        print(fn.__name__,time.time()-start,flush=True)
