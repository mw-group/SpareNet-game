from scene import *
from PIL import Image,ImageDraw,ImageFilter
import io,subprocess
a=Asset('refs/sw-body.glb')
w=Asset('refs/sw-pendulum.glb')
body=Image.open(io.BytesIO(a.jpg))
prop=Image.open(io.BytesIO(w.jpg))
mask=Image.new('L',body.size);d=ImageDraw.Draw(mask)
for tri in a.mesh[0]['TEXCOORD_0'][a.mesh[0]['F']]*1024:d.polygon([tuple(pt) for pt in tri],255)
tile=np.array(mask.filter(ImageFilter.MaxFilter(11))).reshape(64,16,64,16).max((1,3))
env=dict(os.environ,TMPDIR=os.path.abspath('tmp'))
subprocess.run(['clang','-O3','-shared','-o','tmp/draw.dylib','draw.c'],env=env,check=True)
subprocess.run(['clang','-I/opt/homebrew/include','-L/opt/homebrew/lib','-ljpeg','blocks.c','-o','tmp/blocks'],env=env,check=True)
new=Image.new('RGB',body.size,(147,135,129))
uv=w.mesh[0]['TEXCOORD_0'].astype(float)*512
for start,end,x,y,width,height in [
    (0,96,512,96,176,176),(96,192,688,128,176,176),(192,264,672,320,192,96),
    (264,282,0,0,528,64),(282,327,672,416,192,80),(327,384,128,176,192,32),(384,389,528,0,64,64)]:
    assert not tile[y//16:(y+height)//16,x//16:(x+width)//16].any()
    p=uv[start:end]
    x1,y1=np.floor(p.min(0)-3).astype(int);x2,y2=np.ceil(p.max(0)+3).astype(int)
    sw,sh=np.array([width,height])-8
    im=prop.crop((x1,y1,x2,y2)).resize((sw,sh),Image.Resampling.LANCZOS)
    new.paste(Image.fromarray(np.pad(np.asarray(im),((4,4),(4,4),(0,0)),mode='edge')),(x,y))
    p[:]=(p-[x1,y1])*[sw/(x2-x1),sh/(y2-y1)]+[x+4,y+4]
np.save('tmp/weapon_uv.npy',uv/1024)
tile.tofile('tmp/blockmask')
open('tmp/body.jpg','wb').write(a.jpg)
new.save('tmp/patch.jpg',qtables=body.quantization,subsampling=2)
subprocess.run(['tmp/blocks'],check=True)
actual=np.asarray(Image.open('tmp/atlas.jpg'))
used=np.asarray(mask.filter(ImageFilter.MaxFilter(5)))>0
assert np.array_equal(actual[used],np.asarray(body)[used])
print('identical body texels',used.sum())
