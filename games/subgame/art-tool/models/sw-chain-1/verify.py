"""Read back geometry and verify row interfaces and common paint, then write production notes."""
from check import *
from crosscheck import intersections
stats=json.load(open('tmp/geometry.json'))
data=json.load(open('tmp/report.json'))
tiles=json.load(open('paint/trims.json'))
lines=['# The Chain  /  VIII','','All 22 files contain the same 1024 × 1024 JPEG. One unlit material `set` and one mesh `hard` per file.','',
       '| Asset | Triangles near / far | Shells near / far |','|---|---:|---:|']
def inspect(key):
    c,uv=load(Path('out/'+key+'.glb'))
    assert not intersections(c),key
    inside=np.zeros(len(c),bool)
    for x,y,w,h in tiles.values():
        inside |= ((uv>=[x-.001,y-.001])&(uv<=[x+w+.001,y+h+.001])).all((1,2))
    assert inside.all(),key
    points,indices=np.unique(c.reshape(-1,3),axis=0,return_inverse=True)
    indices=indices.reshape(-1,3)
    edge=Counter((i,j) for f in indices for i,j in zip(f,np.roll(f,1)))
    borders=[]
    for i,j in edge:
        assert edge[i,j]==1,(key,'same winding',i,j)
        if edge[j,i]==0:borders.append((i,j))
    if 'steps' not in key and 'gallery' not in key:
        assert not borders,key
        v=np.sum(c[:,0]*np.cross(c[:,1],c[:,2]))/6
        assert v>0,key
    else:
        ax=1 if 'steps' in key else 0
        limit=1.5 if ax else 1
        matches=[]
        for side in [-1,1]:
            ext=[]
            for i,j in borders:
                a,b=points[i],points[j]
                if abs(a[ax]-limit*side)<1e-6 and abs(b[ax]-limit*side)<1e-6:
                    shift=np.eye(3)[ax]*limit*side+np.array([0,0,.9*side*ax])
                    ext.append(tuple(sorted(tuple(np.round(p-shift,5)) for p in (a,b))))
            matches.append(sorted(ext))
        assert matches[0]==matches[1] and len(matches[1])>0,key
for name in budgets:
    a,b=data[name]['details']
    for file in [a,b]:
        inspect(file['name'])
        assert not file['bad'],file['name']
    lines.append(f"| sw-{name} | {a['tris']} / {b['tris']} | {stats[a['name']][1]} / {stats[b['name']][1]} |")
lines+=['','Shells count connected faces after welding UV and normal seams. The far stairs use nine open treads with a folded front edge, six uprights, two rails and two beams. Both row pieces have matching open ends within each level of detail.',
        '', 'The pads average 170–172 per channel in a surface-area sample of the embedded JPEG. The two spare iron trims are `tear` and `flake` in `paint/trims.json`.','',
        'The weakest transitions are the flower, which loses its separate leaves at distance, and the underside of the bed, where the far trestles taper. The cuff and rag corner hang down the front within the 30 cm envelope. The hatch pull is a raised ring with a recessed centre.','',
        'The sheet uses Cycles emission after GLB import. The rooms, scale figures and distant links appear only in the sheet. Run `node blender.mjs make.py` to rebuild.']
Path('out/notes.md').write_text('\n'.join(lines)+'\n')
print('Verified 22 exports.')

