"""Measure side-profile stand-off in millimetres, from trousers to outer hide."""
from engine import *

def section(p,f,z):
    a=p[f].reshape(-1,3)
    b=p[f[:,[1,2,0]]].reshape(-1,3)
    take=(a[:,2]>=z)&(b[:,2]<z)
    A=a[take];B=b[take]
    return A+(B-A)*((z-A[:,2])/(B[:,2]-A[:,2]))[:,None]

def study(b,pants):
    gaps=[]
    for z in np.arange(416,961):
        a=section(b['p'],b['f'],z)
        q=section(pants['p'],pants['f'],z)
        if len(a)==0:continue
        # In the rest pose the entire sleeve is above the leg.
        gaps.append([z,q[:,1].min()-a[:,1].min(),a[:,1].max()-q[:,1].max(),
                    q[:,1].min()-a[a[:,1]<0,1].max(),a[a[:,1]>0,1].min()-q[:,1].max()])
    gaps=np.array(gaps)
    print("profile from outside and from the turned edge, front and back",gaps[:,1:].max(0))
    np.savetxt("tmp/profile.csv",gaps,fmt="%.3f",delimiter=",",header="height,front,back,front_inside,back_inside",comments="")
    return gaps
if __name__=='__main__':
    file=File('out/sw-apron.glb')
    study(file.mesh(1),file.mesh(3))
