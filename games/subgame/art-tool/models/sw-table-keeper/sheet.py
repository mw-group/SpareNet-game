"""Release contact sheet. The geometry in every panel is sampled from table in the new file."""
import plates as studio
from keeper import *
import bpy
from math import pi

paper=[224,219,208];ink=[34,40,41];rust=[147,74,42];thin=[155,151,140]
fog=[209,206,196];ivory=[241,237,227];gold=[226,177,122]
def sheet(frames):
    studio.setup()
    studio.scene.display.render_aa='16'
    W,H=1600,3000
    sheet=np.full((H,W,3),paper,'f')
    words=[]
    def text(s,x,y,size,c=ink,align='LEFT',gap=1.12):
        words.append((s,x,y,size,c,align,gap))
    def line(y,left,right):
        sheet[y:y+48]=ink
        text(left,34,y+25,21,ivory)
        text(right,W-34,y+25,18,gold,'RIGHT')
    def put(raw,x,y,factor=1,tint=None):
        h,w,_=raw.shape
        h//=factor;w//=factor
        a=raw[:,:,3:]
        rgb=raw[:,:,:3]*255 if tint is None else np.array(tint)
        def avg(im):
            return im.reshape(h,factor,w,factor,-1).mean((1,3)) if factor!=1 else im
        dest=sheet[y:y+h,x:x+w]
        dest[:]=dest*(1-avg(a))+avg(a*rgb)
    def shadow(x,y,w,h,panels):
        # Soft contact marks on the paper only. No shading on the character.
        panel=sheet[y:y+h,x:x+w]
        for A,B,xc,yc,s,az,el,cen,dist,stage in panels:
            def smudge(p,dx,dy,opacity):
                u,_,z=studio.project(np.array([p]),az,el,cen,dist)[0]
                u=xc-u*s;z=yc-z*s
                dx*=s;dy*=s
                l,r=max(0,int(u-2*dx)),min(w,int(u+2*dx)+1)
                a,b=max(0,int(z-2*dy)),min(h,int(z+2*dy)+1)
                if l>=r or a>=b:return
                j,i=np.mgrid[a:b,l:r]
                panel[a:b,l:r]*=(1-opacity*np.exp(-1.9*(((i-u)/dx)**2+((j-z)/dy)**2)))[:,:,None]
            smudge([0,.20,0],.39,.024+.12*sin(radians(el)),.19)
            smudge([0,.03,0],.18,.014+.05*sin(radians(el)),.22)
            for k in sides:
                heel=A[body.tags=='boot'+k]
                smudge(heel[heel[:,2].argmin()],.095,.014+.024*sin(radians(el)),.24)
            if stage:
                smudge([0,.62,0],.55,.02+.36*sin(radians(el)),.10)
                for x1 in (-.404,.404):
                    for y1 in (.424,.816):
                        smudge([x1,y1,0],.078,.012+.035*sin(radians(el)),.18)
    def render(x,y,w,h,panels,name,ground=True,factor=1,tint=None):
        if ground:shadow(x,y,w,h,panels)
        scaled=[(a,b,u*factor,z*factor,s*factor,*etc) for a,b,u,z,s,*etc in panels]
        out=studio.plate(w*factor,h*factor,scaled,name)
        put(out,x,y,factor,tint)
    def view(t,x,y,sc,az,el=0,center=(0,.44,.43),dist=0,stage=False):
        return (*frames[t],x,y,sc,az,el,np.array(center),dist,stage)

    # Title and two large studies.
    sheet[:102]=ink
    text('THE DOORKEEPER',36,53,48,ivory,gap=1.1)
    text('table',1020,51,38,gold,'RIGHT',1.03)
    sheet[32:70,1057:1059]=[107,112,106]
    text('6.00 S     /     30 FPS     /     IN-PLACE LOOP',1564,53,21,ivory,'RIGHT')
    sheet[102:802,1024:]=[102,112,109]
    render(0,102,1024,700,[view(86,514,328,624,-78,12,(0,.422,.414),5.5,True)],'setting')
    render(1024,102,576,700,[view(47,292,364,1736,33,3,(0,.044,.682))],'portrait',False)
    text('01    /    AT THE TABLE',36,138,18,rust)
    text('F 086',36,768,17)
    text('F 047',1566,138,17,ivory,'RIGHT')
    line(802,'SEATED POSE','UNLIT     /     F 000')
    sheet[850:1264]=fog
    centers=[171,568,964,1373]
    views=[view(0,centers[0],191,387,0,0,(-.06,.4,.43)),
           view(0,centers[1],191,387,-90),
           view(0,centers[2],191,387,180,0,(-.06,.4,.43)),
           view(0,centers[3],191,376,43,4,(0,.36,.43))]
    render(0,850,1600,375,views,'turn',True,2)
    for name,x in zip(('FRONT','SIDE','BACK','THREE QUARTERS'),centers):
        text(name,x,1235,18,ink,'CENTER')
    # One continuous twelve-exposure strip. This tighter crop makes the
    # small movement of the face legible at the same width as the full poses.
    line(1264,'table     /     HEAD AND SHOULDERS','12 SAMPLES     /     0.50 S APART')
    sheet[1312:1506]=paper
    for b in range(2):
        views=[view(15*(j+6*b),160+336*j,88,460,-90,0,(0,.083,.681)) for j in range(6)]
        raw=studio.plate(4032,320,[(a,c,x*2,y*2,s*2,*etc) for a,c,x,y,s,*etc in views],'gaze'+str(b))
        for i in range(6):
            j=i+b*6
            x=20+j*130
            put(raw[:,2*(96+i*336):2*(224+i*336)],x+1,1312,2)
            text('%03d'%(15*j),x+65,1489,17,rust,'CENTER')
    line(1506,'table     /     FULL MOTION','FRONT     /     SIDE     /     ABOVE THE HERO AT 2.5 M')
    for row in range(2):
        y=1554+row*599
        sheet[y:y+599]=fog
        sheet[y+211:y+399]=paper
        sheet[y+563:y+599]=[189,186,174]
        panels=[]
        for i in range(6):
            t=15*(i+row*6);x=150+260*i
            panels.append(view(t,x,105,219,0,0,(-.06,.34,.43)))
            panels.append(view(t,x,305,199,-90,0,(0,.44,.43),0,True))
            az,el,cen,dist=studio.hero_view()
            panels.append(view(t,x-7,457,114,az,el,cen,dist,True))
            text('F %03d'%t,x,y+581,17,ink,'CENTER')
        render(0,y,W,563,panels,'loop'+str(row),True,2)
    line(2752,'RESTING SILHOUETTES     /     NO WARNINGS','GAME VIEW     /     3.5 M')
    sheet[2800:,1216:]=[135,145,141]
    render(0,2800,1216,200,[view(115,135,100,189,0,0,(-.06,.4,.43)),
           view(115,435,100,189,-90),view(115,755,100,189,180,0,(-.06,.4,.43)),
           view(115,1053,100,189,51,0,(0,.39,.43))],'silhouettes',False,2,[0,0,0])
    render(1216,2800,384,200,[view(115,192,99,187,-90,5,(0,.44,.43),3.5,True)],'game',True,2)
    # Blender's built-in type, rendered as a separate mask.
    studio.scene.display.shading.color_type='SINGLE'
    studio.scene.display.shading.single_color=(1,1,1)
    for s,x,y,size,c,align,gap in words:
        cu=bpy.data.curves.new('caption','FONT')
        cu.body=s;cu.align_x=align;cu.align_y='CENTER'
        cu.size=size;cu.space_character=gap
        o=bpy.data.objects.new('caption',cu)
        studio.scene.collection.objects.link(o)
        o.location=(x,0,H-y);o.rotation_euler=(pi/2,0,0)
    alpha=studio.exposure(W,H,'type')[:,:,3:].copy()
    for s,x,y,size,c,align,gap in words:
        a=int(y-size*.53);b=int(y+size*.53)+1
        width=int(size*len(s)*.95)
        l=max(0,x-(width if align!='LEFT' else 3))
        r=min(W,x+(width if align!='RIGHT' else 3))
        mask=alpha[a:b,l:r]
        sheet[a:b,l:r]=sheet[a:b,l:r]*(1-mask)+mask*c
        mask[:]=0
    studio.save(sheet,'out/sheet.png')
