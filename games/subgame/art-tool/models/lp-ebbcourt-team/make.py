"""Build with node blender.mjs make.py. No external Python packages."""
import os, sys
from pathlib import Path
import bpy, numpy as np
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True
from source import Glb,path_a,replace
from paint import paint
work=Path('tmp')
out=Path('out')
work.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)
args=[s for s in sys.argv[sys.argv.index('--')+1:] if s!='--']
def read_jpeg(jpg):
    f=work/'source.jpg'
    f.write_bytes(jpg)
    img=bpy.data.images.load(str(f.resolve()))
    img.colorspace_settings.name='Non-Color'
    pix=np.empty(4*1024*1024,dtype=np.float32)
    img.pixels.foreach_get(pix)
    bpy.data.images.remove(img)
    return (pix.reshape(1024,1024,4)[::-1,:,:3]*255).round()

def save_jpeg(pix,f):
    scene=bpy.context.scene
    scene.view_settings.view_transform='Raw'
    scene.render.dither_intensity=0
    fmt=scene.render.image_settings
    fmt.file_format='JPEG'
    fmt.quality=100
    fmt.color_mode='RGB'
    img=bpy.data.images.new('Fabric',width=1024,height=1024,alpha=False,float_buffer=True)
    img.colorspace_settings.name='Non-Color'
    buf=np.ones((1024,1024,4),np.float32)
    buf[:,:,:3]=pix[::-1]/255.
    img.pixels.foreach_set(buf.ravel())
    img.save_render(str(f.resolve()),scene=scene)
    bpy.data.images.remove(img)
    from jpeg import encode
    data=encode(pix,f.read_bytes())
    f.write_bytes(data)
    return data

def build():
    for i in range(6):
        a=Glb(path_a(i))
        col,ids=paint(i,a,read_jpeg(a.image()))
        np.savez(work/f'parts{i}.npz',paint=col.astype(np.float32),labels=ids)
        jpg=save_jpeg(col,work/f'cloth{i}.jpg')
        replace(a,jpg,out/f'man{i}b.glb')
        print('Baked',i,len(jpg),flush=True)
if not args or 'paint' in args or ('atlas' in args and not all((work/f'parts{i}.npz').exists() for i in range(6))): build()
if not args or 'review' in args:
    from studio import proofs
    proofs(out)
if not args or 'sheet' in args:
    from studio import sheet,distance
    sheet(out)
    distance(out)
def batched(folder):
    from atlas import shared
    folder.mkdir(exist_ok=True)
    pixels,coords=shared(work)
    jpeg=save_jpeg(pixels,work/'atlas.jpg')
    for i,uv in enumerate(coords):
        replace(Glb(path_a(i)),jpeg,folder/f'man{i}b.glb',uv=uv)

if not args or 'atlas' in args:
    from studio import sheet,distance
    batch=Path('shared')
    batched(batch)
    sheet(batch)
    distance(batch,'-packed')
if not args or 'pose' in args:
    from studio import closeup,readback
    closeup(out)
    readback(out)

    if not args:
        readback(Path('shared'))
if not args or 'check' in args:
    from checks import check,write_notes
    for directory,batched_set in ((out,False),(Path('shared'),True)):
        checked=check(directory,batched_set)
        write_notes(directory,checked,batched_set)
    from zipfile import ZipFile,ZIP_DEFLATED
    if not args:
        for i in range(6):
            for n in [f'parts{i}.npz',f'loading{i}.jpg',f'cloth{i}.jpg']:
                (work/n).unlink(missing_ok=True)
        (work/'source.jpg').unlink(missing_ok=True)
    with ZipFile('team-b.zip','w',compression=ZIP_DEFLATED) as package:
        for folder in (out,Path('shared')):
            for item in [*(f'man{i}b.glb' for i in range(6)),'sheet.png','notes.md']:
                package.write(folder/item)
    with ZipFile('team-b.zip') as package:
        assert len(package.namelist())==16 and package.testzip() is None
