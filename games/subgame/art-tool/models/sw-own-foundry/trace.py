from choreography import *
def trace(i,start=0,end=2,rate=30):
    func=[ladle,post,globals().get('cutter'),globals().get('axe')][i];wp=File(tools[i]).meshes[0]
    print(names[i],"t / hip y,z / shoulder yz / hands xyz / tool xyz / low / drop, grip error mm / max rot / distance")
    prev=None
    for t in np.arange(start,min(ends[i],end)+.0001,1/rate):
        f=func(round(t,7));Q=mount(f)
        tip=f.pos('gripR')+Q@[v(0,1.30,0),v(0,-.45,0),v(0,1.45,.11),v(0,.4,.13)][i]
        lo=prop(wp,f)[:,2].min()
        turn,n=max((angle((prev.rot(p).T@prev.rot(k)).T@f.rot(p).T@f.rot(k)),k) for k,(p,*_) in bones.items() if p) if prev else (0,'')
        def mm(a):return ' '.join('%4d'%round(x*1000) for x in a)
        print('%5.3f'%t,mm(f.pos('hips')[1:]),'|',mm(f.pos('armR')[1:]),'|',mm(f.pos('gripR')),mm(f.pos('gripL')),'|',mm(tip),mm([lo]),'|',mm(f.errors.get(k,0) for k in ['dropL','dropR','R','L']), '|%3d'%round(turn),n if turn>32 else '',mm([norm(f.pos('gripR')-f.pos('armR')),norm(f.pos('gripL')-f.pos('armL'))]))
        prev=f
if __name__=='__main__':
    trace(int(sys.argv[1]),*map(float,sys.argv[2:]))
