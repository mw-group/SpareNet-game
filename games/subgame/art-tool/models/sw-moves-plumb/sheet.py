from exported import *
from PIL import ImageColor
dark='#101C24';ink='#F7F1DF';quiet='#9AB0BA';gold='#F7BC73';blue='#A9D8E7';rule='#394953'
width=1600
def rgb(s):return np.array(ImageColor.getrgb(s))
def gradient(w,h,a,b):
    colors=np.linspace(rgb(a),rgb(b),h).astype('uint8')[:,None,:]
    return Image.fromarray(colors).resize((w,h))
def label(panel,x,y,words,size=16,col=quiet,face=5,anchor='lm'):
    font=ImageFont.truetype('Avenir Next.ttc',size,index=face)
    ImageDraw.Draw(panel).text((x,y),words,col,font,anchor=anchor)
def foot(panel,x,y,L):
    shade=Image.new('RGBA',(L*2,30))
    d=ImageDraw.Draw(shade)
    for r in range(24):
        a=L*(1-r*.033);b=13-r*.46
        d.ellipse((L-a,15-b,L+a,15+b),fill=(5,11,16,2+r*3))
    panel.paste(shade,(int(x)-L,int(y)-15),shade)
def center(panel,data,cam,box,shadow=False):
    points=np.concatenate([q[0] for q in data])@cam.T
    mi,ma=points.min(0),points.max(0)
    x,y,w,h=box
    pos=cam.T@((mi+ma)*.5)
    size=min((w-12)/(ma-mi)[0],(h-12)/(ma-mi)[1])
    rendered=render(data,w,h,size,cam,pos,4)
    if shadow:foot(panel,x+w/2,y+h-6,round(.41*w))
    panel.paste(rendered,(x,y),rendered)
def cover():
    panel=gradient(width,518,'#152530','#263742')
    drawp=ImageDraw.Draw(panel)
    label(panel,43,52,'Plumb',56,ink,0)
    label(panel,260,60,'M O T I O N    S T U D Y',17,gold,2)
    label(panel,1557,54,'09   ACTIONS      /      02   RIGS      /      30   FPS',17,blue,2,'rm')
    drawp.line((45,98,1555,98),fill=rule,width=2)
    drawp.line((934,128,934,482),fill=rule,width=2)
    foot(panel,221,447,153)
    center(panel,final_scene('light3',.53),camera(-76,4),(48,122,850,336))
    label(panel,49,478,'plumb-light3',20,ink,2)
    label(panel,887,478,'0.53 s    /    3.60 m',18,gold,2,'rm')
    label(panel,974,138,'sw-moves-plumb',21,ink,2)
    label(panel,1554,138,'SW-HUMAN',14,blue,2,'rm')
    for j,cam in enumerate([camera(-145,4),camera(24,4)]):
        center(panel,final_scene('light1',0)[:1],cam,(1030+j*258,160,188,202),True)
    drawp.line((973,381,1555,381),fill=rule)
    label(panel,974,406,'sw-line-moves',21,ink,2)
    label(panel,1554,406,'SW-LINE',14,blue,2,'rm')
    for j,cam in enumerate([camera(-90),camera(90)]):
        center(panel,scene(cord,cms,shared),cam,(973,428+34*j,582,29))
    return panel

def strip(n,i,scenes,ts,above):
    dur,t0,t1,dist,ta,tb=clips[n]
    cam=camera(0,90) if above else camera(-90)
    # Twelve samples, common scale and ground line. Each frame is allocated
    # its silhouette width so the weight is never cut off by a cell boundary.
    boxes=[]
    for data in scenes:
        P=np.concatenate([q[0] for q in data])@cam.T
        boxes.append([P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max()])
    boxes=np.array(boxes)
    left,right,top,bottom=boxes.T
    def spans(s):
        return np.maximum((right-left)*s+18,72)
    lim=212 if above else 222
    if above:depth=max(bottom-top)
    else:depth=bottom.max()-top.min()
    scale=min(lim/depth,112)
    while sum(spans(scale))>1536:scale*=.995
    widths=spans(scale);widths+=(1536-sum(widths))/12
    boundaries=32+np.round(np.r_[0,np.cumsum(widths)]).astype(int)
    inner=round(depth*scale)+22
    head=33 if above else 65
    band=gradient(width,head+inner+38,'#16242D' if above else '#1A2933','#192833' if above else '#21323D')
    d=ImageDraw.Draw(band)
    if above:
        d.line((47,1,1553,1),fill=rule)
        label(band,45,23,'ABOVE',14,blue,0)
        label(band,1552,23,'FORWARD AT TOP',14,quiet,5,'rm')
    else:
        d.rectangle((0,0,width,54),fill=dark)
        label(band,44,27,f'{i:02}',19,gold,2)
        label(band,93,26,'plumb-'+n,25,ink,2)
        label(band,390,28,'SIDE',14,blue,0)
        if dist:label(band,681,28,f'STEP    {dist:.1f} m     /     {ta:.2f}–{tb:.2f} s',16,quiet,5)
        label(band,1102,28,('HOLD' if n in ['kill','backstab'] else 'HIT')+f'    {t0:.2f}–{t1:.2f} s',17,gold,2)
        label(band,1555,28,f'{dur:.2f} s',21,ink,2,'rm')
    for j,(data,t) in enumerate(zip(scenes,ts)):
        x=int(boundaries[j]);w=int(boundaries[j+1])-x
        impact=t0<=t<=t1
        if not above:
            ycenter=(top.min()+bottom.max())/2
            baseline=head+inner*.5-scale*ycenter
            d.line((x+5,baseline,x+w-5,baseline),fill='#42525A')
        else:ycenter=(top[j]+bottom[j])/2
        centerpos=cam.T@v((left[j]+right[j])/2,ycenter,0)
        frame=render(data,w,inner,scale,cam,centerpos,5)
        band.paste(frame,(x,head),frame)
        xmid=x+w/2
        if impact:d.line((xmid-18,head+inner-2,xmid+18,head+inner-2),fill=gold,width=2)
        label(band,xmid,head+inner+13,f'{t:.2f}',14,gold if impact else quiet,2 if impact else 5,'mm')
    return band

def sheet():
    panels=[cover()]
    for i,n in enumerate(clips):
        ts=np.linspace(0,clips[n][0],12)
        scenes=[final_scene(n,t) for t in ts]
        panels.append(strip(n,i+1,scenes,ts,False))
        if n in ['light2','heavy','run-hit','roll-hit']:
            panels.append(strip(n,i+1,scenes,ts,True))
    page=Image.new('RGB',(width,sum(p.height for p in panels)+15),dark)
    y=0
    for p in panels:
        page.paste(p,(0,y));y+=p.height
    page.save('out/sheet.png')
    page.resize((960,int(page.height*.6)),Image.Resampling.LANCZOS).save('tmp/montage.png')
    print('Unlit motion sheet',page.size)
if __name__=='__main__':sheet()
