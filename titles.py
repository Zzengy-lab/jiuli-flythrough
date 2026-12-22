from PIL import Image, ImageDraw,ImageFont,ImageFilter
from math import *
from pathlib import Path
import json
gold='#ffda85';ink='#fffcef'
cards=[]
def plate(order,i,ts,te,title,sub,side='L'):
 im=Image.new('RGBA',(2560,1440));d=ImageDraw.Draw(im)
 x=128 if side=='L' else 2560-135-155-len(title)*100;y=1128
 if i==8:x,y=125,108
 if side=="R":x=min(x,2410-173-max(99*len(title),98+18*len(sub)))
 def ln(*pairs,width=4,c=gold):
  d.line([(x+round(a*1.32),y+round(b*1.32)) for a,b in pairs],fill=c,width=width,joint='curve')
 def oval(l,t,r,b,w=3,col=gold):
  d.ellipse((x+int(l*1.32),y+int(t*1.32),x+int(r*1.32),y+int(b*1.32)),outline=col,width=w)
 def wave(y):
  ln(*[(j,y+sin(j*.155)*2.35) for j in range(6,93)],width=3)
 if i in (1,8):
  ln((2,88),(98,88));ln((10,85),(10,13),(35,23),(35,83));ln((90,85),(90,13),(65,23),(65,83))
  for a in [18,82]:ln((a,19),(a,78),width=2)
  for v in range(27,80,8):ln((35,v),(65,v),width=3)
  if i==8:oval(40,3,60,23);wave(96)
 if i==2:
  ln((6,82),(6,38),(28,30),(28,24),(72,24),(72,30),(94,38),(94,82));ln((2,82),(98,82))
  ln((26,80),(26,39),(74,39),(74,80))
  for a in range(32,74,9):ln((a,43),(a,78),width=2)
  ln((12,48),(20,45));ln((88,48),(80,45));ln((13,62),(20,60));ln((87,62),(80,60));ln((20,89),(80,89))
 if i==3:
  oval(19,14,81,76);ln((19,45),(80,45),width=3);ln((50,14),(50,76),width=3)
  for s in [-1,1]:ln(*[(50+s*(21-8*cos(j*pi/20)),45+21*sin(j*pi/20)) for j in range(-10,11)],width=3)
  ln((8,84),(92,84))
 if i==4:
  for k in [0,8,16]:
   d.rounded_rectangle((x+6+1.32*k,y+33+1.32*k,x+126-1.32*k,y+107-1.32*k),radius=37-1.32*k,outline=gold,width=4)
  ln((48,26),(48,41));ln((53,26),(53,41))
 if i==5:
  ln((9,76),(9,34),(30,21),(70,21),(91,34),(91,76));ln((19,73),(19,40),(81,40),(81,73))
  for a in [31,69]:ln((a,44),(a,71),width=3)
  ln((22,93),(43,58),(57,58),(78,93));ln((30,82),(70,82));ln((37,72),(63,72))
 if i==6:
  ln((2,84),(98,84));ln((10,84),(10,35),(40,35),(40,84));ln((40,84),(40,16),(71,16),(71,84));ln((71,39),(91,39),(91,84))
  for a in [18,29,48,59,79]:
   for b in range(45,81,12):ln((a,b),(a+5,b),width=4)
 if i==7:
  oval(35,19,65,49);wave(58);wave(70);wave(82)
  ln((7,51),(21,43),(38,51),width=3);ln((62,51),(84,37),(95,44),width=3)
 if i==9:
  ln((3,86),(97,86));ln((35,82),(35,72),(65,72),(65,82))
  for x0 in [6,72]:
   ln((x0,83),(x0,21),(x0+22,21),(x0+22,83))
   for a in (14,20,30,68,72):ln((x0-2,a),(x0+24,a),width=3)
   ln((x0+5,67),(x0+5,43),*[(x0+11-6*cos(j*pi/18),43-6*sin(j*pi/18)) for j in range(19)],(x0+17,67),width=2)
  ln((37,63),(37,34),(47,39),(53,39),(63,34),(63,63),width=2)
 if i==10:
  oval(8,17,92,46);ln((8,32),(8,77),(92,77),(92,32))
  for j in range(14,90,9):ln((j,48),(j,76),width=2)
  ln((3,84),(97,84))
 if i==11:
  for k in (0,12):
   ln((8+k,83),(8+k,56),*[(50-(42-k)*cos(j*pi/28),56-(42-k)*sin(j*pi/28)) for j in range(29)],(92-k,83))
  ln((23,93),(45,56),(56,56),(77,93));ln((37,73),(63,73))
 if i==12:
  for j in [59,70,81]:wave(j)
  oval(61,23,77,39);ln((9,51),(41,33),(29,23),(46,13),(65,21));ln((42,34),(59,51))
 if i==13:
  ln((7,82),(92,82));ln((10,82),(10,31),(65,31),(65,80));ln((6,30),(39,12),(69,30))
  for j in [18,34,50]:
   for k in [45,60]:ln((j,k),(j+6,k),width=6)
  oval(70,33,96,62);ln((83,62),(83,81))
 if i==14:
  ln((6,75),(49,75),(49,43),(9,43),(9,75));ln((4,37),(58,37));ln((15,57),(42,57));ln((49,73),(88,52),(88,77));oval(51,69,57,75);ln((3,83),(97,83))
 if i==15:
  oval(63,12,85,34);ln((8,53),(32,31),(56,53),(56,80),(8,80),(8,53));ln((56,52),(69,41),(93,58),(93,80),(56,80));ln((23,80),(23,61),(37,61),(37,80));wave(90)
 if i==18:
  oval(42,56,58,72,3)
  ln((4,84),(96,84))
  for a in [-1,1]:
   def wing(*pts):ln(*[(50+a*xx,yy) for xx,yy in pts],width=3)
   wing((13,78),(30,78),(43,65),(48,46),(38,47),(35,31),(26,20),(21,23),(16,14),(8,19),(6,44),(14,55),(14,67),(9,74),(13,78))
   wing((7,44),(16,14));wing((11,46),(26,20));wing((17,48),(35,31))
   wing((42,65),(23,51),(38,47));wing((34,74),(19,60),(39,63))
 if i==17:
  ln((7,50),(93,50),(84,69),(67,81),(33,81),(16,69),(7,50));ln((28,87),(72,87))
  ln((48,48),(89,9));ln((57,48),(95,15))
  for a in [19,32,45]:ln(*[(a+3*sin(j*.24),39-j) for j in range(23)],width=3)
 if i==16:
  for j in [26,39]:oval(21,j-11,79,j+11)
  ln((21,24),(21,63),(79,63),(79,24))
  for j in range(29,78,8):ln((j,48),(j,63),width=2)
  wave(75);wave(85)
 d.line((x+149,y+18,x+149,y+119),fill=gold,width=2)
 tx=x+173
 def text(a,b,s,size,font,c):d.text((a,b),s,font=ImageFont.truetype(font,size),fill=c,anchor='lt')
 for j,ch in enumerate(title):text(tx+j*99,y+7+(3 if j%2 else 0),ch,107,'MaShanZheng-Regular.ttf',ink)
 text(tx+5,y+111,'%02d'%order if i!=8 else '1896',25,'MaShanZheng-Regular.ttf',gold)
 start=tx+(62 if i!=8 else 88);d.line((start-13,y+121,start+20,y+121),gold,2)
 for ch in sub:
  text(start+36,y+112,ch,21,'MaShanZheng-Regular.ttf',ink)
  start+=18 if ch!=' ' else 10
 if i==8:
  for j,ch in enumerate('西南交通大学'):text(x+178+j*55,y+157,ch,37,'MaShanZheng-Regular.ttf',ink)
 mask=im.getchannel('A')
 result=Image.new('RGBA',im.size,(10,27,38,0))
 result.putalpha(mask.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(25)).point(lambda a:min(157,int(a*2.65))))
 shadow=Image.new('RGBA',im.size,(0,9,16,0));shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(4)).point(lambda a:min(225,int(a*1.65))))
 result.alpha_composite(shadow,(1,4));result.alpha_composite(im)
 file='plates/%02d.png'%order;result.save(file);cards.append([ts,te,file])
Path('plates').mkdir(exist_ok=True)

from timeline import *
for j,((k,i,n,sub,*_), (a,b,path)) in enumerate(zip(stops,json.loads(Path('title_times.json').read_text()))):
 plate(j+1,i,a,b,n,sub,'R' if i in [2,6,11,15] else 'L')
assert len(cards)==18
Path('cards.json').write_text(json.dumps(cards))
