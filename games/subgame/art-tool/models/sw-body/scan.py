from sample import *
def com(f):
    point=0
    for n,m in [('hips',.143),('spine',.15),('chest',.198),('neck',.018),('head',.066),('arm',.028),('fore',.016),('hand',.006),('leg',.1),('shin',.0465),('foot',.0145)]:
        for k in ([''] if n in bones else ['L','R']):
            name=n+k;_,h,t=bones[name]
            point+=m*(f.pos(name)+f.rot(name)@(t-h)*.44)
    return (point*75+1.2*mix(f.pos('gripR'),f.tip(),.18))/(75*.997+1.2)
def ankle(o,k):
    return (o['P'][:,0]*sides[k]>0)&(o['P'][:,2]<.003)
def report(name):
    objects=load()
    o=objects[0]
    for t in frames(name):
        f=evaluate(objects,name,t)
        p=points(o,f)
        minid=p[:,2].argmin()
        closest=list(bones)[o['W'][minid].argmax()]
        print('%4.1f'%t,closest,'%4.0f'%(p[minid,2]*1000),'hips',f.pos('hips').round(2),'com',com(f)[:2].round(2),*[p[ankle(o,k)].min(0)[2].round(3) for k in 'LR'],*[round(degrees(acos(np.clip((f.rot('fore'+k)@rest['fore'+k][1][:,0])@(f.rot('hand'+k)@rest['hand'+k][1][:,0]),-1,1)))) for k in 'RL'])
if __name__=='__main__':
    import sys
    for n in sys.argv[1:]:report(n)
def support(p,c):
    # signed distance by separating axes of the contact hull
    q=sorted(map(tuple,p[:,:2]))
    def chain(q):
        h=[]
        for a in q:
            while len(h)>=2:
                x,y=h[-2];u,v=h[-1]
                if (u-x)*(a[1]-y)>(v-y)*(a[0]-x):break
                h.pop()
            h.append(a)
        return h
    hull=np.array(chain(q)[:-1]+chain(q[::-1])[:-1])
    if len(hull)<3:return np.inf
    d=np.roll(hull,-1,axis=0)-hull
    n=np.stack([d[:,1],-d[:,0]],1)
    return np.max(((c[:2]-hull)*n).sum(1)/np.maximum(1e-9,np.linalg.norm(n,axis=1)))
