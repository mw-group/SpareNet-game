from bake import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
import sys
def shellcount(m):
    p,u,tr,w=m
    _,inv=np.unique(p.round(6),axis=0,return_inverse=True)
    tr=inv.reshape(-1)[tr]
    links=defaultdict(set);visited=set();counts=[]
    for a,b,c in tr:
        links[a].update([b,c]);links[b].update([a,c]);links[c].update([a,b])
    for i in links:
        if i in visited:continue
        children=[i];visited.add(i)
        for node in children:
            for j in links[node]-visited:visited.add(j);children.append(j)
        counts.append(len(children))
    return counts
def state(gl,M):
    f=Frame()
    for j,i in enumerate(gl.j):
        r=M[i]@gl.bind[j]
        f.d[gl.nodes[i]['name']]=(C@M[i,:3,3],C@r[:3,:3]@C)
    return f
def bend(f,a,b):
    r=f.rot(a)@rest[a][1];d=f.rot(b)@rest[b][1][:,0]
    return degrees(atan2(-r[:,1]@d,r[:,0]@d))
def compare(f,g):
    return max(norm(f.pos(q)-g.pos(q)) for q in bones if q in g.d),max(angle(f.rot(q).T@g.rot(q)) for q in bones if q in g.d)
def inspect(interference):
    hero=GL('out/sw-moves-plumb');cord=GL('out/sw-line-moves')
    ref=state(reference,reference.world('ready',0))
    assert hero.img==cord.img
    assert list(hero.an)==list(cord.an)==['plumb-'+n for n in clips]
    h=hero.mesh(0);ms=[cord.mesh(i) for i in (0,1)]
    print('Mesh islands',*[shellcount(m) for m in [h,*ms]])
    report={};catchpose={}
    for n,(end,begin,stop,travel,a,b) in clips.items():
        if len(sys.argv)>0 and 'spot' in sys.argv and n not in ['heavy','roll-hit']:continue
        name='plumb-'+n
        q=hero.an[name];ts=next(iter(q.values()))[0]
        assert all(np.array_equal(track[0],ts) for track in [*q.values(),*cord.an[name].values()])
        assert abs(end-ts[-1])<1e-6 and np.all(np.diff(ts)>0)
        assert all((i,'rotation') in q for i in hero.j)
        assert all((i,'rotation') in cord.an[name] for i in cord.j)
        k=[];e=[];low=[];grip=[];slips=[];root=[];length=[];fs={}
        contacts={};hits={};clothhits={};hold=[];bodyhits={};tips=[]
        tags=np.array([hero.nodes[i]['name'] for i in hero.j])[h[3][h[2]].mean(1).argmax(1)]
        plants={}
        samples=np.unique(np.round(np.r_[ts,(ts[:-1]+ts[1:])/2,np.arange(0,end,1/30),end,begin,stop,(begin+stop)*.5,.66],7))
        track=[hero.ids[bn] for bn in cloth]
        for t in samples:
            H=hero.world(name,t);W=cord.world(name,t)
            f=state(hero,H);fs[t]=f
            root.append(max(norm(f.pos('root')),norm(W[1,:3,3])))
            p=hero.skin(H,h);wp=[cord.skin(W,m) for m in ms]
            low.append((min(p[:,2].min(),*[P[:,2].min() for P in wp]),t))
            grip.append((norm(f.pos('gripR')-C@W[2,:3,3]),t))
            length.append((np.linalg.norm(np.diff(W[2:13,:3,3],axis=0),axis=1).sum(),t))
            tips.append((t,C@W[12,:3,3],C@W[12,:3,1]))
            for s in sides:
                k.append(bend(f,'leg'+s,'shin'+s));e.append(bend(f,'arm'+s,'fore'+s))
            rig=pose(n,t)
            for i,s in enumerate(sides):
                if not rig.plant[s]:
                    plants.pop(s,None)
                    continue
                # Measure the ball of the sole on a push-off and the entire foot on flat plants.
                local=v(0,.19,-.08)
                pt=f.pos('foot'+s)+f.rot('foot'+s)@local+advance(n,t)*Y
                target=rig.foot[i][0]+rig.foot[i][1]@local+advance(n,t)*Y
                if s not in plants:plants[s]=target
                slips.append((norm(pt-plants[s]),t,s))
            if norm(W[12,:3,1])>.001:
                tree=interference(n,t,f,p,wp,hits)
            else:tree=BVHTree.FromPolygons(p.tolist(),h[2].tolist(),all_triangles=True)
            for key in cloth:
                pa=head=f.pos(key)
                delta=f.rot(key)@(bones[key][2]-bones[key][1]);dist=norm(delta);ray=unit(delta)
                off=.022 if key!='cape2' else 0.
                while off<dist:
                    loc,normal,j,d=tree.ray_cast(Vector(head+ray*off),Vector(ray),dist-off)
                    if loc is None:break
                    off+=d+.001
                    tag=tags[j]
                    if tag.startswith(('hips','spine','chest','leg','shin','foot','toe')):
                        clothhits.setdefault((key,str(tag)),[]).append(float(t))
            for i,j in tree.overlap(tree):
                if j<i:continue
                u,vv=sorted([str(tags[i]),str(tags[j])])
                if u==vv:continue
                def region(tag):
                    if tag.startswith(('hand','fore','fingers')):return 'wrist'+tag[-1]
                    if tag.startswith(('leg','shin','foot')):return 'leg'+tag[-1]
                    if tag in ['hips','head','chest','spine','neck']:return 'body'
                    return ''
                if region(u)!=region(vv) and region(u) and region(vv) and not (u=='hips' and vv.startswith('leg')):
                    bodyhits.setdefault((u,vv),set()).add(round(float(t),3))
        original=np.round(np.r_[np.arange(0,end-1e-6,1/30),end],7)
        turn=sorted([(round(angle((fs[s].rot(p).T@fs[s].rot(m)).T@fs[t].rot(p).T@fs[t].rot(m)),2),m,float(s)) for s,t in zip(original,original[1:]) for m,(p,_,_) in bones.items() if p],reverse=True)
        start=compare(fs[0],catchpose.get(n,ref)) if n not in ['roll-hit','run-hit','fall-hit'] else (0,0)
        finish=compare(fs[round(end,7)],ref)
        if n in ['light1','light2']:catchpose['light'+str(int(n[-1])+1)]=fs[.66]
        def reduced(hits):
            return {str(tuple(map(str,k))):[round(float(min(t)),4),round(float(max(t)),4),len(t)] for k,t in hits.items()}
        def value(tm,index=.12):
            t,b,d=min(tips,key=lambda p:abs(p[0]-tm))
            return (b+index*d).round(4).tolist()
        pts=[value(t) for t in [begin,(begin+stop)/2,stop]]
        if n in ['kill','backstab','fall-hit']:pts=[value(t,.248) for t in [begin,(begin+stop)/2,stop]]
        row=dict(duration=end,keys=len(ts),samples=len(samples),low=round(min(low)[0]*1000,3),slip=round(max(slips)[0]*1000,3),grip=round(max(grip)[0]*1000,3),root=max(root),line=max(length)[0],knees=[min(k),max(k)],elbows=[min(e),max(e)],turn=turn[0],start=start,finish=finish,pts=pts,bodyhits=reduced(bodyhits),cloth=reduced(clothhits),hits=reduced(hits))
        print(n, 'floor',row['low'],'grip',row['grip'],'slip',row['slip'], 'bends',np.round([min(k),max(k),min(e),max(e)],1),'turn',turn[0], 'pos err',start[0],finish[0],'line',row['line'])
        print('weapon',row['hits'],'cloth',row['cloth'],'self',row['bodyhits'],'pts',pts)
        report[n]=row
    if 'spot' in sys.argv:return
    json.dump(report,open('tmp/numbers.json','w'),indent=1)
