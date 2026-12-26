from inspect_mesh import *
def errs(f):
    q=pose(P,f)
    hs=cross(q)
    cc=Counter()
    for i,j in hs:
        def part(v):
            i=ix[v]
            return m.tag[i]+('R' if i>=1020 else 'L')+str(int(m.v[i][2]//100))
        cc[tuple(sorted((part(E[i,0]),part(F[j,0]))))]+=1
    print(len(hs),' '.join('/'.join(k)+'='+str(v) for k,v in cc.most_common()))
if __name__=='__main__':
    for f in [motion.idle(0),motion.idle(50)]+[motion.walk(t) for t in range(0,36,5)]:
        errs(f)
    for i in [251,252,272,292,939,951,957,1008,1009,1010,1011,1012,1013,1014,1015,124,140,1329,1294]:print(i,m.v[i],m.w[i])
