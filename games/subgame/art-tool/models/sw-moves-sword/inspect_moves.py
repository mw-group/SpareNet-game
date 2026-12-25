"""Measure the packed data with the reference FK. Rebuild world contacts after game travel."""
from choreography import *
from mathutils.bvhtree import BVHTree
import bpy

def shells(m):
    # Welding coincident seam splits for topology counting only.
    _,ids=np.unique(m['P'].round(6),return_inverse=True,axis=0)
    ids=ids.ravel()
    parent=list(range(max(ids)+1))
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,b,c in ids[m['F']]:
        parent[root(b)]=root(a);parent[root(c)]=root(a)
    return len({root(i) for i in range(len(parent))})
def normq(q):return q/np.linalg.norm(q,axis=-1,keepdims=True)
def distance(x,y):
    return 2*np.degrees(np.arccos(np.minimum(1,np.abs((normq(x)*normq(y)).sum(axis=-1)))))
def audit(gl):
    body,sword=gl.meshes
    g=gl.g
    assert list(gl.clips)==list(dur)
    old,buf=read('refs/sw-body.glb')
    for field in ('meshes','materials','images','textures','samplers'):assert old[field]==g[field]
    for index,bv in enumerate(old['bufferViews'][:14]):
        i,j,L=bv['byteOffset'],g['bufferViews'][index]['byteOffset'],bv['byteLength']
        assert buf[i:i+L]==gl.bin[j:j+L]
    for i,n in enumerate(old['nodes']):
        assert all(g['nodes'][i][key]==val for key,val in n.items() if key!='children')
    for anim in g['animations']:
        ts,data=gl.clips[anim['name']]
        assert set(gl.joints)=={i for i,p in data if p=='rotation'}
        assert all(s['interpolation']=='LINEAR' for s in anim['samplers'])
        assert abs(ts[-1]-dur[anim['name']])<1e-5 and ts[0]==0
    dims=bpy.data.images.load(os.path.abspath('tmp/field.jpg')).size[:]
    rows=[];details=[];count=0;combos=[];peaks=[]
    tags=np.array(list(bones))[body['W'][body['F']].mean(1).argmax(1)]
    tag=np.array(list(bones))[body['W'].argmax(1)]
    G,Q=rest['gripR']
    blade=((sword['P'][sword['F']].mean(1)-G)@Q[:,0])>.072
    readydata=gl.clips['light1'][1]
    for ch in old['animations'][0]['channels']:
        sam=old['animations'][0]['samplers'][ch['sampler']]
        bv=old['bufferViews'][old['accessors'][sam['output']]['bufferView']]
        k=ch['target']['node'],ch['target']['path']
        a=np.frombuffer(buf,offset=bv['byteOffset'],dtype='<f4',count=len(readydata[k][0]))
        assert min(norm(readydata[k][0]-a),norm(readydata[k][0]+a))<1e-7
    def match(n,i,m='light1',j=0):
        a=gl.clips[n][1];b=gl.clips[m][1]
        e=max(min(norm(x[i]-b[k][j]),norm(x[i]+b[k][j])) if k[1]=='rotation' else norm(x[i]-b[k][j]) for k,x in a.items())
        assert e<1e-6,(n,m,e)
        return e
    worstgrip=0
    for n,(keys,data) in gl.clips.items():
        T=dur[n]
        if n in ('light1','kill','backstab','heavy'):match(n,0)
        if n not in loops:match(n,-1)
        if n in ('light2','light3'):
            m='light1' if n=='light2' else 'light2'
            combos.append(match(n,0,m,gl.clips[m][0].searchsorted(15)))
        ts=np.sort(np.r_[keys,.5*(keys[:-1]+keys[1:])])
        fs=[gl.pose(n,t) for t in ts]
        count+=len(ts)
        if n in loops:
            match(n,0,n,-1)
            h=.00004
            x=gl.pose(n,h);y=gl.pose(n,T-h)
            vel=max(norm((x.pos(k)-fs[0].pos(k))-(fs[-1].pos(k)-y.pos(k)))*30/h for k in bones)
            rate=max(norm((x.rot(k)-fs[0].rot(k))-(fs[-1].rot(k)-y.rot(k)))*30/h for k in bones)/sqrt(2)
            details.append(f'{n.capitalize()} closes at {1000*positionerr(fs[0],fs[-1]):.4f} mm with a maximum joint velocity mismatch of {vel:.5f} m/s and {rate:.5f} rad/s.')
        cross={};trace={};gap=0;low=1;grip=0;slip=0
        angles=[[],[]];anchors={};sole={}
        for t,f in zip(ts,fs):
            ctrl=motion(n,t)
            for k,c in ctrl.contact.items():
                on,roll,target,x,y,z=c
                if not on:
                    anchors.pop(k,None);sole.pop(k,None)
                    continue
                toe=f.pos('foot'+k)+travel(n,t)*Y+f.rot('foot'+k)@v(-.005*sides[k],.188,-.08)
                # Compare the same actual front sole vertex across a complete support interval.
                anchors.setdefault(k,toe)
                slip=max(slip,1000*norm((toe-anchors[k])[:2]))
                if abs(roll)<1e-7:
                    sole.setdefault(k,f.pos('foot'+k)+travel(n,t)*Y)
                    slip=max(slip,1000*norm((f.pos('foot'+k)+travel(n,t)*Y-sole[k])[:2]))
            va=points(body,f);vb=points(sword,f)
            low=min(low,va[:,2].min(),vb[:,2].min())
            ta=BVHTree.FromPolygons(va.tolist(),body['F'].tolist(),all_triangles=True)
            tb=BVHTree.FromPolygons(vb.tolist(),sword['F'].tolist(),all_triangles=True)
            for k in ['cape1','cape2','skirtF','skirtB']:
                d=f.rot(k)@(bones[k][2]-bones[k][1])
                hit=ta.ray_cast(f.pos(k),unit(d),norm(d))
                if hit[2]!=None:cross.setdefault((k+'-'+tags[hit[2]]),set()).add(float(t))
            for i,j in ta.overlap(tb):
                if blade[j] or tags[i] not in ('handR','handL','fingersR','fingersL','foreL','foreR'):
                    cross.setdefault(('blade ' if blade[j] else 'hilt ')+tags[i],set()).add(float(t))
            for k in sides:
                for j,(a,b) in enumerate([('leg','shin'),('arm','fore')]):angles[j].append(bend(f,a+k,b+k))
            if ctrl.ctrl[-2]>=.99999:grip=max(grip,1000*norm(f.pos('gripL')-mix(f.pos('gripR'),f.tip(),-.097/.922)))
            if n=='fall-hit' and t==0:print('fall entry mm',[va[tag=='toe'+k,2].min()*1000 for k in sides])
            if n=='land' and t==4:print('land knuckles',va[tag=='fingersL',2].min()*1000)
            assert norm(f.pos('root'))<1e-6 and norm(f.rot('root')-I)<1e-5
        # Check all one-frame windows starting on an exported key, including fractional frames.
        u=np.array([i for i,t in enumerate(keys) if t+1<=T and abs(keys[keys.searchsorted(t+1)]-t-1)<1e-6])
        w=np.searchsorted(keys,keys[u]+1)
        a,b=hits.get(n,(-2,-1))
        safe=(keys[w]<=a)|(keys[u]>=b)
        turn=np.max([distance(q[u],q[w]) for (i,p),q in data.items() if p=='rotation'],axis=0)
        if n in hits:
            # Central derivative of the actual point on the blade.
            tips=np.array([f.tip() for f in fs])
            speeds=np.linalg.norm(np.gradient(tips,ts/30,axis=0),axis=1)
            peak=ts[np.argmax(speeds)]/30
            peaks.append(f'{n} {peak:.3f}')
            assert a/30-.002<=peak<=b/30+.002
            print(n,'peak',round(peak,4),'window',a/30,b/30,'tip',gl.pose(n,a).tip().round(3))
        row=f'| {n} | {T/30:.2f} | {len(keys)} | {slip:.2f} | {max(0.,-1000*low):.2f} | '+''.join(f'{min(A):.1f}–{max(A):.1f} | ' for A in angles)+f'{turn[safe].max():.1f} | {turn.max():.1f} |'
        print(row,'grip',round(grip,4),'crossings',{k:(min(v),max(v),len(v)) for k,v in cross.items()})
        worstgrip=max(worstgrip,grip)
        assert not cross and slip<15 and low>-.01 and turn[safe].max()<60
        assert all(0<=min(aa) and max(aa)<=150 for aa in angles)
        rows.append(row)
    for m in ['light1','light2','light3','heavy','run-hit','roll-hit','fall-hit','kill','backstab']:
        i,j=hits[m]
        def tip(t):
            f=gl.pose(m,t)
            v=unit(f.tip()-f.pos('gripR'))
            return [round(degrees(atan2(v[0],v[1])),1),round(float(f.tip()[2]),3)]
        print('blade',m,tip(i),tip(j))
    for n,t in [('kill',18),('backstab',16.5)]:
        assert abs(gl.pose(n,t).tip()[1]-1.10)<.001
    held=gl.pose('kill',21.5)
    for frame in np.arange(21.5,29.01,.125):
        sample=gl.pose('kill',frame)
        for k in list(bones)[:28]:
            assert norm(held.pos(k)-sample.pos(k))<1e-6 and norm(held.rot(k)-sample.rot(k))<1e-6
    text=f"""# Sword motions

{len(tags)+len(blade):,} triangles ({len(tags):,} body, {len(blade)} sword). One {dims[0]} × {dims[1]} JPEG. {shells(body)+shells(sword)} loose shells after welding UV splits, one per mesh. Compared the mesh buffers, texture and 28 original bind matrices byte for byte with the accepted GLB. The four unweighted cloth bones bring the total to {len(bones)}.

## Playback checks

{count:,} poses from the exported GLB, including every key and every midpoint. The root stays at zero. Slip tracks the front sole through toe roll and the ankle during flat support, after adding the specified game travel. Below measures the deepest body or sword vertex. Bends are signed. The final columns give the largest local rotation over one frame outside a blow and over the full clip.

No blade intersections or cloth centreline crossings with the body were detected. The maximum error in the second hand’s grip during two-handed holds was {worstgrip:.2f} mm.

| Action | s | Keys per bone | Slip mm | Below mm | Knee ° | Elbow ° | Outside ° | All ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(rows)+'\n\n'+ ' '.join(details)+"""

## Timing

All ten single actions end in the accepted ready pose. The actions `light1`, `heavy`, `kill` and `backstab` also start there. Both combo entries match the preceding 0.50 s pose on every channel. The actions `run-hit`, `roll-hit`, `fall-hit` and `land` use their specified entry poses. Fall and rest are independent loops.

The first cut travels from 75° right to 65° left, at about 1.31 m. Both finishing thrusts reach 1.10 m within 1 mm at contact. The upward thrust holds for 0.25 s after extension.

Measured times of peak tip speed in seconds — """+', '.join(peaks)+""".

## Art review

I reviewed the side, front and rear three-quarter strips and the blade trails. The long lunge reads best in profile. The backward spring and launch are compressed by the fixed travel times. The front skirt anchor rises with the thigh in deep bends. The control paths are checked, but drape on a dressed character is untested. The two finishers assume a bent opponent at 1.10 m. I used the target distance to check the strikes. The scene contains no opponent.
"""
    open('out/notes.md','w').write(text)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-moves-sword.glb'))
    print('reimport',[(a.name,a.frame_range[:]) for a in bpy.data.actions],len(bpy.data.objects['sw-human'].data.bones))
    assert len(bpy.data.actions)==12 and len(bpy.data.objects['sw-human'].data.bones)==32
    print(*details)
