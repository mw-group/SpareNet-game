"""Independent read-back of the rendered buffers, including projected silhouette checks."""
import numpy as np, json,struct,collections,itertools
from pathlib import Path
from PIL import Image,ImageDraw
from math import sin,cos,radians
def read(path):
    b=path.read_bytes()
    l=struct.unpack('<I',b[12:16])[0]
    g=json.loads(b[20:20+l])
    def view(i):
        v=g['bufferViews'][i];o=v.get('byteOffset',0)+28+l
        return b[o:o+v['byteLength']]
    assert len(g['materials'])==1 and g['materials'][0]['name']=='set'
    assert g['meshes'][0]['name']=='hard'
    assert view(g['images'][0]['bufferView'])==Path('paint/set.jpg').read_bytes()
    p,n,t,idx=[np.frombuffer(view(i),'<f4' if i<3 else '<u2').reshape(-1,size) for i,size in enumerate([3,3,2,3])]
    v=p[:,[0,2,1]]*[1,-1,1];V,I=np.unique(v,axis=0,return_inverse=True)
    tri=I[idx];tc=t[idx];ts=V[tri];a,b,c=ts.transpose(1,0,2)
    nn=np.cross(b-a,c-a);areas=np.linalg.norm(nn,axis=1)
    m=np.linalg.norm(np.cross(p[idx[:,1]]-p[idx[:,0]],p[idx[:,2]]-p[idx[:,0]])/areas[:,None]-n[idx[:,0]],axis=1)
    assert m.max()<.001
    uv=(tc[:,1:]-tc[:,0:1])*1024;uvarea=np.abs(np.linalg.det(uv))
    density=np.sqrt(uvarea/areas)
    edges=collections.defaultdict(list)
    for i,(x,y,z) in enumerate(tri):
        for x0,y0 in [(x,y),(y,z),(z,x)]:edges[tuple(sorted([x0,y0]))].append(i)
    assert max(map(len,edges.values()))<=2
    border=[e for e,f in edges.items() if len(f)==1]
    name=path.stem[3:].removesuffix('-far')
    assert not np.any(areas<1.e-8)
    assert np.isfinite(t).all() and t.min()>0 and t.max()<1
    assert not np.any(density<1)
    assert len(g['meshes'])==len(g['nodes'])==len(g['textures'])==len(g['images'])==1
    assert set(g['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    if name.startswith('heap'):
        rim=V[np.unique(np.array(border))]
        left=rim[rim[:,0]==-2,1:];right=rim[rim[:,0]==2,1:]
        assert np.array_equal(left,right)
        assert np.array_equal(rim[rim[:,2]==0],np.array([[-2,0,0],[2,0,0]]))
        if name=='heap':
            assert len(border)==4 and np.array_equal(rim[rim[:,2]==3],np.array([[-2,0,3],[2,0,3]]))
        else:
            assert len(border)==10 and np.allclose(rim[rim[:,1]>1],np.array([[-2,1.2,.9],[2,1.2,.9]]))
        assert not (np.all(ts[:,:,0]==-2,axis=1)|np.all(ts[:,:,0]==2,axis=1)).any()
    else:
        assert not border
        assert (nn*a).sum()>0
        assert V[:,2].min()==0
        bounds={'bed':[2,3,1.15],'leaf':[1.1,.16,2.3],'wardrobe':[1.1,.6,2.1],
                'chair':[.6,.84,1.1],'chairs':[4,.9,1.1],'clock':[.6,.6,2]}
        assert np.allclose(np.ptp(V,axis=0),bounds[name],rtol=.05001)

    links=np.eye(len(V),dtype=bool)
    for i,j in edges:links[i,j]=links[j,i]=1
    for i in range(len(V)):links|=links[i,:]&links[:,i,None]
    cnt=len(np.unique(links,axis=0))
    # Test all non-neighboring segments against triangles.
    errs=[]
    ix=np.array(list(edges))
    P,Q=V[ix[:,0]][:,None,:],V[ix[:,1]][:,None,:]
    U=b-a;W=c-a;T=P-a;L=Q-P
    cross=np.cross(L,W);det=(cross*U).sum(-1)
    det[np.abs(det)<1e-10]=np.nan
    x=(T*cross).sum(-1)/det
    y=(L*np.cross(T,U)).sum(-1)/det
    z=(W*np.cross(T,U)).sum(-1)/det
    intr=np.where((z>1e-6)&(z<1-1e-6)&(x>-1e-6)&(y>-1e-6)&(x+y<=1.000001))
    for k,j in zip(*intr):
        if not set(ix[k]).intersection(tri[j]):errs.append([np.round(V[ix[k]],3).tolist(),np.round(V[tri[j]],3).tolist()])
    stats={'tris':len(tri),'shells':cnt,'open':len(border),'density':round(float(np.average(density,weights=areas))),'uvflat':int((density<1).sum()),'hits':len(errs)}
    print(path.stem,stats)
    assert not errs,errs[:2]
    return ts,stats
def mask(v,yaw,pitch,r=110):
    a=radians(yaw);b=radians(pitch)
    p=v@np.array([[cos(a),sin(b)*sin(a)],[-sin(a),sin(b)*cos(a)],[0,cos(b)]])
    im=Image.new('1',(r*6,r*6))
    draw=ImageDraw.Draw(im)
    for t in p:
        draw.polygon(tuple((r*(t+3)).ravel()),fill=1)
    return np.array(im)
def main():
    d={p.stem:read(p) for p in sorted(Path('out').glob('*.glb'))}
    report={k:v[1] for k,v in d.items()}
    assert len(report)==16
    assert Image.open('paint/set.jpg').size==(1024,1024)
    for k in d:
        if k.endswith('-far'):continue
        near=d[k][0];far=d[k+'-far'][0]
        def overlap(a,b):
            m=mask(near,a,b);n=mask(far,a,b)
            return round(100*(m&n).sum()/(m|n).sum())
        o=[overlap(i,j) for i,j in [(0,0),(90,0),(0,90),(45,10),(10,5),(30,20)]]
        print(k,'front side top three-quarter',o)
        report[k]['iou']=o
    Path('tmp/validation.json').write_text(json.dumps(report,indent=2))
    lines=[
      '# Dropfields I','',
      'The 16 files embed byte-identical copies of one 1024 × 1024 JPEG. Each has one unlit material `set` and one mesh `hard`. Shell counts use welded positions.','',
      '| Piece | Near triangles | Far triangles | Shells near / far |',
      '|---|---:|---:|---:|']
    for n in ['heap','heap-top','chairs','chair','leaf','wardrobe','bed','clock']:
        a,b=report['sw-'+n],report['sw-'+n+'-far']
        lines.append(f"| sw-{n} | {a['tris']} | {b['tris']} | {a['shells']} / {b['shells']} |")
    lines+=['','## Where it shows','',
      '* The chairs lose leg detail at 45 m. Side silhouette intersection over union measured %d%% for the single and %d%% for the row, below 85%%. I kept four closed chairs in the far row to preserve the gaps. The row’s stone risers are painted into its front legs.'%(report['sw-chair']['iou'][1],report['sw-chairs']['iou'][1]),
      '* Both hill pieces keep their joining edges open at both distances. The repeated cupboard and chair are still visible in a long stack.',
      '* The far bed loses the raised pillow and front feet. The side profile changes most at the headboard.',
      '','Rebuild with `node blender.mjs make.py`. The five painted sources, concept and built-in image prompts are in `paint/`. The trim coordinates in `paint/layout.json` run from the top left in pixels.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':main()
