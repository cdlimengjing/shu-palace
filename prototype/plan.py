from PIL import Image,ImageDraw,ImageFont
I=Image.new('RGB',(3520,3090),'#f6f3eb')
D=ImageDraw.Draw(I)
ink='#1c3836';b='#825635';red='#8a3926';muted='#495e59';fn='C:/Windows/Fonts/'
def text(x,y,t,size,fill=ink,f='msyh.ttc',a='lt'):
 D.text((x,y),t,font=ImageFont.truetype(fn+f,size),fill=fill,anchor=a)
text(110,83,'成都蜀王府',108,ink,'STKAITI.TTF');text(710,132,'万历二十八年  /  建筑总平面',45,muted)
text(3390,137,'成都府    ·    约 1600 年',36,muted,a='rt')
D.line((112,235,3408,235),fill=ink,width=4)
I.paste(Image.open('survey.png').convert('RGB'),(110,276))
groups=[('正南至正北',[(0,-222,'金水河三桥'),(0,-187,'棂星门与端礼门'),(0,-91,'承运门'),(0,0,'承运殿'),(0,89,'圜殿'),(0,164,'存心殿'),(0,240,'寝殿'),(0,435,'广智门')]),('两翼与城垣',[(155,170,'东苑回池与水榭'),(160,-135,'宗庙院落'),(-271,-127,'社稷坛'),(-240,58,'遵义门'),(240,58,'体仁门'),(-240,278,'宫城西垣'),(321,305,'外萧墙')])]
def dot(x,y,n):
 D.ellipse((x-31,y-31,x+31,y+31),fill=red,outline='#ffefc8',width=3)
 text(x,y-1,f'{n:02}',30,'#fff7e7','arialbd.ttf','mm')
off=2620;cy=323;n=1
for name,records in groups:
 text(off,cy,name,54,ink,'msyhbd.ttc');cy+=101
 for x,y,t in records:
  dot(1310+3*x,2016-3*y,n)
  dot(off+30,cy+27,n)
  text(off+99,cy+8,t,40,ink)
  n+=1;cy+=101
 cy+=46
D.line((off,cy,3380,cy),fill=ink,width=2);cy+=55
for num,txt in enumerate(['图面向北。编号对应工程中的建筑，','位置取自同一场景的正交俯视图。','','两重城垣、南北中轴与水苑形态','参考地方志和考古资料。各院的','间距、配殿与街坊属创作推演。']):
 text(off,cy,txt,37,muted);cy+=61
cy+=47
D.line((off,cy,3380,cy),fill=ink,width=2);cy+=80
text(off,cy,'模型比例尺',35,muted)
cy+=102
for i in range(4):
 D.rectangle((off+i*75,cy,off+i*75+75,cy+20),fill=ink if i%2==0 else '#f6f3eb',outline=ink,width=2)
for i,t in [(0,'0'),(2,'50'),(4,'100 m')]:text(off+i*75,cy+50,t,31,a='mt')
D.polygon([(3254,cy-33),(3214,cy+85),(3254,cy+57),(3294,cy+85)],fill=ink)
text(3254,cy-87,'北',36,ink,a='mt')
text(110,3020,'SHU  PRINCELY  RESIDENCE      /      CHENGDU      ·      ORTHOGRAPHIC  PLAN',26,muted,'arial.ttf')
text(3400,3017,'历史场景推演图，仅供理解影片空间关系。',30,muted,a='rt')
I.save('Shu-Plan.png',compress_level=6)

