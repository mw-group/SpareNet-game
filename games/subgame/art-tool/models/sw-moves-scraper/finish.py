"""All player-side checks are against the serialized result, including between keys."""
import verify
from verify import FILE,summary,strikes,File,bind_skin,skins,V,Path,np,lengths
import board,film
def breast(g):
    # Downward line of the game sword. The attacker's mesh is external.
    m=skins()[0];idx=bind_skin(g,m)
    contact=[]
    for t in np.arange(18,31.501,.125):
        v=g.apply(g.pose('killed',t))[0].p[idx]
        start=V(0,1100,920)
        d=V(0,0,326)-start
        a,b,c=v[m.f].transpose(1,0,2)
        e=b-a;f=c-a
        cross=np.cross(d,f);w=start-a;perp=np.cross(w,e)
        dot=lambda a,b:(a*b).sum(1)
        det=dot(e,cross)
        det[abs(det)<1.e-8]=1.e-8
        u=dot(w,cross)/det;l=dot(d,perp)/det;r=dot(f,perp)/det
        mask=(u>=0)&(l>=0)&(u+l<=1)&(r>0)
        j=np.argmin(np.where(mask,r,100))
        assert mask[j] and m.zone[j]=='chest'
        contact.append((start+d*r[j])[2])
    return round(min(contact)),round(max(contact))
def notes():
    stats,gap,seam,error,side=summary()
    speeds=strikes()
    g=File(FILE)
    lo,hi=breast(g)
    print('Smallest signed pole alignment',side,flush=True)
    assert side>0 and gap<.01 and max(seam)<.001
    assert all(d<20 and z>-15 and count==0 for d,z,_,_,count,_ in stats.values())
    frames=sum(x[-1] for x in stats.values())
    report=['# Rust-scraper  /  motion set',
      '',
      'Eleven actions at 30 fps. Every action keys all 23 bones with linear interpolation. The root is fixed at the origin. The sack has no scale animation. Its upper and lower controls follow the body at 3.3 and 5.3 frames.',
      '',
      'The first 632,884 binary bytes, mesh definitions, materials, nodes and skin match the reference. One 1024 × 1024 embedded JPEG. Three connected shells in the file, one per mesh. The body has 2,216 triangles, the full sack 480 and the empty sack 288. Total 2,984. The game displays two shells at once, either 2,696 or 2,504 triangles.',
      '',
      '## Playback checks',
      '',
      f'Tested {frames:,} poses in the exported GLB at 1/8 frame intervals plus authored key times. Slip measures the largest heel or toe displacement during each plant after adding the specified uniform game travel. Floor is the lowest vertex across both sack states. Flexion is measured from straight.',
      '',
      '| Action | Seconds | Slip mm | Floor mm | Elbows ° | Knees ° |',
      '|---|---:|---:|---:|---:|---:|']
    for name,(drift,under,a,b,cnt,_) in stats.items():
        report.append(f'| {name} | {lengths[name]/30:.2f} | {drift:.2f} | {under:.2f} | {a[0]:.1f}–{b[0]:.1f} | {a[1]:.1f}–{b[1]:.1f} |')
    report.extend(['',
      f'No reversed bends. The minimum signed alignment with the IK bend direction was {side:.3f}. Triangle tests found no limb crossings through the trunk, head or opposite limbs outside the shared joint transitions. These checks exclude cloth touching the body and the deliberate reach into the sack.',
      '',
      f'The six clips that return to their own starting pose close with zero position and velocity mismatch in place. The other five have distinct endpoints. The largest vertex mismatch at a handoff or against the supplied scrapes start was {gap:.6f} mm. The largest joint position difference from the controls on whole frames was {error:.6f} mm.',
      '',
      '## Blade timing',
      '',
      'Peak speed uses the centre of the cutting edge after adding game travel, sampled every 1/1200 s. The time is the end of the fastest interval. Reach is measured forward from the root at the centre crossing or floor impact.',
      '',
      '| Action | Edge | Peak s | Speed m/s | Reach m |',
      '|---|---|---:|---:|---:|'])
    for n,k,t,v,tip in speeds:
        span={'scrape':(.55,.68),'scrape2':(.50,.63),'plane':(.95,1.2),'puff':(.49,.51)}[n]
        assert span[0]-1.e-6<=t<=span[1]+1.e-6
        reach=f'{tip[1]*.001:.3f}' if n!='puff' else 'cloud'
        report.append(f'| {n} | {dict(L="Left",R="Right")[k]} | {t:.4f} | {v:.2f} | {reach} |')
    report.extend(['',f'For killed, a downward centre line from 1.1 m in front at 0.92 m high meets the chest first throughout 0.60–1.05 s, at {lo}–{hi} mm above ground. The sword, puff cloud, travel and sack swap belong to the game.',
      '',
      '## Art review',
      '',
      'Reviewed the front, profile and elevated player views with both sacks, including the held poses in black. Reworked the long blade’s silhouette, paired floor contact, shoulder clearance and final sack fall. The weakest angle is puff from directly ahead. The raised elbow reads, but the sack hides most of the scoop.',
      '',
      'Rebuild with `node blender.mjs make.py` followed by `python3 finish.py`. The larger six-row strips are in `tmp/film-*.png`.'])
    Path('out/notes.md').write_text('\n'.join(report)+'\n')
if __name__=='__main__':
    notes()
    board.build()
    gl=File(FILE)
    for name in lengths:film.film(gl,name)
