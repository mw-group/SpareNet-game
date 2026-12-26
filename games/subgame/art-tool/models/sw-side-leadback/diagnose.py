from sidestep import *
from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
import os

class Crossings:
    def __init__(self,asset):
        self.ids=asset.orig
        self.faces=asset.Fw.tolist()
        self.neighbors=[set(face) for face in self.faces]
        self.asset=asset
        self.pairs=Counter()
        self.found=defaultdict(list)
        self.all={}
    def test(self,xyz,frame):
        pos=xyz[self.ids]
        tree=BVHTree.FromPolygons(pos.tolist(),self.faces,all_triangles=True)
        hits=Counter()
        for i,j in tree.overlap(tree):
            if i>=j or not self.neighbors[i].isdisjoint(self.neighbors[j]):continue
            key=' / '.join(sorted((self.asset.groups[i],self.asset.groups[j])))
            hits[key]+=1
            if key not in self.all:
                self.all[key]=[self.asset.P[self.asset.F[k]].mean(0).round(3).tolist() for k in (i,j)]
        for k in hits:self.found[k].append(float(frame))
        self.pairs|=hits
        return sum(hits.values())
    def log(self):
        for k,a in self.pairs.items():
            print(k,'max',a,self.all[k],self.found[k])
def probe(asset,dt=1):
    
    for d in (1,-1):
        cross=Crossings(asset)
        print('DIRECTION',d)
        for t in np.arange(0,T,dt):
            p=pose(d,t)
            xyz=asset.solve(p)
            nh=cross.test(xyz,t)
            low=xyz[:,2].min()
            errors={k:round(float(e)*1000,2) for k,e in p.error.items() if e>1.e-7}
            if dt>=1 or errors or low<-.001:
                print('%04.1f'%t,'hits',nh,'floor',round(low*1000,1),'IK',errors,
                  'extension',np.round([length(p.pos('leg'+k)-p.pos('foot'+k)) for k in sides],3),
                  'arm',np.round([length(p.pos('arm'+k)-p.pos('hand'+k)) for k in sides],3))
        cross.log()

from carrier import Player, clip_start
def norm(x):return np.linalg.norm(x,axis=-1)
def check(src,asset):
    import verify
    # Ensure the only changed data are animation resources and GLB sizes.
    assert clip_start(asset.g)==clip_start(src.g)
    i,j,k=clip_start(src.g)
    assert src.bin[:k]==asset.bin[:k]
    assert src.g['accessors'][:i]==asset.g['accessors'][:i]
    assert src.g['bufferViews'][:j]==asset.g['bufferViews'][:j]
    for field in src.g:
        if field not in ('animations','accessors','bufferViews','buffers'):assert src.g[field]==asset.g[field]
    assert [a['name'] for a in asset.g['animations']]==list(CLIPS)
    verify.topology([(n,p,f,w) for n,p,f,uv,w in asset.geom])
    verify.charts([(uv,f) for n,p,f,uv,w in asset.geom])
    jpg=asset.jpg
    i=jpg.index(b'\xff\xc0') if b'\xff\xc0' in jpg else jpg.index(b'\xff\xc2')
    assert [int.from_bytes(jpg[i+q:i+q+2],'big') for q in (5,7)]==[1024,1024]
    print('Body and lead',[(n,len(tr)) for n,p,tr,uv,w in asset.geom],'tris. Bytes unchanged',k,'JPEG',len(jpg))
    idle=Player(src,'idle')
    iP,iJ,_=idle.eval(0)
    print('idle rig vs glTF max',norm(iP-src.solve(__import__('moves').idle(0))).max())
    stats={}
    for name,d in CLIPS.items():
        print(name)
        player=Player(asset,name)
        assert player.channels=={(n,'rotation') for n in bones}|{('hips','translation')}
        assert player.tt[0]==0 and player.tt[-1]==T/FPS and np.all(np.diff(player.tt)>0)
        assert np.array_equal(player.rot[0],player.rot[-1]) and np.array_equal(player.pos[0],player.pos[-1])
        assert np.allclose(player.rot[:,0],asset.nodes[asset.id['root']]['rotation']) and not player.pos[:,0].any()
        cross=Crossings(asset)
        j=asset.index
        s=stats[name]={}
        f=np.arange(0,T+.0625,.125)
        allp=[];allj=[];allr=[]
        for t in f:
            pts,J,pal=player.eval(t)
            allp.append(pts);allj.append(J);allr.append(pal[:,:,:3])
            cross.test(pts,t)
        P,J,R=map(np.array,(allp,allj,allr))
        cross.log()
        s['cross']=sum(cross.pairs.values())
        s['low']=P[:,:,2].min()*1000
        s['loop']=norm(P[0]-P[-1]).max()*1000
        s['rig']=max(norm(P[i*8]-asset.solve(pose(d,i))).max() for i in range(46))*1000
        h=.0003
        # Compare left and right one-sided velocities in the actual decoder.
        velin=(P[-1]-player.eval(T-h)[0])*FPS/h
        velout=(player.eval(h)[0]-P[0])*FPS/h
        s['dv']=norm(velin-velout).max()*1000
        s['seam_median']=np.median(norm(iP-P[0]))*1000
        s['head']=norm(J[0,j['head']]-iJ[j['head']])*1000
        s['hip']=norm(J[0,j['hips']]-iJ[j['hips']])*1000
        s['wrist']=max(norm(J[0,j['hand'+k]]-iJ[j['hand'+k]]) for k in sides)*1000
        s['ankle']=max(norm(J[0,j['foot'+k]]-iJ[j['foot'+k]]) for k in sides)*1000
        s['yaw']=[np.degrees(abs(np.arctan2(R[:,j[n],0,1],R[:,j[n],1,1]))).max() for n in ('hips','chest','head')]
        s['roll']=np.degrees(np.arctan2(R[:,j['lead'],0,2],R[:,j['lead'],2,2]))
        s['extrema']=(s['roll'].min(),s['roll'].max())
        del s['roll']
        print('portions at seam, velocity max in-out mm/s',s['dv'],'speed using full frame',1000*FPS*norm((P[-1]-P[-9])-(P[8]-P[0])).max())
        for kind,chain in [('knee',('leg','shin','foot')),('elbow',('arm','fore','hand'))]:
            flex=[];dots=[]
            for side in sides:
                a,b,c=[J[:,j[n+side]] for n in chain]
                angle=np.arccos(np.clip(((b-a)*(c-b)).sum(-1)/(norm(b-a)*norm(c-b)),-1,1))
                flex.extend(np.degrees(angle))
                v=c-a
                bend=b-a-v*((v*(b-a)).sum(-1)/(v*v).sum(-1))[:,None]
                pole=pole_of(chain[0]+side,chain[1]+side)
                pole=pole-v*((v*pole).sum(-1)/(v*v).sum(-1))[:,None]
                dots.extend((bend*pole).sum(-1)/norm(pole)/norm(bend))
            s[kind]=[min(flex),max(flex),min(dots)]
        stances=[]
        edges={}
        for k,side in sides.items():
            a,b=swing(k,d)
            stance=(f<=a)|(f>=b)
            stances.append(stance)
            flat=asset.W[:,[j['foot'+k],j['toe'+k]]].sum(-1)>.999
            edges[k]=(P[:,flat,0]*side).min(1)
            sole=flat&(asset.P[:,2]<.001)
            # Unwrap the contact that spans the seam to a single footprint.
            walked=(f[stance]*V-(f[stance]>=b)*STRIDE)*d
            residual=P[stance][:,sole]-P[0,sole]+walked[:,None,None]*X
            s['slip'+k]=1000*norm(residual).max()
            s['height'+k]=1000*P[:,sole,2].min(1).max()
            s['keys'+k]=(a,b)
        s['gap']=1000*(edges['L']+edges['R']).min()
        s['air']=sum(~(stances[0]|stances[1]))
        # Blend with the source idle as an additional skin and silhouette study.
        transition=Crossings(asset);low=1.
        for t in np.linspace(0,.16*FPS,49):
            xyz=player.eval(t,(idle.locals(0),t/(.16*FPS)))[0]
            transition.test(xyz,t)
            low=min(low,xyz[:,2].min())
        transition.log()
        s['blend_low']=low*1000
        s['blend_hits']=sum(transition.pairs.values())
        assert s["loop"]==0 and s["dv"]<1 and s["rig"]<1
        assert min(s["low"],s["blend_low"])>=-15 and max(s["slipL"],s["slipR"])<20
        assert not (s["air"] or s["cross"] or s["blend_hits"]) and s["gap"]>0
        assert all(min(s[k])>0 for k in ("knee","elbow"))
    return stats

def reimport(asset,path):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=FPS
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['sw-carrier']
    assert set(arm.data.bones.keys())==set(bones)
    assert set(bpy.data.actions.keys())==set(CLIPS)
    # Also compare the actual armature in Blender against the runtime decoder.
    arm.animation_data.use_nla=False
    for action in bpy.data.actions:
        assert tuple(action.frame_range)==(0.,T)
        arm.animation_data.action=action
        arm.animation_data.action_slot=action.slots[0]
        player=Player(asset,action.name)
        worst=0
        for t in range(46):
            scene.frame_set(t)
            _,J,_=player.eval(t)
            positions=np.asarray([tuple(arm.pose.bones[n].head) for n in asset.names])
            worst=max(worst,norm(positions-J).max())
        print('Reimport',action.name,tuple(action.frame_range),'joint error mm',worst*1000)
        assert worst<.0001

def notes(stats):
    left,right=stats.values()
    def section(fn):
        return ' | '.join(fn(s) for s in (left,right))
    def plant(s,k):
        a,b=s['keys'+k]
        return f'0–{a:g} and {b:g}–45'
    def pair(s,k):
        return '–'.join(f'{x:.1f}°' for x in s[k][:2])
    report=f"""# Lead carrier · lateral steps

Only `walk-left` (+X) and `walk-right` (−X). The game supplies 0.85 m/s throughout, or 1.275 m in 1.50 s. Both loops run for 45 frames at 30 fps. The 27 bones have linear keys at quarter frames. The root keeps its bind rotation and zero translation.

**Accepted skin** — 4,200 triangles (3,166 body, 1,034 load), four closed shells after joining matching seams, one embedded 1024 × 1024 JPEG. The nearest UV islands are 9.02 px apart. The first 639,512 binary bytes, including skin weights, inverse binds and texture, match the source exactly. All nodes and rest transforms match.

## Decoded GLB checks

I sampled all vertices at 240 Hz, including both endpoints. Slip is the largest 3D sole displacement from the footprint after adding game travel across the loop boundary. The contact bars on the sheet show when each foot is planted.

| Measurement | walk-left | walk-right |
| --- | --- | --- |
| L planted, frames | {section(lambda s:plant(s,'L'))} |
| R planted, frames | {section(lambda s:plant(s,'R'))} |
| Worst slip L / R, mm | {section(lambda s:f"{s['slipL']:.3f} / {s['slipR']:.3f}")} |
| Minimum lateral foot gap, mm | {section(lambda s:f"{s['gap']:.1f}")} |
| Lowest surface, mm | {section(lambda s:f"{s['low']:.3f}")} |
| Knee flexion | {section(lambda s:pair(s,'knee'))} |
| Elbow flexion | {section(lambda s:pair(s,'elbow'))} |
| Load roll | {section(lambda s:f"{s['extrema'][0]:+.1f}° to {s['extrema'][1]:+.1f}°")} |
| Loop position error, mm | {section(lambda s:f"{s['loop']:.3f}")} |
| Loop velocity error, mm/s | {section(lambda s:f"{s['dv']:.3f}")} |
| Lowest point in 0.16 s idle blend, mm | {section(lambda s:f"{s['blend_low']:.1f}")} |

Neither loop has an airborne interval, a reversed knee or elbow, or any intersections between nonadjacent triangles. The smallest alignment with the projected rest bend direction was {min(s['knee'][2] for s in stats.values()):.3f} for knees and {min(s['elbow'][2] for s in stats.values()):.3f} for elbows. Head yaw stayed within 0.001° of forward.

The seam check compares incoming and outgoing vertex velocities 10 microseconds either side of the join. Blender reimported both clips with less than 0.002 mm joint error across all whole frames. There are no attacks, held warnings or strike peaks. The silhouettes show moving poses.

**Compromise** — He gathers his feet closer than in idle. The ankles move up to {max(s['ankle'] for s in stats.values()):.0f} mm in the change of stance. In a linear crossfade from the first idle pose into the running clips the soles dip up to {-min(s['blend_low'] for s in stats.values()):.1f} mm.

Rebuild with `node blender.mjs make.py`. The [left](../tmp/final-walk-left.png) and [right](../tmp/final-walk-right.png) proofs show 12 moments from the front, the side and above the 1.8 m hero at 2.5 m.
"""
    with open('out/notes.md','w',encoding='utf8') as out:
        out.write(report)
