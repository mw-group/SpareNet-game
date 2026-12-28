from rig import *
def skin(p,weights):
    joints=np.zeros((len(p),4),int);w=np.zeros_like(joints,float)
    for i,d in enumerate(weights):
        for k,(b,v) in enumerate(d.items()):joints[i,k]=names.index(b);w[i,k]=v
    x=np.column_stack([p,np.ones(len(p))*1000])
    def calc(key,f):
        M=(pose(key,f)@inv)[:,:3]
        return np.einsum('nvij,nv,nj->ni',M[joints],w,x)
    return calc
def check(P,F,tags,weights,crosscheck):
    from collections import Counter,defaultdict
    calc=skin(P,weights)
    tally=Counter();worst=defaultdict(lambda:(0,'',0));counts=Counter()
    for act,a in acts.items():
        peaks=Counter()
        for fr in range(frames(a)):
            p=calc(act,fr)
            c=Counter('/'.join(sorted((tags[a],tags[b]))) for a,b in crosscheck(p))
            peaks |= c;tally.update(c);counts.update(c.keys())
            for k,v in c.items():worst[k]=max(worst[k],(v,act,fr))
        print(act,peaks.most_common(8))
    print('CONTACTS',len(worst))
    for k,v in tally.most_common():print(k,v,counts[k],worst[k])
    return worst
sequence={'idle':(0,18,44),'walk':(4,12,20),'run':(0,4,10),'knead':(10,16,29),'carry':(3,20,45),'carry-run':(0,4,9),'aim':(4,9,22),'throw':(4,7,10),'throw-big':(4,23,36),'hit':(1,7,12),'fall-back':(5,10,20),'fall-front':(4,10,17),'up':(1,10,20),'up-front':(1,10,17),'dizzy':(5,13,28),'dodge':(1,6,14),'slide':(0,9,17),'glad':(6,18,53),'glad-2':(6,15,34),'sad':(11,27,53),'sad-2':(13,24,32)}
