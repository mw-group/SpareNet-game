from choreography import *
def hitpoint(n,p):
    a=np.array(list(bones))[W.argmax(1)]
    if n=='bellyfall':return p[(P[:,1]<-2.03)&(P[:,2]<1.24)&(abs(P[:,0])<.5)].mean(0)
    if n=='stamp':return p[a=='footL'].mean(0)
    if n=='spew':return p[(abs(P[:,0])<.18)&(P[:,2]>3.5)&(P[:,2]<3.6)&(P[:,1]<-.82)].mean(0)
    return p[np.isin(a,['fingers1R','fingers2R','handR'])].mean(0)
if __name__=='__main__':
 for n in hits:
    path=[];mins=[]
    for t in range(clips[n]+1):
        f=sample(n,t);p=deform(f)
        path.append(hitpoint(n,p)-Y*travel(n,t))
        mins.append(p[underside,2].min())
    speeds=30*np.linalg.norm(np.diff(path,axis=0),axis=1)
    print(n,np.argmax(speeds)+.5,round(speeds.max(),2),'min torso',round(min(mins),3))
    for i in range(int(hits[n][0])-3,int(hits[n][1])+2):
        print(i,path[i].round(2),round(speeds[i],1),round(mins[i],3))
