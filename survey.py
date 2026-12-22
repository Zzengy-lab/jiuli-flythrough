from pathlib import Path
import shapely as sh
import os
os.chdir(Path(__file__).resolve().parent)
src=Path('source/base').resolve(strict=True)
assert src != Path.cwd()
exec(Path('model.py').read_text(encoding='utf8'))
w=json.load(open(src/'world.json',encoding='utf8'));parts=w['parts']+json.load(open(src/'plus.json',encoding='utf8'))
assert len(parts)==126 and [row[1] for row in parts]==list(range(126))
assert len(set(row[0] for row in parts))==126
def modify(k,sel):
 data=np.load(src/'mesh'/f'{k}.npz');v,f,c=[data[n] for n in 'vfc']
 x,y,z=v[f].mean(axis=1).T
 keep=~sel(1118+x*1.08,923-y*1.08,z)
 idx,fc=np.unique(f[keep].flatten(),return_inverse=True)
 np.savez(ROOT/f'{k}.npz',v=v[idx],f=fc.reshape(-1,3).astype('i4'),c=c[keep]);parts[k][2]=int(keep.sum())
def rewrite(k):
 global parts
 prev=parts;parts=parts[:k];save();prev[k]=parts[k];parts=prev
def addtree(x,y,h,k=0):w['trees'].append([x,y,h,k,u(0,6.28)])
def bush(x,y,h=1.28,k=15):addtree(x,y,h,k)
def file(s):return Path(s).read_text(encoding='utf-8-sig')
def clean(zones):w['trees']=[t for t in w['trees'] if not any(a<t[0]<c and b<t[1]<d for a,b,c,d in zones)]
def pv(g,z,c,m=0,h=0):
 for item in sh.get_parts(g):
  if item.geom_type=='Polygon' and item.area>.001:poly(item,z,c,m,h)
def rim(g,z,width,c,m=0):pv(g.difference(g.buffer(-width)),z,c,m)
def vert(g,fn,c,m=0):
 for tr in constrained_delaunay_triangles(g).geoms:
  p=list(tr.exterior.coords)[:3]
  if tr.exterior.is_ccw:p.reverse()
  tri(*[fn(x,y) for x,y in p],c,m)
def slab(g,x,y,d,col,side):
 for a in [-1,1]:vert(g,lambda l,z:(x+l,y+a*d/2,z),col)
 for item in sh.get_parts(g):
  for b in [item.exterior,*item.interiors]:
   for (l,z),(r,Z) in zip(b.coords,b.coords[1:]):quad((x+l,y-d/2,z),(x+l,y+d/2,z),(x+r,y+d/2,Z),(x+r,y-d/2,Z),side)

import shutil
# Regenerate the six separate south gate letters from the bundled OFL font.
for k in range(len(parts)):
 if 46<=k<=51:
  begin(parts[k][0])
  textmesh('西南交通大学'[k-46],1118+(k-48.5)*1.246,1120.17,1.04,1.13,1.14,0xffd353)
  rewrite(k)
  continue
 if (src/'mesh'/f'{k}.npz').resolve()!= (ROOT/f'{k}.npz').resolve():
  shutil.copyfile(src/'mesh'/f'{k}.npz',ROOT/f'{k}.npz')

exec(file('footprints.inc'))
exec(file('site.inc'))
exec(file('circulation.inc'))
if 'roads' in sys.argv:quit()
exec(file('canteen.inc'))
exec(file('facades.inc'))
exec(file('shop.inc'))
exec(file('athletics.inc'))
exec(file('ends.inc'))
exec(file('corrections.inc'))
# Add only local crowns after all pre-existing IDs, masks, NPZ geometry & RNG are finalized.
for U,Vv,height,kind in [(8.35,-14.5,13.5,0),(7.3,-20.6,13.1,4),(9.4,-26.55,14.5,1),(12.77,-10.23,11.1,0),(6.5,-32.02,12.5,4),(10.72,8.96,15.3,1),(9.6,14.74,14.8,1),(9.41,18.9,14.55,0),(10.6,24.06,10.9,4)]:
 x=482+cos(-.528)*U-sin(-.528)*Vv;y=905+sin(-.528)*U+cos(-.528)*Vv
 addtree(x,y,height,kind)
from audit_parts import validate
validate(parts)
assert len(w['roads'])==67

w['parts']=parts[:40]
Path('world.json').write_text(json.dumps(w,ensure_ascii=False),encoding='utf8')
Path('plus.json').write_text(json.dumps(parts[40:],ensure_ascii=False),encoding='utf8')
print(len(parts),len(w['trees']))
