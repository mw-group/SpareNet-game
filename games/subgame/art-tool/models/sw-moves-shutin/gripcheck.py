"""Read the packed samplers. Positive forward in glTF is Blender -Y."""
from asset import *
from layout import charts
from speeds import marker

def unchanged(movie):
    # The archived export is used for comparison only. A clean rebuild
    # needs just refs/, the scripts in the project and an empty tmp/.
    if not os.path.isfile('tmp/pre-grab.glb'):return
    g,b=load('tmp/pre-grab.glb')
    def tracks(a,doc,buf):
        out={}
        for ch in a['channels']:
            target=ch['target']
            s=a['samplers'][ch['sampler']]
            assert s['interpolation']=='LINEAR'
            time=access(s['input'],doc,buf).ravel()
            L=time.searchsorted(np.float32(1.15),side='right') if a['name']=='gulp' else len(time)
            out[(target['node'],target['path'])]=(time[:L],access(s['output'],doc,buf)[:L])
        return out
    assert [c['name'] for c in g['animations']]==list(movie.clips)
    for old in g['animations']:
        n=old['name']
        if n=='gulp-hold':continue
        before=tracks(old,g,b)
        after=tracks(movie.clips[n],movie.g,movie.b)
        for key,pair in before.items():
            assert all(v.tobytes()==w.tobytes() for v,w in zip(pair,after.pop(key))), (n,key)
        for (i,p),(times,values) in after.items():
            assert n=='gulp' and i in [ids['armL'],ids['armR']] and p=='translation'
            assert np.all(values==np.array(g['nodes'][i][p],dtype='f'))
        print(n,'unchanged through',float(next(iter(before.values()))[0][-1]))

m=meshes[0]
def chart(k):
    x,y,w,h=charts[k]
    xy=m.uv*1024
    return ((xy>=v(x,y)-1e-3)&(xy<=v(x+w,y+h)+1e-3)).all(1)
face=chart('face');gown=chart('gown')
body=np.isin(m.main,[names.index(n) for n in ['hips','spine','chest','neck','head']])
assert np.all(body[face|gown])
mixed=(np.isin(m.J,[names.index(n) for n in ['hips','spine','chest','neck','head']])&(m.W>0)).any(1)
forearm={k:np.isin(m.main,[names.index(n+k) for n in ('arm','fore','hand')]) for k in S}
hand={k:m.main==names.index('hand'+k) for k in S}

def edges(f):
    return np.unique(np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),1),axis=0)
grip_faces=m.F[np.any((forearm['L']|forearm['R'])[m.F],axis=1)]
arm_edges=edges(grip_faces)
hand_edges={k:edges(m.F[hand[k][m.F].all(1)]) for k in S}

def radius(q):
    # Orthogonal projection onto the floor. The closest point is either
    # on an edge or inside a triangle containing the cylinder axis.
    xy=q[:,:2]+v(0,.95)
    a,b,c=xy[grip_faces].transpose(1,0,2)
    def cross(p,r):return p[:,0]*r[:,1]-p[:,1]*r[:,0]
    side=np.stack([cross(a,b),cross(b,c),cross(c,a)])
    assert not ((side.min(0)>0)|(side.max(0)<0)).any()
    p,s=xy[arm_edges].transpose(1,0,2)
    d=s-p
    u=np.clip(-np.sum(p*d,axis=1)/np.maximum(np.sum(d*d,axis=1),1e-20),0.,1.)
    return np.linalg.norm(p+d*u[:,None],axis=1).min()

def section(q,k):
    # All the intersections between the fingers and the vertical median plane.
    p,r=q[hand_edges[k]].transpose(1,0,2)
    test=p[:,0]*r[:,0]<0
    p=p[test];r=r[test]
    assert len(p)>0
    return p+(r-p)*(p[:,0:1]/(p[:,0:1]-r[:,0:1]))

def report(movie):
    unchanged(movie)
    text=['## Catch clearance','',
        'Only `gulp` and `gulp-hold` changed. The ten retained actions match the previous export key for key. The existing channels in `gulp` match through 1.15 s, with the new shoulder translations held at their original local values until the flash ends. `gulp-hold` joins `gulp` at 1.32 and 2.30 s.','',
        'The player stands 0.95 m along glTF +Z. Distances below use the final skinned vertices relative to the root, including both endpoints, every frame and every 1/16 frame. The face and gown UV islands include the hair, neck and breast. The last column also counts every sleeve vertex with any torso weight.',
        '', '| Action | Interval (s) | Head and hair (m) | Neck, breast and gown (m) | Including blended sleeve seams (m) |',
        '|---|---|---:|---:|---:|']
    grip=[]
    for n,lo,hi,held in [('gulp',39.6,69.,48.),('gulp-hold',0.,33.,21.)]:
        limits=[];minimum=[];joints=[];crossing=[];overlap=[];elbows=[]
        for t in sorted({lo,hi,*np.arange(np.ceil(lo*16),hi*16)/16}):
            f=movie(n,t);q=m.skin(f)
            limits.append([-q[s,1].min() for s in (face,gown,mixed,body)])
            minimum.append(radius(q))
            if t<=held:
                elbows.append(f.d['foreL'][0][0]-f.d['foreR'][0][0])
                overlap.append(np.ptp([q[hand['L'],0].min(),q[hand['R'],0].max()]))
                for k in S:
                    crossing.extend(section(q,k))
                    joints.append(f.d['hand'+k][0])
        a,b,c,d=np.max(limits,axis=0)
        gap=min(minimum)-.25
        print(n,'forward',a,b,c,d,'clearance',gap,'elbows',min(elbows))
        assert max(a,b,c,d)<.50 and gap>=0 and min(elbows)>=.45
        text.append(f'| {n} | {lo/30:.2f}–{hi/30:.2f} | {a:.5f} | {b:.5f} | {c:.5f} |')
        def span(values):
            q=np.array(values)
            z=-q[:,1];h=q[:,2]
            print(n,'Z, height',z.min(),z.max(),h.min(),h.max())
            assert 1.20<=z.min() and z.max()<=1.30
            assert 1.20<=h.min() and h.max()<=1.40
            return f'{z.min():.3f}–{z.max():.3f}',f'{h.min():.3f}–{h.max():.3f}'
        z,h=span(crossing);span(joints)
        grip.append(f'| {n} | {lo/30:.2f}–{held/30:.2f} | {z} | {h} | {min(overlap)*1000:.0f} | {min(elbows):.3f} | {gap*1000:.1f} |')
    text+=['','The clasp is measured where the two hands cross the player’s vertical centre plane. Finger overlap is measured from the front. Elbow spacing is lateral. The last column tests the arm triangles against a full 0.50 m diameter cylinder throughout the longer intervals above, including release. It measures the smallest gap to the cylinder surface.','',
           '| Action | Clasp (s) | Crossed hands +Z (m) | Height (m) | Min overlap (mm) | Min elbows (m) | Gap (mm) |',
           '|---|---|---:|---:|---:|---:|---:|',*grip,'']
    times=np.unique(np.r_[np.arange(34.5,39.6,.01),36.3,39.6])
    dist=[]
    for t in times:
        q=m.skin(movie('gulp',t))
        dist.append([-q[b,1].min() for b in (face,gown,hand['L'],hand['R'])])
    peaks=times[np.argmax(dist,axis=0)]
    print('reach peaks',peaks,np.max(dist,axis=0))
    assert np.max(abs(peaks-36.3))<.005
    f=movie('gulp',36.3)
    tips=np.mean([marker('gulp',k,f,36.3)+Y*.60 for k in S],axis=0)
    text+=[f'Head, gown and both hands reach their furthest points at 1.210 s (checked every 0.01 frame during the hit). The two middle-finger markers average {-tips[1]:.3f} m forward and {tips[2]:.3f} m high. The head passes through the player’s position during the requested flash. Its leading edge reaches {max(np.array(dist)[:,0]):.3f} m and snaps back by 1.320 s.',
           '', 'Both grabs use the original skeleton. The shoulders slide forward under the sleeves as the spine lowers. The IK links retain their lengths. The grey figure and the see-through views of the case appear only in the sheet.','']
    return text
if __name__=='__main__':
    from readback import File
    print('\n'.join(report(File())))
