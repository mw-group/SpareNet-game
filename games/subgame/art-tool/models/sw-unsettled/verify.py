from contacts import *
from audituv import islands,area
def compare_accepted(g):
    """The rig, animation channels and both tools must survive the portrait revision."""
    baseline=Path('tmp/accepted/sw-unsettled.glb')
    if not baseline.is_file():return
    old=File(baseline)
    assert len(g.f)==len(old.f)
    assert g.g['nodes']==old.g['nodes'] and np.array_equal(g.ib,old.ib)
    assert g.clips.keys()==old.clips.keys()
    for name,(times,channels) in g.clips.items():
        t,c=old.clips[name]
        assert np.array_equal(times,t) and channels.keys()==c.keys()
        assert all(np.array_equal(c[k],v) for k,v in channels.items())
    def weighted_positions(file,bone):
        index=file.names.index(bone)
        w=(file.w*(np.array(file.bones)[file.j]==index)).sum(1)
        return set(map(tuple,np.column_stack((file.p,w))[w>1.e-6]))
    for n in ('handL','handR','footL','footR','flakeA','flakeB'):
        assert weighted_positions(g,n)==weighted_positions(old,n)
    print('Identical joint data, animation samples and weighted positions on hands, feet and back hinges')

def examine():
    g=File('out/sw-unsettled.glb')
    compare_accepted(g)
    m=model();r=Renderer(g)
    print('mesh',len(g.f),'position range',g.p.min(0),g.p.max(0),'uv area',abs(area(g.uv[g.f])).sum(),'max weights',np.sum(g.w>1.e-6,1).max())
    print('animation',[(name,t[-1],len(d)) for name,(t,d) in g.clips.items()])
    print('weight error',abs(g.w.sum(1)-1).max())
    assert 'COLOR_0' not in g.g['meshes'][0]['primitives'][0]['attributes']
    U=g.uv[g.f]*1024.
    groups=list(islands(g.f,U))
    def boundary(idx):
        def edges(t):return [(tuple(a),tuple(b)) for a,b in zip(t,np.roll(t,-1,axis=0))]
        d=set(item for tri in U[idx] for item in edges(tri))
        return np.array([[a,b] for a,b in d if (b,a) not in d])
    borders=[boundary(q) for q in groups]
    gap=1024
    for i,e in enumerate(borders):
        p=e[:,0,None]
        a,b=np.concatenate(borders[:i]+borders[i+1:]).transpose(1,0,2)
        d=b-a
        delta=p-a
        t=np.clip((delta*d).sum(2)/(d*d).sum(1),0,1)
        gap=min(gap,np.linalg.norm(delta-d*t[:,:,None],axis=2).min())
    print(len(groups),'charts, min margin (px)',gap,'atlas outer',U.min((0,1)),1024-U.max((0,1)))
    indices=np.zeros(len(m.p),int)
    indices[r.ids]=np.arange(len(r.ids))
    assert gap>=7.999
    assert (area(U)<0).all()
    assert len(g.g['meshes'])==len(g.g['materials'])==len(g.g['skins'])==1
    assert not g.g.get('cameras') and not g.g.get('extensions')
    assert set(g.g['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert abs(g.p[:,1].min())<1.e-6 and abs(g.p[:,1].max()-1.75)<1.e-6
    assert len(cross(m.p))==0
    assert len(g.g['images'])==1 and g.tex.size==(1024,1024)
    assert g.g['images'][0]['mimeType']=='image/jpeg'
    assert set(g.clips)==set(clips) and len(g.f)<=2800
    assert set(np.array(g.names)[g.bones])==set(bones)
    assert all(a['interpolation']=='LINEAR' for clip in g.g['animations'] for a in clip['samplers'])
    topology=r.ids[g.f]
    ed=np.stack((topology,np.roll(topology,1,axis=1)),2).reshape(-1,2)
    delta=m.p[ed[:,0]]-m.p[ed[:,1]]
    print('smallest edge, mm',1000*np.linalg.norm(delta,axis=1).min())
    assert 1000*np.linalg.norm(delta,axis=1).min() >=12.0
    assert (np.unique(np.sort(ed,axis=1),axis=0,return_counts=True)[1]==2).all()
    assert set(map(tuple,ed))==set(map(tuple,ed[:,::-1]))
    assert len(np.unique(topology))-len(ed)//2+len(g.f)==2
    assert all(len(cross(stress(n,m).skin(m)))==0 for n in tests)
    for n,(ts,tracks) in g.clips.items():
        assert np.ptp(tracks[g.names.index('root'),'rotation'],axis=0).max()==0
        assert all(np.max(abs(a[0]-a[-1]))<1.e-5 for a in tracks.values())
        print(n,'frame error',abs(ts*30-np.r_[0,.1,np.arange(1,len(ts)-3),len(ts)-3.1,len(ts)-3]).max())
        p=np.stack([g.pose(n,j)[0] for j in range(len(ts))])
        print('floor range',p[:,:,2].min(1).min(),p[:,:,2].min(1).max(),'loop velocities mm',1000*abs(p[1]+p[-2]-2*p[0]).max())
        dif=[np.linalg.norm(p[i]-r.skin(clips[n][0](ts[i]*30.,m)),axis=1).max() for i in [0,1,4,len(ts)//3,len(ts)//2,len(ts)-5,len(ts)-2,len(ts)-1]]
        print('max pos difference',max(dif),max(dif[2:-2]))
        assert max(dif)<.00015
        hits=[cross(q[indices]) for q in p]
        print('crossings',sum(len(z) for z in hits), [i for i,z in enumerate(hits) if len(z)][:5])
        assert not any(len(h) for h in hits)
        if n=='walks':
            for k,s in side.items():
                seq=np.arange(29)
                frames=(seq+(0 if s==1 else 27))%54;frames[frames>0]+=1
                x=p[frames]
                near=(g.w*(np.array(g.bones)[g.j]==g.names.index('foot'+k))).sum(1)>.99
                target=np.argmin(x[:,near,2].mean(0))
                toe=x[:,near][:,target];troop=toe-seq[:,None]*v(0,.8/30,0)
                assert np.linalg.norm(np.ptp(troop,axis=0))<.015
                print('foot',k,'tracking mm',np.ptp(troop,axis=0)*1e3,'floor',toe[:,2].min(),toe[:,2].max())
if __name__=='__main__':examine()
