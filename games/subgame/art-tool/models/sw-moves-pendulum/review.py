from film import *
from dance import *
def preview(n,t):
    f=controls(n,t)
    for k in ref.names:
        if k not in f.d:f.d[k]=(O,I)
    return [ref.points(f,0),f.pos('gripR')+pend.mesh[0]['POSITION']@(f.rot('gripR')@C@ref.R['gripR']).T]
pend=Asset('refs/sw-pendulum.glb')
def review(run,gl=None):
    if gl:a=gl
    else:
        a=Asset('refs/sw-body.glb')
        a.jpg=open('tmp/atlas.jpg','rb').read()
        a.mesh[1]=pend.mesh[0]
        a.mesh[1]['TEXCOORD_0']=np.load('tmp/weapon_uv.npy').astype('f')
    for n,T in clips.items():
        frames=sequence(a,'pendulum-'+n) if gl else [preview(n,t) for t in np.linspace(0,T,12)]
        out=Image.new('RGB',(12*218,4*244),(36,41,49))
        for i,(r,h) in enumerate([(-90,0),(0,2),(143,11),(180,90)]):
            im=strip(a,frames,cam(r,h),218,240,ss=2,fit=False)
            out.paste(im,(0,244*i))
        out.save('tmp/'+run+'-'+n+'.jpg',quality=95)
        out.resize((1680,626),Image.Resampling.LANCZOS).save('tmp/'+run+'s-'+n+'.jpg',quality=93)
if __name__=='__main__':review(sys.argv[1],Asset('out/sw-moves-pendulum.glb') if len(sys.argv)>2 else None)
