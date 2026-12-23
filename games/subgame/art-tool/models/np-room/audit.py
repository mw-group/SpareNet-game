from mathutils.bvhtree import BVHTree
from collections import Counter
def inspect(key,obs):
    index=0;Vs=[];Fs=[];deg=0
    for ob in obs:
        mesh=ob.data
        layers=mesh.uv_layers[0].data
        Vs.extend([v.co+ob.location for v in mesh.vertices])
        Fs.extend([tuple(v+index for v in f.vertices) for f in mesh.polygons])
        for f in mesh.polygons:
            x,y,z=[layers[l].uv for l in f.loop_indices]
            if abs((y-x).cross(z-x))<1e-10:deg+=1
        index+=len(mesh.vertices)
    tree=BVHTree.FromPolygons(Vs,Fs,all_triangles=True)
    bad=[(a,b) for a,b in tree.overlap(tree) if a<b and set(Fs[a]).isdisjoint(Fs[b])]
    counts=Counter(tuple(sorted((f[i],f[(i+1)%3]))) for f in Fs for i in range(3))
    print(f'{key:13s} cuts {len(bad):4d} / degUV {deg:2d} / boundary {sum(v==1 for v in counts.values()):3d} / >2 {sum(v>2 for v in counts.values())}')
    def points(f):return [tuple(round(c,4) for c in Vs[v]) for v in Fs[f]]
    return '\n'.join(f'{a}, {b}:  {points(a)} & {points(b)}' for a,b in bad)
Path('tmp/cuts.txt').write_text('\n'.join(key+'\n'+inspect(key,obs)+'\n' for key,obs in models.items()))
