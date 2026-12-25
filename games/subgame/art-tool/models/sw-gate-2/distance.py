import numpy as np
from PIL import Image,ImageDraw,ImageFont
import json
from proof import proof
tags=['sw-scale','sw-scale-small','sw-crates','sw-gallery','sw-hoist']
bg=Image.new('RGB',(1340,1260),'#ebe5da')
d=ImageDraw.Draw(bg)
for lod in range(2):
    im=Image.open('tmp/inspect%d.png'%lod)
    for n,name in enumerate(tags):
        v=[]
        row=n*249
        if not lod:d.text((23,row+3),name,font=ImageFont.load_default(size=17),fill='#342a20')
        lo,hi=json.load(open('tmp/'+name+('-far' if lod else '')+'.json'))['bounds']
        for j in range(6):
            tile=im.crop((j*330,n*312,(j+1)*330,(n+1)*312))
            trim=tile.crop(tile.getchannel('A').getbbox())
            x=np.asarray(trim)
            v.append(np.average(x[:,:,:3].mean(2),weights=x[:,:,3]))
            # ~16px per metre at 50m at 1600-wide and 90 degree horizontal FOV
            h=int(16*(hi[2]-lo[2])) if name!='sw-crates' else 34
            trim=trim.resize((round(trim.width*h/trim.height),h),Image.Resampling.LANCZOS)
            bg.paste(trim,(j*222+111-trim.width//2,row+74+lod*112-h//2),trim)
        print(name,lod,round(np.mean(v),1),np.rint(v))
bg.save('tmp/distance.png')
proof('distance')
