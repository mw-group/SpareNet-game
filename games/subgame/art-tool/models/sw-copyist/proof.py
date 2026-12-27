"""Unlit reference rasteriser. Triangles, bilinear filtering, supersampling. Also reads final glTF."""
import os,sys,struct,json,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from surface import *
def draw(model,size,angle=0,el=4,bg=188,scale=0,aa=2,cen=None,sil=False,dist=None):
    points,faces,tex,img=model
    w,h=size;W,H=w*aa,h*aa
    if cen is None:cen=v(0,.10,.846)
    # orthographic except distance tests
    cam=(points-cen)@yaw(angle)@pitch(-el)
    k=aa*scale if scale else .91*H/1.74
    view=cam[:,[0,2]]*(-k)
    if dist:view/=1-cam[:,1:2]/dist
    view+=v(W/2,H/2)
    tri=view[faces]
    lo=np.maximum(0,np.floor(tri.min(1)).astype(int));hi=np.minimum([W,H],np.ceil(tri.max(1)).astype(int))
    image=np.full((H,W),bg,np.uint8)
    zbuf=np.full((H,W),-100.)
    e=tri[:,1]-tri[:,0];f=tri[:,2]-tri[:,0]
    det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    depth=cam[:,1][faces]
    good=np.nonzero((abs(det)>.00001)&(hi>lo).all(1))[0]
    # Evaluate small screens in batches so each film strip uses a single pass
    span=hi-lo
    cost=np.prod(span[good],axis=1)
    cuts=np.r_[0,np.flatnonzero(np.diff(np.cumsum(cost)//220000))+1,len(good)]
    for l,r in zip(cuts,cuts[1:]):
        if l==r:continue
        steps=cost[l:r]
        i=np.repeat(good[l:r],steps)
        pix=np.arange(len(i))-np.repeat(np.cumsum(steps)-steps,steps)
        x=lo[i,0]+pix%span[i,0];y=lo[i,1]+pix//span[i,0]
        xx=x+.5-tri[i,0,0];yy=y+.5-tri[i,0,1]
        a=(xx*f[i,1]-yy*f[i,0])/det[i];b=(yy*e[i,0]-xx*e[i,1])/det[i]
        ok=(a>=-1.e-7)&(b>=-1.e-7)&(a+b<=1.0000001)
        x=x[ok];y=y[ok]
        if sil:
            image[y,x]=8
            continue
        u=a[ok];v0=b[ok];i=i[ok]
        bar=np.stack((1-u-v0,u,v0),axis=-1)
        z=np.einsum('ij,ij->i',depth[i],bar)
        np.maximum.at(zbuf,(y,x),z)
        ok=z==zbuf[y,x]
        st=np.einsum('ijk,ij->ik',tex[i[ok]],bar[ok])*1024-.5
        ix,iy=st.astype(int).T
        dx=st[:,0]-ix;dy=st[:,1]-iy
        image[y[ok],x[ok]]=(img[iy,ix]*(1-dx)+img[iy,ix+1]*dx)*(1-dy)+(img[iy+1,ix]*(1-dx)+img[iy+1,ix+1]*dx)*dy
    return Image.fromarray(image).resize((w,h),Image.Resampling.LANCZOS)
def base():
    import ink
    m=build()
    tex=ink.atlas(m)
    return m,tex
def model(m,tex,f=None,sheet=False):
    vs=[];fs=[];uv=[];t=0
    for a in m[:2 if sheet else 1]:
        p=a.verts if f is None else f.skin(a)
        vs.append(p);fs.append(a.faces+t);uv.append(a.atlas);t+=len(p)
    return np.concatenate(vs),np.concatenate(fs),np.concatenate(uv),tex
def angles(p,name):
    strip=Image.new('L',(1640,1280))
    for i,a in enumerate([0,48,90,142,180,-125,-80,-34]):
        strip.paste(draw(p,(410,640),a,4,[199,176,162,193,200,12,236,125][i]),(410*(i%4),640*(i//4)))
    strip.save('tmp/'+name+'.png')
if __name__=='__main__' and len(sys.argv)==1:angles(model(*base()),'fitting')
def bounds(p,a,e):
    v=p[0]@yaw(a)@pitch(-e)
    w=v[:,[0,2]]
    return ((v.min(0)+v.max(0))/2)@pitch(e)@yaw(-a),np.ptp(w,axis=0)
def grey_outline(img,c,z,h,c0):
    # 1.80 m reference, height includes the crown and sole
    side=[(0,0),(28,4),(44,19),(48,54),(38,91),(27,107),(34,124),(97,143),(126,161),(140,218),(145,275),(158,317),(168,393),(177,439),(169,477),(158,472),(149,442),(140,453),(135,429),(139,406),(118,342),(112,302),(98,267),(82,226),(75,321),(89,396),(93,438),(97,513),(84,614),(83,661),(92,709),(88,750),(79,814),(78,862),(110,886),(110,900),(54,900),(45,891),(45,858),(27,746),(26,683),(19,639),(13,557),(0,469)]
    outline=side+[(-x,y) for x,y in side[::-1]]
    layer=Image.new('L',(int(h*.44*4),int(h*4)+8),0)
    pen=ImageDraw.Draw(layer)
    pen.line([(layer.width/2+4*h*x/900,3+4*h*y/900) for x,y in outline],fill=255,width=6 if h>100 else 4,joint='curve')
    mask=layer.resize((layer.width//4,layer.height//4),Image.Resampling.LANCZOS)
    img.paste(c0,(round(c-mask.width/2),int(z-h)-1,round(c-mask.width/2)+mask.width,int(z-h)-1+mask.height),mask)
def sheetfile():
    from filecheck import File
    from motion import challenge,stress,lengths
    data=File()
    # A compact plate in four registers. All views derive from the embedded JPEG.
    W,H=1600,3440
    out=Image.new('L',(W,H),196);pen=ImageDraw.Draw(out)
    def label(x,y,s,size=16,c=47,align='left',letter=2):
        font=ImageFont.load_default(size=size)
        dx=[font.getlength(t)+letter for t in s]
        if align=='center':x-=(sum(dx)-letter)/2
        if align=='right':x-=sum(dx)-letter
        for d,t in zip(dx,s):
            pen.text((round(x),y),t,font=font,anchor='lm',fill=c)
            x+=d
    def block(x,y,w,h,c):pen.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def bar(y,title,sub,h=48):
        block(0,y,1600,h,39)
        label(30,y+h//2,title,18,237,letter=2)
        label(1570,y+h//2,sub,15,210,'right',1)
    def studio(model,x,y,w,h,bg,a,e=4,ppm=None,aa=2,sil=False,pad=24):
        center,span=bounds(model,a,e)
        k=min((w-pad)/span[0],(h-pad)/span[1],ppm or 10000)
        out.paste(draw(model,(w,h),a,e,bg,k,aa,center,sil),(x,y))
    block(0,0,1600,81,28)
    label(34,39,'THE COPYIST',37,246,letter=4)
    label(1569,40,'THE GREAT PILLAR     /     1.70 M     /     INK ON PAPER',17,216,'right',2)
    rest=data.model()
    for i,(a,tit) in enumerate(zip([0,90,180,-39],['FRONT','PROFILE','BACK','THREE QUARTERS'])):
        studio(rest,i*400,81,400,610,203,a,4,315,3,pad=17)
        block(i*400,691,400,41,203)
        label(200+400*i,699,tit,15,49,'center')
    print('Turnaround',flush=True)
    bar(732,'VALUE STUDY','FRONT    /    1.80 M FIGURE    /    BACK')
    for j,bg in enumerate([0,128,247]):
        x=[0,533,1067][j];c=[189,237,64][j];mc=[140,195,144][j]
        block(x,780,534,500,bg)
        for d,y,h,offset,w in [(3,797,314,150,220),(10,1143,106,58,80)]:
            for s,ang in [(-1,0),(1,180)]:
                out.paste(draw(rest,(w,h),ang,0,bg,443/d,3,v(0,0,.90),False,d),(x+267+s*offset-w//2,y))
            grey_outline(out,x+267,y+h//2+.9*443/d,1.80*443/d,mc)
            label(x+267,y+h+9,str(d)+' M',14,c,'center')
        block(x+27,1137,478,1,[31,145,225][j])
    bar(1280,'SILHOUETTE','FRONT    /    45°    /    90°    /    135°    /    BACK    /    SEATED')
    block(0,1328,1600,339,219)
    for j,a in enumerate([0,45,90,135,180,38]):
        p=rest if j<5 else data.model('writes',18)
        studio(p,266*j,1328,268,339,219,a,3 if j<5 else 20,167 if j<5 else 187,2,True)
    bar(1667,'RANGE OF MOTION','CONTROL POSES     /     SAME SKIN AND WEIGHTS')
    for j,(n,t,a,e) in enumerate(zip(stress,['DRAW BACK','SWEEP   /   2.2 M','RAISE','STRIKE','DRY','KNEEL'],[38,73,26,48,51,-54],[4,12,6,7,5,8])):
        p=data.model(n,frame=challenge(n));x=[0,533,1066][j%3];y=1715+355*(j//3)
        studio(p,x,y,534,314,185 if j<3 else 197,a,e,pad=22)
        block(x,y+314,534,41,185 if j<3 else 197)
        label(x+267,y+322,t,15,52,'center',2)
    print('Values and range',flush=True)
    for j,(name,d) in enumerate(lengths.items()):
        y=2425+329*j
        sub=['4.0 S     /     120 FRAMES','1.2 S     /     36 FRAMES     /     1.5 M/S','3.2 S     /     96 FRAMES'][j]
        bar(y,name.upper(),sub)
        bg=[204,185,207][j]
        block(0,y+48,1600,281,bg)
        for i in range(10):
            t=round(d*i/10)
            p=data.model(name,t);a=[59,66,36][j];e=[2,2,24][j]
            cen=[v(0,.185,.973),v(0,.19,.826),v(0,.18,.54)][j]
            view=(p[0]-cen)@yaw(a)@pitch(-e)
            k=[115,121,100][j]
            if np.abs(view[:,0]).max()*k>77:
                k=min(k,151/np.ptp(view[:,0]))
                cen+=(view[:,0].min()+view[:,0].max())*.5*yaw(a)@X
            out.paste(draw(p,(160,246),a,e,bg,k,3,cen),(160*i,y+50))
            label(i*160+80,y+303,f'{t:02d}',13,67,'center',1)
        print('Strip',name,flush=True)
    block(0,3412,1600,28,28)
    label(35,3424,'SW-COPYIST',12,230)
    label(1565,3424,'30 FPS    /    UNLIT    /    1024 PX',12,211,'right')
    out.save('out/sheet.png')
if __name__=='__main__' and 'final' in sys.argv:sheetfile()
