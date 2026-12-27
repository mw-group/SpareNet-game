from choreography import *
def analyze(n,a,b,dt=.125):
    ts=np.arange(a,b+.01,dt)
    pts=[]
    for t in ts:
        p=pose(n,t)
        a=deformed(m,p)
        pts.append(np.vstack([p.pos('gripR'),*[a[m.marks['cordR'+str(j)][-1]].mean(0) for j in range(5)]]))
    pts=np.array(pts)
    s=np.linalg.norm(np.diff(pts,axis=0),axis=2)*(30/dt)
    print(n,'max speed',s.max(0).round(1),'at',ts[s.argmax(0)]+dt*.5)
    for j,t in enumerate(ts[:-1]):print(t,'grip',pts[j,0].round(3),'tips',pts[j,3].round(2),'r',round(np.linalg.norm(pts[j,:,0:2],axis=1).max(),3),s[j,0].round(2),s[j,3].round(2))
if __name__=='__main__':analyze('noose',29,33,.25);analyze('slap',19,22,.25)
