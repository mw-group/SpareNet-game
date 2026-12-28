# A single orthographic camera for both rows. The background and captions
# are only part of the proof, entirely separate from the meshes and GLB.
def plate(name,pixels,x,y,w,h):
    me=bpy.data.meshes.new(name)
    me.from_pydata([(x,-0.,y),(x+w,0,y),(x+w,0,y+h),(x,0,y+h)],[],[[0,1,2,3]])
    uv=me.uv_layers.new()
    for i,p in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=p
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=savepixels(pixels,'tmp/'+name+'.png',False)
    mat.node_tree.nodes.active=tex
    me.materials.append(mat)
    plane=bpy.data.objects.new(name,me);s.collection.objects.link(plane)
    plane.location.y=600
def caption(words,x,y,sz,hue,align='CENTER',space=1.24):
    c=bpy.data.curves.new('Type','FONT')
    c.body=words;c.align_x=align;c.align_y='CENTER';c.size=sz;c.space_character=space
    o=bpy.data.objects.new(words,c);s.collection.objects.link(o)
    o.location=(x-800,300,half-y)
    o.rotation_euler.x=pi/2
    mat=bpy.data.materials.new(words)
    mat.diffuse_color=tuple((i/255)**2.2 for i in hue)+(1.,)
    c.materials.append(mat)
def shadow(at,base,rad,strength=1):
    global backdrop
    f=bump(X,at,rad)
    dim=(.34*bump(Y,base,rad*.083)*f+.19*bump(Y,base,rad*.022)*f**2)*strength
    backdrop*=1-dim[...,None]
half=605
Y,X=np.mgrid[0:half*2,0:1600].astype('f')+.5
backdrop=col([28,36,50])+tone(col([41,49,54]),bump(Y,442,440)*(.76+.24*bump(X,800,600)))+tone(col([26,30,33]),bump(Y,1087,250))
backdrop[Y>763]*=.83
gold=(248,198,121);silver=(182,199,209)
backdrop[29:30,221:1202]=[113,109,99]
backdrop[763:764,40:-40]=[112,113,111]
caption('TALLOW',48,28,28,gold,'LEFT',1.48)
caption('3,200 TRIANGLES    /    1024²    /    UNLIT',1550,30,15,silver,'RIGHT',1.14)
for a,x in [(0,241),(90,586),(180,928),(-37,1352)]:
    size=stage(None,0,a,x-800,half-727,324,3 if a==-37 else 0)
    shadow(x,727,111 if a!=90 else 80)
    print('proof',a,size)
events=[('idle',29,0,1),('walk',10,-38,2),('attack',15,26,3),('hit',6,-31,2),('melt',14,57,5),('rise',26,-16,8)]
for k,(act,fr,ang,tilt) in enumerate(events):
    x=153+k*259
    size=stage(act,fr,ang,x-800,half-1137,169,tilt)
    shadow(x,1137,78)
    caption(act.upper(),x,1174,17,gold,'CENTER',1.36)
    print(act,size)
plate('ground',backdrop,-800,-half,1600,half*2)
shoot('out/sheet.png',1600,half*2)
