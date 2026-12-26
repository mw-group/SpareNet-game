"""Contact sheet. The three props are temporary rigid children of gripR."""
from show import *
from roll import output,tools
ink=(235,233,223);sub=(155,179,191);gold=(235,183,112)
page=(19,29,39);bg=(30,43,55);rule=(55,72,83)
S=3
def make_sheet(src):
    doc=Image.new('RGB',(1600*S,1648*S),page)
    d=ImageDraw.Draw(doc)
    def type_at(x,y,label,size=15,fill=ink,anchor='lm',strong=False):
        font=ImageFont.load_default(size=round(size*S))
        d.text((round(x*S),round(y*S)),label,fill,font=font,anchor=anchor,stroke_width=round(size*S*.016) if strong else 0)
    def line(xa,ya,xb,yb,col=rule,width=1):
        d.line((xa*S,ya*S,xb*S,yb*S),fill=col,width=width*S)
    def rect(x,y,w,h,col):
        d.rectangle((x*S,y*S,(x+w)*S-1,(y+h)*S-1),fill=col)
    def place(obs,view,x,y,w,h,base,zoom,color):
        # Constant ground line. Fit the weapon at every azimuth, including the pommel.
        P=np.vstack([p for p,*_ in obs])@view.T
        lo=P.min(0);hi=P.max(0)
        mag=min((w-10)/(hi[0]-lo[0]),(base-5)/max(.01,-lo[1]),(h-base-4)/max(.01,hi[1]),zoom)
        im=render(obs,view,w*S,h*S,zoom=mag*S,bg=color,border=.03,ss=1,base=base/h,floor=False)
        doc.paste(im,(x*S,y*S))
    def prop(n,x,y,w,h):
        tool=tools[n];P,W,F,U=tool.meshes[0]
        # Broad face to camera, point to screen right
        Q=np.column_stack([P[:,1],P[:,0] if n=='great' else -P[:,2],P[:,2] if n=='great' else P[:,0]])
        Q[:,0]-=(Q[:,0].min()+Q[:,0].max())/2
        place([(Q,F,U,tex(tool))],camera(180,4),x,y,w,h,h//2,260,page)
    type_at(34,40,'Long weapon rolls',36,strong=True)
    type_at(1564,39,'30 FPS      /      0.62 s      /      3.60 m',19,anchor='rm',fill=gold,strong=True)
    line(34,74,1564,74)
    f=src.pose('great-roll',0);obs=layers(src,f,tools['great'])
    rect(32,94,1536,282,bg)
    for j,(az,label) in enumerate([(0,'FRONT'),(90,'SIDE'),(180,'BACK'),(134,'REAR  3/4')]):
        x=32+[0,327,749,1080][j];w=[327,422,331,456][j]
        place(obs,camera(az,0),x,94,w,254,243,142,bg)
        type_at(x+w/2,356,label,13,sub,anchor='mm',strong=True)
    for idx,n in enumerate(names):
        label=n+'-roll'
        at=394+idx*416
        type_at(34,at+24,f'0{idx+1}',17,fill=gold,strong=True)
        type_at(77,at+23,label,28,strong=True)
        prop(n,1286,at-4,281,56)
        type_at(263,at+25,['Great sword','Maul','Polearm'][idx],17,fill=sub)
        line(32,at+53,1567,at+53)
        times=np.linspace(0,18.6,12)
        poses=[layers(src,src.pose(label,t),tools[n]) for t in times]
        for i,t in enumerate(times):
            x=32+i*128
            type_at(x+64,at+76,'%03d ms'%round(t*1000/30),14,fill=ink if i in (0,11) else sub,anchor='mm')
            line(x+64,at+89,x+64,at+94,gold)
        for r,(az,el,base,mag,cap) in enumerate([(-85,4,137,93,'SIDE'),(180,8,129,83,'REAR')]):
            y=at+95+r*151
            for i,obs in enumerate(poses):
                x=32+i*128
                color=bg if i%2==0 else (33,47,60)
                place(obs,camera(az,el),x,y,128,150,base,mag,color)
            line(32,y+150,1567,y+150,rule)
            tag=Image.new('RGB',(94*S,24*S),page)
            ImageDraw.Draw(tag).text((47*S,12*S),cap,font=ImageFont.load_default(size=13*S),anchor='mm',fill=sub,stroke_width=1)
            doc.paste(tag.transpose(Image.Transpose.ROTATE_90),(5*S,(y+28)*S))
    doc.resize((1600,1648),Image.Resampling.LANCZOS).save('out/sheet.png')
if __name__=='__main__':make_sheet(File(output))
