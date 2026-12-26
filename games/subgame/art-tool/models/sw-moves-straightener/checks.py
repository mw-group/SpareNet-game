"""Validate the exported tracks after reconstructing the skin, in metres."""
from asset import *
from mathutils.bvhtree import BVHTree
def bend(x,y):return degrees(np.arccos(np.clip(unit(x)@unit(y),-1,1)))
def audit(src,ctrl):
 from between import test
 from validate import check
 check()
 midpoints=test(src,ctrl)
 ref=GLB()
 for k in ['nodes','meshes','skins','images','materials','textures','samplers']:assert src.g.get(k)==ref.g.get(k)
 assert src.buf[:669092]==ref.buf[:669092]
 assert list(src.frames)==list(lengths)
 m,r=src.meshes
 tags=[]
 for face in m.F:
  n=m.names[face[0]]
  if n.startswith(('arm','fore','hand','thumb','fingers')):
   if norm(m.P[face].mean(0)-B('arm'+n[-1]))<.24:n='socket'
   else:n='limb'+n[-1]
  elif n.startswith(('shin','leg','foot')):n='leg'+n[-1]
  elif n.startswith('coat'):n='coat'
  elif n.startswith('bob'):n='bob'
  elif n in ['spine','chest','neck']:n='trunk'
  elif n.startswith('shoulder'):n='socket'
  tags.append(n)
 fs=m.F.tolist();rs=r.F.tolist()
 totals=[];table=[];seams=[];parries=[]
 root=0;slant=0;lengtherr=0;maxerr=0;over=0;poleerr=0;stationary=0
 whole=0;report=Counter()
 for name,N in lengths.items():
  bad=defaultdict(list);feet=defaultdict(list);tips=[];floor=bar=1e3;grip=0;reach=0;arms=[];legs=[];wrong=0;sw=0
  ts=times(name);ch=src.anim[name]
  assert set(n for n,path in ch if path=='rotation')==set(Bones)
  assert np.max(abs(src.frames[name]-ts))<.00002
  assert all(np.isfinite(v).all() for v in ch.values())
  parry=name.endswith('parried')
  base='idle2' if name.startswith('up-') else 'idle'
  for key,v in ch.items():
   if key in ref.anim[base]:
    home=ref.anim[base][key][0];seams.append(min(norm(v[-1]-home),norm(v[-1]+home)))
   if parry:
    i=np.argmin(abs(src.frames[name[:-8]]-26.4))
    same=src.anim[name[:-8]][key][i]
    parries.append(min(norm(v[0]-same),norm(v[0]+same)))
   else:
    seams.append(min(norm(v[0]-v[-1]),norm(v[0]+v[-1])))
    stationary=max(stationary,norm(v[1]-v[0]),norm(v[-1]-v[-2]))
  for idx,(t,f) in enumerate(zip(ts,ctrl[name])):
   a=src.pose(name,idx);whole+=1
   p=m.pose(a);q=r.pose(a)
   tips.append(a.p['ruler']+6.4*a.r['ruler'][:,2])
   root=max(root,norm(a.p['root']))
   lengtherr=max(lengtherr,abs(norm(tips[-1]-a.p['ruler'])-6.4))
   sw=max(sw,bend(a.r['bob1']@Z,Z))
   for n in Bones:
    maxerr=max(maxerr,norm(a.p[n]-f.p[n]))
   for n in ['spine','chest']:
    # Horizontal direction perpendicular to the torso's forward fold.
    rgt=a.r[n]@X
    pitch=np.degrees(np.arctan2(-rgt[2],rgt[0]))
    if abs(rgt[1])<.9999:
     slant=max(slant,abs((pitch-(0 if name.startswith('up-') else 9)+90)%180-90))
   floor=min(floor,p[:,2].min());bar=min(bar,q[:,2].min())
   for k in sides:
    if f.p['foot'+k][2]<.14001:
     seq='foot'+k+('out' if k=='R' and -f.p['footR'][1]>1 else '')
     feet[seq].append(p[(m.names=='foot'+k)&(m.P[:,2]<.012)])
    for x,y,z,angles in [('arm','fore','hand',arms),('leg','shin','foot',legs)]:
     u=a.p[y+k]-a.p[x+k];v=a.p[z+k]-a.p[y+k]
     angles.append(bend(u,v))
     if hasattr(f,'poles'):
      pole=f.poles[k] if x=='arm' else Rz(f.spread*sides[k]*57+.15*degrees(atan2(f.hip[1,0],f.hip[0,0])))@-Y
      mid=unit(u+v)
      wrong+=int((u-mid*(u@mid))@pole < -1.e-5)
   local=(p-a.p['ruler'])@a.r['ruler']
   d=norm(np.maximum(abs(local-[0,0,3.2])-[.12,.03,3.2],0),axis=1)
   skin=BVHTree.FromPolygons(p.tolist(),fs,all_triangles=True)
   tool=BVHTree.FromPolygons(q.tolist(),rs,all_triangles=True)
   for k in getattr(f,'grasp',{'R':0}):
    ids=np.where(np.isin(m.names,['fingers'+k,'thumb'+k,'hand'+k]))[0]
    near=ids[d[ids]<.015]
    gap=min((tool.find_nearest(point.tolist())[3] for point in p[near]),default=float(d[ids].min()))
    grip=max(grip,gap)
   for n,e in f.err:
    if n.startswith('leg') or n[-1] in getattr(f,'grasp',{'R':0}):reach=max(reach,e)
   # Triangle against triangle, with self-adjacent faces removed.
   pairs=set()
   for i,j in skin.overlap(skin):
    if i>=j:continue
    x,y=tags[i],tags[j]
    if x==y or 'socket' in (x,y) or 'hips' in (x,y):continue
    if set(m.weld[m.F[i]])&set(m.weld[m.F[j]]):continue
    pairs.add('/'.join(sorted([x,y])))
   for i,j in skin.overlap(tool):
    n=m.names[m.F[i,0]]
    if not n.startswith(('hand','thumb','fingers')):pairs.add('rule/'+n)
   for pair in pairs:bad[pair].append(t)
   report.update(pairs)
  print(name,'min',round(floor,5),'bar',round(bar,5),'grip',round(grip,6),'reach',round(reach,5),'inversions',wrong,flush=True)
  for k,seq in sorted(bad.items()):
   print(k,len(seq),','.join('%g'%v for v in seq[:12]),flush=True)
  hits=sum(len(v) for k,v in bad.items() if 'trunk' in k and ('limb' in k or 'leg' in k))
  over+=hits;poleerr+=wrong
  slip=max(norm(np.ptp(seq,axis=0),axis=1).max() for seq in feet.values())
  v=norm(np.diff(tips,axis=0),axis=1)*30/np.diff(ts)
  for h in events.get(name,[]):
   i=np.where((ts[1:]>=h-6)&(ts[1:]<=h+5))[0];idx=i[v[i].argmax()]
   dt=9.6 if 'level' in name else 5.4 if 'plumb' in name else 3
   table.append('| %s | %.2f–%.2f | %.3f | %.2f |'%(name,h/30,(h+dt)/30,ts[idx+1]/30,v[idx]))
  totals.append('| %s | %.3f | %.3f | %.3f | %.3f | %.1f | %.1f | %d | %.1f |'%(name,slip*1000,floor*1000,bar*1000 if abs(bar)>.0000005 else 0.,grip*1000,max(legs),max(arms),hits,sw))
 print('Totals',whole,'max joint error',maxerr,'slant',slant,'seam',max(seams),'parry',max(parries),'seam speed',stationary,flush=True)
 print('crossings',report,flush=True)
 with open('out/notes.md','w',encoding='utf8') as fp:
  fp.write(f"""# The Straightener · the ruler

{len(m.F)+len(r.F):,} triangles ({len(m.F):,} body, {len(r.F)} ruler). One embedded unlit 1024 × 1024 JPEG. {len(m.shells)+len(r.shells)} welded shells across the two meshes, comprising the figure, back staff, plumb line with weight and ruler.

Eleven actions at 30 fps with linear samples for all {len(Bones)} bones. The source nodes, rest transforms, skins, materials and binary data through the last mesh buffer match `refs/sw-straightener.glb` exactly. Only the new actions are present.

## Export checks

Reconstructed {whole:,} poses from the GLB, including every frame and extra samples during fast movement. No game translation interval was specified. The right boot steps out and returns locally, with the other boot pinned. Root displacement peaked at {root*1000:.4f} mm. Maximum reconstructed joint-position difference from the controls was {maxerr*1000:.3f} mm.

Slip is the largest bounding-box diagonal swept by any sole vertex during one plant. Floor columns give minimum height across all vertices, in mm. Grip measures the largest nearest hand-vertex to ruler-triangle distance for each hand in contact. Joint columns give maximum flexion in degrees. Cross counts limb versus trunk triangle contacts outside the shared sockets and pelvis. Bob gives maximum cord deflection from vertical in degrees.

| Action | Slip mm | Body floor mm | Rule floor mm | Grip mm | Knee ° | Elbow ° | Cross | Bob ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
""")
  fp.write('\n'.join(totals))
  fp.write(f"""

Measured {poleerr} knee or elbow reversals against the IK poles and {over} limb/trunk contacts. The tilt control is 9° left or 0° for `up-`, separate from forward flexion and swivel. Maximum tilt deviation was {slant:.4f}°. The rigid 6.4 m ruler varied by at most {lengtherr*1000:.4f} mm in the reconstructed poses.

Midway between consecutive keys, the largest sole-vertex displacement from its pin was {max(v[0] for v in midpoints.values()):.2f} mm and the largest maintained grip gap was {max(v[1] for v in midpoints.values()):.2f} mm. Midpoints were reconstructed with linear translations and shortest-path quaternion interpolation.

The nine returning actions have a stationary sample on each side of the cut. Maximum component-vector residuals were {max(seams):.2g} for the idle joins and {stationary:.2g} for the adjacent steps. Both parries start at their thrust's exact 0.88 s sample and end at idle. Their maximum entry residual was {max(parries):.2g}.

## Strikes

Peak speed uses the center of the distal end, measured over each pair of consecutive samples in the blow. The time is the end of the fastest interval. The floor stops are abrupt.

| Action | HIT s | Peak s | m/s |
|---|---:|---:|---:|
""")
  fp.write('\n'.join(table))
  fp.write("""

The first drop lands with the far end 9.50 m forward. The crossed strokes use 2.40 m lateral offsets and 30° diagonals. The mirrored sweeps lock at ±105° and stop at the opposite 28° with a 5.40 m radius. Both thrusts end 6.40 m forward at 1.20 m height.

## Art notes

The closed eye is painted into the accepted face. Head roll and sighting angle carry the squint. The knees and sleeves still clip the coat in deep folds, the collar compresses on turns and the bob can graze a sleeve. The 40° follow-ups vary in height, but the same diagonal still reads similarly across the combinations.
""")
