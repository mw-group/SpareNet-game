"""Measure the completed binary, including between-key skin and combined travel."""
from ledger import *
from contacts import contact
from PIL import Image
import io
def shell_count(p):
    from collections import defaultdict
    total=0
    for x,faces,*_ in p.ob.values():
        _,ix=np.unique(x,return_inverse=True,axis=0)
        graph=defaultdict(set)
        for a,b,c in ix.ravel()[faces]:
            graph[a].update((b,c));graph[b].update((a,c));graph[c].update((a,b))
        seen=set()
        for i in graph:
            if i in seen:continue
            seen.add(i);total+=1;queue=[i]
            for v in queue:
                for u in graph[v]:
                    if u not in seen:seen.add(u);queue.append(u)
    return total
def check():
    ref=Player(src);p=Player()
    for key in ('nodes','skins','materials','meshes','samplers','images','textures','scenes'):
        assert p.g[key]==ref.g[key]
    for key,count in [('accessors',91),('bufferViews',92)]:
        assert p.g[key][:count]==ref.g[key][:count]
    stop=ref.g['bufferViews'][92]['byteOffset']
    assert p.b[:stop]==ref.b[:stop]
    assert list(duration)==list(p.act)
    img=Image.open(io.BytesIO(blob(p.g,p.b,p.g['images'][0]['bufferView'])))
    assert img.size==(1024,1024) and img.format=='JPEG'
    tris=sum(len(f) for _,f,*_ in p.ob.values())
    assert tris==6948
    plants=json.load(open('tmp/plants.json'))
    bvh=json.load(open('tmp/overlap.json'))
    imported=json.load(open('tmp/import.json'))
    slopes=[];low=[];lowall=[];slip=[];keys=0;frames=0;turn=[];blows={};lines=[]
    joins={'notice':('count','idle'),'kick2':(('kick',33),'idle'),'grab-hold':(('grab',43.8),('grab',75)),
           'open':('idle',None),'killed':(('open',78),('open',78)),'rise':(('open',78),'idle'),'collapse':(('open',78),None)}
    for a,(ts,v) in p.act.items():
        assert len(v)==105 and ts[-1]==duration[a] and np.all(np.diff(ts)>0)
        assert all(u in ts for u in range(duration[a]+1))
        assert np.max(np.abs(v['root','translation']))==0
        assert np.max(np.ptp(v['root','rotation'],0))==0
        keys+=len(ts);frames+=duration[a]+1
        loop=a.startswith('limp')
        for (n,k),x in v.items():
            if k=='rotation':
                assert abs(np.linalg.norm(x,axis=1)-1).max()<1e-5
                assert (x[1:]*x[:-1]).sum(1).min()>=0
            if loop:
                assert np.array_equal(x[0],x[-1])
                dx=(x[1]-x[0])/(ts[1]-ts[0])-(x[-1]-x[-2])/(ts[-1]-ts[-2])
                if k=='rotation':dx-=x[0]*np.dot(x[0],dx)
                slopes.append(abs(dx).max())
            else:
                for i,rule in zip([0,-1],joins.get(a,('idle','idle'))):
                    if rule is None:continue
                    if isinstance(rule,str):q=ref.act[rule][1][n,k][0]
                    else:
                        pos,other=p.act[rule[0]];q=other[n,k][np.where(pos==rule[1])[0][0]]
                    assert np.array_equal(q,x[i]) or (k=='rotation' and np.array_equal(q,-x[i])),(a,n,k,i)
        _,drift=contact(p,a,plants)
        slip.append(drift)
        times=np.unique(np.r_[ts,np.arange(0,duration[a],.25)])
        m,h=p.evaluate(a,times)
        bottom=0;floor=0
        for n in p.ob:
            z=p.skin(m,n)[:,:,2].min()
            bottom=min(bottom,z)
            if visible(n,a):floor=min(floor,z)
        low.append(floor);lowall.append(bottom)
        for n in feetlist:
            ix=[p.id[n+k] for k in 'abc']
            hip,knee,foot=h[:,:,:,3][:,ix,:3].transpose(1,0,2)
            localpole=np.array([1 if n[-1]=='2' else -1,[-.48,.21,.53]['FMB'.index(n[3])],0])
            pole=m[:,p.id['house'],:3,:3]@localpole
            turn.append(((knee-(hip+foot)*.5)*pole).sum(-1).min())
        if a in hits:
            if a=='lurch':
                q=p.skin(m,'sill')[:,p.ob['sill'][0][:,1]<-2.47].mean(1)
                q[:,1]-=travel(a,times)
            if a=='grab':q=p.skin(m,'hands')[:,p.ob['hands'][0][:,1]<-1.59].mean(1)
            if a.startswith('kick'):
                cast=[p.id['leg'+k+('1' if a=='kick' else '2')+'c'] for k in 'FMB']
                q=h[:,:,:,3][:,cast,:3].mean(1)
            if a=='sit':q=h[:,p.id['house'],:3,3]
            speed=np.linalg.norm(np.diff(q,axis=0),axis=1)*30/np.diff(times)
            j=np.argmax(speed);peak=(times[j]+times[j+1])*.5
            assert hits[a][0]<=peak<=hits[a][1]
            blows[a]=f'{peak/30:.3f} s at {speed[j]:.1f} m/s'
        lines.append(f'| {a} | {duration[a]/30:.2f} | {drift*1000:.2f} | {max(0,-floor*1000):.2f} | {blows.get(a,"")} |')
    print('Minimum bend',min(turn),'max loop derivative',max(slopes),'slip',max(slip),'floor',min(lowall))
    assert min(turn)>0 and max(slip)<.020 and min(lowall)>-.015
    assert all(not any(v) for k,v in bvh.items() if k!='notice')
    assert max(bvh['notice'][0]+bvh['notice'][1])<1
    assert max(imported.values())<.0001
    def at(a,t):return p.evaluate(a,np.array([t]))
    slam=at('sit',24)[1][0,p.id['house'],2,3]
    ground=at('collapse',114)[1][0,p.id['house'],2,3]
    ram=p.skin(at('lurch',44)[0],'sill')[0,p.ob['sill'][0][:,1]<-2.47,2].mean()
    grab=p.skin(at('grab',43.8)[0],'hands')[0,p.ob['hands'][0][:,1]<-1.59].mean(0)
    down=p.skin(at('open',78)[0],'sill')[:,:,2].min()
    for a,t,key,side in [('kick',31,'1',-1),('kick2',28,'2',1)]:
        m,h=at(a,t)
        assert all(abs(h[0,p.id['leg'+row+key+'c'],0,3]-3.4*side)<.00001 for row in 'FMB')
    notes=f"""# The Household · First shape

17 new motions at 30 fps. The original {tris:,} triangles, {len(p.ob)} meshes, {shell_count(p)} connected shells including four spare stumps, one embedded 1024 × 1024 JPEG, two materials and 35 joints are unchanged. The source scene, skin, rest transforms and first {stop:,} binary bytes match the reference.

## Playback

Keep the spare stumps hidden until they replace their matching legs. Use the F1 swap for `limp1` and its idle, both front swaps for `limp2` and its idle. The injury proofs use F1. Visibility remains game controlled. Travel is also external. The root stays at zero throughout.

## Measurements

Checked {frames:,} whole frames including endpoints, {keys:,} baked sample times and quarter frames. The table gives maximum planted sole drift with travel added, deepest visible point below ground, and the fastest interval midpoint for each blow. Strike markers are the leading sill lip, the three stamping ankles, the four sets of fingertips and the deck centre.

| Action | Seconds | Drift mm | Below mm | Peak speed |
|---|---:|---:|---:|---|
"""+'\n'.join(lines)+f"""

- The ram lip centres at {ram:.2f} m on frame 44. Each stamp lands all three ankles at 3.40 m from centre. At the grab handoff the finger pads average {-grab[1]:.2f} m forward and {grab[2]:.2f} m high.
- The high sit reaches {slam:.2f} m. The fallen sill clears the ground by {down*1000:.1f} mm. The final board height is {ground:.3f} m.
- All 105 translation, rotation and scale channels per action are linear. Every specified join matches exactly, allowing quaternion sign. All four loops close exactly. The largest local velocity mismatch is {max(slopes):.2g} per frame including quaternion tangent error.
- With travel of 5 m over 1.05–1.60 s or 1.9 m/s for the limps, the worst drift across all clips is {1000*max(slip):.2f} mm. The sole test includes four subdivisions of every key interval. Even including hidden substitutes the deepest point is {-min(lowall)*1000:.2f} mm below ground.
- No knee changed sides relative to its outward pole. A triangle overlap test found no limb crossing the cabin at any baked sample from frame 1 onward. The required `count` pose already overlaps the belly under the apron. This clears within the first frame of `notice`.
- Blender 5.1 reimported all 17 actions. The largest joint position difference from the independent glTF player was {max(imported.values())*1000:.3f} mm across all whole frames.

## Limits

The table shares the deck bone. At the end of `collapse` the boards are at 0.120 m and the old tabletop remains visible as a round patch {(.839*.022*1000):.0f} mm above them. The cloth at the hips pinches under full compression. The rig moves each roof half as one piece and closes each hand as a unit.

Rebuild with `node blender.mjs make.py`. The three-view review strips are in `tmp/` with the prefix `film-`.
"""
    open('out/notes.md','w').write(notes)
if __name__=='__main__':check()
