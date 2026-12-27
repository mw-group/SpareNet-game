"""Read-back tests for the two first-cast GLBs."""
from itertools import combinations
from collections import Counter
from PIL import ImageChops
from inspectkit import np, load, camera, direction, Image, ImageDraw, intersections

def check_geometry(name):
    p,uv=load(name)
    assert not intersections(p)
    assert np.all(np.max(abs(p),axis=(0,1)) <= [1.3,1.,.550001])
    assert p[:,:,2].min()==0.
    assert np.min(np.linalg.norm(p-np.roll(p,1,axis=1),axis=2))>.04
    assert np.isfinite(uv).all() and np.all((uv>=0)&(uv<1024))
    # Split by welded vertices. Only the cut at street level can be open.
    groups=[]
    edges=Counter()
    for tri in p:
        a,b,c=map(tuple,tri)
        edge_group={a,b,c}
        for g in groups[:]:
            if not g.isdisjoint(edge_group):
                edge_group.update(g)
                groups.remove(g)
        groups.append(edge_group)
        for edge in [(a,b),(b,c),(c,a)]:
            edges[tuple(sorted(edge))]+=1
    for (u,v),val in edges.items():
        assert val==2 or (val==1 and u[2]==0 and v[2]==0)
    assert len(groups)==3
    # A separating strip across the entire projection is a lower bound on
    # empty space, even for the dog's non-convex footprint.
    angle=np.arange(3600)*np.pi/1800
    axis=np.vstack((np.cos(angle),np.sin(angle)))
    supports=[np.asarray(list(g))[:,:2]@axis for g in groups]
    gap=min((b.min(0)-a.max(0)).max() for a,b in combinations(supports,2))
    print(name,'clearance >= %.4f m'%gap)
    assert gap>.20
    return gap

def overlap(view,scale=700):
    # Use a common world origin and scale. Count the union, including
    # enclosed holes in the silhouettes, at subcentimetre resolution.
    proj=camera(-np.array(direction(view)))[:,:2]*scale
    def mask(n):
        size=int(3.7*scale)
        m=Image.new('1',(size,size))
        pen=ImageDraw.Draw(m)
        p=(load(n)[0]-[0,0,.25])@proj+size/2
        for pts in p.reshape(-1,6).tolist():pen.polygon(pts,1)
        return m
    x,y=mask('firstcasts'),mask('firstcasts-far')
    return 100*ImageChops.logical_and(x,y).histogram()[-1]/ImageChops.logical_or(x,y).histogram()[-1]

def check():
    gaps=[check_geometry(name) for name in ('firstcasts','firstcasts-far')]
    a=[overlap(v) for v in ((0,0),(90,0),(0,90))]
    print('Front, side and overhead IoU',a)
    assert min(a)>=85.
    return gaps,a,overlap((45,15))
if __name__=='__main__':print(check())
