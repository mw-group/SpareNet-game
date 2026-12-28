from collections import Counter
import bpy,mathutils,numpy as np
def test(obj,arm,regions,step=1):
    mesh=obj.data
    mesh.calc_loop_triangles()
    tr=[list(t.vertices) for t in mesh.loop_triangles]
    reg=[regions[t.polygon_index] for t in mesh.loop_triangles]
    orig=np.array([v.co[:] for v in mesh.vertices])*1000
    cen=orig[tr].mean(1)
    anim=arm.animation_data
    anim.use_nla=False
    for a in bpy.data.actions:
        anim.action=a
        anim.action_slot=a.slots[0]
        stats=Counter();details=Counter()
        highest=[0,0]
        for frame in range(0,int(a.frame_range[1])+1,step):
            bpy.context.scene.frame_set(frame)
            bpy.context.view_layer.update()
            posed=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            verts=[v.co*1000 for v in posed.vertices]
            tree=mathutils.bvhtree.BVHTree.FromPolygons(verts,tr,all_triangles=True)
            err=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tr[i])&set(tr[j])]
            highest=max(highest,[len(err),frame])
            for i,j in err:
                stats[(reg[i],reg[j])]+=1
                details[(reg[i],reg[j],round(cen[i,2]/50)*50,round(cen[j,2]/50)*50)]+=1
        print(a.name,highest,stats,details.most_common(4))
def spacing(me,regions):
    import mathutils
    me.calc_loop_triangles()
    xyz=np.array([v.co[:] for v in me.vertices])*1000
    tri=np.array([t.vertices[:] for t in me.loop_triangles])
    a,b,c=xyz[tri].transpose(1,0,2)
    norm=np.cross(b-a,c-a)
    area=np.linalg.norm(norm,axis=1)
    norm/=area[:,None]
    print('signed volume',np.sum(a*norm*area[:,None])/6,'smallest face',min(area)/2)
    reg=np.array([regions[t.polygon_index] for t in me.loop_triangles])
    pos=xyz[tri].mean(1)
    counts=Counter()
    for idx in np.where(area<15)[0][:10]: print('tiny',area[idx]/2,reg[idx],np.round(pos[idx]))
    for gap in [4]:
        tree=mathutils.bvhtree.BVHTree.FromPolygons(xyz,tri.tolist(),all_triangles=True,epsilon=gap)
        checks=[(i,j) for i,j in tree.overlap(tree) if i<j and len(set(tri[i])&set(tri[j]))==0]
        cases=[]
        verts=[mathutils.Vector(v) for v in xyz]
        for i,j in checks:
            if norm[i].dot(norm[j])<.15:continue
            p,q=([verts[k] for k in tri[t]] for t in [i,j])
            dist=min((v-mathutils.geometry.closest_point_on_tri(v,*face)).length for pts,face in ((p,q),(q,p)) for v in pts)
            if dist<4:
                counts[(reg[i],reg[j])]+=1
                cases.append((round(dist,2),i,j))
        print('below',gap,counts)
        assert not cases
        for d,i,j in sorted(cases)[:20]:
            print(d,reg[i],reg[j],np.round(pos[i]),np.round(pos[j]))
