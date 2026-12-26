from solve import *
def inspect(n,verbose=False):
    previous=None
    turns=[];bad=[];errors={};mins=[];hits1=[];left=[]
    ts=np.unique(np.round(np.r_[np.arange(0,dur[n],1/30),dur[n],hits.get(n,()),[.05] if n=='fall-hit' else []],6))
    for t in ts:
        f=motion(n,t)
        m=skin(body,f);P=f.pos('gripR');M=blade(f)
        sword=(m-P)@M
        col=np.min(np.maximum.reduce([np.abs(sword[:,0])-.011,np.abs(sword[:,2])-.06,.1-sword[:,1],sword[:,1]-1.5]))
        if col<.005:
            ix=np.where((abs(sword[:,0])<.016)&(abs(sword[:,2])<.065)&(sword[:,1]>.095)&(sword[:,1]<1.505))[0]
            hits1.append((round(float(t),3),sorted(set(body['names'][i] for i in body['W'][ix].argmax(1)))))
        if previous and t-previous[0]>.015:
            g=previous[1]
            turns.append(max((angle((f.rot(p).T@f.rot(k)).T@g.rot(p).T@g.rot(k)),k,round(float(t),3)) for k,(p,*_) in bones.items() if p))
        previous=t,f
        for k,q in f.errors.items():
            if k.startswith('leg') and not f.plant[k[-1]]:continue
            if q>.001:errors.setdefault(k,[]).append((round(float(t),3),round(1000*q)))
        mins.append((round(1000*m[:,2].min()),round(1000*steelmin(f)),round(float(t),3)))
        left.append((round(1000*norm(f.pos('gripL')-P-f.dist*M[:,1])),round(float(t),3)))
        if verbose:
            print('%5.3f'%t,'H',np.round(f.pos('hips'),2),'G',np.round(P,2),'tip',np.round(tip(f),2),'ankle YZ',np.round(np.r_[f.pos('footL')[1:],f.pos('footR')[1:]],2),'knee Z',np.round([f.pos('shin'+k)[2] for k in sides],2),mins[-1][:2])
    print(n, 'min',min(mins),min(mins,key=lambda r:r[1]),'delta',max(left),'turn',[(round(a),b,t) for a,b,t in sorted(turns,reverse=True)[:4]])
    print(errors,'blade',hits1)
if __name__=='__main__':
 for n in sys.argv[1:]:
    inspect(n.strip('+'),n.startswith('+'))
