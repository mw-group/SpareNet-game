"""Read back the actual glTF interpolation, with the game's forward track restored."""
from bake import *
speed={'walk':1.6*Y,'jog':4.4*Y,'run':6.6*Y,'strafeL':-2.2*X,'strafeR':2.2*X,'back':-2*Y,'guard-walk':2.2*Y}
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def angleerr(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p)
def rotation_gap(f,g):
    # orientation in SO(3), ignoring rounding of the float inverse binds
    return max(degrees(acos(np.clip((np.trace(axes(*f.rot(k).T[:2]).T@axes(*g.rot(k).T[:2]))-1)*.5,-1,1))) for k in bones)
def check(gl,ray=None):
    rows=[];extra=[];matches=[];loops=[];problems={}
    assert len(gl.g['meshes'])==1 and len(gl.joints)==32 and gl.names==walk.names
    assert list(gl.clips)==['great-'+n for n in names] and gl.im==walk.im
    original=File('refs/sw-body.glb')
    assert all(np.array_equal(gl.arr(i),original.arr(i)) for i in range(6))
    assert np.array_equal(gl.arr(6)[:28],original.arr(6))
    assert gl.im==original.im and all(len(a['channels'])==34 and all(s['interpolation']=='LINEAR' for s in a['samplers']) for a in gl.g['animations'])
    ready=gl.pose('great-ready',0)
    for n in names:
        nm='great-'+n
        ts,data=gl.clips[nm]
        T=dur[n];assert abs(ts[-1]-T)<1e-5 and (np.diff(ts)>0).all()
        def pose(t):return gl.pose(nm,t)
        test=np.unique(np.round(np.r_[ts,np.arange(0,T,1/30)],7))
        fs=[pose(t) for t in test]
        errs=[];minimum=[];knee=[];elbow=[];drift=[];coll=[];cloth=[];bmin=[];events=[]
        plant={k:None for k in sides}
        for t,f in zip(test,fs):
            assert norm(f.pos('root'))<.00001 and angle(f.rot('root'))<.15
            for k in sides:
                knee.append(bend(f,'leg'+k,'shin'+k));elbow.append(bend(f,'arm'+k,'fore'+k))
                travelpos=t*speed.get(n,O)+offset(n,t)*Y
                pt=f.pos('toe'+k)+f.rot('toe'+k)@v(0,.045 if n in speed else .047,-.027)+travelpos
                if n in speed:on=abs(pt[2])<.0015
                elif n in ('ready','idle','guard'):on=True
                else:on=curve(t,tracks(n)[3 if k=='L' else 4])[-1]<1.e-7
                if on:
                    if plant[k] is None:plant[k]=pt
                    drift.append((norm(pt[:2]-plant[k][:2]),k,float(t)))
                else:plant[k]=None
            m=skin(gl.meshes[0],f)
            minimum.append((float(m[:,2].min()),float(t)))
            bmin.append((float(steelmin(f)),float(t)))
            d=blade(f)[:,1];g=f.pos('gripR')
            if n not in ['idle','guard','guard-walk','toss'] and not (n in ['kill','backstab'] and .149<=t<=T-.25):
                errs.append((norm(f.pos('gripL')-g+.24*d),float(t)))
            if ray:ray(n,t,f,m,coll,cloth)
        fs30=[pose(t) for t in np.r_[np.arange(0,T-.0001,1/30),T]]
        worst=max((*angleerr(f,g),i) for i,(f,g) in enumerate(zip(fs30,fs30[1:])))
        a=max(drift,default=(0,));b=min(minimum);c=min(bmin);e=max(errs,default=(0,))
        row=f'| {nm} | {T:.2f} | {len(ts)} | {a[0]*1000:.2f} | {b[0]*1000:.1f} | {c[0]*1000:.1f} | {e[0]*1000:.2f} | {min(knee):.1f}–{max(knee):.1f} | {min(elbow):.1f}–{max(elbow):.1f} | {worst[0]:.1f} |'
        rows.append(row)
        print(row,worst[1:],flush=True)
        if a[0]>.012 or b[0]<-.009 or c[0]<-.009 or e[0]>.009 or worst[0]>60:
            print('inspect',a,b,c,e)
        if coll or cloth:
            print('collisions',n,len(coll),coll[:4],len(cloth),cloth[:5])
            problems[n]=(coll,cloth)
        if n in names[9:19]:
            h=.000005;a=pose(h);b=pose(float(ts[-1])-h)
            pose_end=pose(float(ts[-1]))
            dv=max(norm((a.pos(k)-fs[0].pos(k))-(pose_end.pos(k)-b.pos(k)))/h for k in bones)
            loops.append((max(norm(fs[0].pos(k)-fs[-1].pos(k)) for k in bones),dv,n))
        else:
            matches.append((rotation_gap(fs[-1],ready),n,'end',max(norm(fs[-1].pos(k)-ready.pos(k)) for k in bones)))
            if n not in ['run-hit','roll-hit','fall-hit']:
                ref=gl.pose('great-light1',1.08) if n=='light2' else gl.pose('great-light2',1.1) if n=='light3' else ready
                matches.append((rotation_gap(fs[0],ref),n,'start',max(norm(fs[0].pos(k)-ref.pos(k)) for k in bones)))
        checktime={'light1':.66,'light2':.62,'light3':.70,'heavy':1,'run-hit':.58,'roll-hit':.48,'fall-hit':.05,'kill':.60,'backstab':.55,'ready':0}
        if n in checktime:
            t=checktime[n];f=pose(t);p=tip(f);g=f.pos('gripR')
            if n in ('kill','backstab'):
                z=1.1 if n=='kill' else 1
                p=g+(p-g)*(z-g[1])/(p[1]-g[1])
            extra.append(f'| {nm} | {t:.2f} | {p[0]:.3f} | {p[1]:.3f} | {p[2]:.3f} |')
        if n=='heavy':
            hold=max(max(norm(f.pos(k)-pose0.pos(k)) for k in bones) for pose0 in [pose(.52)] for t,f in zip(test,fs) if .44<=t<=.60)
            print('measure',hold)
    print('join angle',max(x[0] for x in matches),'max velocity delta',max(x[1] for x in loops))
    json.dump(dict(rows=rows,extra=extra,loop=max(x[0] for x in loops),vel=max(x[1] for x in loops),joins=max(x[3] for x in matches),hold=hold,rotation=max(x[0] for x in matches),issues=problems),open('tmp/results.json','w'))
if __name__=='__main__':check(File('out/sw-moves-great.glb'))
