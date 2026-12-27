from PIL import Image,ImageDraw
import glob,sys,os
L=sorted(glob.glob(sys.argv[1]+'/*.png'))
w=int(sys.argv[2]);h=w*9//16;n=3 if len(L)>7 else 2
I=Image.new('RGB',(w*n, (h+17)*((len(L)+n-1)//n)))
for j,p in enumerate(L):
 a=j%n*w;b=j//n*(h+17)
 try:I.paste(Image.open(p).resize((w,h)),(a,b))
 except:pass
 ImageDraw.Draw(I).text((a+8,b+h+1),os.path.basename(p),fill='white')
I.save('grid.jpg',quality=93)
