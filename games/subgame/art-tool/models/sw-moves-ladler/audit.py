"""Measure the file after baking, including GLB interpolation and inverse binds."""
from views import *
import json
def deformed(gl,M):
    return np.vstack([gl.deform(M,i) for i in range(2)])
def audit():
    gl=Read('out/sw-moves-ladler.glb')
    src=Read('refs/sw-ladler.glb')
    for k in src.g:
        if k not in ('animations','accessors','bufferViews','buffers'):assert src.g[k]==gl.g[k]
    start=min(s['input'] for a in src.g['animations'] for s in a['samplers'])
    cut=src.g['accessors'][start]['bufferView']
    split=src.g['bufferViews'][cut]['byteOffset']
    assert gl.raw[:split]==src.raw[:split]
    assert gl.g['accessors'][:start]==src.g['accessors'][:start]
    assert gl.g['bufferViews'][:cut]==src.g['bufferViews'][:cut]
    assert list(gl.anim)==list(lengths)
    assert len(gl.g['skins'])==1 and set(gl.names)==set(bones)
    P,T,J,W,uv=gl.meshes[0]
    table={tuple(p):i for i,p in enumerate(P[:,[0,2,1]])}
    remap=np.array([table[tuple(p)] for p in skin.P.astype('f')])
    mask=gl.meshes[1][0][:,1]<.521
    idx={k:j for j,k in enumerate(gl.names)}
    def apply(k,p):
        m=M[idx[k]]
        return (p[[0,2,1]]@m[:3,:3].T+m[:3,3])[[0,2,1]]
    def get(n,f):
        return deformed(gl,gl.pose(n,f))
    ref={n:deformed(src,src.pose(n,0)) for n in ['holds','hollow']}
    peak={}; rows={}; errors={};links=[]
    for n,ends in zip(lengths,['F-', 'FE','FF','EE','EF','FF','EE','F-','--','-E','F-']):
        for a,t in zip(ends,[0,lengths[n]]):
            if a!='-':links.append(np.max(np.linalg.norm(get(n,t)-ref[{'F':'holds','E':'hollow'}[a]],axis=1)))
    for a,b in [('open','killed'),('killed','rise')]:
        links.append(np.max(np.linalg.norm(get(a,lengths[a])-get(b,0),axis=1)))
    root=slip=height=integer=miss=loop=period=0.;bend=[1.,1.]
    gap=0;worst={}; impact={}; states={}
    for n,T in lengths.items():
        times,ch=gl.anim[n]
        assert abs(times[-1]-T)<.0001
        assert np.all(ch[gl.joints[idx['root']],'translation']==0)
        if n in ['scoop','scoop-empty','hurt','hurt-empty']:
            v0=get(n,0);v1=get(n,T)
            loop=max(loop,np.linalg.norm(v1-v0,axis=1).max())
            # one-sided derivative at both ends of the closed actions
            dv=get(n,.02)-v0-v1+get(n,T-.02)
            period=max(period,np.linalg.norm(dv,axis=1).max()*1500)
        least=0;tilt=0;offset=0;touch={};coll=defaultdict(list);centres=[];mins=[];rim=[];powers=[]
        s=.125
        for t in np.arange(0,T+.001,s):
            M=gl.pose(n,t)
            p=gl.deform(M,0)[remap]; q=gl.deform(M,1)
            root=max(root,np.max(abs(M[idx['root']]-np.eye(4))))
            if t%1==0 or t==T:
                target=animate(n,t)
                miss=max(miss,np.linalg.norm(p-vertices(target),axis=1).max())
                integer=max(integer,np.ptp(q[mask,2]))
                assert target.liquid or np.ptp(q,axis=0).max()<1.e-5
            if t%.5==0 or n in attacks and abs(t-attacks[n][0])<5:
                i,j=hits(skin,p)
                for pair in set('/'.join(sorted((skin.labels[a],skin.labels[b]))) for a,b in zip(i,j)):
                    coll[pair].append(float(t))
            delta=travel(n,t)*Y
            for k in sides:
                sole=p[skin.loops['leg'+k][11]]+delta
                grounded=n!='die' and n!='fill' and not n.startswith('scoop')
                if n=='die':grounded=t<=(3 if k=='R' else 18) or t>=(18 if k=='R' else 33)
                if n=='fill':grounded=(t<=4 or 16<=t<=40 or t>=48) if k=='R' else (t<=3 or 12<=t<=43 or t>=49)
                if n.startswith('scoop'):
                    grounded=(t<=16.5 or t>=23) if k==('R' if n.endswith('empty') else 'L') else (t<=25 or t>=39)
                if grounded:
                    if k not in touch:touch[k]=sole
                    offset=max(offset,np.linalg.norm(sole-touch[k],axis=1).max())
                else:touch.pop(k,None)
                # Signed pole test using the reconstructed world-space hinge
                # rather than Euler limits, which break across the shoulder carry.
                c=M[idx['chest']][:3,:3][[0,2,1]][:,[0,2,1]]
                for j,(a,b,m,pt,pole) in enumerate([
                    ('leg'+k,'shin'+k,'foot'+k,joint(k,'foot'),v(.17*sides[k],1,0)),
                    ('shoulder'+k,'arm'+k,'handle1',joint(k,'elbow'),c@(joint(k,'arm')-joint(k,'shoulder')))]):
                    start=apply(a,origin(a));end=apply(m,pt)
                    jointpos=apply(b,origin(b));axis=unit(end-start)
                    d=jointpos-start
                    val=(d-axis*(axis@d))@unit(pole)
                    if val<bend[j]:bend[j]=val;worst[j]=(n,t)
            low=p[:,2].min()
            if n=='fill':
                hard=np.unique(skin.T[~np.isin(skin.labels,['cup','base','iron','well'])])
                low=p[hard,2].min()
                if t==16.5:dip=apply('bowl',B)
            least=min(least,low)
            tilt=max(tilt,np.ptp(q[mask,2]))
            cp=apply('bowl',B)
            centres.append(cp+delta)
            mins.append(p[cupidx,2].min())
            if n in attacks and t==attacks[n][0]:
                impact[n]=[float(cp[1]),float(1000*mins[-1])]
            if n=='die' and t==T:
                hood=p[np.unique(skin.T[skin.labels=='hood'])]
                edge=p[skin.loops['cup'][4]]
                gap=np.linalg.norm(hood[:,None]-edge[None,:],axis=2).min()
        if coll:errors[n]={k:(min(a),max(a),len(a)) for k,a in coll.items()}
        if n in attacks:
            motion=np.array(centres)
            d=np.linalg.norm(np.diff(motion[::8],axis=0),axis=1)*30
            fast=np.linalg.norm(np.diff(motion,axis=0),axis=1)*30/s
            peak[n]=[int(d.argmax()+1),float(d.max()),float(s*(fast.argmax()+1)),float(fast.max())]
        rows[n]=[float(x*1000) for x in (offset,least,tilt)]
        height=max(height,tilt);slip=max(slip,offset)
        print(n,np.round(rows[n],4),errors.get(n),peak.get(n),flush=True)
    print('pole m',bend,worst,'surface mm',1000*height,1000*integer,'root',root,'keys mm',1000*miss,'joins mm',max(links)*1000,period,'dip',dip,'rim gap',gap)
    result=dict(peak=peak,rows=rows,errors=errors,root=root,slip=slip,height=height,integer=integer,miss=miss,joins=max(links),period=period,loop=loop,bend=bend,dip=dip.tolist(),gap=gap,impact=impact)
    Path('tmp/report.json').write_text(json.dumps(result,indent=2))
    assert not errors,errors
    assert min(bend)>0 and root<1e-6 and max(links)<.000001
    assert slip<.02 and min(a[1] for a in rows.values())>=-15 and height<.0005
    assert loop<1e-5 and period<.001
    assert all(peak[n][0]==peak[n][2]==t for n,(t,u) in attacks.items())
    return gl
if __name__=='__main__':
    g=audit()
    if 'quick' not in sys.argv:
        plates(g)
        from layout import expose
        expose(g)
