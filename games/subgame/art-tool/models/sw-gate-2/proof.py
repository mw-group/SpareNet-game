from PIL import Image,ImageDraw
import sys
def fit(im,size):
    im=im.copy();im.thumbnail(size,Image.Resampling.LANCZOS);return im
def proof(file):
    im=Image.open('tmp/'+file+'.png').convert('RGBA')
    back=Image.new('RGB',im.size,'#e4ded2')
    back.paste(im,mask=im.getchannel('A'))
    if file.startswith('inspect'):
        for i in [0]:
            part=back.crop((0,1248*i,1980,1560*(i+1)))
            part=fit(part,(1320,1050))
            panel=Image.new('RGB',(1760,part.height),'#e4ded2')
            panel.paste(part)
            ink=Image.open('refs/ink-a.jpg').crop((0,50,920,1030))
            style=Image.open('refs/style-ink.jpg').crop((0,0,1275,1100))
            panel.paste(fit(ink,(440,448)),(1320,0))
            panel.paste(fit(style,(440,380)),(1320,450))
            panel.save('tmp/'+file+str(i)+'.jpg',quality=95)
    else:
        part=fit(back,(1250,1080))
        panel=Image.new('RGB',(part.width+410,max(part.height,811)),'#e4ded2')
        panel.paste(part)
        panel.paste(fit(Image.open('refs/ink-a.jpg').crop((0,0,962,1080)),(410,458)),(part.width,0))
        panel.paste(fit(Image.open('refs/style-ink.jpg').crop((0,0,1275,1090)),(410,350)),(part.width,459))
        panel.save('tmp/'+file+'.jpg',quality=95)
if __name__=='__main__':proof(sys.argv[1])
