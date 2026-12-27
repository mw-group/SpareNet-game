"""Study the delivered GLBs in flat colour, including an 8 m perspective camera."""
from sheet import *
def reference(board):
    o=Image.new('RGB',(board.width+360,max(board.height,1115)),paper)
    o.paste(board)
    top=0
    for src in ['lowpan','ink-a','sheet']:
        im=Image.open('refs/'+src+'.jpg')
        im.thumbnail((360,min(710,board.height-top)),Image.Resampling.LANCZOS)
        o.paste(im,(board.width,top));top+=im.height
    return o

def pieces(name):
    pos,uv=load(name)
    x=pos[:,:,0].mean(axis=1)
    for which in (x<-.53,(x>-.53)&(x<.48),x>.48):
        yield pos[which],uv[which]

def proof(far=False):
    name='firstcasts'+('-far' if far else '')
    board=Image.new('RGB',(1410,1120),paper)
    views=[(0,7),(90,8),(210,27),(7,89.999),(26,24),(-59,30)]
    for i,view in enumerate(views):
        board.paste(render(name,view,690,346,aa=2),((i%2)*705+8,i//2*365+10))
    reference(board).save('tmp/'+name+'.png')

def study(n):
    pos,uv=list(pieces('firstcasts'))[n]
    board=Image.new('RGB',(1350,1185),paper)
    for i,view in enumerate([(0,3),(35,24),(-33,27),(94,13),(157,31),(0,83)]):
        verts=pos@camera(-np.array(direction(view)))
        mn=verts.min((0,1));mx=verts.max((0,1))
        k=2
        scale=min(642/(mx[0]-mn[0]),365/(mx[1]-mn[1]))
        verts-=(mx+mn)*.5
        verts[:,:,:2]*=scale*k
        verts[:,:,:2]+=[675*k*.5-.5,395*k*.5-.5]
        img=np.full((395*k,675*k,3),paper,dtype='uint8')
        depth=np.full(img.shape[:2],1.e4)
        for v,t in zip(verts,uv):tri(img,depth,v,t)
        board.paste(Image.fromarray(img).resize((675,395),Image.Resampling.LANCZOS),((i%2)*675,i//2*395))
    reference(board).save('tmp/piece'+str(n)+'.png')

def perspective(yaw,pitch,metres,far=False,solid=False):
    w,h,k=540,360,3
    pos,uv=load('firstcasts'+('-far' if far else ''))
    v=(pos-[0,0,.205])@camera(-np.array(direction((yaw,pitch))))
    v[:,:,2]+=metres
    v[:,:,:2]=v[:,:,:2]*(k*1080/(2*tan(radians(25))))/v[:,:,2:]
    v[:,:,:2]+=[w*k*.5-.5,h*k*.5-.5]
    img=np.full((h*k,w*k,3),paper,dtype='uint8')
    depth=np.full((h*k,w*k),1.e4)
    for p,t in zip(v,uv):tri(img,depth,p,t,ortho=False,flat=ink if solid else None)
    return Image.fromarray(img).resize((w,h),Image.Resampling.LANCZOS)

def distance():
    board=Image.new('RGB',(1080,1532),paper)
    for i,view in enumerate([(0,10),(90,10),(0,78),(31,17)]):
        for j in (0,1):
            im=perspective(*view,8,solid=bool(j))
            board.paste(im,(j*540,i*360))
    for i,view in enumerate([(2,8),(31,22),(90,9),(0,60)]):
        for j in (0,1):
            im=perspective(*view,45,j)
            board.paste(im.crop((210,141,330,219)),(i*270+135*j,1440))
    reference(board).save('tmp/eight.png')
    page=Image.new('RGB',(1140,1520),paper)
    draw=ImageDraw.Draw(page)
    title=ImageFont.load_default(size=24)
    label=ImageFont.load_default(size=16)
    draw.text((42,22),'The Low Pan   /   sw-firstcasts   ·   8 m',fill=ink,font=title)
    for i,caption in enumerate(('Front','Side','Overhead','Three-quarter')):
        y=72+i*356
        page.paste(board.crop((0,i*360+10,1080,(i+1)*360-10)),(30,y+11))
        draw.line([(42,y),(1098,y)],fill=(181,170,155))
        draw.text((42,y+10),caption,fill=(90,80,70),font=label)
    page.save('tmp/firstcasts-8m.png')
if __name__=='__main__':
    for name in sys.argv[1:]:
        if name=='near':proof()
        elif name=='far':proof(True)
        elif name=='distance':distance()
        else:study(int(name))
