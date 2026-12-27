from gestures import *
import gestures
def study(n,step=1):
    prev=None
    print(n,'-- frame | elbow | grip | twist | wrist flex | L reach err | R reach err | legs err | bend angle | max local | hand pitch')
    for t in np.arange(0,durations[n]+.01,step):
        f=getattr(gestures,n)(t)
        for j in list(bones)[-4:]: f.attached(j)
        a,b,c=(f.rot('handL')@rest['handL'][1]).T
        r=f.rot('foreL')@rest['foreL'][1][:,0]
        m=maxturn(f,prev) if prev else (0,'')
        print('%4.1f'%t,*['%4.0f'%q for q in np.r_[f.pos('foreL'),f.pos('gripL')]*100],'%5.0f %3.0f %4.0f %4.0f %4.0f %4.0f %4.0f %s %3.0f'%(f.twist,degrees(acos(min(a@r,1))),1000*f.errors['armL'],1000*f.errors['armR'],1000*max(f.errors['legL'],f.errors['legR']),f.angles['armL'],*m,degrees(atan2(a[2],norm(a[:2])))))
        prev=f
if __name__=='__main__':
    for n in sys.argv[1:] or durations:study(n)
