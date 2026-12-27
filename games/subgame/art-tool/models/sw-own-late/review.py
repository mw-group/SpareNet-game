from preview import *
from motions import *
from collections import Counter,defaultdict
path='out/sw-own-late.glb'
gl=File(path)
sta=sys.argv[1] if len(sys.argv)>1 else '0'
dest='tmp/pass'+sta+'-'
def contacts():
    issues=defaultdict(list)
    for line in open('tmp/hits'):
        n,t,k,y1,y2=line.split()
        issues[n,k].append([float(t),float(y1),float(y2)])
    for (n,k),rows in issues.items():
        print(n,k,' '.join('%.3f-%.3f (%.3f %.3f)'%(a[0,0],a[-1,0],min(a[:,1]),max(a[:,2]))for a in np.split(np.array(rows),np.flatnonzero(np.diff(np.array(rows)[:,0])>.015)+1)))
def bend(f,a,b):
    A=f.rot(a)@rest[a][1];B=f.rot(b)@rest[b][1][:,0]
    return degrees(atan2(-A[:,1]@B,A[:,0]@B))
def joint(f,k):
    p=bones[k][0]
    return f.rot(p).T@f.rot(k) if p else f.rot(k)
def turns(a,b):
    return max((angle(joint(a,k).T@joint(b,k)),k)for k in bones)
plants={PUSH:{'L':[(0,.574),(.71,1.1),(1.252,1.66)],'R':[(0,.07),(.247,.42),(.562,.724),(.86,1.252),(1.532,1.66)]},
        CAST:{k:[(0,1.5)]for k in sides},CUT:{'L':[(0,.2),(.398,.776),(.92,1.)],'R':[(0,.319),(.466,.65),(.795,1.)]}}
def metrics():
    print(gl.names)
    assert gl.tex==body.tex and len(gl.meshes)==1 and set(gl.names)==set(bones)
    assert all(gl.view(i)==body.view(i) for i in range(7))
    assert gl.view(7)==maul.view(1) and body.view(7)==gl.view(7)[:1792]
    assert set(gl.clips)==set(spec) and len(gl.names)==32
    assert not any(k in gl.g for k in ('cameras','extensionsRequired'))
    assert all(s['interpolation']=='LINEAR' for a in gl.g['animations'] for s in a['samplers'])
    assert len(gl.g['images'])==1 and Image.open(io.BytesIO(gl.tex)).size==(1024,1024)
    summary=[]
    for n in spec:
        end=spec[n][0]
        ts=np.unique(np.round(np.r_[gl.clips[n][0],np.arange(0,end,1/180),end],6))
        fs=[gl.pose(n,t)for t in ts]
        assert max(norm(f.pos('root')) for f in fs)<1e-6
        assert len(gl.clips[n][1])==33
        ref=loaded if n==PUSH else ready
        seam=maul.local('maul-ready',0) if n==PUSH else body.local('ready',0)
        assert abs(end-ts[-1])<1.e-6
        for t in [0,end]:
            q=gl.local(n,t)
            for k,(x0,r0) in seam.items():
                x1,r1=q[k]
                assert norm(x0-x1)<1e-6 and min(norm(r0-r1),norm(r0+r1))<1e-6
        err=max(norm(f.pos(k)-ref.pos(k))for f in [fs[0],fs[-1]]for k in ref.d)
        floor=min((float(gl.skin(f)[:,2].min()),float(t)) for f,t in zip(fs,ts))
        wfloor=min((float((m['P']@mount(f).T+f.pos('gripR'))[:,2].min()),float(t))for f,t in zip(fs,ts)for m in props[n].meshes)
        knees=[bend(f,'leg'+k,'shin'+k)for k in sides for f in fs]
        elbows=[bend(f,'arm'+k,'fore'+k)for k in sides for f in fs]
        table={round(t,5):f for t,f in zip(ts,fs)}
        tr=max((*turns(f,table[round(t+1/30,5)]),float(t))for t,f in zip(ts,fs)if round(t+1/30,5)in table)
        slip=0
        for k,windows in plants[n].items():
            for s,e in windows:
                track=np.array([f.pos('foot'+k)+f.rot('foot'+k)@v(0,.19,-.08)+Y*travel(n,t) for t,f in zip(ts,fs)if s-1.e-6<=t<=e+1.e-6])
                slip=max(slip,np.linalg.norm(np.ptp(track,axis=0)))
        print(n,'slip mm %.2f'% (slip*1000),'floor',floor,wfloor,'seam',err,'turn',tr,'bend %.1f %.1f %.1f %.1f'%(min(knees),max(knees),min(elbows),max(elbows)))
        for start,stop in holds[n]:
            f0=gl.pose(n,start)
            print('hold',start,max((round(1000*float(norm(f0.pos(k)-f.pos(k)+(travel(n,start)-travel(n,t))*Y)),3),k) for t,f in zip(ts,fs) if start<=t<=stop for k in bones if k!='root'))
        for t in {PUSH:[.3,.88],CAST:[.5,.9],CUT:[.46,.54]}[n]:
            f=gl.pose(n,t);print(t,'fist',np.round(f.pos('gripR'),5),'tip',np.round(tip(f,spec[n][-1])+Y*travel(n,t),5))
        assert slip<.015 and floor[0]>=-.01 and wfloor[0]>=-.01
        assert min(knees+elbows)>=0 and max(knees+elbows)<=150 and tr[0]<=60
        assert err<.00001
        if n==PUSH:
            assert abs(tip(gl.pose(n,.88),.95)[1]-2.4)<1e-5
            assert abs(wfloor[0]-.03)<.001
        if n==CAST:
            assert norm(gl.pose(n,.5).pos('gripR')-v(.2,.65,1.4))<1e-5
            assert norm(mount(gl.pose(n,.5))[:,1]-Y)<1e-5
        if n==CUT:
            x=tip(gl.pose(n,.46),.38);y=tip(gl.pose(n,.54),.38)
            assert abs(x[1]-.6)<1.e-5 and norm(x-y-.35*Z)<1.e-5
        summary.append(f'| {n} | {end:.2f} | {len(gl.clips[n][0])} | {slip*1000:.2f} | {floor[0]*1000:.1f} | {wfloor[0]*1000:.1f} | {min(knees):.1f}–{max(knees):.1f} | {min(elbows):.1f}–{max(elbows):.1f} | {tr[0]:.1f} |')
    return summary
def strip(n,i):
    duration=spec[n][0]
    w,h=255,268
    s=Image.new('RGB',(6*w,6*(h+23)),(22,31,41))
    ts=np.linspace(0,duration,12)
    samples=[scene(gl,gl.pose(n,t),props[n])for t in ts]
    for layer,(az,el) in enumerate([(90,2),(0,4),(142,13)]):
        for j,(a,t) in enumerate(zip(samples,ts)):
            x=(j%6)*w;y=(2*layer+j//6)*(h+23)
            s.paste(photo(a,az,el,w,h,2,(39,49,61) if j%2 else (36,46,57)),(x,y+23))
            label(s,(x+6,y+5),'%s     %0.3f'%(['PROFILE','FRONT','REAR 3/4'][layer],t),14)
    s.save(dest+str(i)+'.jpg',quality=95)
def traces():
    w,h=492,374
    canvas=Image.new('RGB',(w*3,h*3),'#1e2935')
    for j,n in enumerate(spec):
        ts=gl.clips[n][0];a,b=spec[n][1:3]
        fs=[gl.pose(n,t)for t in ts]
        for i,az in enumerate([90,0,142]):
            M=camera(az,10 if i==2 else 0)
            P=np.array([[f.pos('gripR'),tip(f,spec[n][-1]),f.pos('hips'),f.pos('head'),f.pos('footR'),f.pos('footL')]for f in fs])@M
            scale=min((w-40)/np.ptp(P[:,:,0]),(h-60)/np.ptp(P[:,:,1]))
            pos=(P[:,:,:2]-P[:,:,:2].min((0,1)))*scale+[w*i+20,h*j+35]
            d=ImageDraw.Draw(canvas)
            for k,col in enumerate(['#eca576','#f4e8ab','#6fa09a','#b9c6c8','#995f56','#4a78a4']):
                for t,p,q in zip(ts,pos[:-1,k],pos[1:,k]):
                    d.line([tuple(p),tuple(q)],fill='#fa684b' if k==1 and a<=t<=b else col,width=2 if k<2 else 1)
                for p in pos[::6,k]:d.ellipse((*p-2,*p+2),fill=col)
            label(canvas,(i*w+14,j*h+8),n+'   /   '+str(az),14)
    canvas.save(dest+'traces.png')
if __name__=='__main__':
    contacts()
    rows=metrics()
    if 'check' not in sys.argv:
        for i,n in enumerate(spec):strip(n,i)
        traces()
        if os.path.exists('sheet.py'):
            import sheet
            sheet.finish(gl,rows)
