import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
from proof import skin
from motion import *
def chk(m,f=rest,debug=False):
    vs=skin(m,f)
    tree=BVHTree.FromPolygons(vs.tolist(),m.f,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(m.f[i])&set(m.f[j])]
    if hits and debug:print(m.name,'cross',len(hits),[(m.f[i],m.f[j]) for i,j in hits[:6]])
    return len(hits)
def check(ms):
    for m in ms:chk(m,debug=True)
    for i in range(5):
        print('stress',i);f=stress(i)
        for m in ms:chk(m,f,True)
    for n in [6,3]:
        for mode in ['idle','walk']:
            poses=[pose(n,mode,t) for t in range(72 if mode=='idle' else 24)]
            chk(ms[0],max(poses,key=lambda f:chk(ms[0],f)),True)
            print('check',n,mode,[(m.name,max(chk(m,f) for f in poses)) for m in [ms[0],ms[4],ms[5],ms[7]]])
def audit(ms,prop,player):
    import bmesh
    for m in ms+prop:
        me=bpy.data.objects[m.name].data
        bm=bmesh.new();bm.from_mesh(me)
        bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm);visited=set();shells=[];near=[]
        for a in bm.verts:
            if a not in visited:
                shell=[a];visited.add(a)
                for i in shell:
                    for e in i.link_edges:
                        j=e.other_vert(i)
                        if j not in visited:shell.append(j);visited.add(j)
                shells.append(len(shell))
            for co,n,i,d in tree.find_nearest_range(a.co,.006):
                f=bm.faces[i]
                if a in f.verts or n.dot(a.normal)<.65:continue
                if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
                near.append((a.index,i,d))
        print(m.name,'shells',shells,'shortest',round(min(e.calc_length() for e in bm.edges)*1000,1),'near',near[:3], 'nonmanifold',sum(len(e.link_faces)>2 for e in bm.edges),'unused',sum(not v.link_faces for v in bm.verts),'open edges',sum(e.is_boundary for e in bm.edges))
        assert len(shells)==1 and not near and min(e.calc_length() for e in bm.edges)>=.012
        if m.name not in ['chair','table']:
            uv=bm.loops.layers.uv.active
            ps=[(*l[uv].uv,0) for f in bm.faces for l in f.loops]
            tr=BVHTree.FromPolygons(ps,[(3*i,3*i+1,3*i+2) for i in range(len(bm.faces))],all_triangles=True)
            hits=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
            print('UV overlaps',len(hits),hits[:5])
            assert not hits
        bm.free()
    body=next(m for m in ms if m.name=='body')
    skirt=next(m for m in ms if m.name=='skirt')
    def tree(m,f):return BVHTree.FromPolygons(skin(m,f).tolist(),m.f,all_triangles=True)
    for n in (6,5,4,3):
        for mode,d in [('idle',72),('walk',24)]:
            count=Counter();bottom=0
            for t in np.arange(0,d,.5):
                f=player.get(n,mode,t)
                tb=tree(body,f);ts=tree(skirt,f)
                if tb.overlap(ts):count['skirt']+=1
                for m in ms:
                    if m.name.startswith(('head','stump')):continue
                    v=skin(m,f)
                    bottom=min(v[:,2].min(),bottom)
                    # ignore adjacent triangles split along UVs
                    tris=np.array(m.v)[m.f]
                    faces=[set(tuple(v) for v in tri) for tri in tris]
                    q=BVHTree.FromPolygons(v.tolist(),m.f,all_triangles=True)
                    hits=[(i,j) for i,j in q.overlap(q) if i<j and not faces[i]&faces[j]]
                    if hits:count[m.name]+=1
            print('audit',n,mode,count,'floor',bottom)
            assert not count and bottom>-.001
def stage(kin,props):
    # In the assembled pose the pulled-out chair bisects the two actors.
    def tree(m,f=rest,t=O,R=I):
        return BVHTree.FromPolygons(((skin(m,f)+t)@R.T).tolist(),m.f,all_triangles=True)
    for n in (3,4,5,6):
        a=pi/n;r=.75/sin(a)
        tab=tree(props[0],R=rot(Z,a-pi/6))
        chairs=[tree(props[1],R=rot(Z,a-pi/6-j*2*a)) for j in [0,1]]
        for mode,d in [('idle',72),('walk',24)]:
            issues=Counter()
            for t in range(d):
                f=pose(n,mode,t)
                for m in [kin[idx] for idx in (0,4,5,7)]:
                    ob=tree(m,f,-r*Y)
                    if ob.overlap(tab):issues['table',m.name]+=1
                    if any(ob.overlap(chair) for chair in chairs):issues['chair',m.name]+=1
            print('stage',n,mode,issues)
            assert not issues
