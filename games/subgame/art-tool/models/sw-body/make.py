import os,sys
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
sys.path.insert(0,base)
import bpy,numpy as np
print('running',bpy.app.version,sys.argv,np.__version__,os.getcwd())
from model import *
from publish import *
if 'fast' in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('tmp/base.blend'))
    arm=bpy.data.objects['sw-human']
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs=[mesh(build(),'body'),mesh(steel(),'sword')]
    unwrap(objs)
    bake(objs)
    data={}
    for ob in objs:
        for n,a in zip('PNWAFU',info(ob)):data[ob.name+n]=a
    np.savez('tmp/model.npz',**data)
    arm=skeleton(objs)
publish(arm)
if 'test' in sys.argv:
    from quality import checks
    checks()
