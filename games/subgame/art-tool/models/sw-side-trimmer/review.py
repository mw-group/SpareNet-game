"""Review the baked file with the reference reader and unlit rasterizer."""
import os,sys
sys.path.insert(0,"refs")
from reader import GLB
from proof import draw,view,raster
from steps import *
from PIL import Image,ImageDraw
from pathlib import Path

TARGET='out/sw-side-trimmer.glb'
def hero(p,a,size,aa=2,eye=(.19,2.90,2.10),focus=(0,.07,.65),zoom=.935):
    # Camera over the shoulder of the 1.8 m hero at y=2.5. Use reciprocal
    # depth for perspective-correct texture sampling.
    look=unit(np.subtract(eye,focus))
    right=unit(np.cross(Z,look))
    up=np.cross(look,right)
    q=(p-eye)@np.stack([right,-up,-look]).T
    q[:,2]=1/q[:,2]
    q[:,:2]*=q[:,2,None]*size[1]*zoom*2
    q[:,:2]=(q[:,:2]+np.array(size)/2)*aa
    res=(size[0]*aa,size[1]*aa)
    x,y,j,w=raster(q,a.F,res)
    w*=q[a.F[j],2]
    w/=w.sum(1,keepdims=True)
    xy=np.einsum('ni,nij->nj',w,a.UV[j])-.5
    i,l=np.floor(xy).astype(int).T
    fx,fy=(xy%1).T
    tex=a.atlas
    light=(tex[l,i]*(1-fx)+tex[l,i+1]*fx)*(1-fy)+(tex[l+1,i]*(1-fx)+tex[l+1,i+1]*fx)*fy
    pixels=np.zeros((res[1],res[0],4),'uint8')
    pixels[y,x,:3]=np.clip(light[:,None],0,255)
    pixels[y,x,3]=255
    return Image.fromarray(pixels).resize(size,Image.Resampling.LANCZOS)
def silhouette(im):
    m=im.getchannel('A')
    shape=Image.new('RGBA',im.size,(0,0,0,255))
    shape.putalpha(m)
    return shape

def strips(a,get,tag):
    for name,d in ACTIONS.items():
        w,h=222,328
        im=Image.new('RGB',(12*w,4*h),(203,200,191))
        pen=ImageDraw.Draw(im)
        for i in range(12):
            p=get(name,i*DURATION/12.)
            for j in range(4):
                x,y=i*w,j*h
                if j==0:
                    tile=front=draw(p,a.F,a.UV,a.atlas,(w,h),(0,0),228,(0,.04,.64),2)
                    pen.line((x,y+310,x+w,y+310),(154,153,149))
                if j==1:
                    pen.rectangle((x,y,x+w,y+h),(185,181,173))
                    tile=draw(p,a.F,a.UV,a.atlas,(w,h),(90,0),228,(0,.229,.64),2)
                    pen.line((x,y+310,x+w,y+310),(154,153,149))
                if j==2:tile=hero(p,a,(w,h))
                if j==3:
                    pen.rectangle((x,y,x+w,y+h),(236,233,225))
                    tile=silhouette(front)
                im.paste(tile,(x,y),tile)
        file='tmp/'+tag+'-'+name+'.png'
        im.save(file)
        print(file,flush=True)
if __name__=='__main__':
    if 'draft' in sys.argv:
        import preview
        strips(preview.a,lambda n,t:preview.skin(pose(t,ACTIONS[n])),sys.argv[1])
    else:
        a=GLB(TARGET)
        strips(a,a.pose,sys.argv[1])
