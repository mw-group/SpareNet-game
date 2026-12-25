def recap():
    rows=["# Weighing Gate · Pass furnishings",
          "",
          "All 22 files embed the same 1024 × 1024 JPEG. Each contains one unlit, double-sided material `set` on one mesh `hard`. Shells are connected components before splitting UVs and normals.",
          "",
          "Part | Near tris | Far tris | Near shells | Far shells | Lowest overlap",
          "--- | ---: | ---: | ---: | ---: | ---:"]
    for k in limits:
        n,f=[stats[joinname(k,i)] for i in (False,True)]
        rows.append(f"sw-{k} | {n['count']} | {f['count']} | {n['shells']} | {f['shells']} | {min(quality[k]['iou'])}%")
    rows.extend(["",
        "Overlap is silhouette intersection divided by union, rounded to the nearest percent, at the worst of nine sampled angles. The four modular pairs have matching open ends within each level of detail. Near UV density by triangle area is at least 100 px/m.",
        "",
        "## Remaining compromises",
        "",
        "The 50 m switch is most visible on the ladder and rail. The far ladder keeps two rungs. The far sign, ladder, rail, basket, bridge and eaves use open faces or multiple shells to preserve gaps under the triangle caps. Distant ropes flatten to strips. Seven pairs fall below 85% in some views. The bottom of the platform stays open at ground depth.",
        "",
        "Up close, the quartered paving repeats around the lead disc. Links are painted on solid bent straps. The amber is baked into the sack opening and casts no light.",
        "",
        "Rebuild from the project folder with `node blender.mjs make.py`. The original paintings and built-in image prompts are in `paint/`."])
    Path('out/notes.md').write_text('\n'.join(rows)+'\n')
recap()
# Check interoperability by importing the emitted files with Blender's
# own glTF implementation in a separate, empty scene after rendering.
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in stats:
    status=bpy.ops.import_scene.gltf(filepath=str(root/'out'/(n+'.glb')))
    assert status=={'FINISHED'}
    o=bpy.context.active_object
    assert o.type=='MESH' and len(o.data.polygons)==stats[n]['count']
    assert o.data.uv_layers and len(o.data.materials)==1
    assert not o.data.color_attributes
    coords=np.array([o.matrix_world@v.co for v in o.data.vertices])
    assert np.allclose([coords.min(0),coords.max(0)],stats[n]['bounds'],atol=1e-5)
    bpy.data.objects.remove(o,do_unlink=True)
log('Round trip verified for',len(stats),'files')
