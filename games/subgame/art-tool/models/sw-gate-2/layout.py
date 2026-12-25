import numpy as np, json, sys, math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from proof import proof
L=Image.Resampling.LANCZOS
def hull(points):
    points=sorted(map(tuple,points))
    def half(points):
        part=[]
        for x,y in points:
            while len(part)>1:
                a,b=part[-2];c,d=part[-1]
                if (x-a)*(d-b)-(y-b)*(c-a)<0:break
                part.pop()
            part.append((x,y))
        return part[:-1]
    return half(points)+half(points[::-1])
def scene():
    w,h=1600,1152
    objects=Image.open('tmp/ensemble.png').convert('RGBA').resize((w,h),L)
    y,x=np.mgrid[0:h,0:w]
    p=np.interp(y,[0,670,790,979,1152],[230,238,235,205,218])+.0019*x
    back=Image.fromarray(np.dstack([p+4,p,p-10]).astype('uint8'))
    for g in json.load(open('tmp/shadows.json')):
        poly=hull(g)
        if len(poly)<3:continue
        a,b=np.mean(poly,0)
        for blur,gain,sx,sy,dx,dy in [(19,64,1.17,1.27,18,-6),(5,96,1.057,1.103,5,-2),(1,164,1.012,1.035,0,0)]:
            layer=Image.new('L',(w,h))
            ImageDraw.Draw(layer).polygon([((i-a)*sx+a+dx,(k-b)*sy+b+dy) for i,k in poly],fill=gain)
            back.paste('#2a2421',mask=layer.filter(ImageFilter.GaussianBlur(blur)),box=(0,0,w,h))
    back.paste(objects,mask=objects.getchannel('A'))
    back.save('tmp/scene.png')
    proof('scene')
if 'scene' in sys.argv:scene()
def sheet():
    w,h=1600,3232
    out=Image.new('RGB',(w,h),'#e3ded3')
    draw=ImageDraw.Draw(out)
    names=['sw-scale','sw-gallery','sw-hoist','sw-crates','sw-scale-small']
    def show(img,cx,cy,dw,dh):
        crop=img.crop(img.getchannel('A').getbbox())
        crop.thumbnail((dw,dh),L)
        out.paste(crop,(int(cx-crop.width/2),int(cy-crop.height/2)),crop)
    def label(s,x,y,w,sz=23,ink='#3b3530'):
        font=ImageFont.load_default(size=sz)
        l=draw.textlength(s,font=font)
        draw.text((x,y),s,font=font,anchor='mm',fill=ink)
        for k in [-1,1]:
            draw.line([(x+k*(l/2+17),y),(x+k*(w*.5-25),y)],fill='#aaa095')
    out.paste(Image.open('tmp/scene.png'))
    draw.line((0,1152,1600,1152),fill='#493f33',width=3)
    draw.rectangle((0,2856,1600,h),fill='#d9d3c8')
    draw.line((0,2856,1600,2856),fill='#635a50',width=2)
    for lod in [False,True]:
        im=Image.open('tmp/plate%d.png'%lod)
        ss=im.width//1600
        for row,n in enumerate(names):
            for col in range(2):
                cell=im.crop((col*800*ss,row*580*ss,(col+1)*800*ss,(row+1)*580*ss))
                if lod:
                    bx=(row+.5)*320;by=3017;ww=320;hh=243
                else:
                    bx,by,ww,hh=[(800,1459,1550,513),(468,2024,930,478),(1265,2024,650,478),(462,2561,917,405),(1258,2561,675,404)][row]
                show(cell,bx+(col-.5)*ww*.495,by,int(ww*(.425 if lod else .467)),hh)
            if lod:label(n+'-far',bx,3180,ww,19)
            else:label(n,bx,[1760,2303,2303,2806,2806][row],ww)
    out.save('out/sheet.png')
    out.thumbnail((1000,2030),L)
    out.save('tmp/sheet.png')
    proof('sheet')
if 'sheet' in sys.argv:sheet()
