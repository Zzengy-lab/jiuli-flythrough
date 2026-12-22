import json,wave,csv
from pathlib import Path
import numpy as np
def fr(k):return round(3600*k/124)
def sec(k):return fr(k)/60
cuts=[fr(i) for i in [31, 43, 50, 66, 96]]
N=fr(123)
# beat, glyph, Chinese name, subtitle, map position
stops=[(0, 9, '南门', 'SOUTH GATE', 1118, 1122), (3, 18, '聚与散', 'JU YU SAN', 1118, 1053), (8, 1, '零号教学楼', 'BUILDING ZERO', 1118, 923), (17, 2, '茅以升图书馆', 'MAO YISHENG LIBRARY', 1117, 750), (27, 3, '篮球场', 'BASKETBALL COURTS', 1085, 630), (31, 10, '大学生会堂', 'STUDENT AUDITORIUM', 1279, 1097), (37, 11, '隧道实验室', 'TUNNEL LAB', 1350, 842), (43, 5, '轨道交通实验室', 'RAIL TRANSIT LAB', 1187, 243), (52, 4, '九里田径场', 'JIULI STADIUM', 1340, 454), (66, 12, '游泳池', 'SWIMMING POOL', 1192, 406), (71, 6, '眷诚斋', 'JUANCHENG ZHAI', 1058, 365), (76, 17, '三食堂', 'DINING HALL 3', 968, 373), (82, 13, '北园', 'BEIYUAN', 513, 560), (88, 14, '西门', 'WEST GATE', 480, 914), (92, 15, '南园', 'NANYUAN', 607, 1053), (96, 16, '明诚堂', 'MINGCHENG HALL', 953, 777), (102, 7, '镜湖', 'JING LAKE', 789, 944), (116, 8, '九里校区', 'JIULI CAMPUS', 1326, 1305)]
markers={k:n for k,i,n,*_ in stops}
markers.update({2:'接近校名石',5:'雕塑正面',10:'中庭仰望',13:'擦过西翼',20:'图书馆前铜像',24:'图书馆屋脊',35:'会堂转向',41:'加速越过实验楼',47:'实验室南立面',50:'转场至田径场',56:'进弯',60:'主重拍 · 压弯',64:'拉高出弯',73:'穿越眷诚斋楼间',80:'向西拉升',85:'北园转向',87:'沿交大路南下',94:'回望湖岸',100:'明诚堂转向',106:'贴水',110:'起升',114:'回望',118:'全景减速',119:'全景停稳'})
if __name__=='__main__':
 Path('timing.json').write_text(json.dumps(sorted([(sec(i),v) for i,v in markers.items()]+[(1.5,'穿过南门双柱'),(3.5,'掠过《聚与散》')]),ensure_ascii=False),encoding='utf8')
 with open('beats.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['影片秒数','Blender 帧','原曲参考秒数（待校准）','距田径场重拍拍数','镜头标记','剪切'])
  for i in range(123):w.writerow([round(sec(i),4),fr(i)+1,round(sec(i)+96*60/124-sec(60),4),i-60,markers.get(i,''),'切镜' if fr(i) in cuts else ''])
 rate=48000;sig=np.zeros(N*800);x=np.arange(int(.14*rate))/rate
 for i in range(123):
  a=round((sec(60)+(i-60)*60/124)*rate);strong=i%4==0
  tap=np.sin(2*np.pi*(1080 if strong else 730)*x)*np.exp(-x*115)*(.22 if strong else .1)
  if strong:tap+=.245*np.sin(2*np.pi*(107*x-185*x*x))*np.exp(-30*x)
  if i==60:tap+=.33*np.sin(2*np.pi*1570*x)*np.exp(-x*40)
  sig[a:a+len(x)]+=tap
 with wave.open('guide.wav','wb') as f:
  f.setparams((1,2,rate,0,'NONE','not compressed'));f.writeframes(np.int16(sig*32767).tobytes())
