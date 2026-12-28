"""Make a flat-colour contact sheet from a clean GLB import."""
import numpy as np, bpy
from __main__ import path
import __main__
from finish import pose
from math import pi
# Small single-line alphabet for motion names
letters={
 'A': [[(0,1),(.37,0),(.74,1)],[(.13,.67),(.61,.67)]],
 'C': [[(.69,.14),(.55,.034),(.35,0),(.16,.065),(.04,.24),(0,.49),(.033,.74),(.16,.93),(.35,1),(.55,.96),(.69,.86)]],
 'D': [[(0,0),(.29,0),(.50,.05),(.66,.21),(.715,.5),(.66,.78),(.50,.949),(.29,1),(0,1),(0,0)]],
 'E': [[(.59,0),(0,0),(0,1),(.59,1)],[(0,.48),(.52,.48)]],
 'H': [[(0,0),(0,1)],[(.68,0),(.68,1)],[(0,.47),(.68,.47)]],
 'I': [[(0,0),(0,1)]],
 'K': [[(0,0),(0,1)],[(0,.61),(.63,0)],[(.24,.395),(.69,1)]],
 'L': [[(0,0),(0,1),(.54,1)]],
 'N': [[(0,1),(0,0),(.69,1),(.69,0)]],
 'P': [[(0,1),(0,0),(.36,0),(.52,.04),(.61,.14),(.63,.28),(.60,.41),(.51,.52),(.36,.56),(0,.56)]],
 'R': [[(0,1),(0,0),(.36,0),(.52,.04),(.61,.14),(.63,.28),(.60,.41),(.51,.52),(.36,.56),(0,.56)],[(.32,.56),(.67,1)]],
 'S': [[(.615,.11),(.47,.02),(.28,0),(.115,.05),(.022,.15),(.018,.27),(.08,.38),(.24,.459),(.44,.519),(.58,.596),(.645,.72),(.612,.865),(.484,.97),(.31,1),(.118,.96),(0,.865)]],
 'T': [[(0,0),(.70,0)],[(.35,0),(.35,1)]],
 'U': [[(0,0),(0,.652),(.032,.815),(.104,.921),(.216,.981),(.343,1),(.47,.982),(.6,.91),(.666,.79),(.69,.65),(.69,0)]]}
def caption(scene,word,cx,cy,scale=14.6):
    strokes=[];x=0
    for c in word.upper():
        strokes.extend(np.array(line)*scale+[x,0] for line in letters[c])
        x=max(t[:,0].max() for t in strokes)+4.8
    x=x-4.8;ox=round(cx-x/2)
    region=scene[cy-2:cy+19,ox-3:ox+int(x)+4]
    Y,X=np.mgrid[:region.shape[0],:region.shape[1]];X=X-2.5;Y=Y-1.5
    d=9999
    for s in strokes:
        for (x0,y0),(x1,y1) in zip(s,s[1:]):
            a=x1-x0;b=y1-y0
            t=np.clip(((X-x0)*a+(Y-y0)*b)/(a*a+b*b),0,1)
            d=np.minimum(d,(X-x0-a*t)**2+(Y-y0-b*t)**2)
    a=np.clip(1.4-np.sqrt(d),0,1)[:,:,None]
    region[:]=region*(1-a)+np.array([62,85,80])*a
def shot(c,a,h,file,scale=2.15,dim=1410):
    __main__.draw(c,a,h,center=(0,0,.839),width=dim,height=dim,scale=scale,name=file)
    im=bpy.data.images.load(path(file))
    im.colorspace_settings.name='Non-Color'
    pixels=np.empty(dim*dim*4,np.float32)
    im.pixels.foreach_get(pixels);pixels=pixels.reshape(dim,dim,4)[::-1].copy()
    bpy.data.images.remove(im)
    mask=pixels[:,:,3]>.1
    I,J=np.nonzero(mask)
    return pixels[I.min():I.max()+1,J.min():J.max()+1]
def place(sheet,im,cx,base,w,h,shadow=1):
    H,W=im.shape[:2]
    f=max(W/w,H/h)
    ww,hh=round(W/f),round(H/f)
    # four subpixels in both directions, resampling premultiplied alpha
    ss=4;ix=np.minimum(W-1,((np.arange(ww*ss)+.5)*W/(ww*ss)).astype(int))
    iy=np.minimum(H-1,((np.arange(hh*ss)+.5)*H/(hh*ss)).astype(int))
    im=im.copy();im[:,:,:3]*=im[:,:,3:]
    pic=im[iy[:,None],ix[None,:]].reshape(hh,ss,ww,ss,4).mean((1,3))
    y,x=np.mgrid[:sheet.shape[0],:sheet.shape[1]]
    a=np.exp(-((x-cx)/(.22*h))**2-((y-base)/(.018*h))**2)
    b=np.exp(-((x-cx)/(.109*h))**2-((y-base)/(.009*h))**2)
    sheet*=1-shadow*(.098*a+.127*b)[:,:,None]
    start=round(cx-ww/2);dst=sheet[base-hh:base,start:start+ww]
    dst[:]=dst*(1-pic[:,:,3:])+255*pic[:,:,:3]
def save(img,name):
    h,w,_=img.shape
    dest=bpy.data.images.new(name,width=w,height=h,alpha=False)
    pix=np.ones((h,w,4),np.float32);pix[:,:,:3]=np.clip(img[::-1]/255,0,1)
    dest.pixels.foreach_set(pix.ravel());dest.file_format='PNG';dest.save(filepath=path(name))
    bpy.data.images.remove(dest)
def sheet(c,ob,rig):
    S=__main__.S;S.display.render_aa='16'
    y,x=np.mgrid[:1152,:1600]
    canvas=np.empty((1152,1600,3),np.float32)
    glow=np.exp(-((x-730)/935)**2-((y-318)/520)**2)
    canvas[:]=[235,234,224]+glow[:,:,None]*[14,13,12]
    canvas[:]-=np.exp(-((y-729)/53)**2)[:,:,None]*9
    canvas[765]=[180,188,171]
    canvas[766:]=np.array([210,222,210])+((y[766:]-765)/380)[:,:,None]*[10,9,10]
    rig.data.pose_position='REST'
    for i,(cx,ang,pitch,w) in enumerate([(218,0,0,406),(570,90,0,310),(947,180,0,410),(1360,-39,5,410)]):
        im=shot(c,ang,pitch,'tmp/plate%d.png'%i,1.80,1960)
        place(canvas,im,cx,717,w,678)
    save(canvas,'tmp/top.png')
    poses=[('run',5,34,21),('pass',4,-17,27),('kick',5,55,14),('slide',12,60,17),('sprint',5,-48,22),('cheer',8,25,13)]
    for i,(name,frame,angle,pitch) in enumerate(poses):
        pose(rig,name,frame)
        im=shot(c,angle,pitch,'tmp/moment%d.png'%i,2.45,1240)
        cx=138+265*i
        place(canvas,im,cx,1083,248,286,.80)
        caption(canvas,name,cx,1107)
    save(canvas,'out/sheet.png')
    game=np.zeros((246,1120,3),np.float32)+[142,183,106]
    for i,(name,f,ang) in enumerate([('idle',1,28),('run',11,-54),('pass',4,132),('sprint',4,82),('kick',6,-20),('cheer',10,51),('slide',10,54),('run',6,-108)]):
        pose(rig,name,f)
        im=shot(c,ang,39,'tmp/gameview%d.png'%i,2.45,480)
        place(game,im,74+139*i,207,127,158-i*9,.8)
    save(game,'tmp/pitch.png')
