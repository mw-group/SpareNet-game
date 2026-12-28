from PIL import Image
a=Image.new('RGBA',(1640,410*3),'#33596d')
for i,n in enumerate(['road0','road1','road2','roadHole','post','light']):
    for j in range(4):
        p=Image.open('tmp/out_'+n+'_test'+str(j)+'.png').convert('RGBA')
        if i<4:p=p.crop((0,154,410,256))
        a.alpha_composite(p,(410*j,102*i if i<4 else 410*(i-3)))
a.resize((1312,984)).save('tmp/orthos.png')
