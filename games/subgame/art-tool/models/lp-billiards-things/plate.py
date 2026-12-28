"""Orthographic product plate from a fresh import of the exported GLBs."""
import numpy as np
import bpy

def view_files(root,names,snap,obs):
    light=obs[-1:]
    # a detail across the top, followed by both complete views
    snap('study_rail',light,(0,-1,-.203),(0,0,1.178),2.204,3200,904,spp=12)
    snap('study_front',light,(0,-1,.235),(0,0,1.704),2.174,1568,1300,spp=10)
    snap('study_back',light,(-.48,1,-.347),(0,0,1.65),2.219,1568,1300,spp=10)
    for nm,ob in zip(names,obs):
        typ=bpy.data.curves.new('label','FONT')
        typ.align_x='CENTER'
        typ.align_y='CENTER'
        typ.body=nm
        typ.size=1
        typ.space_character=1.13
        text=bpy.data.objects.new('label',typ)
        bpy.context.scene.collection.objects.link(text)
        snap('label_'+nm,[text],(0,0,1),(0,0,0),9,1080,180,(0,1,0),spp=6)
        if nm=='lamp':continue
        snap(nm+'_a',[ob],(1,0,0),(0,.730,0),1.60,3200,132,spp=16)
        snap(nm+'_b',[ob],(-.078,.75,1),(0,.730,0),1.29,3200,132,(-1,0,-.078),spp=16)

def read(root,key,f=2):
    im=bpy.data.images.load(str(root/'tmp'/(key+'.png')),check_existing=False)
    w,h=im.size
    buf=np.empty(w*h*4,dtype=np.float32)
    im.pixels.foreach_get(buf)
    img=buf.reshape(h,w,4)[::-1].copy()
    bpy.data.images.remove(im)
    # reduce supersampled straight-alpha PNG in premultiplied colour
    img[:,:,:3]*=img[:,:,3:]
    return img.reshape(h//f,f,w//f,f,4).mean((1,3))
def soften(a,r):
    # separable soft shadow for the plate only
    h,w=a.shape
    for i in range(3):
        for axis in (0,1):
            q=np.swapaxes(a,axis,0)
            b=np.pad(q,((r+1,r),(0,0)))
            b=np.cumsum(b,axis=0,dtype=float)
            a=np.swapaxes((b[2*r+1:]-b[:-2*r-1])/(2*r+1),axis,0)
    return a
def sheet(root,names):
    rng=np.random.default_rng(132)
    h,w=1840,1600
    y,x=np.ogrid[:h,:w]
    lx=(x-800)/800
    ly=(y-h/2)/(h/2)
    falloff=(lx**2*.65+ly**2*.35)
    grain=rng.normal(0,1.15,(h,w))
    paper=(np.array([250.,245.,233.])-(falloff[:,:,None]*np.array([19,24,25]))+grain[:,:,None])/255
    def lay(key,cx,cy,shadow=0,blur=11,dy=12):
        layer=read(root,key)
        ht,wd=layer.shape[:2]
        a=layer[:,:,3]
        if key!='study_rail':
            assert not (a[[0,-1],:].any() or a[:,[0,-1]].any()),key
        x,y=cx-wd//2,cy-ht//2
        if shadow:
            shade=soften(a,blur)*shadow
            z=paper[y+dy:y+dy+ht,x:x+wd]
            z[:]+=shade[:,:,None]*(np.array([.26,.132,.096])-z)
        z=paper[y:y+ht,x:x+wd]
        z[:]=z*(1-a[:,:,None])+layer[:,:,:3]
    def label(nm,cy,short=False):
        mask=read(root,'label_'+nm,4)[:,:,3]
        j,i=np.nonzero(mask>.04)
        mask=mask[j.min():j.max()+1,i.min():i.max()+1]
        ht,wd=mask.shape
        yy,xx=cy-ht//2,800-wd//2
        z=paper[yy:yy+ht,xx:xx+wd]
        z[:]+=mask[:,:,None]*(np.array([.257,.153,.11])-z)
        p=abs(x-800)
        d=abs(y-cy)
        k=wd/2+27
        gold=np.array([.655,.419,.17])
        line=np.clip(1.14-abs(y-cy+.3),0,1)*np.clip((p-k-12)/36,0,1)*np.clip(((196 if short else 745)-p)/62,0,1)
        deco=np.maximum(line*.47,np.clip(5.4-abs(p-k)-d*.78,0,1))
        paper[:]+=deco[:,:,None]*(gold-paper)
    lay('study_rail',800,226,.134,14,dy=14)
    label('lamp',51,True)
    lay('study_front',418,719,.118,10,dy=10)
    lay('study_back',1182,719,.118,10,dy=10)
    for i,key in enumerate(names[:-1]):
        cy=1063+193*i
        label(key,cy)
        lay(key+'_a',800,cy+56,.24,6,dy=9)
        lay(key+'_b',800,cy+113,.24,6,dy=10)
    target=bpy.data.images.new('Billiard hall',w,h,alpha=False,float_buffer=False)
    rgba=np.ones((h,w,4),dtype=np.float32)
    rgba[:,:,:3]=np.clip(paper[::-1],0,1)
    target.pixels.foreach_set(rgba.ravel())
    target.file_format='PNG'
    target.filepath_raw=str(root/'out'/'sheet.png')
    target.save()
