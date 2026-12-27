"""Metrics from the delivered glTF channels and vertex weights in game space."""
from steps import *
from verify import Read,matrix
import json
def angvel(a,b,dt):
    q=matrix(a,[0]*3,1)[:3,:3].T@matrix(b,[0]*3,1)[:3,:3]
    z=q-q.T
    vec=np.array([z[2,1],z[0,2],z[1,0]])/2
    return np.degrees(vec*np.arcsin(mag(vec))/max(mag(vec),1.e-12))/dt

def verify():
    gl=Read('out/sw-side-ladler.glb')
    ref=Read('refs/sw-ladler.glb')
    g=gl.g
    for key,val in ref.g.items():
        if key not in ('accessors','bufferViews','buffers','animations'):assert g[key]==val
    assert g['bufferViews'][:14]==ref.g['bufferViews'][:14]
    assert g['accessors'][:13]==ref.g['accessors'][:13]
    end=ref.g['bufferViews'][14]['byteOffset']
    assert gl.raw[:end]==ref.raw[:end]
    print('IDENTICAL',end,'bytes')
    assert list(gl.anim)==list(lengths) and set(bones)==set(gl.names)
    assert len(g['animations'])==4 and len(g['skins'])==1
    assert np.max(abs(gl.pose()-np.eye(4)))<.00005
    p,t,j,w,uv=gl.meshes[0]
    verts,ids,inverse=np.unique(p,axis=0,return_index=True,return_inverse=True)
    q,f,_,_,_=gl.meshes[1]
    _,ids2,inv2=np.unique(q,axis=0,return_index=True,return_inverse=True)
    T=np.vstack([inverse[t],len(ids)+inv2[f]])
    adj=defaultdict(set)
    for tri in T:
        for i in tri:adj[i].update(tri)
    unseen=set(adj);sizes=[]
    while unseen:
        todo=[unseen.pop()];num=1
        for vtx in todo:
            for x in adj[vtx]&unseen:unseen.remove(x);todo.append(x);num+=1
        sizes.append(num)
    print('Welded shells',sizes,'triangles',len(T))
    assert len(sizes)==2
    sole={k:np.where((verts[:,1]<.00001)&(verts[:,0]*s>0))[0] for k,s in sides.items()}
    print('sole vertices',list(map(len,sole.values())))
    metal=np.where((verts[:,2]>.84)&(verts[:,1]<.99))[0]
    disc=q[:,1]<q[:,1].min()+.001
    rim=~disc
    output={}
    for name,(times,ch) in gl.anim.items():
        state=Walk(name)
        assert abs(times[-1]-state.T)<5.e-6 and times[0]==0.
        assert np.diff(times).min()>0.
        assert all(np.array_equal(a[0],a[-1]) for a in ch.values())
        assert all(np.abs(np.linalg.norm(a,axis=1)-1).max()<1e-5 for (i,path),a in ch.items() if path=='rotation')
        vel=spin=0.
        for (i,path),a in ch.items():
            da=times[1]/30;db=(times[-1]-times[-2])/30
            if path=='rotation':spin=max(spin,mag(angvel(*a[:2],da)-angvel(*a[-2:],db)))
            elif path=='translation':vel=max(vel,1000*mag((a[1]-a[0])/da-(a[-1]-a[-2])/db))
        print(name,'velocity seam mm/s, deg/s',vel,spin)
        sample=np.unique(np.r_[np.arange(0,state.T+.001,1/16),[x for route in state.route.values() for step in route for x in step[2:4]]])
        heights=[];cup=[];steel=[];under=[];slips=[];gaps=[];planes=[];root=[];knee=[];elbow=[];pole=[];elbowpole=[]
        poses=[]
        mats=gl.pose(name,0)
        home='hollow' if state.fast else 'holds'
        delta=1000*np.linalg.norm(gl.deform(mats,0)-ref.deform(ref.pose(home),0),axis=1)
        for time in sample:
            M=gl.pose(name,time)
            P=gl.deform(M,0)[ids];Q=gl.deform(M,1)
            poses.append(np.vstack([P,Q[ids2]]) if not state.fast else P)
            root.append(abs(M[gl.names.index('root')]-np.eye(4)).max())
            under.append(min(P[:,2].min(),Q[:,2].min()))
            if state.fast:assert np.ptp(Q,axis=0).max()<.00001
            else:
                heights.append(Q[:,2].mean())
                planes.append(max(np.ptp(Q[disc,2]),np.ptp(Q[rim,2])))
                steel.append(P[metal,2])
            def axis(n):
                return M[gl.names.index(n),:3,:3][[0,2,1]][:,[0,2,1]]
            def pt(n,p=None):
                if p is None:p=origin(n)
                return axis(n)@p+M[gl.names.index(n),[0,2,1],3]
            cup.append(pt('bowl')[2])
            footCount=0
            gaps.append(P[sole['L'],0].min()-P[sole['R'],0].max())
            for k,s in sides.items():
                foot,rot,plant=state.foot(k,time)
                if plant:
                    footCount+=1
                    world=P[sole[k]]+state.speed*time*X
                    anchor=foot+state.speed*time*X
                    slips.append(np.linalg.norm(world-(verts[sole[k]][:,[0,2,1]]+anchor-joint(k,'foot')),axis=1).max())
                # Signed pole distance and flexion for both two-link solvers.
                for A,B0,C,poleDir,dist,flex in [
                  (pt('leg'+k),pt('shin'+k),pt('foot'+k),Y,pole,knee),
                  (pt('shoulder'+k),pt('arm'+k),pt('arm'+k,joint(k,'elbow')),axis('chest')@(s*X),elbowpole,elbow)]:
                    line=unit(C-A)
                    dist.append(poleDir@(B0-A-line*((B0-A)@line)))
                    flex.append(degrees(np.arccos(np.clip(unit(B0-A)@unit(C-B0),-1,1))))
            assert footCount>0
        F=T[:len(t)] if state.fast else T
        keep=np.isclose(sample*8,np.round(sample*8),rtol=0,atol=1e-6)
        np.savez('tmp/'+name+'.npz',P=np.array(poses,'<f4')[keep],T=F,times=sample[keep])
        stats=dict(slip=1000*max(slips),floor=1000*min(under),soleGap=1000*min(gaps),
                   minKnee=min(knee),maxKnee=max(knee),kneePole=1000*min(pole),
                   minArm=min(elbow),maxArm=max(elbow),armPole=1000*min(elbowpole),
                   maxRoot=max(root),seamV=vel,seamR=spin,startRMS=np.mean(delta**2)**.5,startMax=delta.max())
        if not state.fast:
            stats.update(cupRise=1000*np.ptp(cup),metalRise=1000*np.ptp(steel,axis=0).max(),leadSlope=1000*max(planes),leadRise=1000*np.ptp(heights))
        output[name]=stats
        print(name,{k:round(float(value),6) for k,value in stats.items()},flush=True)
        assert max(root)<1e-5 and max(slips)<.02 and min(gaps)>0 and min(under)>-.015
        assert min(elbowpole)>0 and min(pole)>0
        assert state.fast or (max(planes)<.0001 and np.ptp(steel,axis=0).max()<.01)
    Path('tmp/measurements.json').write_text(json.dumps(output,indent=2))
if __name__=='__main__':verify()
