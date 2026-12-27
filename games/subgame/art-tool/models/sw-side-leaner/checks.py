"""Independent measurements on the delivery with the game transform applied."""
from pathlib import Path
import numpy as np
from glb import File,ref,target,unit,rot
from steps import N,score
def norm(x):return np.linalg.norm(x,axis=-1)
def delta(Q):
    # Spatial angular velocities (degrees per second) at each key interval.
    d=np.array([rot(q) for q in Q])
    d=d[1:]@d[:-1].transpose(0,2,1)
    v=(d-d.transpose(0,2,1))[:,[2,0,1],[1,2,0]]*.5
    return 30*np.degrees(v*np.sinc(np.arcsin(np.clip(norm(v),0,1))[:,None]/np.pi)**-1)
def legangle(a,b,c):
    l=unit(b-a);r=unit(c-b)
    return np.degrees(np.arctan2(norm(np.cross(l,r)),l@r))
def test(m,name,idle):
    lead,direction,phase,a,b,catch,release,close=score[name]
    sl={k:m.sole(k) for k in 'LR'}
    assert all(sl[k].sum()==127 for k in 'LR')
    tr=m.A[name]
    assert all(len(v)==43 for v in tr.values()) and len(tr)==26
    assert np.max(np.ptp(tr[m.idx['root'],'rotation'],axis=0))==0
    seam=max(norm(delta(Q)[0]-delta(Q)[-1]) for (n,path),Q in tr.items() if path=='rotation')
    v=30*np.diff(tr[m.idx['hips'],'translation'],axis=0)
    speed=norm(v[0]-v[-1])*1000
    sample=10
    times=np.arange(N*sample+1)/sample
    arr=[];floor=[];headings=[];knees=[];elbows=[];root=[]
    for t in times:
        P=m.pose(name,t)
        if t==0:first=P
        root.append(norm(m.bone('root')))
        headings.append([abs(np.degrees(np.arctan2(*m.skin[m.names.index(n),[0,2],2]))) for n in ('hips','chest','head')])
        floor.append(P[:,2].min())
        arr.append([P[sl[k]] for k in 'LR'])
        for k in 'LR':
            for typ,chain,result in [('knee',('leg','shin','foot'),knees),('elbow',('arm','fore','hand'),elbows)]:
                A,B,C=[m.bone(n+k) for n in chain];e=unit(C-A)
                # Middle joint displacement from the root-to-effector line.
                u=B-A-(B-A)@e*e
                pole=np.array([0,0,1.]) if typ=='knee' else np.array([(-1 if k=='R' else 1)*(.93 if k=='R' else .54),-.21,-1])
                result.append((legangle(A,B,C),u@unit(pole)))
    assert np.array_equal(P,first) and max(root)==0.
    raw=np.array(arr)
    sep=raw[:,0,:,0].min(1)-raw[:,1,:,0].max(1)
    assert min(sep)>0
    gap=raw[:,:,:,2].min(2)
    assert max(gap.min(1))<.003 and min(floor)>-.015
    drift=[];ground=[];contacts=[]
    for i,k in enumerate('LR'):
        start,stop=(catch,N) if k==lead else (close,release+N)
        a,b=start-phase,stop-phase
        times=np.arange(a*sample,b*sample+1)
        ix=times%(sample*N)
        travel=(direction*.02/sample)*times[:,None,None]*np.array([1.,0,0])
        world=raw[ix,i]+travel
        drift.append(1000*norm(world-world[:1]).max())
        ground.append(1000*abs(gap[ix,i]).max())
        contacts.append(f'{k} {a%N}–{b%N if b%N else N}')
    delta_idle=1000*np.sqrt(np.mean(norm(first-idle)**2))
    lo,hi=np.min(knees,0),np.max(knees,0);u,w=np.min(elbows,0),np.max(elbows,0)
    yaw=np.max(headings,0)
    print(name,'drift',np.round(drift,4),'floor',min(floor)*1000,'stance',ground,'idle',delta_idle,'gap',min(sep))
    print('angle',lo,hi,u,w,'heading',yaw,'seam',seam,speed)
    assert max(drift)<20 and lo[1]>0 and u[1]>0
    assert seam<.01 and speed<.01
    return [name,', '.join(contacts),f'{drift[0]:.2f} / {drift[1]:.2f}',f'{max(0,-1000*min(floor)):.2f}',f'{min(sep)*1000:.0f}',f'{lo[0]:.1f}–{hi[0]:.1f}',f'{u[0]:.1f}–{w[0]:.1f}',f'{lo[1]*1000:.0f} / {u[1]*1000:.0f}',f'{yaw[0]:.1f} / {yaw[1]:.1f} / {yaw[2]:.1f}',f'{delta_idle:.1f}',f'{seam:.4f} / {speed:.4f}']
def report(m,shells,hits):
    source=File(ref)
    assert set(m.A)==set(score)
    for k in source.g.keys()-{'buffers','bufferViews','accessors','animations'}:assert m.g[k]==source.g[k]
    assert m.g['accessors'][:7]==source.g['accessors'][:7]
    assert m.g['bufferViews'][:8]==source.g['bufferViews'][:8]
    assert m.bin[:611948]==source.bin[:611948]
    assert max(hits.values())==0
    idle=source.pose('idle',0)
    data=[test(m,name,idle) for name in m.A]
    labels=['Measurement','Stance frames, wrapping through zero','Max slip L / R (mm)','Deepest floor penetration (mm)','Min lateral gap between feet (mm)','Knee flexion (°)','Elbow flexion (°)','Min bend toward pole, knee / elbow (mm)','Max heading error, hips / chest / head (°)','RMS vertex distance to idle at cut (mm)','Seam velocity difference, angular (°/s) / linear (mm/s)']
    table=['| '+' | '.join([label,*values])+' |' for label,values in zip(labels,zip(*data))]
    table.insert(1,'|:--|--:|--:|')
    notes=f"""# Leaner · lateral walk

{len(m.F):,} triangles · {shells} connected shell after joining UV splits · 1 embedded 1024 × 1024 JPEG · unlit.
The original geometry, UVs, normals, weights, texture and inverse binds match the source byte for byte. All nodes and rest transforms match too.

Only the two side steps are included. Each runs 1.40 s at 30 fps, with linear keys at frames 0–42 for all 25 bones. Root stays fixed at the origin. Add 0.60 m/s along exported +X for left and −X for right, or 0.84 m per cycle. The left foot keeps its forward stagger. The right arm reaches forward for balance on the right step and curls back on the left.

"""+"\n".join(table)+"""

Checked the decoded GLB every tenth of a frame, including the seam. Slip is the largest 3D displacement from touchdown of any of 127 foot and toe vertices per side after adding game travel. At least one sole stays down throughout. Both knees bend forward and elbows bend toward their rear poles. The first and last keys are identical. Velocity differences compare the incoming and outgoing local rotation and translation rates across the cut.

Blender found zero intersections between nonadjacent triangles at all frames and half-frames of both clips. No attacks, held warnings or HIT times apply.

I find the feet harder to distinguish in profile during the gather. I kept the stagger and prioritised the front and elevated game views.

Run `node blender.mjs make.py` from the work folder to rebuild all three files. The supplied motion module imports an absent `refs.rig`, so `support.py` supplies its two-link IK and control math. The pose class and joint frames come from the supplied scripts. Use `python3 -B review.py final` for the large front, profile and elevated strips in `tmp/`.
"""
    Path('out/notes.md').write_text(notes)
if __name__=='__main__':
    m=File(target);idle=File(ref).pose('idle',0)
    for n in m.A:print(test(m,n,idle))
