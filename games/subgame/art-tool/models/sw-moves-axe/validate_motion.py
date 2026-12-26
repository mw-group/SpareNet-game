from bake import *
from audit import intrusions,m,labels
from prop import V
speeds={'walk':1.6*Y,'jog':4.4*Y,'run':6.6*Y,'strafeL':-2.2*X,'strafeR':2.2*X,'back':-2*Y,'guard-walk':2.2*Y}
def bend(f,j,k):
    R=f.rot(j)@rest[j][1];d=f.rot(k)@rest[k][1][:,0]
    return degrees(atan2(-R[:,1]@d,R[:,0]@d))
def world(n,t):return travel(n,t)*Y+speeds.get(n,O)*t
def drift(n,ts,fs):
    maxslip=0;at=''; count=0
    for k in sides:
        for b,delta in [('toe',v(0,.043,-.027)),('foot',v(0,-.058,-.08))]:
            a=np.array([world(n,t)+f.pos(b+k)+f.rot(b+k)@delta for t,f in zip(ts,fs)])
            # At a rolling foot monitor either end while it stays on the ground.
            begin=None
            for i in range(len(a)+1):
                if i<len(a) and a[i,2]<.0015:
                    if begin is None:begin=i
                elif begin!=None:
                    if i-begin>1:
                        slip=np.linalg.norm(a[begin:i,:2]-a[begin,:2],axis=1).max()
                        count+=1
                        if slip>maxslip:
                            maxslip=slip;at=(k,b,round(float(ts[begin]),3),round(float(ts[i-1]),3))
                    begin=None
    return 1000*maxslip,at,count
def joint_error(f,g):
    return max(norm(f.pos(k)-g.pos(k)) for k in bones)
def filecheck(write=False):
    gl=Glb(output);ref=Glb('body')
    assert len(gl.meshes)==1 and len(gl.bind)==32 and len(gl.clips)==20
    assert all(gl.view(i)==ref.view(i) for i in range(7))
    assert all(s['interpolation']=='LINEAR' for a in gl.g['animations'] for s in a['samplers'])
    assert all((ts[-1]==duration[n[4:]] and len(d)==34+(n=="axe-jog") and np.all(np.diff(ts)>0)) for n,(ts,d) in gl.clips.items())
    base=gl.pose('axe-ready',0)
    rows=[];touches=[];errs=[];cyc=[];hit={}
    for n,d in duration.items():
        name='axe-'+n
        ts,tracks=gl.clips[name]
        if n in stride:
            err=max(np.max(abs(a-walk.clips[n][1][k])) for k,a in tracks.items() if k[0] in low)
            if err>1e-5:print('leg differs',err)
        frames=np.unique(np.round(np.r_[np.arange(0,d,1/30),d],6))
        ts=np.union1d(frames,ts)
        fs=[gl.pose(name,t) for t in ts]
        assert max(norm(f.pos('root')) for f in fs)<1e-6
        full=[fs[i] for i in np.searchsorted(ts,frames)]
        turn=max((*maxrot(a,b),round(float(t),3)) for a,b,t in zip(full,full[1:],frames[1:]))
        slip,at,cts=drift(n,ts,fs)
        body=[];tools=[];strikes=[];clash=set()
        for f,t in zip(fs,ts):
            P=points(m,f);M=axe(f)[0]
            body.append(P[:,2].min())
            tools.append(M[:,2].min());strikes.append(M[:,1].max())
            shaft,blade=intrusions(f,P)
            clash|=shaft|blade
        bends=np.array([[bend(f,j+k,b+k) for k in sides for j,b in [('leg','shin'),('arm','fore')]] for f in fs]).reshape(-1,2)
        kn,el=bends.T
        if n in loops:
            h=.00001
            pos=joint_error(fs[0],fs[-1]);a=gl.pose(name,h);b=gl.pose(name,d-h)
            vel=max(norm((a.pos(k)-fs[0].pos(k))-(fs[-1].pos(k)-b.pos(k)))/h for k in bones)
            cyc.append((pos*1000,vel,n))
        else:
            first={'light2':('axe-light1',.68),'light3':('axe-light2',.70)}
            start=gl.pose(*first[n]) if n in first else base
            for f,x in [(fs[-1],base)]+([] if n in ('run-hit','roll-hit','fall-hit') else [(fs[0],start)]):
                errs.append((joint_error(f,x)*1000,*maxrot(f,x),n))
        row=f'| {name} | {d:.2f} | {len(tracks["hips","rotation"])} | {slip:.2f} | {max(0,-min(body)*1000):.1f} | {max(0,-min(tools)*1000):.1f} | {kn.min():.1f}–{kn.max():.1f} | {el.min():.1f}–{el.max():.1f} | {turn[0]:.1f} |'
        print(row,at,turn[1:],clash or '',flush=True)
        rows.append(row)
        if n in blows:
            vels=np.diff(np.array([edge(f)+world(n,t) for f,t in zip(fs,ts)]),axis=0)/np.diff(ts)[:,None]
            speed=np.linalg.norm(vels,axis=1)
            j=np.argmax(speed);when=ts[j:j+2].mean()
            orient=mount(fs[j])[1][:,2]@unit(vels[j])
            hit[n]=(when,speed[j],max(strikes),orient)
            print('peak %.4f %.1f m/s forward %.3f edge dot %.2f'%hit[n])
    print('Closure',max(errs),max(a[1] for a in errs),max(cyc),max(s[1] for s in cyc))
    if write:return rows,errs,cyc,hit
if __name__=='__main__':filecheck()
