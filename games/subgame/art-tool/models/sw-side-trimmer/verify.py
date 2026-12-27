"""Checks on decoded glTF samples, including world-space contact and the seam."""
from review import *
from motion import delta
from audit import groups
from testform import crossing
from collections import defaultdict

G=np.array([[-1.,0.,0.],[0.,0.,1.],[0.,1.,0.]])
def angle(a,b):
    return float(np.degrees(np.arctan2(norm(np.cross(a,b)),a@b)))
def hinge(a,b,c,pole):
    d=unit(c-a)
    offset=b-a-d*((b-a)@d)
    return angle(b-a,c-b),offset@pole

def asset_check(src,obj):
    for k in set(src.g)|set(obj.g):
        if k not in ('animations','accessors','bufferViews','buffers'):
            assert src.g[k]==obj.g[k], k
    assert obj.g['accessors'][:7]==src.g['accessors'][:7]
    assert obj.g['bufferViews'][:8]==src.g['bufferViews'][:8]
    n=src.g['bufferViews'][8]['byteOffset']
    assert obj.buf[:n]==src.buf[:n]
    assert len(obj.g['animations'])==len(ACTIONS) and obj.anim.keys()==ACTIONS.keys()
    assert np.array_equal(obj.pose(),src.pose())
    xyz,shells,edges,F=groups(obj.P,obj.F)
    assert all(e==2 for e in edges.values())
    print('Preserved bytes',n,'triangles',len(obj.F),'shells',list(map(len,shells)))
    return n,len(shells)
def sample_clip(a,name,d,ref):
    ch=a.anim[name]
    assert set(a.sk['joints'])=={channel[0] for channel in ch}
    assert {a.nodes[j]['name'] for j,path,ts,v in ch if path=='translation'}=={'hips'}
    keys=ch[0][2]
    end=keys[-1]
    assert abs(end/30-.44)<1.e-7
    worst=0.
    for j,path,t,data in ch:
        assert t[0]==0 and (np.diff(t)>0).all() and np.all(t==keys)
        assert np.array_equal(data[0],data[-1])
        if path=='rotation':
            assert np.abs(np.linalg.norm(data,axis=1)-1).max()<2e-6
            assert ((data[1:]*data[:-1]).sum(1)>0).all()
            def omega(q,r,df):
                q=unit(q);r=unit(r)
                p=r[:3]*q[3]-q[:3]*r[3]-np.cross(q[:3],r[:3])
                return 2*p*30/df if norm(p)<1e-7 else 2*unit(p)*np.arctan2(norm(p),q@r)*30/df
            worst=max(worst,norm(omega(data[0],data[1],t[1])-omega(data[-2],data[-1],t[-1]-t[-2])))
    # Speed of the skin in the limit of a very short GLTF interpolation.
    eps=.00001
    p0=a.pose(name,0)
    pe=a.pose(name,end)
    assert np.array_equal(pe,p0)
    dv=(a.pose(name,eps)-p0+ a.pose(name,end-eps)-pe)*(30/eps)
    seam=np.linalg.norm(dv,axis=1).max()*1000
    floor=1e3
    # Weld only identical bind positions to exclude UV seams in the face test.
    _,ix,iv=np.unique(a.P,axis=0,return_index=True,return_inverse=True)
    F=iv.reshape(-1)[a.F]
    sole={k:np.flatnonzero((a.P[:,1]<.0001)&(s*a.P[:,0]<0)) for k,s in sides.items()}
    boot={k:np.flatnonzero((a.P[:,1]<.085)&(s*a.P[:,0]<0)) for k,s in sides.items()}
    for k in sides: assert len(sole[k])>=10
    joints={a.nodes[j]['name']:a.B[i] for i,j in enumerate(a.sk['joints'])}
    def world(n):return a.world[a.ids[n]]
    def matrix(n):return G@(world(n)@joints[n])[:3,:3]@G.T
    # Samples at every frame, event, key and regular 1/40-frame intervals.
    T=np.unique(np.r_[np.arange(0,DURATION,.025),keys,end])
    T=T[T<=end]
    stats=defaultdict(list)
    crossings=0
    ref.pose('snips',0.)
    a.pose(name,0.)
    dist=np.array([norm(a.loc(n)-ref.loc(n)) for n in names])
    rms=(dist@dist/len(dist))**.5*1000
    diff=np.max([norm(a.loc('foot'+k)-ref.loc('foot'+k)) for k in sides])*1000
    for t in T:
        p=a.pose(name,t)
        stats['floor'].append(p[:,2].min()*1e3)
        hits=crossing(p[ix],F)
        if len(hits):
            if not crossings:print('first intersection at',t,hits)
            crossings+=len(hits)
        assert np.max(np.abs(world('root')[:3,3]))==0.
        for n in ('hips','chest','head'):
            front=matrix(n)@Y
            stats['yaw'].append(abs(np.degrees(np.arctan2(front[0],front[1]))))
        stats['gap'].append((p[boot['R'],0].min()-p[boot['L'],0].max())*1e3)
        count=0
        for k,s in sides.items():
            def loc(n):return a.loc(n+k)
            leg=hinge(loc('leg'),loc('shin'),loc('foot'),Y)
            arm=hinge(loc('arm'),loc('fore'),loc('cut'),v(s,0,0))
            stats['knee'].append(leg[0])
            stats['elbow'].append(arm[0])
            stats['pole'].append(min(leg[1],arm[1])*1e3)
            ca,cb=[matrix(b+k)@delta(b+k) for b in ('cut','edge')]
            stats['opening'].append(angle(ca,cb))
            stats['down'].append(angle(ca,-Z))
            stats['sole_min_'+k].append(min(p[sole[k],2])*1000)
            if not any(i+1e-6<t<j-1e-6 for i,j in flights(k,d)):
                count+=1
                landed=sum(t>=j-1e-6 for _,j in flights(k,d))
                # Internal +X = exported -X. Compare each vertex with its
                # fixed position for this stance after adding engine motion.
                worldsole=p[sole[k]]+d*SPEED*t*X
                anchor=p0[sole[k]]+d*.44*landed*X
                stats['slip'+k].append(np.linalg.norm(worldsole-anchor,axis=1).max()*1000)
                stats['plant'].append(np.abs(worldsole[:,2]).max()*1000)
        stats['support'].append(count)
    print(name,'checks',len(T),'keys',len(keys),'speed difference mm/s',seam,'rad/s',worst,'intersections',crossings,'RMS',rms, 'feet',diff,flush=True)
    for k,value in stats.items():print(k,round(min(value),6),round(max(value),6),flush=True)
    assert crossings==0 and min(stats['floor'])>=-15
    assert min(stats['support'])>=1 and min(stats['pole'])>0 and min(stats['gap'])>0
    assert max(stats['slipL']+stats['slipR'])<10
    assert seam<5 and worst<.005 and max(stats['opening'])<.01
    return dict(stats=stats,seam=seam,omega=worst,samples=len(T),keys=len(keys),rms=rms,diff=diff)

def blend_check(a,name,src):
    from reader import sample
    _,ix,iv=np.unique(a.P,axis=0,return_index=True,return_inverse=True)
    F=iv.reshape(-1)[a.F]
    def frame(table,t):
        params={}
        for j,path,ts,vals in table:
            i=np.clip(ts.searchsorted(t)-1,0,len(ts)-2)
            params[j,path]=sample(vals[i:i+2],(t-ts[i])/(ts[i+1]-ts[i]))
        return params
    lowest=0.
    for kind in ['start','moving']:
        floor=10000; hits=0.;pmax=0
        for t in np.linspace(0,4.8,49):
            t1=t if kind=='moving' else 0.
            f=frame(src.anim['snips'],t1)
            g=frame(a.anim[name],t1)
            a.anim['transition']=[(j,k,np.array([0.,4.8]),np.array([f[j,k],g[j,k]])) for j,k in f]
            p=a.pose('transition',t)
            z=p[:,2].min()
            floor=min(z,floor)
            pmax=max(z,pmax)
            m=crossing(p[ix],F)
            if len(m):
                print('overlap',t,m[0],p[ix][F[m[0,0]]].mean(0))
                hits+=len(m)
        assert hits==0 and floor>=-.015
        lowest=min(lowest,floor)
        del a.anim['transition']
        print(name,kind,'floor range',floor,pmax,'crossings',hits)
    return lowest*1000

def notes(a,count,nshells,tests):
    lines=['# Trimmer · side steps','',
           f'{len(a.F):,} triangles · {nshells} closed shells (one body, four blades) · one 512 × 512 JPEG · unlit.',
           f'The first {count:,} binary bytes match the reference exactly. Nodes, default pose, mesh, materials, skin and inverse binds are unchanged.',
           '',
           'Only `scurries-left` and `scurries-right` are included. Both run for 0.44 s (13.2 frames at 30 fps), with linear keys on all 22 bones. The root stays fixed at the origin. The game supplies 2 m/s along exported X.',
           '',
           'The right foot keeps its forward stagger. I used the lower, shorter pickup on the rear left leg in both directions. The wrists trail one long dip while the feet take four steps.',
           '',
           '## Decoded GLB checks',
           '',
           '| Measure | scurries-left | scurries-right |',
           '|---|---:|---:|',
           '| Game travel | +0.88 m | −0.88 m |',
           '| Step order | L R L R | R L R L |']
    def row(name,fmt):
        lines.append('| '+name+' | '+' | '.join(fmt(z,z['stats']) for z in tests)+' |')
    row('Samples checked per clip',lambda z,s: f"{z['samples']} ({z['keys']} keys per channel)")
    row('Maximum anchor error, L / R',lambda z,s:f"{max(s['slipL']):.3f} / {max(s['slipR']):.3f} mm")
    row('Worst slip bound within a plant',lambda z,s:f"≤ {np.ceil(2000*max(s['slipL']+s['slipR']))/1000:.3f} mm")
    row('Minimum feet in contact',lambda z,s:str(min(s['support'])))
    row('Narrowest lateral gap between shoes',lambda z,s:f"{min(s['gap']):.1f} mm")
    row('Lowest vertex relative to floor',lambda z,s:f"{min(s['floor']):.3f} mm")
    for key in ('knee','elbow'):
        row(key.title()+' flexion',lambda z,s:f"{min(s[key]):.1f}–{max(s[key]):.1f}°")
    row('Minimum signed joint offset',lambda z,s:f"{min(s['pole']):.1f} mm")
    row('Blade axis from straight down',lambda z,s:f"{min(s['down']):.1f}–{max(s['down']):.1f}°")
    row('Largest opening between blades',lambda z,s:f"{max(s['opening']):.5f}°")
    row('Maximum absolute hip, chest or head yaw',lambda z,s:f"{max(s['yaw']):.5f}°")
    lines.extend(['| Non-adjacent triangle intersections | 0 | 0 |',
                  '| Loop endpoint difference | 0 mm | 0 mm |'])
    row('Maximum vertex velocity mismatch at seam',lambda z,s:f"{z['seam']:.3f} mm/s")
    row('Maximum joint angular velocity mismatch',lambda z,s:f"{z['omega']:.5f} rad/s")
    row('Opening joint RMS distance to `snips`',lambda z,s:f"{z['rms']:.1f} mm")
    row('Opening ankle error against `snips`',lambda z,s:f"{z['diff']:.4f} mm")
    row('Lowest point during 0.16 s crossfade',lambda z,s:f"{z['blend']:.2f} mm")
    lines.extend(['',
        'Every frame, every key and a grid at 1/40 frame were sampled. Each planted sole vertex was compared with its fixed world anchor after adding travel. Twice the maximum error bounds drift between any two samples in the same plant.',
        '',
        'Knees stayed forward of the hip–ankle line and elbows outward of the shoulder–wrist line. Intersection tests used the skinned triangles with UV duplicates welded. Both static and advancing crossfades from `snips` frame zero were sampled 49 times each, with no intersections.',
        '',
        'No blows, held warnings or HIT events occur. The black row shows moving footwork. There is no strike speed to report.',
        '',
        '## Art review',
        '',
        'Six passes of twelve views per loop from the front, side and over the hero’s shoulder. The least clear angle is the exact side, where the two closed shears briefly line up in the rightward loop.',
        '',
        'Rebuild with `node blender.mjs make.py`, then `python3 -B verify.py` and `python3 -B plate.py`.'])
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':
    src=GLB('refs/sw-trimmer.glb')
    a=GLB(TARGET)
    count,nshells=asset_check(src,a)
    tests=[sample_clip(a,n,d,src) for n,d in ACTIONS.items()]
    for n,item in zip(ACTIONS,tests):item['blend']=blend_check(a,n,src)
    notes(a,count,nshells,tests)
