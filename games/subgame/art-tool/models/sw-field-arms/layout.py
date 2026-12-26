from PIL import Image,ImageFont,ImageDraw
import json
stats=json.load(open('tmp/verified.json'))
black=(32,31,30);paper=(232,228,219);grey=(128,125,121)
dark=(10,10,10)
bg=(186,181,174)
content=[
 ('pendulum','01','PENDULUM','maul-ready','RIGHT','1.70 m','LENS  /  REGULATOR'),
 ('coatstand','02','COAT STAND','pole-ready','RIGHT','2.30 m','BENTWOOD  /  CROWN'),
 ('umbrella','03','UMBRELLA','maul-guard','LEFT','1.05 m','OPEN    /    REVERSE    /    CLOSED'),
 ('casement','04','CASEMENT','maul-guard','LEFT','0.90 m','GLASS    /    REVERSE    /    SHARDS'),
 ('pillow','05','PILLOW','toss','THROW','0.55 m','FACE    /    REVERSE    /    SEAM')]
def label(x,y,s,size,c,spread=1.6,align=0):
 f=ImageFont.load_default(size=size*3)
 w=round(sum(f.getlength(ch) for ch in s)+spread*3*len(s))+12
 h=round(size*4.8);im=Image.new('L',(w,h));d=ImageDraw.Draw(im);dx=5
 for ch in s:
  d.text((dx,h*.45),ch,font=f,fill=255,anchor='lm');dx+=f.getlength(ch)+spread*3
 im=im.crop(im.getbbox());im=im.resize((max(1,round(im.width/3)),round(im.height/3)),Image.Resampling.LANCZOS)
 sheet.paste(c,(round(x-im.width*align),round(y-im.height/2),round(x-im.width*align)+im.width,round(y-im.height/2)+im.height),im)
def place(name,x,y,w,h):
 im=Image.open('tmp/'+name+'.png').convert('RGBA').resize((w,h),Image.Resampling.LANCZOS)
 sheet.paste(im,(x,y),im)
def rect(x,y,w,h,c):
 sheet.paste(c,(x,y,x+w,y+h))
sheet=Image.new('RGB',(1600,104+5*912+450+57),black)
label(44,51,'FIELD ARMS',42,paper,6)
label(1556,51,'UNLIT   /   THE TRAVELLER     1.80 M',19,paper,3,1)
for i,(key,n,title,pose,hand,length,caption) in enumerate(content):
 y=104+i*912+225*(int(i>2)+int(i>3))
 rect(0,y,1600,62,(53,52,50))
 label(40,y+31,n,18,(191,185,173),2)
 label(98,y+31,'sw-'+key,25,paper,1.0)
 label(1025,y+31,caption,15,paper,2,1)
 label(1079,y+31,pose,19,paper,1.1)
 label(1558,y+31,str(sum(k[1] for k in stats[key]))+' TRI',16,paper,1.8,1)
 y+=62
 rect(0,y,1048,570,bg)
 rect(1048,y,552,570,(157,153,147))
 if i<2:
  rect(562,y,486,570,(151,147,142))
  place('inset-'+key,567,y,474,570)
 place('large-'+key,0,y,1600,570)
 y+=570
 for j,c in enumerate((dark,grey,paper)):
  x=round(j*1600/3);rect(x,y,534,280,c)
  place('scale-'+key,x,y,534,280)
  if key in ['umbrella','casement']:
   rect(x,y+280,534,225,c)
   place('alt-'+key,x,y+280,534,225)
label(42,sheet.height-29,'SCALE STRIPS     /     sw-sword     /     105 PX PER METRE',15,paper,1.8)
label(1558,sheet.height-29,'BLACK     /     GREY     /     PAPER',15,paper,1.8,1)
sheet.save('out/sheet.png')
sheet.resize((800,sheet.height//2),Image.Resampling.LANCZOS).save('tmp/reduce.jpg',quality=92)
from pathlib import Path
assert sheet.size==(1600,5171)
rows=['# Field arms','',
'| File | Triangles | Embedded image | Connected shells |',
'| --- | ---: | --- | --- |']
for k in ('pendulum','coatstand','umbrella','casement','pillow'):
 data=stats[k]
 total=sum(t for n,t,c in data)
 kind='PNG' if k=='casement' else 'JPEG'
 breakdown=', '.join(f'`{n}` {c}' for n,t,c in data) if len(data)>1 else str(data[0][2])
 rows.append(f'| sw-{k}.glb | {total} | 512 × 512 {kind} | {breakdown} |')
rows.extend(['',
'Counts include all states. Shells share at least one vertex after welding UV splits. The feather meets the seam at one point. The umbrella stretchers meet the shaft and canopy at their ends.',
'',
'## In game',
'',
'- Each GLB has its own unlit base colour image. Only the glass uses a binary alpha mask.',
'- The umbrella defaults to `closed` (328 triangles). Select the `open` scene (318) for guard.',
'- The casement defaults to `intact`, with `frame` (418) and `glass` (4). The `broken` scene reuses the frame and substitutes `shards` (10). The two pane surfaces share one glass mesh.',
'- The scale strips use the reference sword and 105 pixels per metre. The hero uses the first frame of each named clip. For `toss` I placed a pillow corner in the fist. Its file origin stays centred.',
'',
'## What still bothers me',
'',
'The tight hook curls show facets in close-up. The feather nearly disappears from above. The mist on the glass loses contrast against pale paper.',
''])
Path('out/notes.md').write_text('\n'.join(rows))
