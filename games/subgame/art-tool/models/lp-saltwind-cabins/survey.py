from PIL import Image,ImageDraw
import sys
def montage():
    dims=[('front',635,159),('back',635,159),('left',425,222),('right',425,222),('below',635,332)]
    res=Image.new('RGB',(1905,1094),'#adbfc6')
    for i,n in enumerate(['clover','pepper','walnut']):
        y=0
        for v,w,h in dims:
            a=Image.open('tmp/in-'+n+'-'+v+'.png').resize((w,h),Image.Resampling.LANCZOS)
            res.paste(a,(i*635+(635-w)//2,y),a)
            y+=h
    res.save('tmp/survey.png')
if __name__=='__main__':montage()
