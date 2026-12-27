from PIL import Image,ImageDraw
from pathlib import Path
import sys,shutil
def opaque(img,bg=(31,43,53)):
 out=Image.new('RGB',img.size,bg)
 out.paste(img,mask=img.getchannel('A'))
 return out
def review(j):
 folder=Path('tmp/r'+j);folder.mkdir(exist_ok=True)
 for k in ['front','side','rear','top','stance']:
  src=Path('tmp/'+k+'.png')
  shutil.copyfile(src,folder/src.name)
  im=opaque(Image.open(src))
  if k=='stance':
   im.resize((1350,1380),Image.Resampling.LANCZOS).save(folder/(k+'.jpg'),quality=95)
   continue
  tiles=[]
  for r in range(8):
   trim=0 if r in [0,1,6,7] or k=='top' else {'side':145,'front':46,'rear':25}[k]
   tiles.append(im.crop((0,420*r+trim,2832,420*(r+1)-trim)))
  out=Image.new('RGB',(2832,sum(i.height for i in tiles)))
  y=0
  for tile in tiles:out.paste(tile,(0,y));y+=tile.height
  out.resize((1608,round(out.height*1608/2832)),Image.Resampling.LANCZOS).save(folder/(k+'.jpg'),quality=94)
if __name__=='__main__':review(sys.argv[1])
