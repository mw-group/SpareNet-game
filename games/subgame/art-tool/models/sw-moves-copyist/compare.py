from playback import *
for j,group in enumerate([['notice','line','stroke','stroke2'],['dries','full','looks-up','hurt'],['open','killed','rise','die','hurries']]):
    im=Image.new('L',(1550,432*len(group)),248)
    for i,n in enumerate(group):
        a=Image.open('tmp/'+sys.argv[1]+'-'+n+'.png')
        im.paste(a.resize((1550,426),Image.Resampling.LANCZOS),(0,432*i))
    im.save('tmp/'+sys.argv[1]+'group'+str(j)+'.png')
