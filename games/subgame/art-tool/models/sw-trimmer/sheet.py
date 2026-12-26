"""Lay out the unlit asset sheet from out/sw-trimmer.glb, including animation sampling.
The stress tests use the same exported bind vertices with the four additional controls.
"""
from reader import GLB
from proof import draw, view
from motion import stress, names
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from math import radians,tan
W,H=1600,2190
rng=np.random.default_rng(738)
asset=GLB()
neutral=asset.pose()
paper=Image.new('RGB',(W,H))
def ground(rect,tone,grain=1.5):
    x,y,w,h=rect
    raw=np.array(tone).reshape(1,1,3).astype(float)
    if grain:
        base=rng.normal(0,grain,(h,w))
        for r,m in [(4,.48),(12,.53),(37,.47)]:
            filt=Image.fromarray(rng.normal(0,grain*m,(h//r,w//r)).astype('f'))
            base+=np.asarray(filt.resize((w,h),Image.Resampling.BICUBIC))
        val=np.uint8(np.clip(raw+base[:,:,None],0,255))
        paper.paste(Image.fromarray(val),(x,y))
    else:paper.paste(tuple(tone),(x,y,x+w,y+h))
def label(text,x,y,size=14,sp=2,align='center',ink=(48,46,43),font='Avenir.ttc'):
    sc=3
    face=ImageFont.truetype(font,size*sc)
    lengths=[face.getlength(c) for c in text]
    total=round(sum(lengths)/sc+(len(text)-1)*sp+5)
    im=Image.new('L',(total*sc,3*size*sc));d=ImageDraw.Draw(im)
    xx=2*sc
    for c,l in zip(text,lengths):
        d.text((xx,0),c,255,font=face)
        xx+=l+sp*sc
    im=im.crop(im.getbbox())
    im=im.resize((round(im.width/sc),round(im.height/sc)),Image.Resampling.LANCZOS)
    x=round(x-{'left':0,'center':.5,'right':1}[align]*im.width)
    paper.paste(ink,(x,round(y-im.height/2),x+im.width,round(y-im.height/2)+im.height),im)
def rule(x1,y,x2,c):ImageDraw.Draw(paper).line((x1,y,x2,y),c)
def model(p,rect,angle,scale=None,base=None,center=None,sil=False,aa=3):
    x,y,w,h=rect
    if base is not None:
        q=view(p,*angle)
        if scale is None:scale=min(w*.94/np.ptp(q[:,0]),(base-y-3)/np.ptp(q[:,1]))
        u=(q[:,0].min()+q[:,0].max())*.5
        z=q[:,1].max()-(base-y-h*.5)/scale
        center=view(np.eye(3),*angle)@np.array([u,z,0])
    im=draw(p,asset.F,asset.UV,asset.atlas,(w,h),angle,scale,center,aa)
    if sil:
        mask=im.getchannel('A')
        im=Image.new('RGBA',(w,h),(23,22,20,255));im.putalpha(mask)
    paper.paste(im,(x,y),im)
def outline(x,base,px,c):
    # grey reference man drawn at 1.80m
    half=[(0,180),(4.2,179.6),(7,177.8),(8.4,173),(8.1,170),(9,169),(8,165),(7,164),
       (5.5,160),(5.5,156.7),(9,154.6),(18,152.3),(22,149.4),(24,145),(25,136),(26.5,127),
       (27,124),(29,120),(30,109),(31.2,104),(33.6,99),(33.1,94),(31.6,90.5),(30,91),(28,96.2),
       (27.6,94),(26.2,94.2),(26.1,98.8),(27.1,103),(22.7,114),(20,123.5),(16.8,134.4),
       (15.8,127),(14.4,118),(15,111),(16.7,104),(17.4,95),(16.7,84),(14.7,71),(14.1,60),
       (14.6,53),(13.9,49),(15,41),(14.4,35),(12.5,23),(12.5,12),(13.4,8),(17,4),(17,1),(16,0),
       (6,0),(5,2),(5.8,9),(5.6,15),(4.9,23),(3.1,36),(3.2,44),(4,50),(3.5,58),(1.7,70),(0,84)]
    path=half+[(-a,b) for a,b in half[::-1]]
    sc=4
    factor=px*.01*sc
    im=Image.new('L',(round(76*factor+10),round(182*factor+10)))
    d=ImageDraw.Draw(im)
    d.line([(im.width/2+a*factor,im.height-5-b*factor) for a,b in path],fill=255,width=6 if px>100 else 4,joint="curve")
    im=im.resize((round(im.width/sc),round(im.height/sc)),Image.Resampling.LANCZOS)
    left=round(x-im.width/2);top=base-im.height+1
    paper.paste((c,c,c),(left,top,left+im.width,top+im.height),im)
def hard_pose(i):
    p=asset.P[:,[0,2,1]]*[-1,1,1]
    matrices=stress(i).matrices()
    ids=np.array([names.index(asset.nodes[j]['name']) for j in asset.sk['joints']])
    pal=matrices[ids]
    return np.einsum('ni,nijk,nk->nj',asset.W,pal[asset.J],np.column_stack([p,np.ones(len(p))]))
def proofs():
    dark=(37,36,34);cream=(236,232,221);typewhite=(244,241,231)
    # masthead and orthographic plate
    ground((0,0,1600,84),dark,.85)
    label('THE TRIMMER',39,41,39,4,'left',typewhite,'Georgia.ttf')
    label('THE COLD FOUNDRY     /     1.30 m',1559,43,16,2.4,'right',cream)
    ground((0,84,1600,578),(209,206,197),1.62)
    for x,w,az,txt in [(0,421,0,'FRONT'),(421,327,90,'PROFILE'),(748,416,180,'BACK'),(1164,436,-42,'THREE QUARTERS')]:
        model(neutral,(x,89,w,527),(az,0),382,606)
        label(txt,x+w/2,636,13,2.1)
    # distance studies. The projection scale is a 644 px tall, 60 degree view.
    for j,(tone,letter,grey) in enumerate([((0,0,0),cream,136),((131,131,131),typewhite,206),((241,239,232),dark,123)]):
        x=[0,533,1067][j]
        ground((x,662,534 if j==1 else 533,417),tone,0 if j<2 else .9)
        for d,ox,man in [(3,122,311),(10,426,489)]:
            px=644/(2*tan(radians(30))*d)
            w=213 if d==3 else 72
            model(neutral,(x+ox-w//2,680,w,344),(0,0),px,1019,aa=4)
            outline(x+man,1019,px,grey)
            label(str(d)+' m',x+ox,1052,15,1.3,ink=letter)
        label('1.80 m',x+311,1052,13,1,ink=letter)
    ground((0,1079,1600,343),(158,155,148),1.25)
    # Face, working wrist, reverse angle, pure back silhouette
    ground((0,1079,456,343),(96,94,91),1.3)
    model(neutral,(0,1079,456,343),(7,0),1335,center=(0,.272,1.189))
    ground((456,1079,391,343),(179,175,166),1.3)
    model(neutral,(456,1079,391,343),(5,15),1460,center=(.282,.165,.66))
    for j,az in enumerate((45,135,180)):
        x=[847,1098,1349][j]
        if j==2:ground((x,1079,251,343),(225,220,209),1.4)
        model(neutral,(x,1086,251,298),(az,0),212,1375,sil=j==2)
        label(['45°','135°','SILHOUETTE'][j],x+125,1401,12,1.7)
    # pose trials
    ground((0,1422,W,312),(206,203,195),1.35)
    for i,(x,w,angle,text) in enumerate([(0,438,(-5,7),'SPREAD'),(438,381,(-52,10),'CLOSED'),
            (819,392,(60,12),'KNEEL'),(1211,389,(6,56),'CURLED')]):
        model(hard_pose(i),(x,1432,w,259),angle)
        label(text,x+w//2,1706,13,2.25)
    # Holds and pushes, sampled in frame time, same scale throughout each line
    for j,(name,stamp,meta,ts,ang) in enumerate([
      ('snips','SNIPS','48 FRAMES     /     1.60 s',[0,5,10,13,17,23,28,32,35,42],(0,1)),
      ('scurries','SCURRIES','15 FRAMES     /     0.50 s     /     3.6 m/s',np.arange(10)*1.5,(86,1))]):
        y=1734+j*245
        h=245 if j==0 else 211
        ground((0,y,W,h),(178,175,168) if j==0 else (200,197,188),1.25)
        ground((0,y,W,39),dark,0)
        label(stamp,29,y+19,15,2.2,'left',cream)
        label(meta,W-29,y+19,13,1.6,'right',cream)
        for i,t in enumerate(ts):
            p=asset.pose(name,t)
            span=np.ptp(view(p,*ang)[:,0])
            scale=(140 if j==0 else 126)
            if span*scale>157: print('width',name,t,span*scale)
            q=view(p,*ang)
            u=(q[:,0].max()+q[:,0].min())*.5
            c=view(np.eye(3),*ang)@np.array([u,-(h-39)*.5/scale+.098,0])
            model(p,(160*i,y+39,160,h-39),ang,scale,center=c)
    paper.save('out/sheet.png')
if __name__=='__main__':proofs()
