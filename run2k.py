from proxy import *
import hashlib,concurrent.futures
assert size==(2560,1440) and len(cam)==3571 and len(cards)==18
info=json.load(open('version.json'));info.update(renderer=ctx.info['GL_RENDERER'],samples=4,temporal=False)
sha=lambda a:hashlib.sha256(a).hexdigest()
info['inputs']={str(p):sha(p.read_bytes()) for p in [Path('proxy.py'),Path('camera.json'),Path('cards.json'),*sorted(Path('plates').glob('*.png'))]}
v=sha(json.dumps(info,sort_keys=True).encode())
info['version']=v
d=Path('frames');d.mkdir(exist_ok=True)
if (d/'run.json').exists():assert json.load(open(d/'run.json'))==info
else:(d/'run.json').write_text(json.dumps(info,indent=2))
def write(k,raw):
 p=d/f'{k:04}.png';m=p.with_suffix('.json');temp=p.with_suffix('.part')
 im=Image.frombytes('RGB',size,raw);im.save(temp,'PNG',compress_level=1)
 with Image.open(temp) as check:assert check.size==size and check.tobytes()==raw
 h=sha(temp.read_bytes());temp.replace(p);m.write_text(json.dumps(dict(frame=k,version=v,sha256=h)))
def exists(k):
 p=d/f'{k:04}.png';m=p.with_suffix('.json')
 if not m.exists():return False
 meta=json.load(open(m));assert meta['version']==v and meta['frame']==k and sha(p.read_bytes())==meta['sha256']
 return True
start=time.time()
with concurrent.futures.ThreadPoolExecutor(3) as pool:
 jobs=[]
 for k in range(1,3572):
  if exists(k):continue
  jobs.append(pool.submit(write,k,render(k-1,4)))
  if len(jobs)>5:jobs.pop(0).result()
  if k%60==0 or k in [1,3571]:print(k,round(time.time()-start,1),flush=True)
 for job in jobs:job.result()
print('COMPLETE',time.time()-start,flush=True)
