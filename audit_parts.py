import json,hashlib,numpy as np
from pathlib import Path
def validate(parts):
 part_names=[p[0] for p in parts]
 assert len(part_names) == len(set(part_names)), 'Duplicate part name'
 assert len(parts)==170 and [p[1] for p in parts]==list(range(len(parts)))
 assert part_names[18]=='14 · 成都远景 / 城市轮廓' and parts[18][2]<450000
 assert part_names[169]=='14 · 成都远景 / 街区硬质地面'
 assert sorted(n for n in part_names if '眷诚斋' in n)==['48 · 眷诚斋 / %02d 号楼'%j for j in range(1,17)]
 assert len([n for n in part_names if 'W街' in n])==1
 hashes={}
 for name,i,count in parts:
  with np.load(f'mesh/{i}.npz') as d:v,f,c=[d[k] for k in 'vfc']
  assert len(f)==count==len(c)>0 and np.isfinite(v).all() and f.min()>=0 and f.max()<len(v),name
  if '眷诚斋' in name:assert max(np.ptp(v,axis=0))<130,name
  h=hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()
  assert h not in hashes,(name,hashes.get(h))
  hashes[h]=name
 print('verified',len(parts),'unique parts;',parts[18],parts[169])
 return hashes
if __name__=='__main__':
 parts=json.load(open('world.json'))['parts']+json.load(open('plus.json'))
 hashes=validate(parts)
 print(hashlib.sha256(json.dumps(hashes).encode()+b''.join(Path(n).read_bytes() for n in ['world.json','plus.json','clear.json'])).hexdigest())
