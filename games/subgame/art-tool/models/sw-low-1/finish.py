"""Assemble the two Blender proofs and typeset their captions."""
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import json
root=Path(__file__).resolve().parent
T=root/'tmp';O=root/'out'
sheet=Image.new('RGB',(1600,3190))
street=Image.open(T/'street.png')
cat=Image.open(T/'catalogue.png').convert('RGB')
sheet.paste(street)
sheet.paste(cat,(0,940))
draw=ImageDraw.Draw(sheet)
color=(66,57,50)
line=(173,162,146)
for y in (940,2460):draw.line((0,y,1599,y),fill=color,width=3)
fontpath=next((f for f in ['/System/Library/Fonts/Menlo.ttc','/System/Library/Fonts/Courier.ttc'] if Path(f).is_file()),None)
for text,a,b,y,isfar in json.loads((T/'layout.json').read_text()):
    font=ImageFont.truetype(fontpath,17 if isfar else 21) if fontpath else ImageFont.load_default(19)
    y+=940
    x=(a+b)//2
    w=round(font.getlength(text)*.5)+20
    draw.text((x,y),text,font=font,fill=color,anchor='mm')
    draw.line((a+16,y,x-w,y),fill=line)
    draw.line((x+w,y,b-16,y),fill=line)
sheet.save(O/'sheet.png')
measure=json.loads((T/'measured.json').read_text())
notes=['# The Low Pan','', 'Each GLB has one connected shell, one mesh named `hard` and one unlit material named `set`. All 18 embed the identical 1024 × 1024 RGB JPEG at quality 97. The atlas uses 8 px of edge padding per trim.','', '| Model | Near triangles | Far triangles | Shells per GLB |','| --- | ---: | ---: | ---: |']
for a,b,_ in measure:
    notes.append(f"| sw-{a['n']} | {a['nt']} | {b['nt']} | {a['shells']} |")
notes.extend(['','The wall fittings have open backs. The brace is open at both ends, the glazing has no underside and the sign socket is open at the wall. The load and the cast floor are closed.','',
'## Art review','',
'The far sign fills the gap between its hangers with painted shadow. The far load softens the steps between courses. Both changes are easiest to see in an enlarged side view. The shallow floor relief relies on the painted highlights for most of its depth.','',
'The sheet uses the reimported GLBs. The street, distance haze and 1.8 m figure are staging only. Run `node blender.mjs make.py` in the project folder to rebuild from the four paintings.'])
(O/'notes.md').write_text('\n'.join(notes)+'\n')
