"""Optional real-time proofs from the final GLB. Run python3 -B preview.py."""
from steps import *
from verify import Read
from proof import Image,ImageDraw,ImageFont,draw
def play():
    g=Read('out/sw-side-ladler.glb')
    P=[];T=[];uv=[]
    for p,t,j,w,u in g.meshes:
        T.extend(t[:,::-1]+len(P));P.extend(p);uv.extend(u[t[:,::-1]]*1024)
    T=np.array(T);uv=np.array(uv)
    w,h=360,420
    for speed in ['shuffle','hurries']:
        frames=[]
        actions=[Walk(speed+'-'+d) for d in ['left','right']]
        N=actions[0].T;scale=141 if N==27 else 179
        for t in range(N):
            out=Image.new('L',(2*w,h),190)
            for j,act in enumerate(actions):
                pose=g.pose(act.name,t)
                P=np.vstack([g.deform(pose,i) for i in range(2)])
                body,alpha=draw(P,T,uv,g.tex,0,6,(w,h),186,2,scale,centre=v(0,(210-382)/scale),mask=True)
                plate=Image.new('L',(w,h),186);d=ImageDraw.Draw(plate)
                d.rectangle((0,0,w,37),24)
                d.text((w/2,19),act.name+'     /     '+(' +X' if not j else ' -X'),font=ImageFont.load_default(17),fill=230,anchor='mm')
                d.line((0,389,w,389),fill=106)
                grid=act.speed*N*scale/(5 if N==27 else 4)
                for k in range(-10,11):
                    x=round(w/2+k*grid-t*scale*act.speed)
                    d.line((x,389,x,398),fill=56,width=2)
                    d.line((x+grid*.5,389,x+grid*.5,393),fill=87,width=1)
                plate.paste(body,mask=alpha)
                d.line((w-1,0,w-1,h),68)
                out.paste(plate,(j*w,0))
            frames.append(out)
        frames[0].save('tmp/'+speed+'.gif',save_all=True,append_images=frames[1:],duration=[30,40,30]*(N//3),loop=0,optimize=False)
        print(speed,flush=True)
if __name__=='__main__':play()
