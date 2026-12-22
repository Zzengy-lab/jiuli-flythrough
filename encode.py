from pathlib import Path
import time,subprocess as sp,hashlib,json,os
d=Path('frames');root=Path('stage');(root/'联播').mkdir(parents=True,exist_ok=True)
segments=[(1511,1810),(2060,2340),(2556,2672),(2788,3571)]
selected=[n for a,b in segments for n in range(a,b+1)]
assert len(selected)==1482
(root/'剪辑帧段_本轮.json').write_text(json.dumps(dict(fps=60,segments=segments,first_frame=1,inclusive=True,total=len(selected),duration=len(selected)/60),indent=2))
targets=[root/'联播/Jiuli.mp4',root/'重点修改_正常速度.mp4']
cmd=['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-f','image2pipe','-framerate','60','-c:v','png','-threads','3','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-threads','6','-preset','fast','-crf','16','-g','60','-movflags','+faststart','-y']
data=json.load(open(d/'run.json'));hs={}
pp=[sp.Popen(cmd+[str(p.with_suffix('.part.mp4'))],stdin=sp.PIPE) for p in targets]
try:
 for i in range(1,3572):
  p=d/f'{i:04}.png';m=p.with_suffix('.json')
  for j in range(2):
   if m.exists() and m.stat().st_size>140:break
   time.sleep(.2)
  r=json.load(open(m));x=p.read_bytes()
  assert i==r['frame'] and r['version']==data['version'] and hashlib.sha256(x).hexdigest()==r['sha256']
  hs[p.name]=r['sha256'];pp[0].stdin.write(x)
  if i in selected:pp[1].stdin.write(x)
  if i%300==0:print(i,flush=True)
finally:
 for proc in pp:proc.stdin.close()
assert all(p.wait()==0 for p in pp) and len(hs)==3571
for p in targets:os.replace(p.with_suffix('.part.mp4'),p)
Path('manifest.json').write_text(json.dumps(dict(version=data['version'],sha256=hs),indent=2))
print('Encoded',len(hs),len(selected),flush=True)
