from inspect_glb import *
from PIL import Image
def render(n,a,b,w,h,bg=(197,222,223),margin=.94):
    j,obs,tex=read('out/'+n+'.glb')
    return view(obs,a,b,w*2,h*2,np.array(Image.open(io.BytesIO(tex))),bg,margin).resize((w,h),Image.Resampling.LANCZOS)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        ns=sys.argv[1:]
        im=Image.new('RGB',(1560,390*len(ns)))
        for row,n in enumerate(ns):
            for i,(a,b) in enumerate([(0,6),(90,14),(193,34),(25,73)]):im.paste(render(n,a,b,390,390),(i*390,row*390))
        im.save('tmp/rows.png')
    else:
        im=Image.new('RGB',(1600,1170))
        for i,(a,b) in enumerate([(0,0),(159,26)]):im.paste(render('goal',a,b,1600,550),(0,i*550))
        im.crop((0,0,1600,1100)).save('tmp/gate.png')
        im=Image.new('RGB',(1650,834))
        for i,(a,b) in enumerate([(0,0),(89,6),(166,24),(-46,29),(-94,61)]):im.paste(render('lantern',a,b,330,834),(i*330,0))
        im.save('tmp/lamp.png')
