"""Lay out the two turnarounds and the motion contact sheet from Cycles. Uses the local system Python's installed Pillow."""
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from pathlib import Path
import math,json,functools
import numpy as np
def meta(a):return json.loads(Path('tmp/'+a+'.json').read_text())
timing=meta('timing')
cuts=meta('frames')
audit=meta('report')
ink='#192630';mineral='#3f5058';faded='#616966';orange='#ab4621';tangerine='#ee834a';ivory='#f8f5ee';line='#b6b6ac'
W=1600;heroH=1594;rowH=306;band=68;tail=244
H=heroH+42*rowH+band*3+tail
out=Image.new('RGB',(W,H),ivory)
d=ImageDraw.Draw(out)
@functools.lru_cache(None)
def face(sz,style):
    font,idx={'b':('HelveticaNeue.ttc',1),'r':('HelveticaNeue.ttc',0),'m':('Menlo.ttc',0),'mb':('Menlo.ttc',1),'c':('Avenir Next Condensed.ttc',0)}[style]
    return ImageFont.truetype(font,sz,index=idx)
def label(x,y,s,size,style='r',fill=ink,align='la'):
    d.text((round(x),round(y)),s,font=face(size,style),fill=fill,anchor=align)
def rect(x,y,w,h,col):d.rectangle((x,y,x+w-1,y+h-1),fill=col)
def cut(im,c,r,width,height):
    tile=im.crop((c*width,r*height,(c+1)*width,(r+1)*height))
    bb=tile.getbbox()
    assert bb and min(bb[:2])>0 and bb[2]<width and bb[3]<height,(r,c,bb)
    return tile.crop(bb)
def contact(x,base,w,height,info,points):
    # Project the posed mesh onto the ground plane. Thin darker contacts for
    # the soles, then two wider penumbras, fading as the foot lifts.
    if len(points)==0:return
    dx=info['hi'][0]-info['lo'][0];dy=info['hi'][2]-info['lo'][2]
    scale=height/dy
    pad=round(.24*scale)+6
    px=(points[:,0]-info['lo'][0])*w/dx+pad
    py=(info['lo'][2]-points[:,1])*scale+pad
    result=np.zeros((2*pad,w+2*pad))
    for limit,width,amount,blur in [(.28,.082,46,.066),(.086,.041,77,.027),(.025,.018,135,.008)]:
        stencil=Image.new('L',(w+pad*2,pad*2))
        pen=ImageDraw.Draw(stencil)
        a=max(.8,scale*width);b=max(1,a*.32)
        # Retain nearest point per small grid cell.
        v=points[:,2]<limit
        cell=max(1,.36*a)
        active=np.column_stack([px[v],py[v]])/cell
        z=points[v,2]
        order=np.argsort(z)
        _,where=np.unique(active[order].round().astype('i'),axis=0,return_index=True)
        for i in order[where][::-1]:
            u,l=active[i]*cell
            pen.ellipse((u-a,l-b,u+a,l+b),int(amount*(1-max(z[i],0)/limit)))
        result+=np.array(stencil.filter(ImageFilter.GaussianBlur(max(.55,scale*blur))))
    mask=Image.fromarray(np.minimum(218,result).astype('uint8'))
    out.paste('#221d19',(x-pad,base-pad,x+w+pad,base+pad),mask)
def put(im,cx,base,maxw,maxh,ground=None):
    s=min(maxw/im.width,maxh/im.height)
    im=im.resize((round(im.width*s),round(im.height*s)),Image.Resampling.LANCZOS)
    x=round(cx-im.width*.5);y=round(base-im.height)
    if ground:contact(x,base,im.width,im.height,*ground)
    out.paste(im,(x,y),im)
    return (x,y,im.width,im.height)
rect(0,0,W,114,ink)
rect(0,0,13,114,tangerine)
label(44,20,'CANYON VAULT',55,'c',ivory)
label(411,33,'Patrol   /   Motion library',36,'r',ivory)
label(1558,29,'CV-MOVES     /     HD',20,'mb',tangerine,'ra')
label(1558,62,'42 ACTIONS    /    30 FPS    /    40 JOINTS',17,'m',ivory,'ra')
def turnaround(key,y,heading,description):
    img=Image.open('tmp/'+key+'.png');info=meta(key)
    ground=np.load('tmp/'+key+'-ground.npz')
    bg=np.linspace([235,233,225],[205,202,192],740)
    out.paste(Image.fromarray(np.tile(bg.astype('uint8')[:,None,:],(1,W,1))),(0,y))
    label(43,y+19,heading,18,'mb',orange)
    label(1557,y+19,description,17,'m',mineral,'ra')
    rect(42,y+53,1516,1,'#b9b7ac')
    for i,title in enumerate(['FRONT','PROFILE','BACK','THREE QUARTERS']):
        x=200+400*i
        if i:rect(i*400,y+77,1,627,'#c6c5bc')
        put(cut(img,i,0,806,1376),x,y+679,380,603,(info[i],ground[str(i)]))
        label(x,y+704,title,16,'mb',mineral,'ma')
    ground.close()
turnaround('beauty',114,'SOFT LIGHT   /   ALL MAPS',f"{audit['triangles']:,} TRIANGLES    /    BODY + HEAD    /    4096 PX")
turnaround('colour',854,'BASE COLOUR   /   UNLIT','STAND-1    /    CARBINE ON HOLD.R')
sections={0:('01','Locomotion','Fourth view of each moving gait adds the weapon layer'),
          18:('02','Handling & aim','Upper body on a fixed stance    /    Aim poses shown with rifle'),
          31:('03','Full body','Interaction, impact, recovery and menu poses')}
y=heroH
cols=[434,758,1082,1406]
for i,(a,parts) in enumerate(cuts.items()):
    if i in sections:
        code,title,cap=sections[i]
        rect(0,y,W,band,ink)
        label(44,y+20,code,21,'mb',tangerine)
        label(99,y+12,title,32,'b',ivory)
        label(1556,y+22,cap,18,'r',ivory,'ra')
        y+=band
    if i%3==0:
        key='plate'+str(i)
        img=Image.open('tmp/'+key+'.png');measure=meta(key)
        ground=np.load('tmp/'+key+'-ground.npz')
    t=timing[a];ticks=t['ticks'];l=ticks[-1]/30
    run=np.linalg.norm(t['vel'])
    bg='#e6e5df' if i%2==0 else '#efeee9'
    rect(0,y,W,rowH,bg)
    rect(0,y+rowH-1,W,1,line)
    rect(263,y+22,1,rowH-44,'#c8c8c0')
    typ='LOOP' if t['loop'] else 'POSE' if not l else 'ONCE'
    label(42,y+63,f'{i+1:02d}   /   {typ}',16,'mb',orange)
    label(40,y+90,a,33,'c')
    value='60°  '+('UP' if a=='aim-up' else 'DOWN') if not l else ('%.3f'%l).rstrip('0').rstrip('.')+' s'
    if run>0:value+='    '+('%g'%round(run,2))+' m/s'
    label(42,y+145,value,17,'m',mineral)
    if l:
        rect(43,y+200,172,2,line)
        for k in range(11):rect(43+17*k,y+198,1,6,line)
        for part in parts:
            xx=round(43+ticks[part[1]]/ticks[-1]*170)
            rect(xx-2,y+195,5,12,orange)
    else:label(42,y+193,'+ rifle-hold',16,'m',faded)
    for col,(_,idx,ang,_) in enumerate(parts):
        tile=cut(img,col,i%3,510,588)
        v=measure[i%3*4+col]
        upper=18<=i<29
        x=cols[col]
        if upper:
            # More pixels for the glove and weapon contact. Include the holster in the draw.
            bottom=.61 if a=='draw' else .81
            tile=tile.crop((0,0,tile.width,min(tile.height,round((v['hi'][2]-bottom)*v['scale']))))
            tile=tile.crop(tile.getbbox())
            put(tile,x,y+263,292,237)
        else:
            points=ground[str(i%3*4+col)]
            g=(v,points) if a not in ('air','ladder') else None
            height=v['hi'][2]-v['lo'][2]
            pixels=min(241,round(height*(154 if a.startswith('crouch') else 139)))
            # Keep the same ground line through the airborne part of a stride.
            lift=0
            if (a.startswith('run-') or a in ('air','jump','land')) and len(points):
                lift=round(max(0,float(points[:,2].min()))*pixels/height)
                lift=min(lift,252-pixels)
            put(tile,x,y+263-lift,298,pixels,g)
        cap=f'{ticks[idx]/30:.3f} s' if l else f'{ang:+d}°'
        label(x,y+278,cap,14,'m',faded,'ma')
    if i%3==2:ground.close()
    y+=rowH
assert y==H-tail
rect(0,y,W,tail,'#d5d4cb')
label(42,y+25,'Distance check',30,'c')
label(42,y+76,'1080 px high',17,'m',mineral)
label(42,y+102,'60° vertical field',17,'m',mineral)
dist=Image.open('tmp/distance.png');dm=meta('distance')
for j,m in enumerate([10,15,30,40]):
    x=cols[j]
    size=round(1080/(2*m*math.tan(math.pi/6))*(dm[j]['hi'][2]-dm[j]['lo'][2]))
    put(cut(dist,j,0,420,510),x,y+171,290,size)
    label(x,y+180,f'{m} m',15,'mb',mineral,'ma')
rect(0,H-31,W,31,ink)
label(42,H-25,'CV-COP-1     /     40 JOINTS',14,'m',ivory)
label(1558,H-25,'CYCLES     /     BASE COLOUR AT DISTANCE     /     sRGB',14,'m',ivory,'ra')
out.save('out/sheet.png',compress_level=6)
print('Sheet',out.size)
