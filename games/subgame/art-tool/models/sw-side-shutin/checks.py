from asset import *
from steps import stride,flying,FLIGHTS,PHASE
from mathutils.bvhtree import BVHTree
from collections import Counter
from math import atan2
def norm(v):
    return np.linalg.norm(v,axis=-1)
def unit(v):
    return v/norm(v)
def angle(v,w):
    return np.degrees(np.arccos(np.clip(unit(v)@unit(w),-1.,1.)))
class Topology:
    def __init__(self,a):
        indices=[];faces=[];tags=[];self.shells=[]
        offset=0
        for m in a.meshes:
            _,keep,ids=np.unique(m['POSITION'],axis=0,return_index=True,return_inverse=True)
            fw=ids.reshape(-1)[m['tri']]
            edges=[set() for _ in keep]
            for i,j,k in fw:
                edges[i].update([j,k]);edges[j].update([i,k]);edges[k].update([i,j])
            clusters=[]
            seen=set()
            for i in range(len(keep)):
                if i not in seen:
                    group=[i];seen.add(i)
                    for k in group:
                        for q in edges[k]-seen:seen.add(q);group.append(q)
                    clusters.append(len(group))
            self.shells.append(len(clusters))
            weights=np.zeros((len(m['POSITION']),len(a.j)))
            for row in range(4):
                weights[np.arange(len(weights)),m['JOINTS_0'][:,row]]+=m['WEIGHTS_0'][:,row]
            tags.extend(a.names[i] for i in weights[m['tri']].sum(1).argmax(1))
            faces.extend(map(tuple,(fw+len(indices)).tolist()))
            indices.extend(keep+offset);offset+=len(m['POSITION'])
        self.tags=tags;self.faces=faces;self.ids=indices;self.sets=list(map(set,faces))
    def crossings(self,points):
        pts=points[self.ids]
        tree=BVHTree.FromPolygons(pts.tolist(),self.faces,all_triangles=True)
        return [(i,j) for i,j in tree.overlap(tree) if i<j and self.sets[i].isdisjoint(self.sets[j])]
def seam(tracks):
    # Compare derivatives at the joint in local space. For a rotation, the
    # tangent of the unit quaternion great circle is half the angular speed.
    linear=angular=0
    for (_,key),(t,x) in tracks.items():
        assert t[0]==0 and abs(t[-1]-39)<1.e-5 and np.all(np.diff(t)>0)
        assert np.array_equal(x[0],x[-1]) and np.isfinite(x).all()
        dt0=t[1]/30;dt1=(t[-1]-t[-2])/30
        if key=='rotation':
            assert np.all(abs(norm(x)-1)<1.e-5)
            assert np.all((x[:-1]*x[1:]).sum(1)>0)
            base=unit(x[0])
            def tangent(q):
                q=unit(q);p=q-base*(base@q)
                return 2*unit(p)*atan2(norm(p),base@q) if norm(p)>1.e-12 else 0*base
            angular=max(angular,np.degrees(norm(tangent(x[1])/dt0+tangent(x[-2])/dt1)))
        else:
            assert key=='translation'
            linear=max(linear,norm((x[1]-x[0])/dt0-(x[-1]-x[-2])/dt1)*1e3)
    return linear,angular

def elbow_frame(q,R,k):
    a,b,c=[q[n+k] for n in ('arm','fore','hand')]
    return R['chest'].T@unit(np.cross(b-a,c-b))
def transforms(a,g):
    q={n:mt[:3,3]@C for n,mt in zip(a.names,g)}
    r={n:C.T@mt[:3,:3]@C for n,mt in zip(a.names,g@a.inv)}
    return q,r

def blend_depth(a,src,n):
    # Auxiliary playback test, running both clips during a 160 ms crossfade.
    # Transition into t=0 and out over the last 4.8 frames of the loop.
    depth=0
    for entering in [True,False]:
        for b in np.linspace(0,1,97):
            t=b*4.8;weight=b if entering else 1-b
            base=src.channels('idle',t)
            values=a.channels(n,t if entering else 39-4.8+t)
            for i,props in values.items():
                for key,q in props.items():
                    p=base[i][key]
                    props[key]=interp(unit(p),unit(q),weight) if key=='rotation' else p+(q-p)*weight
            g=a.globals(values=values)
            depth=max(depth,-np.concatenate(a.skin(g))[:,2].min()*1e3)
    return depth

def check(a,quick=False):
    src=Asset(SRC)
    for key in src.g:
        if key not in ('accessors','bufferViews','buffers','animations'):
            assert src.g[key]==a.g[key]
    assert a.g['accessors'][:13]==src.g['accessors'][:13] and a.g['bufferViews'][:14]==src.g['bufferViews'][:14]
    assert a.buf[:709708]==src.buf[:709708]
    assert list(a.clips)==list(CLIPS) and len(a.g['animations'])==3
    assert a.g['images'][0]['mimeType']=='image/jpeg' and len(a.g['images'])==1
    jpeg=a.view(a.g['images'][0]['bufferView'])
    i=jpeg.index(b'\xff\xc0')
    height,width=struct.unpack_from('>HH',jpeg,i+5)
    top=Topology(a)
    print('triangles',len(top.faces),'shells',top.shells,'image',width,height)
    m=a.meshes[0]
    soles={k:(m['POSITION'][:,1]<.0001)&(m['POSITION'][:,0]*s>0) for k,s in [('L',1),('R',-1)]}
    idle=src.globals('idle',0)
    iq,iR=transforms(src,idle)
    stats=[]
    for name in CLIPS:
        tracks=a.clips[name]
        assert {i for i,key in tracks if key=='rotation'}==set(a.j)
        tangent=seam(tracks)
        print(name,'seam',tangent)
        results=[];collisions={};seen=Counter()
        step=.25 if quick else 1/16
        feet={'L':[],'R':[]}
        for t in np.arange(0,39.001,step):
            g=a.globals(name,t)
            points=np.concatenate(a.skin(g))
            q,R=transforms(a,g)
            assert norm(q['root'])==0
            assert norm(R['root']-np.eye(3)).max()<1e-5
            hits=top.crossings(points)
            for i,j in hits:
                pair=top.tags[i],top.tags[j]
                seen[pair]+=1
                collisions.setdefault(pair,[]).append((float(t),i,j))
            props=dict(floor=points[:,2].min()*1000,spread=(q['footL']-q['footR'])[0]*1000)
            contact=[]
            for k in 'LR':
                b,e,p=[q[n+k] for n in ('leg','shin','foot')]
                mid=e-b-unit(p-b)*((e-b)@unit(p-b))
                props['knee'+k]=angle(e-b,p-e)
                props['pole'+k]=-mid[1]*1000
                b,e,p=[q[n+k] for n in ('arm','fore','hand')]
                props['elbow'+k]=angle(e-b,p-e)
                props['align'+k]=elbow_frame(q,R,k)@elbow_frame(iq,iR,k)
                sole=points[:len(m['POSITION'])][soles[k]]
                feet[k].append(sole)
                props['lift'+k]=sole[:,2].min()*1000
                if not flying(name,k,t):contact.append(sole)
            assert contact
            props['contact']=max(abs(np.concatenate(contact)[:,2]))*1000
            props['separation']=1000*(feet['L'][-1][:,0].min()-feet['R'][-1][:,0].max())
            door=R['case'].T@R['doorL']
            props['door']=502*door[1,0]
            for b in ('hips','chest','head'):
                facing=-R[b][:,1]
                props[b]=abs(np.degrees(atan2(facing[0],-facing[1])))
            results.append(props)
        print(name,'hits',seen)
        for pair,hits in collisions.items():
            print(pair,'at',list(dict.fromkeys(t for t,*_ in hits))[:35],hits[0][1:])
        lo={};hi={}
        for key in results[0]:
            x=np.array([p[key] for p in results])
            lo[key],hi[key]=x.min(),x.max()
            print(key,'%.5g..%.5g at %.3f, %.3f'%(x.min(),x.max(),x.argmin()*step,x.argmax()*step))
        slip={};near=[]
        for k,spans in FLIGHTS[name].items():
            shoe=np.array(feet[k])[:-1]
            slip[k]=[]
            for (_,end,_),(start,_,_) in zip(spans,spans[1:]+spans[:1]):
                if start<end:start+=39
                t0=end-PHASE[name];t1=start-PHASE[name]
                ts=np.arange(t0,t1+.0001,step)
                def take(t):
                    return shoe[int(round(t/step))%len(shoe)]+t*stride(name)
                world=np.array([take(t) for t in ts])
                # Bounding-box diagonal for each vertex bounds every pair
                # of locations within the plant, including across the join.
                slip[k].append(norm(np.ptp(world,axis=0)).max()*1000)
                print(k,'stance',t0,t1,'slip bound mm',round(slip[k][-1],5))
                # Also test an independently extended contact window. Include
                # the approach and departure down to 10 mm from the floor.
                while take(t0-step)[:,2].min()<.010 and t0>ts[0]-5:t0-=step
                while take(t1+step)[:,2].min()<.010 and t1<ts[-1]+5:t1+=step
                extended=np.array([take(t) for t in np.arange(t0,t1+.0001,step)])
                near.append(norm(np.ptp(extended[:,:,:2],axis=0)).max()*1000)
        print('extended',max(near))
        stats.append(dict(name=name,blend=0 if quick else blend_depth(a,src,name),lo=lo,hi=hi,slip=slip,near=max(near),seam=tangent,
            idle=norm((a.globals(name,0)-idle)[:,:3,3]).max()*1e3,hits=sum(seen.values())))
        if not quick:
            assert stats[-1]['blend']<15 and max(near)<20
            assert not seen and lo['floor']>=0 and hi['contact']<1 and lo['separation']>0
            assert min(lo['poleL'],lo['poleR'],lo['alignL'],lo['alignR'])>0
            assert tangent[0]<.1 and tangent[1]<.02 and max(slip['L']+slip['R'])<1
    if not quick:notes(top,width,height,stats)

def notes(top,w,h,stats):
    lines=['# The Shut-in','',
      f'{len(top.faces):,} triangles · {sum(top.shells)} connected shells ({top.shells[0]} body, {top.shells[1]} wardrobe) · one embedded {w} × {h} JPEG · unlit.',
      'Mesh data, weights, texture, bind matrices, node hierarchy and rest transforms match the source. Only the three new loops are present. All 22 joints have linear keys over 39 frames at 30 fps (1.30 s). Root translation stays zero.','',
      '## Playback checks','',
      '625 samples per clip, every 1/16 frame, read back from the GLB. Travel is added in exported coordinates. Slip bounds the 3D displacement of every planted sole vertex, including contacts that wrap. The 10 mm column also counts horizontal drift during takeoff and landing while any part of the sole is within 10 mm of the floor.','',
      '| Clip | Game travel | L slip | R slip | 10 mm test | Lowest point | Knee flexion | Elbows L / R |',
      '|---|---|---:|---:|---:|---:|---:|---:|']
    for row,travel in zip(stats,['+X 1.17 m','−X 1.17 m','+Z 1.56 m']):
        lo,hi=row['lo'],row['hi']
        def flex(part):
            return '%.1f–%.1f°'%(min(lo[part+k] for k in 'LR'),max(hi[part+k] for k in 'LR'))
        lines.append('| %s | %s | %.3f mm | %.3f mm | %.2f mm | +%.3f mm | %s | %s |'%(row['name'],travel,max(row['slip']['L']),max(row['slip']['R']),row['near'],lo['floor'],flex('knee'),'%.1f–%.1f° / %.1f–%.1f°'%(lo['elbowL'],hi['elbowL'],lo['elbowR'],hi['elbowR'])))
    lines+=['',
      '- At least one full sole stays within %.2f mm of the floor. Minimum lateral gap between the two soles is %.1f mm.'%(max(r['hi']['contact'] for r in stats),min(r['lo']['separation'] for r in stats)),
      '- Knees stay at least %.1f mm forward of the hip-to-ankle line. Elbow bend normals stay aligned with idle in chest space (minimum dot %.5f). Zero intersections between nonadjacent triangles, including limbs against trunk and case.'%(min(r['lo']['pole'+k] for r in stats for k in 'LR'),min(r['lo']['align'+k] for r in stats for k in 'LR')),
      '- End keys match exactly. Worst local velocity differences across the joins are %.4f mm/s and %.4f°/s. Largest joint offsets from the first idle pose at entry are %s mm in table order.'%(max(r['seam'][0] for r in stats),max(r['seam'][1] for r in stats),', '.join('%.1f'%r['idle'] for r in stats)),
      '- The loops themselves stay above the floor. In a separate simulation of 0.16 s crossfades to and from the original idle, both clips playing, peak sole penetration was %.2f mm, within the 15 mm limit.'%max(r['blend'] for r in stats),
      '- The two side steps cover 615 and 555 mm in opposite orders. The same left door opens to %.0f and %.0f mm at its free edge. The right slipper uses a lower arc in each side-step role. Sideways chest and head yaw stay within %.1f° and %.1f° of forward.'%(stats[0]['hi']['door'],stats[1]['hi']['door'],max(r['hi']['chest'] for r in stats[:2]),max(r['hi']['head'] for r in stats[:2])),
      '- No blows, held warnings, HIT events or strike speeds apply. The black row shows moving poses. Coloured bars mark left and right support.','',
      '## Art review','',
      'Reviewed 12 moments per loop from the front, side and above and behind a 1.8 m hero position 2.5 m ahead. Reworked the gathers, stocking folds, toe clearance and return to idle. The eye and fingers are hard to see at 8 m. The tipping corners and striped legs carry the motion there.','']
    Path('out/notes.md').write_text('\n'.join(lines))
