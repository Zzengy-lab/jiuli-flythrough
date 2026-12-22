import heapq
from scipy.ndimage import distance_transform_edt
from PIL import Image,ImageDraw
mask=Image.new('L',(1510,1250),1);drr=ImageDraw.Draw(mask)
for g in sh.get_parts(crop):
 drr.polygon(list(g.exterior.coords),0)
 for j in g.interiors:drr.polygon(list(j.coords),1)
dist=distance_transform_edt(np.asarray(mask))
def solve(p,W):
 x0,y0,x1,y1=map(int,LineString(p).bounds);x0=max(0,x0-49);y0=max(y0-49,0);x1+=49;y1+=49
 ds=dist[y0:y1,x0:x1]
 sky=Image.new('L',ds.shape[::-1],1);dr=ImageDraw.Draw(sky)
 dr.line([(x-x0,y-y0) for x,y in p],0)
 ref=distance_transform_edt(np.asarray(sky))
 cost=1+(ref/18)**2+np.maximum(0,(W*.5+2.2)-ds)**2*.28
 cost[ds<W*.5+.9]=1e5
 Y,X=np.indices(ds.shape)
 def snap(x,y):
  j=np.argmin((X+x0-x)**2+(Y+y0-y)**2+cost)
  t,l=divmod(int(j),ds.shape[1]);return l,t
 s=snap(*p[0]);end=snap(*p[-1]);tx,ty=end
 queue=[(0,0,*s)];best={s:0};prev={}
 while queue:
  h,v,x,y=heapq.heappop(queue)
  if best[x,y]<v:continue
  if (x,y)==end:break
  for dx,dy in [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]:
   a=x+dx;b=y+dy
   if not (0<=a<ds.shape[1] and 0<=b<ds.shape[0]) or cost[b,a]>100:continue
   f=v+cost[b,a]*(1.414 if dx and dy else 1)
   if f<best.get((a,b),1e9):
    best[a,b]=f;prev[a,b]=(x,y);heapq.heappush(queue,(f+hypot(a-tx,b-ty),f,a,b))
 if end not in prev:return None
 q=[end]
 while q[-1]!=s:q.append(prev[q[-1]])
 a=LineString([(x+x0,y+y0) for x,y in q[::-1]]).simplify(2)
 if a.length>LineString(p).length*1.76:return None
 return list(a.coords)
