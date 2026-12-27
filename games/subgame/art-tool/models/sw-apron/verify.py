"""Read the actual exported binary, not the intermediate construction mesh."""
import sys
sys.dont_write_bytecode=True
from engine import *
from PIL import Image
import io,csv
from skin import edges
def shells(f):
    groups=np.arange(f.max()+1)
    for a,b,c in f:
        i,j,k=groups[[a,b,c]]
        if j!=i:groups[groups==j]=i
        if k!=i:groups[groups==k]=i
    return len(np.unique(groups[f]))
def verify():
    file=File('out/sw-apron.glb');g=file.g
    assert file.joints==allbones and np.array_equal(file.ibm,hero.ibm)
    for obj in (hero,file):
        table={n['name']:dict(**{k:v for k,v in n.items() if k!='children'},children=[obj.nodes[j]['name'] for j in n.get('children',[]) if 'mesh' not in obj.nodes[j]])for n in obj.nodes if 'mesh' not in n}
        if obj is hero:source=table
        else:assert table==source
    assert 'animations' not in g and not g.get('cameras') and len(g['materials'])==len(g['images'])==1
    assert 'KHR_materials_unlit' in g['materials'][0]['extensions']
    jpg=file.block(g['images'][0]['bufferView'])
    im=Image.open(io.BytesIO(jpg))
    assert im.format=='JPEG' and im.size==(768,768)
    im.verify()
    total=count=0;area=0;rows=[]
    names,t,D=motions()
    assert len(t)==8*len(File('refs/hero.glb').g['animations'])
    stretch=1.
    for k,(suffix,lim)in enumerate(zip(['head','body','arms','legs'],[1250,2900,900,1050])):
        m=file.mesh(k);name=g['meshes'][k]['name']
        assert name=='apron-'+suffix
        p=m['p'];f=m['f'];w=weights(m)
        assert np.allclose(w.sum(1),1) and (w>=0).all()
        assert len(f)<=lim and np.allclose(np.linalg.norm(m['NORMAL'],axis=1),1,atol=3e-5)
        assert set(m)=={'uv','f','p','POSITION','TEXCOORD_0','JOINTS_0','NORMAL','WEIGHTS_0'}
        _,ind=np.unique(m['POSITION'],axis=0,return_inverse=True)
        n=shells(ind.ravel()[f]);count+=n;total+=len(f)
        rows.append(f'| {name} | {len(f):,} | {n} |')
        u=m['TEXCOORD_0'][f].astype(float)
        a=np.linalg.det(u[:,1:]-u[:,:1]);assert np.abs(a).min()>1e-8
        area+=.5*abs(a).sum()
        E=edges(type('Surface',(),{'f':f}));x,y=E.T
        P=transform(D,p,w)
        smax=max(np.max(np.linalg.norm(A[:,y]-A[:,x],axis=-1)/np.linalg.norm(p[y]-p[x],axis=1))for A in np.array_split(P,6))
        print(name,len(f),'shells',n,'stretch',smax)
        stretch=max(stretch,smax)
        if k==0:
            def points(p):return {tuple(q)for q in p.round(3)}
            miss=points(old[0]['p'][old[0]['f'][:712]].reshape(-1,3))-points(p)
            assert not miss,miss
        if k==2:
            for off in [0,442]:
                keep=np.unique(old[2]['f'][312+off:off+442])
                assert points(old[2]['p'][keep])<=points(p)
        if k==3:assert abs(p[:,2].min())<.001
    assert stretch<2 and total<=6100
    print(total,count,area,stretch,len(jpg))
    rect,_=json.load(open('tmp/pack.json'))
    for n,(x,y,w,h,r) in rect.items():
        assert x>=4 and y>=4 and x+w<=764 and y+h<=764
        for name,(X,Y,W,H,R) in rect.items():
            if n!=name:assert max(X-x-w,Y-y-h,x-X-W,y-Y-H)>=8
    print(len(rect),'charts')
    img=Image.open('out/sheet.png')
    assert img.width==1600 and img.format=='PNG'
    img.verify()
    checks=list(csv.DictReader(open('tmp/fit.csv')))
    assert len(checks)==len(t)
    assert abs(max(float(row['stretch'])for row in checks)-stretch)<.001
    assert list(row['clip']for row in checks)==names
    from hemcheck import study
    gaps=study(file.mesh(1),file.mesh(3))[:,1:3].max(0)
    for label in list(checks[0].keys())[2:]:
        q=np.array([float(row[label]) for row in checks])
        print(label,round(q.max(),3),names[np.argmax(q)])
    print(*rows,sep='\n')
    def peak(label):
        return max(float(row[label])for row in checks)
    def contact(label):
        return max(checks,key=lambda q:float(q[label]))['clip']
    def worst(label):
        return f"{peak(label):.1f} mm in `{contact(label)}`"
    over=sum(max(float(row[k])for k in ('board_leg','fore_trunk','upper_trunk'))>=40 for row in checks)
    data='\n'.join(rows)
    contact_count=(f"{over} of {len(names):,} samples reached 40 mm" if over else f"All {len(names):,} samples stayed below 40 mm")
    hanging=max(['cuff_lap','sleeve_lap'],key=peak)
    assert len(g['meshes'])==4 and len(g['skins'])==1
    assert len([x for x in file.nodes if "mesh" in x])==4
    assert np.all(gaps<50)
    assert peak('trunk_flask')<=5 and peak('leather_flask')<=5
    assert over==0
    assert peak(hanging)<40 and peak('shoulder_head')<20 and peak('yoke_head')<20
    print("PASS: skeleton, joints, export, materials, triangle budgets, motion samples and fit")
    report=f"""# The Weigher

| Piece | Triangles | Shells |
| --- | ---: | ---: |
{data}
| **Total** | **{total:,}** | **{count}** |

One embedded 768 × 768 JPEG, unlit. The {len(rect)} texture charts have 8 px gutters. Shells count connected surfaces across UV seams. The two cuffs are separate. All 32 original bones are present. No clips are embedded.

## Fit

All 16 combinations cleared the adjoining pieces at rest. The outer leather sat at most {gaps[0]:.1f} mm in front of the trousers and {gaps[1]:.1f} mm behind them in profile.

I sampled all {len(names)//8} clips at eight times each. Peak stretch was {stretch:.3f}×. Estimated peaks were {worst('board_leg')} for the leg against the apron, {worst('fore_trunk')} for the forearm against the trunk and {worst('upper_trunk')} for the upper arm. {contact_count} in those tests. The shoulder reached {worst('shoulder_head')} against the head piece. The apron reached {peak('trunk_flask'):.1f} mm against the flask and the cuff leather reached {peak('leather_flask'):.1f} mm.

## Remaining issues

The sleeve still clips the hanging leather by up to {worst(hanging)}. Hand and cuff contact with the head reached {worst('cuff_head')}. I kept the original fist and grip, so the fist still passes into the flask by {worst('fist_flask')}. [Motion measurements in mm](../tmp/fit.csv)

The black masks on black have a one-pixel grey edge for visibility. Rebuild from the project folder with `python3 make.py`.
"""
    Path('out/notes.md').write_text(report)
if __name__=='__main__':verify()
