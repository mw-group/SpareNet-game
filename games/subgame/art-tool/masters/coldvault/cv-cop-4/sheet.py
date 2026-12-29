"""Mount the unretouched Cycles renders on a neutral sweep."""
import numpy as np
from PIL import Image, ImageFilter
def back(w,h,top,mid,low,seed):
    y,x=np.mgrid[:h,:w].astype('f');v=y/h
    t=(np.cos(v*np.pi)*.5+.5)[...,None]
    c=np.array(top)*t+np.array(mid)*(1-t)
    g=np.clip((v-.66)/.34,0,1)[...,None]**1.74
    c=c*(1-g)+g*np.array(low)
    c+=np.random.default_rng(seed).normal(0,1.16,(h,w,1))
    return Image.fromarray(c.astype('uint8')).convert('RGBA')
def load(name,h):
    im=Image.open('tmp/'+name+'.png').convert('RGBA')
    return im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS)
def mount(canvas,img,cx,row):
    x=cx-img.width//2
    alpha=np.asarray(img.getchannel('A'))
    by,bx=np.where(alpha>100)
    bottom=by.max()
    mask=np.zeros((img.height,img.width),'uint8')
    yy,xx=np.mgrid[:img.height,:img.width]
    for wide,rise,dy,amp in [(1,.018,0,.21),(.6,.006,.002,.31)]:
        foot=np.max(alpha[max(0,bottom-int(img.height*.035)):bottom+1],axis=0)
        line=Image.fromarray(np.tile(foot,(100,1))).filter(ImageFilter.GaussianBlur(wide*img.height*.043))
        mask=(mask+np.exp(-((yy-bottom-dy*img.height)/(img.height*rise))**2)*np.asarray(line)[0,:]*amp).clip(0,255)
    sha=Image.new('RGBA',img.size,(28,23,22,0));sha.putalpha(Image.fromarray(mask.astype('uint8')))
    canvas.alpha_composite(sha,(x,row));canvas.alpha_composite(img,(x,row))
def go():
    sheet=Image.new('RGB',(1600,3074))
    portraits=back(1600,682,(79,77,76),(161,147,131),(116,106,99),5)
    for k,cx in enumerate([263,804,1341]):
        im=load('portrait'+str(k),682)
        portraits.alpha_composite(im,(cx-im.width//2,0))
    sheet.paste(portraits,(0,0))
    for i,mode in enumerate(['lit','diffuse']):
        bg=back(1200,744,*([((93,101,106),(175,179,180),(144,142,138)),((126,120,117),(195,189,183),(158,150,145))][i]),i)
        for k,cx in enumerate([174,438,706,1033]):
            mount(bg,load(mode+str(k),744),cx,0)
        b=back(400,744,*([((96,82,73),(160,143,127),(104,91,83)),((83,95,104),(142,156,162),(118,130,137))][i]),i)
        b.alpha_composite(load(mode+'4',744))
        sheet.paste(bg,(0,682+744*i));sheet.paste(b,(1200,682+744*i))
    for i in range(2):
        bg=back(1600,452,(95,92,91),(167,162,153),(125,119,115),i+2)
        for k in range(4):
            mount(bg,load('pose'+str(i*4+k),452),200+400*k,0)
        sheet.paste(bg,(0,2170+452*i))
    sheet.save('out/sheet.png')
if __name__=='__main__':go()
