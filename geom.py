import numpy as np, json
from shapely.geometry import Polygon,Point,LineString,box
from shapely.affinity import rotate
import shapely as sh
from pathlib import Path
from math import *
d=Path('.')
w=json.load(open(d/'world.json'))
cuts=[900,1248,1452,1916,2787]
B=w['blocks'];gs=[rotate(box(x-a/2,y-l/2,x+a/2,y+l/2),ang,(x,y),use_radians=True) for name,x,y,a,l,ang,h,b in B]
lake=Polygon(w['lake']).buffer(0)
mats=[];cam=json.load(open(d/'camera.json'))
P=np.array([f[0] for f in cam]);Q=np.array([f[1:4] for f in cam]);xy=P[:,:2]*[1.08,-1.08]+[1118,923]
Sp=np.linalg.norm(np.diff(P,axis=0),axis=1)*60
r=Q[1:]@Q[:-1].transpose((0,2,1));rates=np.degrees(np.arccos(np.clip((r.trace(axis1=1,axis2=2)-1)/2,-1,1)))*60
if __name__=='__main__':
 print('overlap with lake',[(n[:2],x,y,round(g.intersection(lake).area/1.1664,2)) for g,(n,x,y,*_) in zip(gs,B) if g.intersection(lake).area>.5])
 overlap=[(round(g.intersection(h).area/min(g.area,h.area),2),B[i][0][:2],B[i][1:3],B[j][0][:2],B[j][1:3]) for i,g in enumerate(gs) for j,h in enumerate(gs[:i]) if g.intersects(h)]
 print('other blocks overlapping',sorted(overlap,reverse=True)[:8])
 cut=set(json.load(open(d/'clear.json')))
 trees=np.array([t for i,t in enumerate(w['trees']) if i not in cut and t[2]>3])
 print('trees in blocks',[(b[1:3],len(t)) for b,g in zip(B,gs) if len(t:=trees[sh.contains_xy(g.buffer(-.8),*trees[:,:2].T)])>0][:25])
 print('trees in water', sh.contains_xy(lake.buffer(-1),*trees[:,:2].T).sum())
 print('road center crossings')
 for i,(p,W) in enumerate(w['roads']):
  g=LineString(p);n=g.intersection(sh.union_all(gs)).length;z=g.intersection(lake).length
  if n>1 or z>1:print(i,round(n,2),round(z,2))
 print('speed and angular peaks')
 for a,b in zip([0]+cuts,cuts+[3571]):
  print(a,b,*[(round(max(x[a:b-1]),2),round((np.argmax(x[a:b-1])+a)/60,2)) for x in (Sp,rates)])
 print('end',next(i for i in range(3570,0,-1) if cam[i-1]!=cam[i]),Sp[-33:])
 print('water proximity')
 for k in [1,2,3,4,5,6,7,8,10,16,19,42]:
  data=np.load(d/'mesh'/f'{k}.npz');v=data['v'].astype(float);v[:,:2]=v[:,:2]*[1.08,-1.08]+[1118,923];m=v[sh.contains_xy(lake.buffer(-1.2),v[:,0],v[:,1]) & (v[:,2]>.3)]
  if len(m):print(k,len(m),np.round(m.min(axis=0),1),np.round(m.max(axis=0),1))
