"""Run node blender.mjs make.py to bake, model, export and render."""
from pathlib import Path
import sys,bpy,numpy as np,time
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
(root/'tmp').mkdir(exist_ok=True)
(root/'out').mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'all'
stamp=time.monotonic()
import atlas as A, parts as P, studio as S
if mode=='verify':
    import verify
    verify.test()
    sys.exit(0)
S.init()
A.paint()
A.write('tmp/trim.jpg',A.sheet)
mat=S.material('set','tmp/trim.jpg')
lit=S.material('lit_shine','tmp/trim.jpg')
models={}
def build(name,*parts):
    models[name]=[]
    for part in parts:
        obj=part.build(lit if part.name=='hard-light' else mat)
        obj.hide_render=True
        models[name].append(obj)
for name in ('road','steps','wall','pier','arch'):
    build(name,getattr(P,name)())
if mode=='stone':
    S.preview(models,list(models),'tmp/stone.png')
if mode=='arch':
    S.layout(models,[('arch',370,341,720,650,0,0),('arch',1060,331,594,608,39,13),('arch',360,971,693,570,182,5),('arch',922,971,462,577,-55,21),('arch',1260,971,162,590,90,4)],'tmp/arch.png',1380,1280)
    S.check('tmp/arch.png')
build('lamp',*P.lamp())
if mode=='lamp':
    S.layout(models,[('lamp',406,410,785,800,0,2),('lamp',1169,394,708,765,34,10),('lamp',347,1124,660,628,189,7),('lamp',797,1124,193,618,91,1),('lamp',1228,1124,597,620,-49,25)],'tmp/lamp.png',1540,1460,5)
    S.check('tmp/lamp.png')
S.bake(models)
import distant as D
for name,fun in [('wall',D.wall),('steps',D.stairs),('pier',D.pier),('arch',D.gate),('lamp',D.lamp)]:
    m=fun()
    build(name+'-far',*(m if isinstance(m,tuple) else [m]))
if mode=='compare':
    panels=[]
    for j,(key,w) in enumerate([('arch',430),('pier',134),('wall',234),('steps',233),('lamp',231)]):
        for f in range(2):
            for i,angle in enumerate([7,-146]):
                panels.append((key+('-far' if f else ''),[232,532,749,1005,1266][j],(i*2+f+.5)*318,w,298,angle,12 if j!=3 else 23))
    S.layout(models,panels,'tmp/switch.png',1400,1272,4)
    S.check('tmp/switch.png')
if mode=='hero':S.stage(models)
import delivery as E
if mode in ('audit','all'):E.export(models)
if mode=='measure':
    import evaluate
    evaluate.compare(models)
if mode in ('all','sheet'):
    S.stage(models)
    S.sheet(models)
print('Done in %.2f seconds'%(time.monotonic()-stamp))
