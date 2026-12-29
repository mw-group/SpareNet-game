"""Run with node blender.mjs make.py.  Optional flags after -- include quick (skip sheet), paint (only atlas) and inspect (reimport and render)."""
import bpy, sys, os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for folder in ("out","tmp","jobs"):Path(folder).mkdir(exist_ok=True)
sys.path.insert(0,str(root))
import numpy as np
from math import *
from mathutils import Vector, Matrix
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('Build',args,bpy.app.version_string,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.quality=98

def save_image(name,data):
    h,w=data.shape[:2]
    img=bpy.data.images.new(name,width=w,height=h,alpha=False,float_buffer=False)
    pix=np.ones((h,w,4),np.float32)
    pix[:,:,:3]=np.clip(data[::-1]/255,0,1)
    img.pixels.foreach_set(pix.ravel())
    img.update()
    img.file_format='JPEG' if name.endswith('.jpg') else 'PNG'
    img.filepath_raw=str(root/name)
    sc.render.image_settings.file_format=img.file_format
    img.save_render(filepath=str(root/name),scene=sc)
    bpy.data.images.remove(img)

import enamel
if 'reuse' not in args or not Path('enamel.jpg').exists():
    save_image('enamel.jpg',enamel.paint())
if 'paint' in args:
    print('Atlas ready')
else:
    exec(Path('foundry.py').read_text())
