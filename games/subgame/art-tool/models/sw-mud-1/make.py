import bpy,os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,os.getcwd())
for directory in ('tmp','out'):Path(directory).mkdir(exist_ok=True)
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:]
from paint import bake
if not args or 'paint' in args:bake()
if 'tufts' in args:
    # Rebuild just the four grass meshes, keeping the approved plates and atlas.
    from mesh import make_set
    import meadow
    if not Path('tmp/set.jpg').exists():bake()
    mat=make_set()
    for kind in 'ab':
        for far in (False,True):
            meadow.tuft(kind,far).finish(mat)
if 'tuft-preview' in args:
    import show
    from math import sin,cos,radians,sqrt
    Path('tmp/blades').mkdir(exist_ok=True)
    show.load()
    show.display('blades/turn',['tuft-a','tuft-b','tuft-a-far','tuft-b-far'],
                 1,[(0,8),(90,10),(180,16),(-42,38),(270,29)],340,280)
    for view,angle,yaw in [('front',13,0),('turning',33,-32),('back',21,154)]:
        show.clear()
        show.floor()
        d=sqrt(1.5**2-.29**2)
        show.look(0,-d*cos(radians(angle)),.14+d*sin(radians(angle)),angle,40)
        show.place('tuft-a',(-.29,0,0),yaw)
        show.place('tuft-b',(.29,0,0),yaw)
        show.render('blades/'+view,1600,734,12)
    for far in [False,True]:
        show.clear()
        show.floor()
        show.look(0,-45,2.4,2.9,45)
        for i in range(-9,10):
            for j in [0,1]:
                show.place('tuft-'+('ab'[j])+('-far' if far else ''),(i*.97+j*.46,0,0),i*20)
        show.render('blades/'+('far' if far else 'near'),1920,112,16)
    show.clear()
    show.floor()
    show.look(0,-4.7,1.76,17,49)
    show.place('nest-large',(.2,.62,0),-14)
    show.place('nest-small',(1.92,1.52,0),47)
    for i,(x,y,yaw) in enumerate([(-1.22,-.44,12),(-1.01,-.51,23),
                               (.27,-1.26,18),(.57,-1.30,3),(1.09,-.73,-28),
                               (-.96,2.1,174),(-1.26,2.24,166),(1.1,2.4,136)]):
        show.place('tuft-'+('a' if i in (0,3,5,7) else 'b'),(x,y,0),yaw)
    show.render('blades/meadow',1600,680,10)
if not args or 'build' in args:
    from mesh import make_set
    import meadow, relics
    mat=make_set()
    data=[]
    for far in [False,True]:
        models=[meadow.nest(i,far) for i in range(3)]+[meadow.mound(far),meadow.tuft('a',far),meadow.tuft('b',far),meadow.root(far),meadow.fine(far),relics.lamp(far),relics.bar(far),relics.weight(far),relics.stone(far)]
        for m in models:data.append(m.finish(mat))
    import json
    Path('tmp/stats.json').write_text(json.dumps(data))
if 'test' in args:
    import show
    show.load()
    show.display('views',[list(show.models)[j] for j in (4,5,8,9)],1,[(0,22),(90,17),(180,33),(-38,57)])
if 'scenes' in args:
    import show
    show.load()
    show.field()
    show.shaft()
    show.distance()
if not args or 'sheet' in args:
    import show
    show.catalogue()
    show.labelled(0)
    show.labelled(1)
    show.assemble()
if not args or 'build' in args:
    counts={n:(t,s) for n,t,s in data}
    notes=['# The Mud Bed','',
           'All 24 GLBs embed the same 1024 × 1024 JPEG. One opaque unlit material `set` on mesh `hard`. Units are metres.',
           '', 'Shell counts ignore UV splits. Hollows have open ground edges. Each tuft blade is a single two-sided surface. The 60 cm mound height includes its 14 cm sprout.',
           '', '|Asset|Near triangles|Far triangles|Near shells|Far shells|',
           '|---|---:|---:|---:|---:|']
    for name,(tri,shells) in counts.items():
        if name.endswith('-far'):continue
        low,parts=counts[name+'-far']
        notes.append(f'|{name}|{tri}|{low}|{shells}|{parts}|')
    notes += ['', '## Where the change shows', '',
              'The far tufts keep six blades and have more space between them. The lampfoot slips just below 85% in some views. The far round weight loses its open eye.',
              '', 'I kept six separate, capped strands for the far fine roots. The shortest seventh strand drops out at 45 m. The branch tips, grass blades and sprout narrow below 4 cm.',
              '', 'Rebuild with `node blender.mjs make.py`. The sheet uses reimported GLBs. The scale figure and surrounding ground and wall only appear in the two scene views.']
    Path('out/notes.md').write_text('\n'.join(notes)+'\n')
