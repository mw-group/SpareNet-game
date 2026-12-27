from gestures import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
def hull(q):
    q=sorted(set(map(tuple,q)))
    def chain(seq):
        h=[]
        for p in seq:
            while len(h)>1:
                a,b=h[-2:]
                if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]):break
                h.pop()
            h.append(p)
        return h[:-1]
    return np.array(chain(q)+chain(q[::-1]))
def support(f,feet):
    # Projected segment-mass estimate for a light 54 kg adult plus the accepted sword.
    centre= .28*mix(f.pos('spine'),f.pos('neck'),.52)+.215*f.pos('hips')+.081*mix(f.pos('head'),end(f,'head'),.35)
    for k in sides:
        for part,w,r in [('leg',.1,.433),('shin',.046,.433),('foot',.015,.4),
                         ('arm',.028,.436),('fore',.017,.43),('hand',.006,.73)]:
            n=part+k
            centre+=w*mix(f.pos(n),end(f,n),r)
    centre=(54*centre+1.2*mix(f.pos('gripR'),f.tip(),.23))/55.2
    poly=hull(feet[feet[:,2]<.004,:2])
    edges=np.roll(poly,-1,0)-poly
    return ((edges[:,0]*(centre[1]-poly[:,1])-edges[:,1]*(centre[0]-poly[:,0]))/np.linalg.norm(edges,axis=1)).min()
def checks(gl,src):
    a,b=gl.meshes
    body=File('refs/sw-body.glb')
    assert gl.bin[:307868]==body.bin[:307868] and gl.image==body.image
    assert gl.g['nodes'][:15]==body.nodes[:15]
    assert set(gl.clips)==set(durations)
    assert all(s['interpolation']=='LINEAR' for anim in gl.g['animations'] for s in anim['samplers'])
    for n,(ts,data) in gl.clips.items():
        for j in gl.joints:
            assert (j,'rotation') in data
        for dest,vals in data.items():
            refval=src.clips['ready'][1][dest][0]
            assert all(norm(k-refval)<1e-7 for k in vals[[0,-1]])
        assert ts[-1]==durations[n]
    tags=np.array(list(bones))[a['W'][a['F']].mean(1).argmax(1)]
    G,Q=rest['gripR']
    blade=((b['P'][b['F']].mean(1)-G)@Q[:,0])>.072
    lid=File('refs/sw-lid.glb').meshes[0]
    ref=src.pose('ready',0)
    summary={}
    toe=(a['P'][:,2]<.001)&(a['P'][:,1]>.14)
    refsoles=points(a,ref)[toe,:2]
    hand_tag=np.isin(tags,['handL','fingersL','foreL','handR','fingersR','foreR'])
    check_tag=np.isin(tags,['hips','spine','chest','neck','head','legL','legR'])
    disc=lid['P'][lid['F']][:,:,2].min(1)>.065  # exclude the grip and forearm loop
    heel=np.array([(a['P'][:,1]<-.04)&(a['P'][:,0]*i>0)&(a['P'][:,2]<.001) for i in [-1,1]])
    def tree(p,m):
        return BVHTree.FromPolygons(p.tolist(),m['F'].tolist(),all_triangles=True)
    for n,(ts,data) in gl.clips.items():
        rows=[];coll=defaultdict(list)
        for t in ts:
            f=gl.pose(n,t)
            va=points(a,f);vb=points(b,f)
            vl=lid['P']@f.world['gripL'].T+f.pos('gripL')
            ta=tree(va,a);tb=tree(vb,b);tl=tree(vl,lid)
            hits=ta.overlap(tb)
            def note(label,parts):
                for tag in set(parts):coll[label+' '+str(tag)].append(float(t))
            note('blade',[tags[i] for i,j in hits if blade[j]])
            note('hilt',set(tags[i] for i,j in hits)-{'handR','fingersR','foreR'})
            note('lid',set(tags[i] for i,j in ta.overlap(tl))-{'handL','fingersL','foreL'})
            note('shield disc',[tags[i] for i,j in ta.overlap(tl) if disc[j] and tags[i]=='foreL'])
            th=BVHTree.FromPolygons(va.tolist(),a['F'][hand_tag].tolist(),all_triangles=True)
            tt=BVHTree.FromPolygons(va.tolist(),a['F'][check_tag].tolist(),all_triangles=True)
            note('hand/forearm vs', [tags[check_tag][j] for i,j in th.overlap(tt)])
            if tl.overlap(tb):note('lid',['sword'])
            for j in list(bones)[-4:]:
                start=f.pos(j);line=end(f,j)-start
                if ta.ray_cast(Vector(start),Vector(line),norm(line))[0] is not None:note('cloth',[j])
            if norm(f.pos('root'))>1e-7:raise ValueError('root drifts')
            soles=va[a['P'][:,2]<.012]
            slip=max(norm(f.pos('toe'+k)-ref.pos('toe'+k)) for k in sides)
            sole=np.linalg.norm(va[toe,:2]-refsoles,axis=1).max()*1000
            heels=[va[m,2].min()*1000 for m in heel]
            knees=[bend(f,'leg'+k,'shin'+k) for k in sides]
            elbows=[bend(f,'arm'+k,'fore'+k) for k in sides]
            turn=glob=0
            if t>=1:
                prev=gl.pose(n,t-1)
                turn=maxturn(prev,f)[0]
                glob=max(angle(prev.rot(j).T@f.rot(j)) for j in bones)
            arrow=f.tip()
            rows.append([t,slip*1000,va[:,2].min()*1000,vb[:,2].min()*1000,min(knees),max(knees),min(elbows),max(elbows),turn,glob,support(f,soles)*1000,arrow[2]*1000,sole,*heels])
        r=np.array(rows)
        summary[n]={k:float(op(r[:,i])) for i,(k,op) in enumerate([
            ('end',max),('slip',max),('body',min),('sword',min),('kmin',min),('kmax',max),('emin',min),('emax',max),('turn',max),('world',max),('support',min),('tip',min),('sole',max),('hl',max),('hr',max)])}
        print(n,{k:round(m,3) for k,m in summary[n].items()})
        print('hits',{k:(min(a),max(a),len(a)) for k,a in coll.items()})
        summary[n]['hits']=dict(coll)
        np.savetxt('tmp/'+n+'.txt',r,fmt='%.4f')
    json.dump(summary,open('tmp/checks.json','w'),indent=1)
