from PIL import Image
a=Image.new('RGB',(1536,1024),'#d6d5d2')
for i in range(6):
 b=Image.open(f'tmp/ref{i}.png');a.paste(b,(i%3*512,i//3*512),b)
a.save('tmp/reference.png')
