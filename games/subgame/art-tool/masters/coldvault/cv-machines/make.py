"""node blender.mjs make.py
After -- : paint (build relief and maps only), reuse (reuse artist bakes),
draft (skip high mesh and export), quick (skip sheet), inspect (game proofs).
"""
import bpy, sys, os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for folder in ("out","tmp","hd","jobs"):Path(folder).mkdir(exist_ok=True)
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
sc.render.image_settings.quality=95

def save_image(name,data):
    h,w=data.shape[:2]
    img=bpy.data.images.new(name,width=w,height=h,alpha=False,float_buffer=False)
    pix=np.ones((h,w,4),np.float32)
    pix[:,:,:3]=np.clip(data[::-1].astype('f')/255,0,1)
    img.pixels.foreach_set(pix.ravel())
    img.update()
    img.file_format='JPEG' if name.endswith('.jpg') else 'PNG'
    img.filepath_raw=str(root/name)
    sc.render.image_settings.file_format=img.file_format
    img.save_render(filepath=str(root/name),scene=sc)
    bpy.data.images.remove(img)

import enamel
maps=['hd/'+x+'.jpg' for x in ['base','normal','orm']]
if 'reuse' not in args or not all(Path(s).exists() for s in maps+['hd/relief.npy','hd/raw0.npy','hd/raw2.npy']):
    for i,(name,data) in enumerate(zip(maps,enamel.paint(root))):
        if i!=1:np.save(root/('hd/raw%d.npy'%i),data)
        save_image(name,data)
if 'paint' not in args:
    exec(Path('foundry.py').read_text())
