# Decode the packed tracks back into Blender for all proof frames.
g,blob=read(out);log=json.loads(Path('tmp/timing.json').read_text())
channels={}
for animation in g['animations']:
    ch={}
    for c in animation['channels']:
        cts=animation['samplers'][c['sampler']]
        key=(names[c['target']['node']],c['target']['path'])
        ch[key]=acc(g,blob,cts['output'])
    channels[animation['name']]=ch
def packed(name,k):
    p=Pose();p.set('root')
    values=channels[name]
    for i,n in enumerate(names[1:],1):
        x,y,z,w=values[n,'rotation'][k] if (n,'rotation') in values else g['nodes'][i]['rotation']
        rot=p.q[parent[n]]@bind[parent[n]]@Q((w,x,y,z))@bind[n].inverted()
        loc=None
        if (n,'translation') in values:
            x,y,z=values[n,'translation'][k];loc=pt(x,z,y)
        p.set(n,rot,loc)
    p.prop=log[name]['props'][k]
    return p
def check_packed():
    maximum=0;worst=None
    for a,(ticks,loop,vel) in spec.items():
        for i,u in enumerate(log[a]['ticks']):
            p=makepose(a,u/ticks if ticks else 0)
            test=packed(a,i)
            e=max((p.p[n]-test.p[n]).length for n in names)
            if e>maximum:maximum=e;worst=(a,i)
            if i==0:
                test.apply()
                actual=np.array([v.co[:] for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
                assert np.max(abs(skin(test)-actual))<.00005 # 0.05 mm Blender modifier evaluation tolerance
    print('Worst reconstructed joint error (m)',maximum,worst)
    assert maximum<.00001
def choose(a,fracs):
    ticks=log[a]['ticks']
    return [int(np.argmin(abs(np.array(ticks)-s*ticks[-1]))) for s in fracs]
def samples(a):
    ang=-52;incline=4;fractions=[0,.25,.50,.75]
    if a.startswith(('walk-','run-','crouch-')):
        ang={'l':-16,'r':18,'b':-71,'f':65}[a[-1]]
        fractions=[.08,.25,.49,.716] if a[-1] in 'fb' else [.05,.246,.548,.79]
    if a=='idle':ang=-34
    if a=='crouch':ang=48
    if a=='jump':ang=67;fractions=[.04,.39,.7,1]
    if a=='land':ang=-60;fractions=[0,.24,.49,1]
    if a=='ladder':ang=132
    if a.endswith('-fire'):fractions=[0,.226,.53,1];ang=79
    if a.endswith('-reload'):fractions=[.15,.39,.59,.82];ang=-51
    if a=='knife-cut':fractions=[.22,.392,.57,.8];ang=64
    if a=='throw':fractions=[.11,.29,.436,.635];ang=73
    if a=='draw':fractions=[0,.31,.56,.99];ang=56
    if a=='carry-low':ang=14
    if a=='air':ang=-63
    if a.startswith('hit-'):ang=55;fractions=[0,.20,.43,.89]
    if a.startswith('out-'):
        ang={'front':73,'back':-66,'side':-13,'crouch':23}[a[4:]]
        fractions=[.138,.372,.54,.936];incline=13
    if a=='work':ang=-50;fractions=[0,.24,.58,.90]
    if a=='lost':ang=32
    if a=='glad':ang=22
    angles=[ang]*4
    if a in ['idle','crouch','glad','lost','work','stand-1','stand-2'] or a.endswith('-hold'):
        angles=[12,74,152,-44] if a!='work' else [68,27,-43,-101]
    if a.startswith('aim-'):angles=[-32,89,146,-77]
    return [(a,i,ang,incline) for i,ang in zip(choose(a,fractions),angles)]
def layer(a,k):
    p=packed(a,k)
    if a.startswith('aim-'):
        weapon=packed('rifle-hold',0)
        combo=Pose()
        for n in names:
            combo.set(n,p.q[n]@weapon.q[n],weapon.p[n] if n=='hips' else None)
        combo.prop='rifle'
        forward=combo.socket(-1)[1]@F
        assert abs(forward.z-(.8660254 if a=='aim-up' else -.8660254))<.00001
        return combo
    if a.startswith(('walk-','run-','crouch-')) and k==samples(a)[-1][1]:
        # Last exposure shows the weapon layer on the moving body.
        weapon=packed('carry-low',k%16) if a.startswith('run-') else packed('rifle-hold',0)
        for n in names[3:30]:
            p.set(n,weapon.q[n])
        p.prop='rifle'
    return p
def prints():
    global makepose
    makepose=layer
    turn=[('stand-1',1,i,2) for i in (0,90,180,46)]
    if mode in ('all','render','portrait'):
        light(True,42)
        rush('tmp/beauty',turn,cw=806,ch=1376,sz=1.976,dynamic=True)
        light(False,14)
        rush('tmp/colour',turn,cw=806,ch=1376,sz=1.976,dynamic=True)
        rush('tmp/distance',[(a,i,ang,2) for a,i,ang in [('run-f',4,67),('rifle-hold',0,35),('crouch',0,-39),('stand-2',0,4)]],cw=420,ch=510,sz=2.0,dynamic=True)
    if mode=='portrait':return
    light(True,12)
    groups=range(0,len(spec),3)
    if mode=='pilot':groups=[18]
    if mode=='plates' and len(args)>1:groups=[int(n) for n in args[1:]]
    for k in groups:
        group=list(spec)[k:k+3]
        frames=sum([samples(a) for a in group],[])
        rush(f'tmp/plate{k}',frames,cols=4,cw=510,ch=588,sz=2.018,dynamic=True)
    Path('tmp/frames.json').write_text(json.dumps({a:samples(a) for a in spec}))
if mode in ['all','verify','export']:
    from audit import audit
    audit()
    check_packed()
if mode in ['render','all','pilot','plates','portrait']:prints()
if mode=='layers':
    makepose=layer
    rush('tmp/layers',samples('aim-up')+samples('aim-down')+[samples(a)[-1] for a in spec if a.startswith(('walk-','run-','crouch-'))],cw=430,ch=525,sz=2.15,dynamic=True)
