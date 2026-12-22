from pathlib import Path
import sys,subprocess,hashlib,json
def digest():
 names=['world.json','plus.json','clear.json']+[f'mesh/{i}.npz' for i in range(170)]
 return {n:hashlib.sha256(Path(n).read_bytes()).hexdigest() for n in names}
h=digest()
subprocess.run([sys.executable,'survey.py'],check=True)
h2=digest()
assert h==h2,[n for n in h if h[n]!=h2[n]]
print('Two runs byte identical',len(h))
Path('rebuild-proof.json').write_text(json.dumps(dict(files_checked=len(h),changed=[],before=h,after=h2),indent=2))
