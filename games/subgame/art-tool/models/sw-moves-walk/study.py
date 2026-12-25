import sys
from steps import *
from film import Game
gl=Game()
def study(n,dt=.2):
    T=period[n]
    items={}
    def log(key,value):items.setdefault(key,[]).append((float(value),round(float(t),3)))
    for t in np.arange(0,T,dt):
        f=pose(n,t)
        for k,z in f.errors.items():log(k,z*1000)
        for k,s in sides.items():
            b=f.rot('fore'+k)@rest['fore'+k][1]
            a=f.rot('hand'+k)@rest['hand'+k][1]
            log('wrist'+k,degrees(acos(np.clip(a[:,0]@b[:,0],-1,1))))
            log('twist'+k,angle(a.T@b))
            log('knee'+k,f.angles['leg'+k])
            log('elbow'+k,f.angles['arm'+k])
            log('ankle'+k,angle(f.rot('foot'+k).T@f.rot('shin'+k)))
            log('shin'+k,f.pos('foot'+k)[2]*1000)
        log('handL-Z1',f.pos('gripL')[2]-f.pos('head')[2])
        log('spread',(f.pos('footR')-f.pos('footL'))[0])
        log('tip',f.tip()[2])
        p,sw=gl.points(f);log('floor',p[:,2].min()*1000)
        for k in sides:
            wt=gl.meshes[0][1][:,gl.names.index('foot'+k)]+gl.meshes[0][1][:,gl.names.index('toe'+k)]
            if f.plant[k]:log('stanceZ',p[wt>.8,2].min()*1000)
            else:log('airZ',p[wt>.8,2].min()*1000)
    print(n)
    for k,x in items.items():
        print(k,*['%.3f @%.2f'%val for val in [min(x),max(x)]])
if __name__=='__main__':
    for n in (sys.argv[1:] or period):study(n)
