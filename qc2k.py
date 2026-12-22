from pathlib import Path
import json,subprocess as sp,hashlib,numpy as np,sys,io,math
from PIL import Image,ImageDraw,ImageFont
root=Path('stage')
read=lambda p:json.loads(Path(p).read_text(encoding='utf8'))
labels='南门 聚与散 零号教学楼 茅以升图书馆 篮球场 大学生会堂 隧道实验室 轨道交通实验室 九里田径场 游泳池 眷诚斋 三食堂 北园 西门 南园 明诚堂 镜湖 九里校区'.split()
cards=read('cards.json');segments=read(root/'剪辑帧段_本轮.json')['segments']
cardframes=[40,150,296,562,847,956,1146,1310,1743,1961,2090,2239,2440,2612,2712,2840,3077,3490]
extra=[1,91,211,620,1453,1917,2155,2230,2251,2308,2640,2788,3010,3330,3571]
more=sorted(set(extra+cardframes+[a for a,b in segments]+[b for a,b in segments]+[i+j for i in [900,1248,1452,1916,2787] for j in [0,1]]))
def probe(p,ids):
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
 assert len(meta['streams'])==1
 pts=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','packet=pts','-of','json',str(p)]))['packets']
 tt=sorted(int(a['pts']) for a in pts)
 assert len(tt)==len(ids) and tt[0]==0 and tt[1]>0 and len(set(np.diff(tt)))==1
 assert meta['streams'][0]['color_space']=='bt709'
 st=meta['streams'][0]
 assert st['r_frame_rate']==st['avg_frame_rate']=='60/1' and int(st['nb_frames'])==len(ids) and abs(float(st['duration'])-len(ids)/60)<.0001
 assert (st['width'],st['height'],st['codec_name'],st['pix_fmt'])==(2560,1440,'h264','yuv420p')
 sp.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True,stderr=open(p.stem+'_errors.log','wb'))
 assert not Path(p.stem+'_errors.log').stat().st_size
 print('decode OK',p,len(ids),flush=True)
 gray=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(p),'-vf','scale=96:54:flags=area,format=gray','-f','rawvideo','-'])
 g=np.frombuffer(gray,dtype=np.uint8).reshape((-1,54,96));l=g.mean((1,2));assert len(l)==len(ids) and l.min()>10
 checks={i+1:n for i,n in enumerate(ids) if n in more}
 sel='+'.join('eq(n\\,%d)'%(k-1) for k in checks)
 pr=sp.Popen(['ffmpeg','-v','error','-i',str(p),'-vf','select='+sel+',scale=in_color_matrix=bt709,format=rgb24','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE)
 folder=Path(p.stem);folder.mkdir(exist_ok=True)
 errors={}
 for index,n in checks.items():
  im=Image.frombytes('RGB',(2560,1440),pr.stdout.read(2560*1440*3))
  im.save(folder/f'{n}.png',compress_level=1)
  ref=Image.open(f'frames/{n:04}.png')
  err=float(np.abs(np.array(im,dtype='f4')-np.asarray(ref)).mean())
  errors[n]=round(err,4)
 assert pr.wait()==0 and max(errors.values())<12
 stats={k:st[k] for k in 'codec_name width height pix_fmt r_frame_rate avg_frame_rate duration nb_frames color_space'.split()}
 stats.update(pts_step=tt[1],time_base=st['time_base'],file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),decode_errors=0,decoded=len(l),min_frame_luma=float(l.min()),black_frames=int((l<=10).sum()),rgb_MAE=errors)
 return stats,g
def make():
 out={'blend':read('version.json'),'preview':read('frames/run.json')}
 out['full'],g=probe(root/'联播/Jiuli.mp4',list(range(1,3572)))
 ix=[n for a,b in segments for n in range(a,b+1)]
 out['highlights'],h=probe(root/'重点修改_正常速度.mp4',ix)
 delta=np.abs(g[np.array(ix)-1].astype('f4')-h).mean((1,2))
 assert max(delta)<3
 out['max_segment_luma_mae']=float(max(delta))
 out['cards']=[]
 for j,((a,b,f),n,lab) in enumerate(zip(cards,cardframes,labels),1):
  assert a+.43<=(n-1)/60<b-.45
  plate=Image.open(f).convert('RGBA').resize((2560,1440),Image.Resampling.LANCZOS)
  mask=np.array(plate)[:,:,3]>248
  rgb=np.array(plate)[:,:,:3].astype('f4')
  white=(rgb.mean(2)>190)&mask
  fg=np.asarray(Image.open(f'Jiuli/{n}.png'))[white].mean()
  assert fg>180 and white.sum()>300
  out['cards'].append(dict(id=j,landmark=lab,frame=n,start=a,end=min(b,3571/60),mean_bright_text=round(float(fg),3)))
 print('checked all titles',len(out['cards']),flush=True)
 (root/'视频验收_本轮.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
def sheet(name,rows,cols,w,head,sub,thumb,src='Jiuli'):
 h=w*9//16;gap=12;margin=26;ch=44
 canvas=Image.new('RGB',(cols*(w+gap)+2*margin-gap,114+math.ceil(len(rows)/cols)*(h+gap+ch)+14),'#0F2126')
 dr=ImageDraw.Draw(canvas)
 font=lambda size,bold=False:ImageFont.truetype('MaShanZheng-Regular.ttf',size)
 dr.rectangle((margin,24,margin+6,88),fill='#d6b36d')
 dr.text((margin+23,14),head,font=font(36,True),fill='#FEFAEE')
 dr.text((margin+24,68),sub,font=font(20),fill='#b9cec9')
 for i,(n,title) in enumerate(rows):
  y=114+(i//cols)*(h+gap+ch);x=margin+(i%cols)*(w+gap)
  im=Image.open(f'{src}/{n}.png').resize((w,h),Image.Resampling.LANCZOS)
  canvas.paste(im,(x,y));dr.rectangle((x,y+h,x+w-1,y+h+ch-1),fill='#193339')
  dr.text((x+15,y+h+6),title,font=font(21,True),fill='#f8ecce')
  dr.text((x+w-14,y+h+9),f'F {n:04}     {(n-1)/60:05.2f} s',anchor='rt',font=font(18),fill='#b4d5cf')
 canvas.save(root/name,quality=96,subsampling=0)
 canvas.thumbnail((1200,2300));canvas.save(thumb,quality=93)
if __name__=='__main__':
 if 'sheets' not in sys.argv:make()
 rows=[(n,f'{i:02d}   {lab}') for i,(n,lab) in enumerate(zip(cardframes,labels),1)]
 rows+=list(zip([91,2155,2230,2640,2788,3571],['南门过柱','宿舍楼间','门厅与广场','西门转弯','明诚堂切入','全景停稳']))
 sheet('成片抽帧核验_本轮.jpg',rows,3,800,'九里晴昼    /    18 处地标与航线复核','Jiuli.mp4    ·    2560 × 1440    /    60 fps    /    3,571 帧    ·    前六排为地标字卡，末两排为重点机位','contact.jpg')
 cuts=[(n,'片段 %d   %s'%(j,t)) for j,(a,b) in enumerate(segments,1) for n,t in [(a,'起始'),(b,'结束')]]
 sheet('重点片段切点核验_本轮.jpg',cuts,2,640,'重点修改    /    原速节选','四个片段的首尾画面，标注对应的主航线帧号和时间','clips.jpg','重点修改_正常速度')
