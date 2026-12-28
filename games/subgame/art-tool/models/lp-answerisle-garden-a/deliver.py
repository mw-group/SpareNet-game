# Presentation camera. Each prop is shown in orthographic projection against
# an emission backdrop. The soft grounding on the page is outside the files.
def sheet():
    clear()
    m=art_material()
    lettering=emit('Letterpress',(61,87,76))[0]
    w,h=1600,1632
    split=906
    bgcolor=np.zeros((h,w,4),'f')
    y,x=np.mgrid[:h,:w]
    col=mix('fff9ee','f7edd9',(y/split)**2*.67)
    col[split:]=mix('e3f1e7','f5f6e6',sat((y-split)/(h-split))**1.2)[split:]
    col+=vec(noise(x*.6,y*.6)*1.78+noise(x*.13,y*.13)*.76)
    def ground(xc,yc,s,params):
        # elliptical occlusion spots in world space
        for x0,y0,rx,ry,alpha in params:
            screen=rot@np.array([x0,y0,0])
            px=xc+s*screen[0];py=yc-s*screen[1]
            R=max(rx,ry)*s*2.9
            a=max(int(py-R),0);b=min(int(py+R+1),h)
            c=max(int(px-R),0);d=min(int(px+R+1),w)
            v,u=np.mgrid[a:b,c:d]
            dy=(py-v)/max(.18,rot[1,1]*rot[0,0]-rot[1,0]*rot[0,1])/s
            dx=(u-px)/s
            X=(rot[0,0]*dx-rot[0,1]*dy)/rx
            Y=(rot[0,1]*dx+rot[0,0]*dy)/ry
            col[a:b,c:d]-=vec(alpha*exp(-(X*X+Y*Y)**1.47))*[.78,1,1.08]
    coords={
        'birdbath':[(0,0,.36,.34,54),(0,0,.51,.46,14)],
        'castle':[(0,0,.85,.783,36),(0,0,1.04,.96,12),(.94,-.299,.221,.216,48)],
        'flowers':[(a,0,.52,.428,38) for a in [-.84,-.28,.28,.84]],
        'garland':[(a,0,.235,.21,50) for a in [-2.1,2.1]],
        'hammock':[(a,0,.205,.216,49) for a in [-1.49,1.49]]+[(0,0,1.018,.425,19)],
        'parasol':[(x,y,.108,.09,40) for c in [-.738,.738] for x in [c-.269,c+.269] for y in [-.907,.132]]+[(0,0,.116,.127,51),(0,0,1.139,1.084,12)]+[(c,-.341,.392,.676,29) for c in [-.738,.738]]}
    layouts=[
        ('birdbath',[(6,29),(162,25)],.983),
        ('castle',[(-16,21),(147,34)],1.),
        ('parasol',[(17,23),(-147,32)],1.),
        ('flowers',[(13,26),(162,42)],1.),
        ('hammock',[(18,35),(159,26)],1.),
        ('garland',[(8,12),(159,31)],1.)]
    for i,(key,views,ratio) in enumerate(layouts):
        cx=round(278+(i%3)*522)
        for j,view in enumerate(views):
            rot=proj(*view)
            y0=([249,650] if i<3 else [1104,1417])[j]
            ht=([407,331] if i<3 else [314,274])[j]
            wd=([494,406] if i<3 else [491,444])[j]
            p=np.vstack([a['pos'] for a in unpack('out/x-'+key+'.glb')[0].values()])@rot.T
            s=min(wd/np.ptp(p[:,0]),ht/np.ptp(p[:,1]))*ratio
            mid=(p.max(0)+p.min(0))/2
            draw(key,view,cx-w/2,h/2-y0,wd,ht,m,s)
            ground(cx-mid[0]*s,y0+mid[1]*s,s,coords[key])
        ft=bpy.data.curves.new('label','FONT')
        ft.body='x-'+key
        ft.align_x=ft.align_y='CENTER'
        ft.space_character=1.135
        ft.size=33
        ob=bpy.data.objects.new(ft.body,ft);bpy.context.collection.objects.link(ob)
        ob.location=(cx-w/2,h/2-(855 if i<3 else 1582),15)
        ob.data.materials.append(lettering)
    bgcolor[:,:,:3]=sat(col/255);bgcolor[:,:,3]=1
    im=bpy.data.images.new('Ground',w,h,alpha=False)
    im.pixels.foreach_set(bgcolor[::-1].copy().ravel())
    mat,tr,e=emit('Ground')
    tex=tr.nodes.new('ShaderNodeTexImage');tex.image=im;tex.extension='EXTEND'
    tr.links.new(tex.outputs[0],e.inputs[0])
    ob=place('Backdrop',[(a*w,b*h,-1300) for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],[[0,1,2,3]])
    ob.data.uv_layers.new().data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],dtype='f'))
    ob.data.materials.append(mat)
    render(w,h,'out/sheet.png',samples=20)
def finish():
    sheet()
    report()

def verify_geometry(a):
    # Rejoin identical positions at UV seams before measuring connectivity.
    from mathutils.bvhtree import BVHTree
    p,ix=np.unique(a['POSITION'],axis=0,return_inverse=True)
    f=ix.ravel()[a['faces']]
    dirs=set()
    parent=list(range(len(p)))
    def group(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for tri in f:
        for x,y in zip(tri,np.roll(tri,-1)):
            assert x!=y and (x,y) not in dirs
            dirs.add((x,y))
            parent[group(x)]=group(y)
    lengths=np.linalg.norm(p[f]-np.roll(p[f],-1,axis=1),axis=-1)
    assert lengths.min()>=.01
    assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=.0001)
    tri_uv=a['TEXCOORD_0'][a['faces']]
    assert np.min(abs(np.linalg.det(tri_uv[:,1:]-tri_uv[:,:1])))>1.e-12
    charts=np.zeros(len(f),bool)
    for x,y,w,h in rects.values():
        # at least five painted pixels of guard on each side
        lo=np.array([x+5,1024-y-h+5])-.001
        hi=np.array([x+w-5,1024-y-5])+.001
        charts|=((tri_uv*1024>=lo)&(tri_uv*1024<=hi)).all(axis=(1,2))
    assert charts.all(),np.where(~charts)[0]
    b=BVHTree.FromPolygons(p,f,all_triangles=True)
    for i,j in b.overlap(b):
        if i<j:assert not set(f[i]).isdisjoint(f[j]),(i,j)
    return len(set(group(i) for i in range(len(p))))
def report():
    import hashlib
    binary=Path('atlas.jpg').read_bytes()
    assert binary.startswith(b'\xff\xd8\xff')
    im=bpy.data.images.load(str(ROOT/'atlas.jpg'))
    assert tuple(im.size)==(1024,1024)
    header=['# Island garden','',
        'The six GLBs use the same embedded 1024 × 1024 JPEG at quality 98. The build compared the image bytes in every file. Each painted region has five pixels of edge padding per side, leaving ten pixels between regions. Matching details reuse the same UVs.',
        '', 'JPEG SHA-256 `'+hashlib.sha256(binary).hexdigest()+'`','',
        '## Export checks','',
        'The build compared each exported node and mesh name, material assignment, transform and bounding box with its reference. All six files reimported into Blender. Dimensions are width × height × depth in metres, in glTF XYZ order. Box error is the largest difference between corresponding minimum or maximum coordinates across all meshes.','',
        '| File | Triangles / limit | Shells | Dimensions | Max box error | Origin | Mesh and material names |',
        '| --- | ---: | ---: | --- | ---: | --- | --- |']
    lines=[]
    for key in keys:
        name='x-'+key+'.glb'
        original,old,_=unpack('refs/'+name)
        output,new,read=unpack('out/'+name)
        assert list(original)==list(output)
        assert new['nodes']==old['nodes']
        assert not any(t in new for t in ('skins','cameras','animations'))
        assert new['extensionsUsed']==['KHR_materials_unlit']
        image,=new['images']
        assert image['mimeType']=='image/jpeg' and read(image['bufferView'])==binary
        assert len(new['textures'])==1 and new['textures'][0]['source']==0
        triangles=0; shells=[];errors=[];names=[]
        for n,a in output.items():
            assert a['mat']==original[n]['mat'] and a['mesh']==original[n]['mesh']==n
            assert set(a.keys())=={'POSITION','NORMAL','TEXCOORD_0','pos','mat','faces','mesh'}
            names.append('`'+n+'` → `'+a['mat']+'`')
            triangles+=len(a['faces'])
            shells.append(verify_geometry(a))
            for fn in [np.min,np.max]:
                errors.append(abs(fn(original[n]['POSITION'],0)-fn(a['POSITION'],0)).max())
        assert triangles<=budgets[key]
        assert max(errors)<1.e-6
        size=np.ptp(np.concatenate([a['POSITION'] for a in output.values()]),0)
        def dims(size):return ' × '.join('%.4f'%d for d in size)
        clear()
        bpy.ops.import_scene.gltf(filepath=str(ROOT/'out'/name))
        objs=list(bpy.context.scene.objects)
        assert sorted(o.name for o in objs)==sorted(output)
        for o in objs:
            assert o.type=='MESH' and o.data.name==o.name and o.matrix_world==Matrix.Identity(4)
            a=output[o.name]
            assert len(o.data.materials)==1 and o.data.materials[0].name==a['mat']
            assert o.data.uv_layers.active is not None and not o.data.color_attributes and not o.data.shape_keys
            assert len(o.data.polygons)==len(a['faces'])
            pos=np.array([tuple(v.co) for v in o.data.vertices])
            for fn in (np.min,np.max): assert np.allclose(fn(pos,0),fn(a['pos'],0),atol=1.e-6)
        shellstr=str(sum(shells))
        if len(shells)>1:shellstr+=' ('+' + '.join(map(str,shells))+')'
        lines.append(f"| {name} | {triangles} / {budgets[key]} | {shellstr} | {dims(size)} | {max(errors)*1000:.3f} mm | (0, 0, 0) ✓ | {', '.join(names)} ✓ |")
    lines+=['','Shells are counted per mesh after joining identical positions across UV seams. The two counts in parentheses give the solid and glowing parts in order. The water and lanterns retain their own draw calls. All transforms are applied, with +Y up in glTF and the front facing Blender’s −Y.',
        '', '## Art review','',
        'The lanterns still look a little angular at close range. From the side, the petals show their low polygon count. I kept the detail in the colour map for the overhead game view.',
        '', 'Rebuild with `node blender.mjs make.py`. Run `node blender.mjs make.py view check` for front, side, rear, oblique and distance views. The sheet adds soft ground shadows for presentation only.']
    Path('out/notes.md').write_text('\n'.join(header+lines)+'\n')
