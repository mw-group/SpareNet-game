from bake import *
from look import *
hm=human.mesh(0);wm=[weapon.mesh(i) for i in (1,2)]
ti=tex(human);tj=tex(weapon)
def preview(n,t):
    f=pose(n,t);p,d,s=flight(n,t,f)
    w,_=lineworld(p,d,s)
    return scene_raw(human,humans(f),[hm],ti)+scene_raw(weapon,w,wm,tj)
def scene_raw(gl,w,ms,im):
    return [(gl.skin(w,m),m[1],m[2],im) for m in ms]
def study(names,tag,source=preview,width=255):
    height=int(width*1.04);page=Image.new('RGB',(width*12,3*len(names)*height),'#26343c')
    for i,n in enumerate(names):
        for j,t in enumerate(np.linspace(0,clips[n][0],12)):
            pieces=source(n,t)
            for a,cam in enumerate([camera(-90,0),camera(180,3),camera(-37,12)]):
                hgt=1.15 if n in ['heavy','light3'] else .905
                allp=np.concatenate([p[0] for p in pieces])@cam.T
                xmin,ymin=allp[:,:2].min(0);xmax,ymax=allp[:,:2].max(0)
                view=cam.T@v(.5*(xmin+xmax),.5*(ymin+ymax),0)
                scale=min((width-12)/(xmax-xmin),(height-17)/(ymax-ymin),height*.504)
                el=render(pieces,width,height,scale,cam,view,3)
                pos=(j*width,(3*i+a)*height)
                page.paste(el,pos,el)
                dr=ImageDraw.Draw(page)
                if j==0:dr.text((6,pos[1]+4),n,'#dfb77c',font=ImageFont.load_default(size=13))
                dr.line((pos[0],pos[1],pos[0]+width,pos[1]),'#60717d')
                dr.text((pos[0]+width-42,pos[1]+5),f'{t:.2f}',fill='#fcba5f' if clips[n][1]<=t<=clips[n][2] else '#899cac',font=ImageFont.load_default(size=12))
    page.save('tmp/'+tag+'.png')
    page.resize((1560,round(1560*page.height/page.width)),Image.Resampling.LANCZOS).save('tmp/'+tag+'s.png')
if __name__=='__main__':
 for i in range(3):study(list(clips)[3*i:3*i+3],sys.argv[1]+str(i))
