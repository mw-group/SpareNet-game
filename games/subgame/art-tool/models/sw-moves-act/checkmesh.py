from act import *
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
class Intersections:
    def __init__(self,gl):
        body,steel=gl.meshes
        self.meshes=gl.meshes
        self.a=body['F'].tolist();self.b=steel['F'].tolist()
        self.tags=np.array(gl.names)[body['W'][body['F']].mean(1).argmax(1)]
        self.where=body['P'][body['F']].mean(1)
        G,Q=rest['gripR']
        self.blade=((steel['P'][steel['F']].mean(1)-G)@Q[:,0])>.07201
        self.pieces=[set(map(tuple,np.round(body['P'][face],5))) for face in self.a]
    def check(self,f,selfcheck=False):
        v,w=[points(o,f) for o in self.meshes]
        body=BVHTree.FromPolygons(v.tolist(),self.a,all_triangles=True)
        steel=BVHTree.FromPolygons(w.tolist(),self.b,all_triangles=True)
        hits=body.overlap(steel)
        what=set()
        for i,j in hits:
            tag=self.tags[i]
            if self.blade[j]:what.add('blade-'+tag)
            elif tag not in ('handR','fingersR','foreR'):what.add('hilt-'+tag)
        if selfcheck:
            for i,j in body.overlap(body):
                if j>=i or self.pieces[i]&self.pieces[j]:continue
                t,u=sorted((str(self.tags[i]),str(self.tags[j])))
                if t==u:continue
                if norm(self.where[i]-self.where[j])<.115:continue
                what.add(t+'_'+u)
        return what
def run():
    import time
    c=Intersections(reference)
    for n in duration:
        stats=defaultdict(list)
        for t in np.arange(0,lengths[n],.5):
            f=pose(n,t)
            for key in c.check(f,True):
                stats[key].append(float(t))
        print(n, {k:(min(x),max(x),len(x)) for k,x in stats.items()})
