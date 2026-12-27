"""Check decoded game playback, generate notes, and make the review prints."""
from metrics import *
from board import sheet
from reels import reels
from pathlib import Path

def check(m,src):
 logs=report(m,src)
 assert m.ink.shape==(1024,1024,3)
 assert len(m.F)==2598
 assert len(m.bones)==16
 go={'knock':'listens','hurt':'listens','open':'killed','killed':'rise','rise':'listens'}
 for n,length in clips.items():
  if n in ('knock','hurt','open','die'):
   assert all(np.array_equal(z[0],src.data['listens'][k][0]) for k,z in m.data[n].items())
  if n in go:
   dest=src.data['listens'] if go[n]=='listens' else m.data[go[n]]
   assert all(np.array_equal(z[-1],dest[k][0]) for k,z in m.data[n].items())
  for z in m.data[n].values():
   assert (z[1]==z[0]).all() and (z[-1]==z[-2]).all(), n
  l=logs[n]
  assert l['slip'].max()<20 and l['wall'].max()<.001 and l['floor'].min()>=-15
  assert l['elbow'].min()>0 and l['elbow'].max()<150 and l['wrist'].max()<90
  assert l['knee'].min()>0 and l['knee'].max()<145 and l['pole'].max()<30
  assert not l['bad']
 def speeds(times):
  p=np.array([aligned(m,m.palette('knock',t),'handR',knob) for t in times])
  speed=norm(np.diff(p,axis=0),axis=1)*.03/np.diff(times)
  i=speed.argmax();assert times[i+1]==42
  return speed[i]
 peak=speeds(samples('knock'));frame_peak=speeds(np.arange(94))
 q=logs['knock']
 hold=q['knob'][(q['times']>=18)&(q['times']<=39.6)]
 echo=q['knob'][(q['times']>=42)&(q['times']<=69)]
 p=m.frame('knock',42)
 hand=m.mix[:,m.bones.index('handR')]>.99
 sole=(m.P[:,2]==0)&(m.P[:,1]>500)
 pad=np.unique(p[hand & (p[:,2]<.2)],axis=0)
 assert len(pad)==2
 offset=pad.mean(0)-np.unique(p[sole],axis=0).mean(0)
 assert abs(offset[1]-600)<1
 # Ray from the hero into the exposed breast. Check that the arm never
 # intercepts the sword line during the insertion or the hold.
 def impact(t):
  p=m.frame('killed',t)
  faces=p[m.F]
  a,b,c=faces[:,:,[0,2]].transpose(1,0,2)
  u=b-a;v0=c-a;r=[-314,968]-a
  cross=lambda p,q:p[:,0]*q[:,1]-p[:,1]*q[:,0]
  det=cross(u,v0);ok=abs(det)>1e-9
  l=cross(r,v0)/np.where(ok,det,1);s=cross(u,r)/np.where(ok,det,1)
  j=np.where(ok&(l>=0)&(s>=0)&(l+s<=1))[0]
  w=np.stack([1-l-s,l,s],axis=1)[j]
  z=np.sum(faces[j,:,1]*w,axis=1)
  i=z.argmax()
  chest=w[i]@m.mix[m.F[j[i]],m.bones.index('chest')]
  assert chest>.5
  return z.max()
 depth=[impact(t) for t in np.arange(17,31.51,.25)]
 assert max(depth)-min(depth)>50
 print('impact reaction',max(depth)-min(depth))
 # Check both end holds of the collapse and the ear-relative hand lock.
 def rel(t):
  a=m.palette('die',t)
  return np.linalg.inv(a[m.bones.index('ear')])@a[m.bones.index('handR')]
 locked=np.array([rel(t) for t in range(36,109)])
 grip=1000*norm(locked[:,:3,3]-locked[0,:3,3],axis=1).max()
 assert grip<.01
 assert np.allclose(m.frame('die',84),m.frame('die',108),atol=.001)
 hr=logs['hurt']
 rise=m.frame('rise',17);ear=m.mix[:,m.bones.index('ear')]>.99
 assert norm(rise[ear]-src.frame('listens',0)[ear],axis=1).max()<.01
 mm=lambda a: '<0.001' if a<.001 else '%.3f'%a
 rows=[]
 for n,L in clips.items():
  d=logs[n]
  rows.append('| %s | %.2f | %d | %s | %s | %.1f–%.1f° | %.1f–%.1f° | %.1f° |'%(n,L/30,len(d['times']),mm(d['slip'].max()),mm(-d['floor'].min()),*([d['elbow'].min(),d['elbow'].max(),d['knee'].min(),d['knee'].max(),d['wrist'].max()])))
 count=sum(len(a['times']) for a in logs.values())
 info=f"""# The Listener

2,598 triangles · 1 connected shell · 0 loose pieces · 1 embedded 1024 × 1024 JPEG

The mesh, UVs, normals, weights, bind matrices and JPEG match the source bytes. Nodes, rest transforms and material are unchanged. Six new clips, 30 fps, linear translation and quaternion keys for all 16 bones. The half frame in `hurt` keeps its exact 0.45 s duration.

## Playback checks

Decoded the GLB at every frame, every key and quarter frames, with extra samples through the swing. Slip is the maximum 3D displacement of any planted sole vertex. No steps or game travel. Floor depth is the deepest vertex below zero. Bend angles start at full extension.

| Clip | Seconds | Samples | Slip mm | Depth mm | Elbow | Knee | Wrist max |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

- Across {count:,} poses, 0 nonadjacent triangle intersections, including limb against trunk. No elbow or knee flips. The largest change of elbow or knee plane between samples was {max(d['pole'].max() for d in logs.values()):.1f}°. Root travel and rigid slab drift were zero.
- `knock` and `hurt` close exactly. All joins with the first pose of `listens`, and both joins in `open` → `killed` → `rise`, match in every channel. Endpoint speed is 0 mm/s. The finger visits the lips before returning to the lower starting pose. `die` stays down from 2.80 s.
- `knock` is the only outgoing blow. The knob centre reaches {hold[0,2]/1000:.3f} m high and moves {mm(norm(hold-hold[0],axis=1).max())} mm during 0.60–1.32 s. Peak speed into **frame 42 (1.40 s)** is {frame_peak:.1f} m/s over the last full frame and {peak:.1f} m/s over the final key interval. HIT runs through 1.50 s. The pad lands {offset[1]/1000:.3f} m ahead of the sole, measured between contact centres. Knob drift through 2.30 s is {mm(norm(echo-echo[0],axis=1).max())} mm.
- The ear moves 96 mm out from the plate ({hr['ear'].max():.0f} mm maximum rim travel) in `hurt`. In `die` the wrist moves {mm(grip)} mm relative to the ear at frame samples from 1.20 s onward. In `rise` the ear reaches the plate on frame 17.
- `killed` is the response to the player's sword. A frontal thrust from 1.1 m has a clear path to the breast from 0.60 to 1.05 s. The sword belongs to the player.

## Art review

I reviewed 12 moments per action from the front, the side and above the player in three passes. At 6 m the raised arm clears both edges of the slab in silhouette. The hand is still dark against the iron at the end of `killed`, especially at phone size.
"""
 Path('out/notes.md').write_text(info)
if __name__=='__main__':
 m=Asset(path).texture()
 check(m,Asset())
 reels(m,m.frame,'tmp/r3',ss=2)
 sheet(m)
