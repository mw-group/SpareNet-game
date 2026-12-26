from view import *
from motion import *
gl=Asset('out/sw-moves-maul.glb')
model=parts(gl)
def get(n,t):return gl.pose('maul-'+n,t)
def points(f):return [skin(m,gl.names,f) for m in gl.geo]
def sequence(n,ts,views,tag,w=196,h=229):
    fs=[get(n,t) for t in ts]
    strip([points(f) for f in fs],model,views,w=w,h=h).save('tmp/'+tag+n+'.png')
if __name__=='__main__':
    for n,d in durations.items():
        sequence(n,np.linspace(0,d,12),[project(90),project(0),project(145,11)],'3')
        st,en=hits[n]
        sequence(n,np.linspace(st-.07 if st>.07 else 0,en+.05,12),[project(125,15)],'hit',166,185)
    strip([points(get('heavy',0))],model,[project(a,0) for a in [0,90,180,143]],columns=1,w=470,h=540).save('tmp/ready.png')
