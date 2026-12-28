from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
from forms import *
def check(m):
    faces=[f for _,f,*_ in m.faces]
    b=BVHTree.FromPolygons(m.v,faces)
    hits=Counter()
    coll=defaultdict(list)
    for i,j in b.overlap(b):
        if i>=j or set(faces[i])&set(faces[j]):continue
        a,c=m.faces[i][2],m.faces[j][2]
        hits[a,c]+=1
        coll[a,c].append([i,j])
    print(m.name,hits)
    e=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]))
    which=Counter(k for p,f,k,_ in m.faces for a,b in zip(f,f[1:]+f[:1]) if e[tuple(sorted((a,b)))]!=2)
    print('boundaries',which)
    for pair,fs in coll.items():
        if pair[0]==pair[1] or pair[0]=='coat':
            vs=m.coord([v for ij in fs for i in ij for v in faces[i]])
            print(pair,vs.min(0).round(),vs.max(0).round())
    for part in ['gun','gun-light','hands']:
        vs=m.coord([v for p,f,*_ in m.faces if p==part for v in f])
        print(part,vs.min(0).round(2),vs.max(0).round(2))
def run():
    for m in build():
        check(m)
        for i in hidden(m):
            p,f,k,uv=m.faces[i]
            if p!="hands":print(k,m.coord(f).mean(0).round(),np.mean(uv,axis=0).round(2))
        print("inside",Counter(m.faces[i][2] for i in hidden(m)))

def hidden(m):
    b=BVHTree.FromPolygons(m.v,[f for _,f,*_ in m.faces])
    rays=[(math.cos(i*2.39996)*math.sqrt(1-t*t),math.sin(i*2.39996)*math.sqrt(1-t*t),t) for i,t in enumerate(np.linspace(-1,1,152))]
    def buried(p):
        for d in rays:
            if b.ray_cast(p+np.array(d)*.2,d,1600)[0] is None:return False
        return True
    bad=[]
    for i,(part,f,k,uv) in enumerate(m.faces):
        pts=m.coord(f)
        center=pts.mean(0)
        if buried(center) and all(buried(.83*p+.17*center) for p in pts):
            bad.append(i)
    return bad
def inspect_pairs(m):
    faces=[f for _,f,*_ in m.faces]
    b=BVHTree.FromPolygons(m.v,faces)
    for i,j in b.overlap(b):
        if i>=j or set(faces[i])&set(faces[j]):continue
        a,c=m.faces[i][2],m.faces[j][2]
        if a in ('Rpalm','R1','lock','topbar','barrel') and c in ('coachgrip','guard','keel','topbar','eject'):
            print(a,c,m.coord(faces[i]).mean(0).round(),m.coord(faces[j]).mean(0).round())
