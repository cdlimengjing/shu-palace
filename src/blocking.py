# No bystander in the principal gate's axis. Market trade is on the city side of the water.
def market_people():
 group('19a｜南岸早市')
 def lane(name,x,y,a,v,role='pass',prop='',woman=False,colors=(4,6,2),hat=None,s=1,age=.33,quality=0,gaze=0):
  action(name,(x,y),'lane',a,1,139,v,role,prop,woman,*colors,hat,s,age,quality,143+len(castlist),gaze,1.123 if v>.94 else .958)
 lane('挑菜入市',46.729,-244.724,-89.34,1.071,'porter','pole',False,(3,6,18),'band',1.039,.43,2,-.318)
 lane('青衫伞客',35.364,-246.16,90.72,1.006,'robe','umbrella',False,(20,25,1),'cap',1.002,.298,2,.461)
 lane('蒸饼摊主',46.38,-248.89,174,0,'stall','',True,(11,1,6),'woman',.929,.394,2,-.294)
 lane('买早食的行人',44.97,-247.173,38,0,'custom','breakfast',False,(8,22,1),'band',1.012,.551,1,.363)
 lane('果摊主人',39.806,-248.692,-171,0,'stall','',False,(4,18,7),'bun',.982,.64,1,-.288)
 lane('问价',39.731,-247.082,9,0,'custom','pear',True,(26,3,22),'woman',.917,.41,1,.256)
 lane('携包归家',39.014,-243.644,-87.35,.987,'pass','satchel',False,(15,14,1),'cap',1.09,.24,1,-.318)
 lane('并肩而行',39.45,-245.084,-90.5,.973,'pass','',True,(9,13,17),'woman',.946,.312,1,.256)
 lane('过客',32.611,-244.46,90,.938,'pass','parcel',False,(14,1,7),'bun',1.018,.38,1,-.42)
 lane('挑柴人',30.61,-244.462,-91.3,1.147,'porter','pole',False,(2,15,13),'straw',.974,.44)
 lane('布店伙计',34.437,-248.577,173,0,'stall','',False,(17,3,26),'band',1.034,.14)
 lane('挑拣货物',32.276,-247.091,-29,0,'custom','',False,(6,3,15),'straw',1.072,.62)
 lane('买菜',30.48,-247.07,17,0,'custom','parcel',True,(10,13,12),'woman',.962,.302)
 lane('街边攀谈',26.482,-247.128,-11,0,'custom','',False,(17,1,13),'cap',.973,.315)
 lane('卖食',25.7,-248.87,176,0,'stall','',False,(24,1,4),'band',.93,.728)
 for j in range(7):
  lane('路人',27.839-j*3.31,-243.46-(j%3)*.13,-89.1,.848+.031*j,'pass',['','umbrella','','parcel','satchel','','umbrella'][j],j in (2,6),[(11,4,3),(15,2,7),(8,6,15),(13,14,1)][j%4],None,.916+.024*(j%5),.19+j*.067)
 for j in range(6):
  lane('前往东街',22.876-j*3.119,-245.4-(j%3)*.442,89.02,.955-.027*j,'pass',['umbrella','','parcel','','umbrella',''][j],j in (0,3),[(14,4,3),(7,2,17),(13,4,16)][j%3],None,.94+.034*(j%4),.19+j*.056)
 for j in range(5):
  lane('府前沿街',-21.043-j*5.21,-245.343+(j%3)*.974,92.01,1.026,'pass',['','umbrella','satchel','','parcel'][j],j in (1,4),[(4,6,2),(14,3,7),(1,6,3)][j%3],None,.922+.041*(j%3),.31)
market_people()
group('19b｜三桥与仪门')
def bridge_people():
 # Court staff use the side bridges; the middle passage stays open. Motions continue over the cut.
 for i,(x,y,s,v,c,a,p) in enumerate([(17.09,-230.73,1.017,.973,7,.387,'parcel'),(17.23,-233.156,.978,.929,22,.236,''),(18.95,-217.43,.963,-.966,8,.497,'umbrella'),(-17.148,-230.395,.943,.899,18,.23,''),(-18.56,-231.041,1.02,.942,14,.45,'')]):
  action('侧桥通行',(x,y),'bridge',180 if v>0 else 0,241,480,abs(v),'service',p,False,c,25,22,'keeper',s,a,1 if i<3 else 0,i,.23)
 for sign in (-1,1):
  action('门侧值守',(sign*7.381,-196.128),.005,sign*-12,341,485,0,'uniform','',False,19,24,22,'keeper',1.027,.293,1,sign+4,-sign*.228)
  action('通报',(sign*10.713,-178.934),.005,sign*-32,350,486,0,'service','',False,21,15,7,'cap',1,.272,0,sign+2,-sign*.16)
 action('侧廊移步',(-4.813,-190.471),.005,96.36,356,483,.921,'service','parcel',False,22,24,18,'keeper',.969,.314,1,12,.213)
bridge_people()
group('19c｜殿前朝服')
def palace_people():
 for s in [-1,1]:
  action('门内值守',(s*3.962,-84.709),.033,-s*7,481,627,0,'uniform','',False,19,24,22,'keeper',1.02,.342,1,4+s,s*.229)
  action('引班',(s*6.319,-81.355),.033,-s*23,481,627,0,'service','',False,25,1,6,'cap',.951,.238,1,94+s,-s*.173)
  action('殿前就位',(s*11.38,-37.916),.033,-s*162,479,770,.775,'uniform','',False,21 if s<0 else 19,24,1,'official',1.013,.448,0,15+s,-s*.262)
  action('阶前值守',(s*8.413,-24.602),.033,-s*12,479,768,0,'uniform','',False,19,24,22,'keeper',1.047,.331,1,20+s,s*.292)
  action('廊庑恭候',(s*5.517,-13.92),3.36,-s*26,480,870,0,'service','',False,15,22,21,'cap',.979,.219,1,25+s,s*.369)
  action('阶下听差',(s*25.713,-25.406),.033,-s*44,485,772,0,'service','',False,21,15,22,'cap',.982,.341,0,49+s,-s*.349)
 action('自西庑来',(-27.679,-37.948),.033,81,622,772,.949,'service','parcel',False,25,17,3,'keeper',.983,.492,1,17,.37)
 action('随行',(-29.878,-38.791),.033,81,622,772,.951,'service','',False,14,24,17,'cap',.942,.142,1,18,.076)
 action('捧卷过廊',(-15.252,-14.269),3.36,90,767,864,.867,'service','parcel',False,20,25,18,'cap',.997,.391,2,17,.14)
 action('殿内侍立',(-2.31,1.042),3.36,152,860,1008,0,'service','',False,21,24,15,'cap',.958,.304,1,66,.26)
 action('殿内候茶',(2.183,-.983),3.36,-7.2,857,942,.508,'service','tray',False,25,4,22,'cap',.967,.201,1,67,-.14)
palace_people()
group('19d｜东苑水榭')
def pond_people():
 action('过桥归榭',(147.143,149.268),'pond',180,1042,1251,.982,'service','umbrella',True,10,13,15,'woman',.942,.234,2,199,-.218,1.011)
 action('后随侍女',(146.816,147.887),'pond',180,1097,1251,.973,'service','tray',True,8,4,6,'woman',.964,.176,2,208,-.127,.953)
 action('榭下奉茶',(152.764,167.026),.001,-44,1008,1251,0,'service','tray',True,13,11,18,'woman',.943,.302,1,311,.32)
 action('候茶',(159.069,165.801),.001,-76,1008,1251,0,'service','',False,20,1,14,'cap',1.013,.38,1,379,.27)
 action('临水停步',(159.208,164.422),.001,-100,1006,1141,.578,'robe','',True,10,13,1,'woman',.936,.261,1,412,.417,.756)
pond_people()
