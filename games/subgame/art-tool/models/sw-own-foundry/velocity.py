from choreography import *
def velocity(i):
    tips=[];side=[]
    for t in np.arange(0,ends[i],.005):
        f=actions[i](t)
        tips.append(f.pos('gripR')+mount(f)@[v(0,1.3,0),v(0,-.45,0),v(0,1.45,0),v(0,.4,.13)][i])
        side.append(f.pos('gripL'))
    ts=np.arange(0,ends[i],.005)[1:]
    for P in [tips]+([side] if i==3 else []):
        V=np.diff(P,axis=0)*200
        print(names[i],[(round(float(t),3),round(float(norm(a)),1)) for t,a in zip(ts,V) if hits[i][0]-.095<t<hits[i][1]+(.25 if P is side else .005)][::2])
        seg=[(norm(a),t) for t,a in zip(ts,V) if stops[i][1]<t<hits[i][1]+.001]
        print('peak',max(seg))
if __name__=='__main__':
    for i in range(4):velocity(i)
