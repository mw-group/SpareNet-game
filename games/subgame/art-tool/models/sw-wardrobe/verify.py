"""Geometry and registration checks on the exported GLB, run inside Blender."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree


def components(faces):
    # A shared edge (not just a shared point) is required.
    links = defaultdict(list)
    for i,face in enumerate(faces):
        for j in range(3):
            links[tuple(sorted((face[j],face[j-1])))].append(i)
    connected = [set() for _ in faces]
    for group in links.values():
        for face in group:
            connected[face].update(group)
    todo = set(range(len(faces)))
    while todo:
        walk = [todo.pop()]
        for i in walk:
            next_faces = connected[i] & todo
            todo -= next_faces
            walk.extend(next_faces)
        yield walk


def islands(tex, indices):
    uv, ids = np.unique(tex,axis=0,return_inverse=True)
    faces = ids[indices]
    boxes = []
    for part in components(faces):
        p = uv[faces[part]].reshape(-1,2)
        boxes.append([p.min(0),p.max(0)])
    margin = min(np.linalg.norm(np.maximum(0,np.maximum(c-b,a-d)))
                 for i,(a,b) in enumerate(boxes) for c,d in boxes[:i])
    assert margin >= 8
    tris = tex[indices].astype(float)
    assert np.all((tris>=0) & (tris<=1024))
    area = abs(np.linalg.det(tris[:,:2]-tris[:,2:]))*.5
    assert area.min()>.01
    # Separating axes of both triangles. Points and edge contacts are OK.
    delta = tris-np.roll(tris,1,axis=1)
    axes = delta[:,:,::-1]*[-1,1]
    overlap = np.zeros((len(tris),len(tris)),bool)
    for i,ax in enumerate(axes):
        span = tris @ ax.T
        overlap[i] = ((span.min(1) < span[i].max(0)-1.e-6) &
                      (span.max(1) > span[i].min(0)+1.e-6)).all(1)
    assert not np.triu(overlap & overlap.T,1).any()
    print('UV:',len(boxes),'islands, min gutter',round(float(margin),3),'px,',
          round(100*area.sum()/1024**2,2),'% of shared atlas')
    return float(margin)


def check_solid(p, normals, idx):
    # Weld only identical positions to reverse flat normal and UV splits.
    points, ids = np.unique(p,axis=0,return_inverse=True)
    tris = ids[idx]
    assert len(list(components(tris)))==1
    directed = [(a,b) for t in tris for a,b in zip(t,np.roll(t,1))]
    assert len(set(directed))==len(directed)
    assert set(directed)=={(b,a) for a,b in directed}
    assert len(points)-len(directed)//2+len(tris)==2
    tree = BVHTree.FromPolygons(points,tris,all_triangles=True)
    assert not [(i,j) for i,j in tree.overlap(tree)
                if i<j and not set(tris[i]) & set(tris[j])]
    # Closest non-incident vertex-face and edge-edge distances. This also
    # catches parallel surfaces near a corner, regardless of winding.
    for i,a in enumerate(points):
        for _,_,face,_ in tree.find_nearest_range(a,.006):
            assert i in tris[face]
    edges = np.array([(i,j) for i,j in directed if i<j])
    starts, ends = points[edges].transpose(1,0,2)
    dirs = ends-starts
    dot = lambda a,b: (a*b).sum(-1)
    delta = starts[None,:,:]-starts[:,None,:]
    normal = np.cross(dirs[:,None],dirs[None,:])
    length2 = dot(normal,normal)
    s = dot(np.cross(delta,dirs[None,:]),normal)
    t = dot(np.cross(delta,dirs[:,None]),normal)
    hits = ((0<s)&(s<length2)&(0<t)&(t<length2)&
            (dot(delta,normal)**2<.006**2*length2))
    assert not hits.any()
    a,b,c = points[tris].transpose(1,0,2)
    cross = np.cross(b-a,c-a)
    area2 = np.linalg.norm(cross,axis=1)
    # The glTF exporter quantizes split normal directions to ~5e-5.
    assert np.allclose(normals[idx],(cross/area2[:,None])[:,None],atol=1e-4)
    assert dot(a,cross).sum()/6>0
    lengths = np.linalg.norm(points[tris]-points[np.roll(tris,1,axis=1)],axis=2)
    altitude = area2/lengths.max(axis=1)
    print('Welded vertices',len(points),'edges',len(edges),'faces',len(tris),
          'shortest edge',round(lengths.min()*1e3,3),'mm, min triangle height',
          round(altitude.min()*1e3,3),'mm')
    assert min(lengths.min(),altitude.min())>.012
    # A single common edge runs between the two outside door corners.
    seam = [(i,j) for i,j in edges if (points[[i,j],0]==0).all() and
            np.allclose(points[[i,j],1],-.28)]
    assert len(seam)==1 and np.ptp(points[list(seam[0]),2])>1.84


def register(ref, obj, named):
    wait,uv,f = ref.sample('case',ref.pose())
    closed = ref.sample('case',ref.pose(True))[0]
    p,t,idx = obj.sample('wardrobe')
    charts = named(uv,f)
    result = named(t,idx)
    def limits(a):
        return np.stack([a.min(0),a.max(0)])*1e3
    # The case bone is independent of both moving door bones.
    a,_ = ref.primitive('case')
    joints = ref.doc['skins'][0]['joints']
    case = next(i for i,j in enumerate(joints) if ref.doc['nodes'][j]['name']=='case')
    fixed = wait[(a['JOINTS_0'][:,0]==case) & (a['WEIGHTS_0'][:,0]==1)]
    delta = abs(limits(fixed)-limits(p))
    assert delta.max() < .001 and abs(limits(closed)-limits(p)).max()<.001
    assert p[:,2].min()==0 and np.allclose(p[:,:2].min(0),-p[:,:2].max(0))
    # Match every exterior corner by its original texel and face. UV shells
    # may share texels along seams, so also match by nearest point there.
    deviation = {}
    for tag in ('base','cornice','lid','sideL','sideR','board','under','doorL','doorR'):
        first,second = f[charts==tag],idx[result==tag]
        assert len(first)==len(second)>0
        err = []
        for i in first.ravel():
            candidates = second.ravel()[np.all(abs(t[second.ravel()]-uv[i])<.001,axis=1)]
            assert len(candidates)>0
            target = closed[i].copy()
            if tag.startswith('door') and abs(target[0])<.008:
                target[0] = 0 # deliberate 7 mm centre closure on each leaf
            err.append(np.linalg.norm(p[candidates]-target,axis=1).min())
        deviation[tag] = round(float(1000*max(err)),4)
        assert deviation[tag]<3
    print('Overlay in mm, XYZ in Blender space')
    print('wait with door',limits(wait),'fixed case',limits(fixed),'export',limits(p))
    print('Max corresponding corner error in mm after closing',deviation)
    report = dict(outer_mm=(limits(p)[1]-limits(p)[0]).round(3).tolist(),
                  fixed_mm=(limits(fixed)[1]-limits(fixed)[0]).round(3).tolist(),
                  max_bound_error_mm=float(delta.max()),
                  open_extra_mm=float(limits(p)[0,1]-limits(wait)[0,1]),
                  deviations_mm=deviation)
    return report


def verify(ref,obj,named):
    g,r = obj.doc,ref.doc
    assert g['nodes']==[dict(mesh=0,name='wardrobe')]
    assert g['scenes'][0]['nodes']==[0]
    assert list(obj.meshes)==['wardrobe'] and len(g['meshes'])==1
    assert not any(k in g for k in ['animations','skins','cameras','lights'])
    assert len(g['images'])==len(g['textures'])==len(g['materials'])==1
    assert obj.jpg==ref.jpg and g['images'][0]['name']==r['images'][0]['name']
    assert g['images'][0]['mimeType']=='image/jpeg'
    for key in ('materials','textures','samplers','extensionsUsed'):
        assert g[key]==r[key]
    a,i = obj.primitive('wardrobe')
    assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'} and len(i)<=300
    assert not any(k in g['meshes'][0]['primitives'][0] for k in ['targets','extensions'])
    p,t,i = obj.sample('wardrobe')
    check_solid(p,a['NORMAL'][:,[0,2,1]]*[1,-1,1],i)
    report = register(ref,obj,named)
    report.update(margin=islands(t,i),triangles=len(i),sha256=sha256(obj.jpg).hexdigest())
    Path('tmp/results.json').write_text(json.dumps(report,indent=2))
    print('Unchanged embedded JPEG',len(obj.jpg),'bytes. SHA256',report['sha256'])
