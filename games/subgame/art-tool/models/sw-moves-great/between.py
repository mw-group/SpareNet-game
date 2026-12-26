"""Supplemental subframe and path review, using only the published file."""
from pictures import *
def examine(gl):
    report=[];maxerr=0;minbody=10;minsteel=10;peaks={}
    im=Image.new('RGB',(1380,1050),(24,33,41));D=ImageDraw.Draw(im)
    for i,n in enumerate(names):
        name='great-'+n;ts=gl.clips[name][0]
        T=dur[n];tm=(ts[:-1]+ts[1:])*.5
        if n in ('guard','idle','guard-walk','toss'):continue
        fs=[gl.pose(name,t) for t in tm]
        err=max(norm(f.pos('gripL')-f.pos('gripR')+.24*blade(f)[:,1]) for t,f in zip(tm,fs) if n not in ('kill','backstab') or t<.149 or t>T-.25)
        maxerr=max(maxerr,float(err));print(n,'midpoint grip %.3f mm'%(err*1000))
        minbody=min(minbody,min(skin(body,f)[:,2].min() for f in fs))
        minsteel=min(minsteel,min(steelmin(f) for f in fs))
        if n in names[:9]:
            lo,hi=hits[n]
            t=np.arange(0,T,.005);fs=[gl.pose(name,u) for u in t]
            pts=np.array([tip(f) for f in fs])
            speed=np.linalg.norm(np.diff(pts,axis=0),axis=1)*200
            apex=float(t[speed.argmax()]+.0025)
            if n in names[:7]:
                peaks[n]=round(apex,4)
                print(n,'fastest',apex,'target',lo,hi)
            x0=460*(i%3);y0=350*(i//3)
            D.text((x0+8,y0+8),name,fill='#f6dc9b',font=ImageFont.load_default(18))
            if n in ['heavy','fall-hit','light3','kill','backstab']:
                points=pts[:,[1,2]]
            else:points=pts[:,[0,1]]
            coords=points*[71,-71]+[x0+(100 if n in ['heavy','fall-hit','light3','kill','backstab'] else 228),y0+257]
            for j,(a,b) in enumerate(zip(coords,coords[1:])):
                active=lo-.006<=t[j]<=hi+.006
                D.line([tuple(a),tuple(b)],(255,165,76) if active else (75,145,155),3 if active else 1)
                if j%10==0:D.ellipse((*list(a-2),*list(a+2)),fill='#f9ebe0')
    assert all(hits[n][0] <= t <= hits[n][1] for n,t in peaks.items())
    im.save('tmp/arcs.png')
    print('max grip',maxerr,'floor',minbody,minsteel)
    return f"The largest two-hand socket error sampled halfway between keys was {maxerr*1000:.2f} mm. The lowest body vertex at those samples was {minbody*1000:.1f} mm. Tip speed peaked within all seven hit windows, at "+', '.join(f"{t:.4f} s" for t in peaks.values())+" respectively."
if __name__=='__main__':
    print(examine(File('out/sw-moves-great.glb')))
