from study import *
hero=GL('out/sw-moves-plumb');cord=GL('out/sw-line-moves')
bms=[hero.mesh(0)];cms=[cord.mesh(i) for i in range(2)];shared=tex(hero)
def final_scene(n,t):
    return scene(hero,bms,shared,'plumb-'+n,t)+scene(cord,cms,shared,'plumb-'+n,t)
if __name__=='__main__':
    for i in range(3):study(list(clips)[3*i:3*i+3],sys.argv[1]+str(i),final_scene)
