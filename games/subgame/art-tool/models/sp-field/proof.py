"""Unlit review board assembled in Blender from Workbench camera passes."""
import blf,bpy,imbuf
import numpy as np
from paint import blur

def sheet(cam,render,path,tmp):
    W,H=1600,1808
    y,x=np.indices((H,W),dtype='f')
    wash=np.exp(-((x-760)/1120)**2-((y-325)/567)**2)
    panel=np.asarray([48,30,52],'f')+wash[...,None]*np.array([53,21,22],'f')
    panel+=np.random.default_rng(554).normal(0,.61,(H,W,1)).astype('f')
    ink=[251,220,183]
    light=[255,238,223]
    minor=[237,187,181]
    labels=[]
    def label(x,base,word,size=18,color=minor,align='center',track=1):
        labels.append((x,base,word,size,color,align,track))
    def line(y,x0=50,x1=1550):
        panel[y:y+1,x0:x1]=panel[y:y+1,x0:x1]*.72+np.array(minor)*.28
    def paw(x0,y0):
        u,v=x-x0,y-y0
        p,q=.32*u-.947*v,.947*u+.32*v
        pad=(np.hypot((p+6+1.8*np.cos(q*.215))/11,q/15)-1)*11
        for z in (-1,0,1):
            a,b=p-13+4*z*z,q-z*13
            toe=(np.hypot((a+b*z*.34)/6.6,(b-a*z*.34)/5.1)-1)*5.
            pad=np.minimum(pad,toe)
        alpha=np.clip(.5-pad,0,1)
        panel[:]+=alpha[...,None]*(np.asarray(ink,'f')-panel)
    def place(name,x0,y0,w,h,eye,aim=(0,0,.85),ortho=0,lens=31,window=False):
        # Supersample the JPEG materials and resolve at the presentation size
        render(cam,name,w*2,h*2,eye,aim,ortho,lens)
        im=bpy.data.images.load(str(tmp/(name+'.png')),check_existing=False)
        pixels=np.empty(w*h*16,'f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        pixels=pixels.reshape((h,2,w,2,4))[::-1,::-1].mean((1,3))
        fg=pixels[:,:,:3]*255
        a=pixels[:,:,3]
        if window:
            sky=np.linspace([161,158,223],[255,204,183],h//4,dtype='f')
            sky=np.pad(sky,((0,h-len(sky)),(0,0)),mode='edge')
            fg=fg*a[...,None]+sky[:,None,:]*(1-a[...,None])
            j,i=np.indices(a.shape,dtype='f')
            a=np.clip(13-np.hypot(np.maximum(np.abs(i-(w-1)/2)-w/2+13,0),np.maximum(np.abs(j-(h-1)/2)-h/2+13,0)),0,1)
        else:
            ao=np.pad(a,40)
            shadow=blur(ao,14 if name=='hero' else 6,1,1)
            area=panel[max(0,y0-40):min(y0+h+40,H),max(0,x0-40):min(x0+w+40,W)]
            u,v=max(0,40-x0),max(0,40-y0)
            area*=1-.34*np.roll(shadow,11 if name=='hero' else 5,axis=0)[v:v+len(area),u:u+area.shape[1],None]
            # Blend in the render exactly as it appears with the game's unlit shader
            print('bounds',name,np.where(a>.1)[1].min(),np.where(a>.1)[1].max(),np.where(a>.1)[0].min(),np.where(a>.1)[0].max())
        piece=panel[y0:y0+h,x0:x0+w]
        piece+=a[...,None]*(fg-piece)
    place('hero',0,93,1600,655,(19,-65,37.5),(0,0,1.02),lens=59)
    paw(70,58)
    label(110,73,'Snowball Meadow',42,light,'left',.36)
    label(1545,67,'40 × 28 m     /     8,820 triangles     /     Unlit',21,ink,'right',.64)
    line(759)
    # Plan and elevations
    place('plan',40,787,858,610,(0,0,60),ortho=41.2)
    label(466,1416,'OVERHEAD')
    place('fascia',914,781,646,198,(0,-62,24.6),ortho=41.4)
    label(1237,991,'FRONT')
    place('reverse',914,996,646,198,(0,62,24.6),ortho=41.4)
    label(1237,1208,'BACK')
    place('east',1245,1228,315,164,(72,0,25.4),ortho=29.7)
    place('west',914,1228,315,164,(-72,0,25.4),ortho=29.7)
    label(1071,1416,'LEFT')
    label(1405,1416,'RIGHT')
    line(1448)
    place('climb',50,1484,448,247,(-7.4,-5.48,2.61),(-4.3,-1.55,.55),lens=24,window=True)
    place('skate',514,1484,572,247,(7.12,-1.76,4.26),(9.46,5.91,-1.04),lens=24,window=True)
    place('hollow',1102,1484,448,247,(12.3,-4.0,4.7),(6.6,.47,-.9),lens=27,window=True)
    label(274,1771,'HILL TRAIL')
    label(800,1771,'FROZEN POND')
    label(1326,1771,'EAST HOLLOW')
    bg=bpy.data.images.new('Board',W,H,alpha=False)
    buf=np.ones((H,W,4),'f')
    buf[:,:,:3]=np.clip(panel[::-1]/255,0,1)
    bg.pixels.foreach_set(buf.ravel())
    bg.update()
    bg.file_format='PNG'
    bg.filepath_raw=str(tmp/'board.png')
    bg.save()
    ib=imbuf.load(str(tmp/'board.png'))
    with blf.bind_imbuf(0,ib):
        for x0,base,word,size,col,align,track in labels:
            blf.size(0,size)
            blf.color(0,*(v/255 for v in col),1.)
            widths=[blf.dimensions(0,c)[0]+track for c in word]
            full=sum(widths)-track
            x0-=full*{'left':0.,'center':.5,'right':1.}[align]
            for c,adv in zip(word,widths):
                blf.position(0,round(x0),H-base,0)
                blf.draw_buffer(0,c)
                x0+=adv
    imbuf.write(ib,filepath=str(path))
