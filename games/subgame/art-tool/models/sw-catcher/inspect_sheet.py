from PIL import Image
def montage(files,cols,w,h,path='tmp/inspect.png'):
    sheet=Image.new("RGB",(w*cols,h*((len(files)+cols-1)//cols)),(139,136,130))
    for i,f in enumerate(files):
        a=Image.open('tmp/'+f+'.png');a.thumbnail((w,h))
        sheet.paste(a,(i%cols*w+(w-a.width)//2,i//cols*h+(h-a.height)//2),a)
    sheet.save(path)
if __name__=='__main__':
    montage([n+k for k in ('','2') for n in ('reach','hug','leap','look','prone')]+['walk'+str(i) for i in (0,1,3,5,7)]+['idle0','idle4','walkup0','idleup0','high'],5,345,382)
