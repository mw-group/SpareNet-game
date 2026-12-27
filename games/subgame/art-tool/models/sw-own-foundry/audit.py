from check import *
def verify(gl):
    g=gl.g
    assert set(gl.clips)==set(names)
    assert len(g['meshes'])==len(g['images'])==len(g['skins'])==1
    assert gl.img()==body.img()
    assert len(gl.joints)==32 and len(gl.nodes)==34 and 'cameras' not in g
    for k in range(6):assert np.array_equal(gl.arr(k),body.arr(k))
    for k in range(28):assert np.array_equal(gl.arr(6)[k],body.arr(6)[k]) or np.max(abs(gl.arr(6)[k]-body.arr(6)[k]))<.000002
    for a in g['animations']:
        assert all(s['interpolation']=='LINEAR' for s in a['samplers'])
        assert set(c['target']['node'] for c in a['channels'] if c['target']['path']=='rotation')==set(gl.joints)
    for i,n in enumerate(names):
        ts,ch=gl.clips[n];assert abs(ts[-1]-ends[i])<1e-6
        assert np.all(np.diff(ts)>0)
        print(n)
        tests=[]
        for t,src in ((0,starts[i]),(ends[i],exits[i])):
            f=gl.pose(n,t)
            ref=initial[src]
            ready=sources[src];a=ready.clips[src+'-ready' if src else 'ready'][1]
            for k in bones:
                if k not in ready.ids:continue
                idx=ready.ids[k]
                q=a[idx,'rotation'][0] if (idx,'rotation') in a else np.array(ready.nodes[idx].get('rotation',[0,0,0,1]))
                r=ch[gl.ids[k],'rotation'][0 if t==0 else -1]
                assert min(norm(unit(q)-unit(r)),norm(unit(q)+unit(r)))<1e-6,k
            tests.append(err(f,ref))
            assert err(f,ref)<1e-6
        print('pose err',tests)
    return True
def measure(gl):
    for i,n in enumerate(names):
        ts,ch=gl.clips[n]
        ts=np.unique(np.round(np.r_[ts,np.arange(0,ends[i],1/240)],7))
        prev=None;peak=[];axe=[];pts=[];wpos=[];pes=[];grips=[]
        held=gl.pose(n,stops[i][0])
        for t in ts:
            f=gl.pose(n,t)
            if stops[i][0]<=t<=stops[i][1]:
                keys=list(bones) if i!=3 else ['gripR','foreR','armR','gripL','chest','head','hips']
                pes.append(max(norm(f.pos(k)-held.pos(k)) for k in keys))
            if i==3 and .60<=t<=.76:
                wpos.append(f.pos('gripR')+mount(f)@v(0,.4,.13))
            if i==2 and .313<=t<=1.225:
                grips.append(abs((f.pos('gripL')-f.pos('gripR'))@mount(f)[:,1]-.95))
            tip=f.pos('gripR')+mount(f)@[v(0,1.3,0),v(0,-.45,0),v(0,1.45,0),v(0,.4,.13)][i]
            pts.append(tip)
            if prev and t-prev[0]>.001:
                if stops[i][1]<t<=(.7201 if i==1 else hits[i][1]):
                    speed=norm(tip-prev[1])/(t-prev[0]);peak.append((speed,t))
                if i==3 and .7<=t<=.84:axe.append((norm(f.pos('gripL')-prev[2])/(t-prev[0]),t))
            prev=(t,tip,f.pos('gripL'))
        print(n,'peak',max(peak),'tap',max(axe,default=None),'wind-up drift mm',max(pes)*1000,'axe hold mm', max([norm(pt-wpos[0]) for pt in wpos],default=0)*1000,'lead support mm',max(grips,default=0)*1000)
if __name__=='__main__':
    gl=File('out/sw-own-foundry.glb')
    verify(gl);measure(gl)
