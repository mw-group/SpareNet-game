from bake import *
from collections import defaultdict
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def turns(f,g):
    return [(angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p]
def err(f,g,omit=()):
    return max(norm(f.pos(n)-g.pos(n)) for n in bones if n not in omit)
def check(gl,bvh=None):
    rows=[];text=[];outs=[]
    for i,n in enumerate(names):
        ts,tracks=gl.clips[n]
        key_count=len(ts)
        ts=np.unique(np.round(np.r_[ts,np.arange(0,ends[i],1/120)],7))
        fs=[gl.pose(n,t) for t in ts]
        assert all(norm(f.pos('root'))<1e-7 and norm(f.rot('root')-I)<1e-5 for f in fs)
        m=gl.meshes[0];wp=File(tools[i]).meshes[0];F=m['F'].tolist();T=wp['F'].tolist()
        labels=np.array(list(bones))[m['W'][m['F']].mean(axis=1).argmax(1)]
        lo=[];legs=[];arms=[];armspeed=[];col=defaultdict(list);velmax=[];contacts={};lift=0;slips=[];hold=[];touch=[]
        crossings=defaultdict(list);grip_hits=defaultdict(list)
        toolpos=wp['P'][wp['F']].mean(1)
        for t,f in zip(ts,fs):
            ctl=actions[i](float(t))
            p=points(m,f);q=prop(wp,f)
            if i==1 and t>.720001:q=v(0,1.2,.45)+wp['P']@shaft(0,90,180).T
            lo.append((p[:,2].min(),q[:,2].min()))
            if bvh:
                a=bvh.FromPolygons(p.tolist(),F,all_triangles=True)
                b=bvh.FromPolygons(q.tolist(),T,all_triangles=True)
                hits0=a.overlap(b)
                for key in set(str(labels[k]) for k,u in hits0):
                    if key.startswith(('hand','fingers')):grip_hits[key].append(round(float(t),4))
                for one,two in set(tuple(sorted([str(labels[j]),str(labels[k])])) for j,k in a.overlap(a) if j<k and labels[j]!=labels[k] and (labels[j].startswith(('hand','fore','fingers')) or labels[k].startswith(('hand','fore','fingers')))):
                    if one[-1]==two[-1] and one.startswith(('arm','fore','hand','fingers')) and two.startswith(('arm','fore','hand','fingers')):continue
                    crossings[one+'-'+two].append(round(float(t),3))
                for part in set(labels[k] for k,u in hits0):
                    xyz=toolpos[[u for k,u in hits0 if labels[k]==part]]
                    if part.startswith(('hand','fingers')):
                        if part.endswith('R') and xyz[:,1].max()<.12:continue
                        if part.endswith('L') and i in (1,2,3):continue
                    col[str(part)].append(round(float(t),3))
                for bone_ in ['cape1','cape2','skirtF','skirtB']:
                    s,e=bones[bone_][1:];vec=f.rot(bone_)@(e-s)
                    origin=f.pos(bone_)
                    hit,normal,j,d=a.ray_cast(origin,unit(vec),norm(vec))
                    if hit is not None:col[bone_+'/'+str(labels[j])].append(round(float(t),3))
            for s in sides:
                legs.append(bend(f,'leg'+s,'shin'+s));arms.append(bend(f,'arm'+s,'fore'+s))
                on,tilt,x,y,spin=ctl.ground[s]
                if not on:continue
                # displacement of a fixed material point on the contacting sole
                pivot=v(0,.190,-.08)
                actual=f.pos('foot'+s)+f.rot('foot'+s)@pivot+Y*dist(i,t)
                ref=v(x,y,.08)+yaw(spin)@pivot
                slips.append(norm(actual-ref))
                contacts.setdefault((s,round(float(x),3),round(float(y),3)),[]).append(actual)
        print("interpolation samples",len(ts))
        for series in contacts.values():
            arr=np.array(series)
            slips.append(np.linalg.norm(arr[None]-arr[:,None],axis=2).max())
        a,b=stops[i]
        fixed=[f for t,f in zip(ts,fs) if a<=t<=b]
        read=['gripR','handR','gripL','handL','hips','head'] if i==3 else list(bones)
        deviation=max(norm(f.pos(k)-fixed[0].pos(k)) for f in fixed for k in read)
        if i==3:
            fixed=[f for t,f in zip(ts,fs) if .6<=t<=.76]
            deviation=max(deviation,max(norm(f.pos('gripR')-fixed[0].pos('gripR')) for f in fixed))
        for t,f in zip(ts,fs):
            if t+1/30>ends[i]+.000001:continue
            g=gl.pose(n,t+1/30)
            for d,k in turns(f,g):
                velmax.append((round(float(d),2),k,round(float(t),3)))
        pos=max(err(fs[0],initial[starts[i]]),err(fs[-1],initial[exits[i]],list(bones)[-4:] if i==1 else ()))
        rows.append(f'| {n} | {ends[i]:.2f} | {key_count} | {1000*max(slips):.3f} | {1000*np.min(lo,0)[0]:.2f} | {1000*np.min(lo,0)[1]:.2f} | {min(legs):.1f}–{max(legs):.1f} | {min(arms):.1f}–{max(arms):.1f} | {max(velmax)[0]:.1f} |')
        print(rows[-1], 'end mm',round(pos*1000,4),'hold mm',round(deviation*1000,4))
        print('turns',sorted(velmax,reverse=True)[:6])
        print('collision',[(key,len(vals),vals[:3],vals[-3:]) for key,vals in col.items()])
        print('self',[(key,len(vals),vals[:3],vals[-3:]) for key,vals in crossings.items()])
        if i==3:print('palm on axe',[(k,vv) for k,vv in grip_hits.items() if k.endswith('L')])
        outs.append((deviation,pos,col,crossings,grip_hits))
    return rows,outs
if __name__=='__main__':check(File('out/sw-own-foundry.glb'))
