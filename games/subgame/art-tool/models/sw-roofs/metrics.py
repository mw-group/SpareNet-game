from render import *
from collections import defaultdict
def stats(n):
    p,u=read(n)
    parent=list(range(len(p)))
    def root(i):
        while i!=parent[i]:i=parent[i]
        return i
    links=defaultdict(list)
    for i,t in enumerate(p):
        for j in range(3):links[tuple(sorted([tuple(t[j-1]),tuple(t[j])]))].append(i)
    for sides in links.values():
        for i in sides[1:]:parent[root(i)]=root(sides[0])
    shells=len(set(map(root,range(len(p)))))
    edge=np.diff(p,axis=1)
    a=np.cross(edge[:,0],edge[:,1])
    area=np.linalg.norm(a,axis=-1)*.5
    stretch=np.linalg.cond(np.linalg.pinv(edge)@np.diff(u,axis=1))
    bary=np.array([(i+.333,j+.333,15.334-i-j) for i in range(16) for j in range(16-i)])/16
    st=(bary@u).reshape(-1,2)
    luma=sample(atlas['set'],*st.T).reshape((len(u),-1,3)).mean((1,2))
    return len(p),shells,np.average(luma,weights=area),np.average(luma,weights=a[:,2].clip(.00001)),stretch.max()
def ratios(n):
    # Sample projected geometric coverage (two-sided) in six orthographic
    # directions, using a common bounding field.
    ps=[read(n+v)[0] for v in ['','-far']]
    scores=[]
    for az,el in [(0,90),(0,0),(90,0),(25,32),(60,15),(127,-28)]:
        v=basis(localview(az,el),(0,0,0),(0,0,1))
        q=np.concatenate(ps)@v[:2].T
        lo=q.min((0,1));hi=q.max((0,1))
        size=(512,256)
        def flat(p):
            im=Image.new('1',size);dr=ImageDraw.Draw(im)
            for t in (p@v[:2].T-lo)/(hi-lo)*(np.array(size)-1):
                dr.polygon(list(map(tuple,t)),fill=1)
            return np.asarray(im)
        a,b=map(flat,ps)
        scores.append(round((a&b).sum()/(a|b).sum()*100))
    return scores
if __name__=='__main__':
    for n in limits:
        for tag in ['','-far']:print(n+tag,' '.join('%.2f'%i for i in stats(n+tag)))
        print(ratios(n))
