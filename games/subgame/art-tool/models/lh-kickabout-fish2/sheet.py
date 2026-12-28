"""Unlit turntable, six key poses and a reduced-size match view."""
import numpy as np
# Narrow single-line lettering
glyphs={
 'R':['08 00 40 61 63 44 04','34 68'],'U':['00 06 18 58 66 60'],
 'N':['08 00 68 60'],'P':['08 00 40 61 63 44 04'],'A':['08 30 68','16 56'],
 'S':['61 50 10 01 03 54 65 67 58 18 07'],'K':['00 08','60 04 68'],
 'I':['30 38'],'C':['61 50 20 01 07 18 58 67'],
 'L':['00 08 68'],'D':['08 00 30 61 67 38 08'],'E':['60 00 08 68','04 54'],
 'T':['00 60','30 38'],'H':['00 08','60 68','04 64']}
def text(im,x,y,label):
    for n,letter in enumerate(label):
        X=round(x-(len(label)-1)*9+18*n-6)
        for stroke in glyphs[letter]:
            arr=np.array([[int(a),int(b)] for a,b in stroke.split()])*1.85
            for a,b in zip(arr,arr[1:]):
                h,w=22,19
                p=np.mgrid[-3:h-3,-3:w-3][::-1].transpose(1,2,0)
                t=np.clip((p-a)@(b-a)/np.sum((b-a)**2),0,1)
                mask=np.clip(1.52-np.linalg.norm(p-a-t[:,:,None]*(b-a),axis=2),0,1)
                pix=im[y-3:y+h-3,X-3:X+w-3]
                pix+=mask[:,:,None]*([68,88,91]-pix)
def crop(arr):
    m=arr[:,:,3]>.015
    y,x=np.where(m)
    return arr[y.min():y.max()+1,x.min():x.max()+1].copy()
def downsample(raw,n=2):
    h,w=raw.shape[:2]
    h=h//n*n;w=w//n*n
    p=raw[:h,:w].copy()
    p[:,:,:3]*=p[:,:,3:4]*255
    return p.reshape(h//n,n,w//n,n,4).mean(axis=(1,3))
def mount(im,p,X,Y,scale=1,shadow=None):
    h,w=p.shape[:2]
    if shadow is not None:
        cx=X;cy=shadow
        y,x=np.ogrid[:im.shape[0],:im.shape[1]]
        sh=np.exp(-((x-cx)/(.42*w))**2-((y-cy)/(9*scale))**2)
        sh2=np.exp(-((x-cx)/(.49*w))**2-((y-cy)/(18*scale))**2)
        im*=1-.18*sh[:,:,None]-.085*sh2[:,:,None]
    x=round(X-w/2);y=round(Y-h)
    print('bounds',x,y,w,h)
    assert x>=0 and y>=0 and x+w<=im.shape[1] and y+h<=im.shape[0]
    im[y:y+h,x:x+w]=p[:,:,:3]+(1-p[:,:,3:4])*im[y:y+h,x:x+w]
def make(H,camera,draw,read,save,shot,pose):
    def png(n):return read('tmp/'+n+'.png',True)[::-1]
    y,x=np.mgrid[:1100,:1600]
    haze=np.exp(-((x-800)/1000)**2-((y-345)/570)**2)
    im=np.array([231,230,214])+haze[:,:,None]*[18,19,23]
    im-=np.exp(-((y-672)/35)**2)[:,:,None]*[5,6,5]
    im[727:]=np.array([200,216,209])+haze[727:,:,None]*[5,9,4]+(y[727:,:,None]-727)*[.055,.046,.040]
    im[726:728]*=.915
    # top
    pics=[]
    for j,angle in enumerate([0,90,180,42]):
        camera(angle,0,(0,0,H/2),1.612,1060,1344)
        draw('turn'+str(j))
        pics.append(downsample(crop(png('turn'+str(j)))))
    gap=(1600-sum(p.shape[1] for p in pics))/5
    print('gap',gap)
    left=gap
    for p in pics:
        w=p.shape[1]
        mount(im,p,left+w/2,665,1.47,666)
        left+=w+gap
    for i,(n,f,a,h) in enumerate([('run',5,19,7),('pass',5,12,10),('kick',5,55,8),('slide',11,-32,13),('sprint',10,-48,17),('cheer',12,24,6)]):
        X=1600*(i+.5)/6
        shot(n,f,a,h,530,580,.949,'pose'+n)
        p=downsample(crop(png('pose'+n)))
        mount(im,p,X,1025-(275-p.shape[0])*.39,.85,1024)
        text(im,X,1049,n.upper())
    save(im[::-1],'out/sheet.png')
    # A 50 mm perspective camera at a downward slant
    field=np.ones((360,1040,3))*[126,175,113]
    for i,(n,f,a) in enumerate([('run',5,30),('idle',10,-43),('sprint',2,135),('kick',5,20),('pass',3,78),('cheer',9,-24),('slide',7,180),('draw',4,49)]):
        pose(n,f)
        from mathutils import Vector
        import bpy
        cam=bpy.context.scene.camera
        camera(a,37,(0,0,.73),1,320,360)
        cam.data.type='PERSP';cam.data.lens=50
        cam.location=Vector((0,0,.73))+cam.rotation_euler.to_matrix()@Vector((0,0,8+i))
        draw('far'+str(i))
        p=crop(png('far'+str(i)))
        fieldX=80+i*125
        mount(field,downsample(p,1),fieldX,243 if i%2 else 162,.5,243 if i%2 else 162)
    save(field[::-1],'tmp/distance.png')
