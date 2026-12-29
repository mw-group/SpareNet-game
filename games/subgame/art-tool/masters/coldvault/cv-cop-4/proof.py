"""Inspection strips for the animation and viewing distance checks."""
from PIL import Image
from pathlib import Path
import json
from package import read
def grid(paths,w,h,n,name):
    sheet=Image.new('RGB',(w*n,h*((len(paths)+n-1)//n)),(118,117,113))
    for i,path in enumerate(paths):
        im=Image.open('tmp/'+path+'.png').convert('RGBA')
        im.thumbnail((w,h),Image.Resampling.LANCZOS)
        sheet.paste(im,((i%n)*w+(w-im.width)//2,(i//n)*h),im)
    sheet.save('tmp/'+name+'.png')
if __name__=='__main__':
    names=Path('tmp/act.txt').read_text().splitlines()
    assert set(names)==set(a['name'] for a in read('refs/cv-moves.glb')[0]['animations'])
    for i in range(2):
        grid(['act%02d'%j for j in range(i*21,(i+1)*21)],207,240,7,'actions'+str(i))
    grid(['far'+str(j) for j in range(4)],280,565,4,'distance')
    grid(['flat'+str(j) for j in range(5)],280,604,5,'turnaround')
    # At 1080 px, vertical field of view 60 degrees.
    for d in (15,40):
        h=round(1080*1.88/(2*d*.57735))
        grid([m+str(j) for m in ['flat','far'] for j in range(4)],round(.52*h),h,4,'range'+str(d))
