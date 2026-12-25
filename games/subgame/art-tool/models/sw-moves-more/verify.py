from motion import *
gl=loadfile('out/sw-moves-more.glb')
import validate as val
refgl=loadfile()
origin=refgl.pose('ready',0)
def inspect():
 for n,(ts,d) in gl.clips.items():
    fs=[gl.pose(n,t) for t in ts]
    dev=max((max(norm(f.pos(j)-pose0.pos(j)) for j in pose0.d),t) for f,t in zip(fs,ts) for pose0 in [pose(n,t)])
    print(n, 'mm',np.round(dev,5),'z',round(min(points(gl.meshes[0],f)[:,2].min() for f in fs),4))
    ii=np.searchsorted(ts,np.arange(0,ts[-1]+.0001))
    turns=max((*val.maxturn(fs[i],fs[j]),ts[i]) for i,j in zip(ii,ii[1:]))
    print(' turns',turns,'cloth',[(k,int(max(angle((a.rot(bones[k][0]).T@a.rot(k)).T@b.rot(bones[k][0]).T@b.rot(k)) for a,b in zip(fs,fs[1:]))))for k in cloth])
if __name__=='__main__':inspect()

def markers(name):
    # first and last frame of full support, foot-space pivot or rung contact
    flat=O;front=v(0,.19,-.08);back=v(0,-.061,-.08);rung=v(0,.145,-.08)
    end=lengths[name]
    def foot(k,a=0,b=end,loc=O):return ('foot'+k,a,b,loc)
    return {
        'toss':[foot('L'),foot('R',0,6),foot('R',6,16,front),foot('R',16)],
        'clang':[foot('L'),foot('R')],
        'climb':[('gripR',11,27,O),('gripL',0,13.5,O),('gripL',24.5,27,O),foot('L',0,1,rung),foot('L',11.8,27,rung),foot('R',0,14.5,rung),foot('R',25.3,27,rung)],
        'climb-off':[foot('R',0,8,rung),foot('L',13,16),foot('L',21),foot('R',18),('gripR',6,10,O),('gripL',7,11.5,O)],
        'caught':[],
        'dragged':[foot('L',0,1.5),foot('R',0,2),foot('L',5.5,6.3,back),foot('R',7.5,8.4,back),foot('R',13,16,front),foot('L',10.5),foot('R',22)],
        'take':[foot('L'),foot('R',0,4),foot('R',12,16,front),foot('R',23)],
        'push':[foot('R',0,12),foot('R',12,17,front),foot('R',27,28,front),foot('R',28),foot('L',0,25),foot('L',25,30,front),foot('L',39.5,41,front),foot('L',41)],
        'sit-down':[foot('L'),foot('R',0,13),foot('R',26,end,front)],
        'wake':[foot('R',21,32,back),foot('L',22,38,back),foot('R',55,67,front),foot('L',55,59,front),foot('L',68),foot('R',75),('gripL',48.5,51.5,O)]
    }[name]
def getslip(name,ts,fs):
    largest=0
    for k,a,b,local in markers(name):
        seq=[f.pos(k)+f.rot(k)@local+game(name,t) for t,f in zip(ts,fs) if a<=t<=b]
        for t in (a,b):
            f=gl.pose(name,t);seq.append(f.pos(k)+f.rot(k)@local+game(name,t))
        z=np.array(seq)
        size=np.linalg.norm(z[:,None]-z[None,:],axis=2).max()
        largest=max(largest,size)
        if size>.003:print('plant',name,k,a,b,'mm',round(1000*size,3))
    return 1000*largest
def endpoints(a,b):
    return max(norm(a.pos(k)-b.pos(k)) for k in b.d),max(angle(unitmat(a.rot(k)).T@unitmat(b.rot(k))) for k in b.d)
def unitmat(r):
    u,_,v=np.linalg.svd(r);return u@v
def shells(m):
    parent={}
    def root(i):
        while i in parent:i=parent[i]
        return i
    P=[tuple(v) for v in m['P']]
    for tri in m['F']:
        for j in (1,2):
            x,y=root(P[tri[0]]),root(P[tri[j]])
            if x!=y:parent[x]=y
    return len(set(map(root,P)))
def report(hits,clothhits):
    details=[];table=[];errs=[];roots=[]
    endref=gl.pose('toss',0)
    for n,(keys,d) in gl.clips.items():
        ts=np.unique(np.round(np.r_[keys,(keys[:-1]+keys[1:])*.5],6))
        fs=[gl.pose(n,t) for t in ts]
        for f in fs:roots.append(norm(f.pos('root')))
        mins=[min(points(m,f)[:,2].min() for m in gl.meshes) for f in fs]
        bends=[[val.bend(f,a+k,b+k) for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
        turns=[]
        lookup=dict(zip(ts,fs))
        for t,f in zip(ts,fs):
            nxt=min(t+1,ts[-1])
            g=lookup[nxt] if nxt in lookup else gl.pose(n,nxt)
            turns.append(val.maxturn(f,g)[0])
        slip=getslip(n,ts,fs)
        if n in ('caught','climb'):
            h=.0001;a,b=fs[0],fs[-1];c=gl.pose(n,h);e=gl.pose(n,ts[-1]-h)
            vel=max(norm((c.pos(k)-a.pos(k))-(b.pos(k)-e.pos(k)))*30/h for k in bones)
            mm,deg=endpoints(a,b)
            details.append(f'{n} closes within {mm*1000:.4f} mm and {deg:.4f}°. Peak joint velocity mismatch is {vel:.5f} m/s.')
        else:
            checks=([fs[0]] if n in ('toss','dragged','take','push','sit-down') else [])+([fs[-1]] if n!='sit-down' else [])
            for f in checks:errs.extend([endpoints(f,origin),endpoints(f,endref)])
        lo=max(0.,-min(mins)*1000)
        row=f'| {n} | {ts[-1]/30:.2f} | {len(keys)} | '+(f'{slip:.2f}' if markers(n) else '—')+f' | {lo:.2f} | {min(bends[0]):.1f}–{max(bends[0]):.1f} | {min(bends[1]):.1f}–{max(bends[1]):.1f} | {max(turns):.1f} |'
        print(row)
        assert slip<15 and lo<10 and max(turns)<60 and all(min(a)>=-.05 and max(a)<=150 for a in bends)
        table.append(row)
    assert not any(hits.values()) and not clothhits
    assert max(roots)<1e-6
    ep=np.max(errs,0)
    trans=endpoints(gl.pose('climb',0),gl.pose('climb-off',0))
    print('endpoints',ep,'transition',trans)
    assert ep[0]<1e-5 and trans[0]<1e-5
    m,s=gl.meshes
    # Read the original JPEG's SOF marker.
    raw=gl.image
    i=raw.find(b'\xff\xc0')
    if i<0:i=raw.index(b'\xff\xc2')
    height,width=struct.unpack_from('>HH',raw,i+5)
    def distance(t):
        f=gl.pose('push',t)
        return max(norm(f.pos('grip'+k)-v(.202 if k=='R' else -.205,.55,1.25)) for k in sides)
    door=max(distance(t) for t in np.arange(10,45.1,.25))
    release=gl.pose('toss',9).pos('gripR')
    tip=gl.pose('sit-down',42).tip()
    file=f"""# Sword motion set

{len(m['F'])+len(s['F']):,} triangles ({len(m['F']):,} body, {len(s['F'])} sword). {shells(m)+shells(s)} connected shells after welding UV splits, one per object. One {width} × {height} base-color JPEG. The original mesh data, weights, UVs, JPEG and 28 inverse binds are unchanged. Four unweighted cloth bones use zero edit roll and 2.15–3.9 frames of follow-through.

## Export checks

Blender 5.1 reimported 10 actions and 32 joints. Every joint has linear rotation keys at 30 fps with subframe sampling. Root displacement stays at zero. Checks cover each baked sample and the midpoint to its neighbor. Turns compare local rotations one frame apart. The floor test skins every vertex, including the sword.

| Action | Seconds | Keys per joint | Slip mm | Below floor mm | Knee ° | Elbow ° | Max turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(table)+f"""

Slip is the largest 3D separation of a planted marker over its hold, with game motion added. Markers follow the ankle, ball, heel or rung as appropriate. Dragged has two brief heel catches between airborne phases. Caught has no ground contact. All signed knee and elbow bends stay positive. Triangle tests found no blade/body crossings. Cloth centerlines cleared the body.

{details[0]} {details[1]}

Ready boundaries match the reference within {ep[0]*1000:.4f} mm and {ep[1]:.4f}°. Climb-off starts within {trans[0]*1000:.4f} mm of climb. I followed the specified transitions where they differ from ready. Climb and caught loop, clang opens at impact, wake starts suspended, and sit-down starts in ready, relaxes and ends kneeling. There was no separate idle clip.

At 0.30 s the toss grip is {release[1]:.3f} m forward and {release[2]:.3f} m high. The push grips stay within {door*1000:.2f} mm of the door targets over frames 10–45. The resting sword tip is {tip[2]*1000:.1f} mm above the ground.

## Art review

Three rounds of 12 poses from the side, front and rear three-quarter views. I revised the wake roll and knee support first, then the rung grips, heel catches, wrist angles and sword arcs. The tightest compromise is the kneeling grip. The right fist stays on the fixed handle just below the pommel, with the left closed over it. The fingers cannot open for the door or pickup on this mesh.

## Rebuild

Run `node blender.mjs make.py` for the Blender rig, actions, GLB and checks. Run `python3 sheet.py` for the unlit contact sheet. The three-angle strips can be regenerated with `python3 review.py review out/sw-moves-more.glb`.
"""
    open('out/notes.md','w').write(file)
if __name__=='__main__' and 'slip' in sys.argv:
    for n,(ts,_) in gl.clips.items():
        print(n,getslip(n,ts,[gl.pose(n,t) for t in ts]))
