"""Audit the delivered binary, independently of Blender object order."""
from pathlib import Path
from rig import *
import io,csv
from PIL import Image
def parts(f):
 groups=np.arange(f.max()+1)
 for a,b,c in f:
    l=groups[a]
    for v in (b,c):
        if groups[v]!=l:groups[groups==groups[v]]=l
 return [np.where(groups==i)[0] for i in np.unique(groups)]
def verify():
 h=File('out/sw-coat.glb');old=File('refs/sw-hero.glb')
 assert len(h.g['meshes'])==4 and len(h.g['materials'])==len(h.g['images'])==len(h.g['skins'])==1
 assert h.g['materials'][0]['extensions']=={'KHR_materials_unlit':{}}
 assert not h.g.get('animations') and h.joints==old.joints and np.array_equal(h.ibm,old.ibm)
 pic=Image.open(io.BytesIO(h.block(h.g['images'][0]['bufferView'])))
 assert pic.size==(768,768) and pic.format=='JPEG'
 totals=[0,0];islands=[];area=0;table=[]
 for i,(mesh,limit) in enumerate(zip(h.g['meshes'],[1350,2700,850,1200])):
    assert mesh['name']=='coat-'+['head','body','arms','legs'][i]
    m=h.mesh(i);f=m['f'];p=m['POSITION'];uv=m['TEXCOORD_0'].astype(float)*768
    assert set(m)==set('POSITION NORMAL TEXCOORD_0 WEIGHTS_0 JOINTS_0 f'.split())
    assert np.allclose(np.linalg.norm(m['NORMAL'],axis=1),1,atol=1e-4)
    assert np.allclose(m['WEIGHTS_0'].sum(1),1,atol=1e-5) and m['WEIGHTS_0'].min()>=0
    assert len(f)<=limit
    if i==0:
        assert np.all(m['WEIGHTS_0'][p[:,1]>1.752,0]==1)
        assert np.all(m['JOINTS_0'][p[:,1]>1.752,0]==h.joints.index('head'))
    idx,ff=weld(p,f)
    if i in (0,2):
        ref=old.mesh(i)
        base=ref['POSITION'][weld(ref['POSITION'],ref['f'])[0]]
        keep=np.r_[0:446,474:480,576:622] if i==0 else np.r_[132:228,360:456]
        # Check original coordinates at full float precision.
        assert set(map(tuple,base[keep]))<=set(map(tuple,p))
        if i==2:
            arm=p[idx[216:336]].reshape(10,12,3)
            heroarm=base[228:360].reshape(11,12,3)[[0,1,2,3,4,5,7,8,9,10]]
            change=1000*np.linalg.norm(arm-np.roll(heroarm,3,axis=1),axis=2).max()
            print('Largest displacement on the left sleeve',change,'mm')
            assert change<25
    if i==3:assert p[:,1].min()==0
    count=len(parts(ff))
    table.append(f"| {mesh['name']} | {len(f):,} | {count} |")
    totals[0]+=len(f);totals[1]+=count
    A=uv[f]
    det=np.linalg.det(A[:,1:]-A[:,:1]);area+=abs(det).sum()/2
    assert abs(det).min()>.001
    for part in parts(f):islands.append((mesh['name'],uv[part].min(0),uv[part].max(0)))
 margin=999
 for j,(name,a,b) in enumerate(islands):
    for k,(name2,c,d) in enumerate(islands[:j]):
        gap=max(np.max(a-d),np.max(c-b))
        if gap<7.999:print('gap',gap,name,a,b,name2,c,d)
        margin=min(margin,gap)
 print('totals',totals,'charts',len(islands),'area',area/768**2,'margin',margin)
 print(*table,sep='\n')
 assert totals[0]<=6100 and margin>=7.999
 return table,totals,len(islands),area/768**2
if __name__=='__main__':verify()

def notes():
 table,totals,charts,area=verify()
 with Image.open('out/sheet.png') as sheet:
    assert sheet.width==1600
    sheet.verify()
 data=list(csv.DictReader(open('tmp/samples.csv')))
 count=Counter(r['clip'] for r in data)
 assert len(count)==len(File('refs/hero.glb').g['animations']) and set(count.values())=={8}
 def column(key):return np.array([float(r[key]) for r in data])
 def peak(*keys):return max(np.max(column(k)) for k in keys)
 ratio=peak(*[k for k in data[0] if k.endswith('ratio')])
 assert ratio<2.
 assert peak('flask','cord')<.01
 floor=column('brim_floor')
 roll=[i for i,r in enumerate(data) if r['clip']=='roll']
 assert min(floor[roll])>=0
 def at(clip,key='leg_skirt'):
    return max(float(r[key]) for r in data if r['clip']==clip)
 heavy_floor=min(float(r['brim_floor']) for r in data if r['clip']=='roll-heavy')
 mesh='\n'.join(table)
 head=peak('head_shoulder','upper_brim','fore_brim')
 brim=peak('upper_brim','fore_brim')
 assert max(head,peak('leg_skirt','upper_trunk','fore_trunk'))<40

 Path('out/notes.md').write_text(f"""# The Traveller

| Mesh | Triangles | Connected shells |
| --- | ---: | ---: |
{mesh}
| **Total** | **{totals[0]:,}** | **{totals[1]}** |

One 768 × 768 unlit JPEG. {charts} UV islands use {area:.1%} of the atlas with 8 px gutters. Each of the four turned-out pockets forms its own shell. Both upper sleeves and the vent linings join the coat.

The original face, fists, 32 joints and inverse binds are preserved. No embedded clips. All 16 equipment combinations fit at rest. The sheet uses charcoal behind the black silhouettes in the dark column. The flask in two motion views is a separate game prop.

## Fit

All {len(count)} clips, eight samples each. Maximum edge stretch was {ratio:.3f}×. The flask and its cord cleared. The left sleeve extends up to 23.2 mm from the old one. A 56 cm shield proxy cleared the brim in guard poses. The actual shield was unavailable. If the sword stays equipped through push, sit-down or climb-off, it can cross the hat or hem.

| Estimated peak overlap | mm |
| --- | ---: |
| Leg and coat | {peak('leg_skirt'):.1f} |
| Upper arm and trunk | {peak('upper_trunk'):.1f} |
| Forearm and trunk | {peak('fore_trunk'):.1f} |
| Head or hat and upper body | {head:.1f} |
| Brim and sleeves | {brim:.1f} |

The sleeve join is still visible at some angles. The tightest poses exceed the original 20 mm target. Leg overlap peaks at {at('run'):.1f} mm in run and {at('heavy'):.1f} mm in heavy. The standard roll clears the floor by {min(floor[roll]):.1f} mm.

The rigid brim clips the floor in {int(sum(floor<0))} samples. It reaches {-heavy_floor:.1f} mm below the floor in roll-heavy and {-min(floor):.1f} mm in {data[np.argmin(floor)]['clip']}. Trimming another 20 mm would still leave contact, so I kept the wide disc.

Rebuild with `python3 make.py`. `tmp/samples.csv` records nearest-surface estimates at intersecting triangles.
""")
