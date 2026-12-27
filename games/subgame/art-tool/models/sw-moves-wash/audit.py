"""Measure posed, weighted vertices and hierarchy after packing. Uses the
studio's File.pose, bend, maxturn and inverse bind matrices throughout."""
from mathutils.bvhtree import BVHTree
def shell_count(mesh):
    _,index=np.unique(mesh['P'],axis=0,return_inverse=True)
    adj=[set() for i in range(index.max()+1)]
    for i,j,k in index[mesh['F']]:
        adj[i].update([j,k]);adj[j].update([i,k]);adj[k].update([i,j])
    unseen=set(range(len(adj)))
    sizes=[]
    while unseen:
        q=[unseen.pop()]
        for i in q:
            for j in adj[i]:
                if j in unseen:q.append(j);unseen.remove(j)
        sizes.append(len(q))
    return sizes
def check_table(p,F):
    # minimum height of the surface over the table (including edge crossings).
    # The top covers the entire width of both arms in these poses.
    one=p[p[:,1]>=.37,2]
    a,b=p[F[:,0]],p[F[:,1]]
    cross=(a[:,1]>.37)&(b[:,1]<.37)
    a,b=a[cross],b[cross]
    edge=b[:,2]+(.37-b[:,1])*(a[:,2]-b[:,2])/(a[:,1]-b[:,1])
    return min(one.min(initial=np.inf),edge.min(initial=np.inf))-.36
def normalized_turns(data,indices):
    # Strip the tiny non-unit scales on the source nodes when measuring
    # angles. Calculate rotation directly from unit quaternion channels.
    locals_={};worlds={}
    def largest(values):
        return max((angle(q.T@r),n,i+1) for n,track in values.items()
                   for i,(q,r) in enumerate(zip(track,track[1:])))
    for n,(parent,_,_) in bones.items():
        rot=data[current.ids[n],'rotation'][indices]
        local=locals_[n]=np.array([check.orient(q) for q in rot])
        worlds[n]=worlds[parent]@local if parent else local
    return largest(locals_),largest(worlds)

def stats():
    assert list(current.clips)==['sit-table','wash']
    assert len(current.g['meshes'])==1
    assert orig.bin[:296316]==current.bin[:296316]
    for anim in current.g['animations']:
        assert all(s['interpolation']=='LINEAR' for s in anim['samplers'])
        assert set(c['target']['node'] for c in anim['channels'])==set(current.joints)
    F=body['F']
    E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1),axis=0)
    E=np.concatenate((E,E[:,::-1]))
    print('shells',shell_count(body),'triangles',len(F),'image',im.size[:])
    print('rig',len(bones))
    names=np.array(list(bones))[body['W'].argmax(axis=1)]
    legs=np.isin(names,[a+k for k in sides for a in ['foot','toe','shin','leg']])
    feet=np.isin(names,[a+k for k in sides for a in ['foot','toe']])
    rows=[]
    info={}
    contact={}
    for n,(ts,data) in current.clips.items():
        fs=[current.pose(n,t) for t in ts]
        full=[fs[i] for i in np.searchsorted(ts,np.arange(151))]
        low=0;slip=0;cloth=defaultdict(list);seat=0
        clearance=1
        table=[];hand={k:[] for k in sides}
        positions=[];wh=[];wipe=[];rtips=[]
        for t,f in zip(ts,fs):
            P=points(body,f)
            low=min(low,P[:,2].min())
            if t==0:V=P
            slip=max(slip,np.linalg.norm((P-V)[feet],axis=1).max())
            seat=max(seat,np.linalg.norm((P-V)[legs],axis=1).max())
            clearance=min(clearance,.37-P[legs,1].max())
            table.append(check_table(P,E))
            for k in sides:
                pp=P[np.isin(names,['hand'+k,'fingers'+k])]
                hand[k].append(pp[:,2].min())
            tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
            for c in cloth_names:
                A=f.pos(c);r=f.rot(c)@(bones[c][2]-bones[c][1])
                q,nn,i,d=tree.ray_cast(A,unit(r),norm(r))
                if q: cloth[c].append((t,i,d))
                assert min(A[2],(A+r)[2])>=0
            assert norm(f.pos('root'))<1e-6 and angle(f.rot('root'))<.01
            if n=='wash':
                a,R=cup(f,n,t)
                pos=bpts@R.T+a
                positions.append((a,R,pos[:,2].min()))
                if t<=111:wh.append((norm(a-bowl(t)[0]),angle(R.T@bowl(t)[1])))
                if 12<=t<=69:
                    wipe.append(f.pos('gripR')[:2]-v(.014,.495))
                    inside=P[(P[:,2]<.43)&np.isin(names,['handR','fingersR'])]
                    rtips.append((t,inside[:,2].min(),np.linalg.norm(inside[:,:2]-v(0,.5),axis=1).max()))
        bends=[[check.bend(f,a+k,b+k) for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
        turn,worldturn=normalized_turns(data,np.searchsorted(ts,np.arange(151)))
        assert max(check.maxturn(a,b)[0] for a,b in zip(full,full[1:]))<60
        print('cloth hits',dict(cloth),'table mm',np.min(table)*1000,ts[np.argmin(table)],'leg clearance',clearance)
        print(n,'peak turn local',turn,'global',worldturn,'seat',seat,'slip',slip)
        rows.append(f'| {n} | {len(ts)} | {1000*slip:.3f} | {max(0,-low*1000):.2f} | {min(bends[0]):.1f}–{max(bends[0]):.1f} | {min(bends[1]):.1f}–{max(bends[1]):.1f} | {turn[0]:.2f} | {worldturn[0]:.2f} |')
        print(rows[-1])
        assert turn[0]<60 and worldturn[0]<60
        assert min(map(min,bends))>=0 and max(map(max,bends))<150
        assert min(table)>-.0001 and not cloth and slip<.015 and low>-.010 and clearance>0
        info[n]=dict(clearance=clearance,table=min(table),seat=seat)
        if n=='sit-table':
            h=.00005
            start=current.pose(n,h);end=current.pose(n,150-h)
            vel=max(norm((start.pos(k)-fs[0].pos(k))-(fs[-1].pos(k)-end.pos(k)))*30/h for k in bones)
            err=check.positionerr(fs[0],fs[-1])
            matching=all(np.array_equal(vv[0],vv[1]) and np.array_equal(vv[0],vv[-1]) and np.array_equal(vv[0],vv[-2]) for vv in data.values())
            print('seam',vel,err,matching)
            assert matching
            seatpose=fs[0]
            print('head',max(angle(f.rot('head').T@fs[0].rot('head')) for f in fs))
        else:
            info[n]['cup']=positions
            print('bowl low',min(z for a,R,z in positions),'high',max(a[2] for a,R,z in positions),'error',np.max(wh,axis=0))
            for idx in [0,81,91,96,98,102,105,108,111,123]:
                print('bowl',idx,positions[ts.searchsorted(idx)][0],positions[ts.searchsorted(idx)][2])
            for k in sides:
                begin=81 if k=='R' else 123
                width=[1000*x for x,t in zip(hand[k],ts) if t>=begin]
                drift=max(norm(f.pos('fingers'+k)-full[begin].pos('fingers'+k)) for f,t in zip(fs,ts) if t>=begin)
                print(k,'contact height',min(width),max(width),'mm; drift',drift*1000)
                contact[k]=drift
            ph=np.unwrap(np.arctan2(np.array(wipe)[:,1],np.array(wipe)[:,0]))
            rounds=(ph[-1]-ph[0])/(2*pi)
            print('wipe',rounds,'z min/max',np.min(rtips,axis=0),np.max(rtips,axis=0))
            match=['root','hips','spine','chest','back','belt']+[a+k for k in sides for a in ('leg','shin','foot','toe')]
            mismatch=max(norm(f.pos(q)-seatpose.pos(q)) for f in [fs[0],fs[-1]] for q in match)
            print('sit registration',mismatch)
            assert mismatch<.00001
            for q in match:
                assert all(np.max(abs(f.rot(q)-seatpose.rot(q)))<1e-6 for f in (fs[0],fs[-1]))
            assert abs(rounds-2)<1e-4 and max(contact.values())<1e-5
            assert min(z for _,_,z in positions)>.35999
            assert abs(max(a[2] for a,R,z in positions)-.495)<1e-5
            for t in [0,81,105,108,111]:
                a,R,z=positions[ts.searchsorted(t)]
                assert norm(R@Z-(Z if t<=81 else -Z))<.00001
                if t!=105:assert abs(z-.36)<1e-5
                if t>=108:assert norm(a-v(-.1,.55,.395))<1e-5
            assert max(p[2] for p in rtips)<.069
            info[n].update(rounds=rounds,registration=mismatch)
            # Transform for a Y-up prop centred midway between rim and base.
            idx=current.ids['gripL']
            T=np.linalg.inv(current.bind[idx])
            r=C@fs[0].rot('gripL')@C.T@T[:3,:3]
            L=np.linalg.solve(r,C@(positions[0][0]-fs[0].pos('gripL')))
            rot=Matrix(np.linalg.inv(r)).to_quaternion()
            info[n].update(loc=L,quat=[rot.x,rot.y,rot.z,rot.w])
            for t,f,(a,R,z) in zip(ts,fs,positions):
                if t>111:break
                m=C@f.rot('gripL')@C.T@T[:3,:3]
                assert norm(C@a-C@f.pos('gripL')-m@L)<1e-5
                assert norm(m@np.array(rot.to_matrix())-C@R@C.T)<1e-5
            print('Y-up prop',L,info[n]['quat'])
        # sudden changes of direction and irregular roll at transitions
        for joint in ('gripR','gripL','foreL','foreR','handR','handL'):
            coords=np.array([f.pos(joint) for f in full])
            accel=np.linalg.norm(np.diff(coords,n=2,axis=0),axis=1)*1000
            print('peak acceleration mm/frame squared',joint,round(accel.max(),2),accel.argmax()+1)
    return rows,info,contact
from collections import defaultdict
rows,info,contact=stats()
