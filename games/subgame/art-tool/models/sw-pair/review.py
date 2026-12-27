from draw import *
from action import *
from mathutils.bvhtree import BVHTree
def tests(pair,img):
    if 'verify' not in __import__('sys').argv:page=Page(1820,1650,img)
    for i,p in enumerate(pair):
        if 'verify' in __import__('sys').argv:break
        for k,(clip,t) in enumerate([('hangs',0),('hangs',64),('hangs-talk',49 if i==0 else 125),('looks',46)]):
            f=pose(p,clip,t)
            V=points(p,f)
            view=v(0,-.23,3.68) if p.L else v(0,0,-2.6)
            page.draw(p,V,173+280*k,325+i*650,289,[0,32,-47,0][k],focus=view)
        for j,n in enumerate(('stand','held')):
            f=pose(p,n,120 if j else 40)
            P=points(p,f)
            page.draw(p,P,1472,325+j*656,330,0,focus=v(0,j*1.2,.9))
        for k,t in enumerate([0,6,12,18,24,30]):
            f=pose(p,'walk',t)
            P=points(p,f)
            page.draw(p,P,148+302*k,1468,166,21,focus=.89*Z)
        print('seat minimums')
        for t in range(108,121):
            P=points(p,pose(p,'held',t))
            print(t,np.round(P.min(0),3),np.round(P.max(0),3),'low groups',p.W[P[:,2].argmin()])
    for n,keys in [('stand',[0,46,91]),('walk',range(0,36,3)),('held',[110,114,118,120]),('hangs',[0,60]),('hangs-talk',[44,126])]:
        for t in keys:
            trees=[]
            for p in pair:
                f=pose(p,n,t);P=points(p,f)
                tr=BVHTree.FromPolygons(P.tolist(),p.F.tolist(),all_triangles=True);trees.append(tr)
                def cat(i):
                    w=p.W[p.F[i][0]]
                    return max(w,key=w.get)
                def hand(j):return j.startswith(('hand','fingers'))
                hits=[(cat(i),cat(j)) for i,j in tr.overlap(tr) if i<j and (hand(cat(i)) or hand(cat(j))) and not set(p.F[i])&set(p.F[j])]
                if hits:
                    print(n,p.name,t,len(hits),'self',set(hits))
                    if t==0:
                        def lab(i):
                            for k,rr in p.rings.items():
                                for j,r in enumerate(rr):
                                    if i in r:return k+'.'+str(j)
                            return 'tip'
                        print(set((lab(p.F[i][0]),lab(p.F[j][0])) for i,j in tr.overlap(tr) if i<j and (hand(cat(i)) or hand(cat(j))) and not set(p.F[i])&set(p.F[j])))
            hits=trees[0].overlap(trees[1])
            if hits:print(n,t,'contact',len(hits))
            if n in ('stand','held'):
                print('dist',t,round(1000*min(trees[0].find_nearest(point)[3] for point in P),2))
    if not {'verify','norender'} & set(__import__('sys').argv):page.render('tmp/fitting.png',2)
