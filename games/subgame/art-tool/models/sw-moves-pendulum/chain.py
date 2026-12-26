from film import *
from dance import *
def blended(a,t):
    old=a.local('pendulum-light3',.98)
    incoming=a.local('pendulum-light1',t)
    u=smooth(t/.24)
    m={}
    for k,A in old.items():
        B=incoming[k]
        if k[1]=='rotation':
            if A@B<0:B=-B
            q=acos(np.clip(A@B,-1,1))
            r=(A*sin((1-u)*q)+B*sin(u*q))/sin(q) if q>1e-5 else A
        else:r=mix(A,B,u)
        m[k]=np.array([r,r])
    a.clips['blend']=([0,1],m)
    a.clips['blend']=(np.array([0,1]),m)
    return a.pose('blend',0)
if __name__=='__main__':
    a=Asset('out/sw-moves-pendulum.glb')
    frames=[]
    for t in np.linspace(0,.24,12):
        f=blended(a,t);ps=[a.points(f,i) for i in (0,1)];frames.append(ps)
        print('%5.3f'%t,np.round(disc(f),2),np.round(f.pos('gripR'),2),np.round(ps[1][:,2].min(),3))
    img=Image.new('RGB',(12*140,550))
    for i,angle in enumerate([0,90,161]):img.paste(strip(a,frames,cam(angle,5),140,180,ss=2,fit=False),(0,i*183))
    img.save('tmp/join.jpg',quality=95)
