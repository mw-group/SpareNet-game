from strips import *
gl=File('out/sw-own-foundry.glb')
def details(i,ts,views):
 fs=[frame(gl.pose(names[i],t),i,t) for t in ts]
 return stack([strip(fs,a,e,298,297,fit=True) for a,e in views])
if __name__=='__main__':
 for i,ts,views in [(3,[.32,.60,.725,.78,.8,.84],[(90,0),(53,6),(147,14)]),(0,[.205,.25,.36,.62,.695,.78],[(85,40),(177,23)]),(2,[.115,.185,.44,.92,.96,1.2],[(109,0),(26,11)]),(1,[.26,.5,.67,.72,.802,1.07],[(90,2),(146,7)])]:
    details(i,ts,views).save(f'tmp/close{i}.jpg',quality=96)
