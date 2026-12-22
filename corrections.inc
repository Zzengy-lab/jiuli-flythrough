# Slot the grille into a continuous sill; the original fascia did not support the fin ends.
begin('55 · 图书馆 / 格栅支撑与边框')
for u1 in [-11.93,-6,0,6,11.93]:
 box(1118+u1,780.67,19.84,.136,.56,2.22,0x939991,5)
box(1118,780.77,19.85,24.25,.84,.156,0xbab9b1,5)
box(1118,780.77,22.017,24.25,.89,.096,0xc8c8c1,5)
for s in [-1,1]:
 for dy in [738,748,758]:
  for x0 in [-1.5,1.5]:box(1118+s*19+x0,dy,19.299,.142,2.43,.115,0x777570,5)
for y in [756.65,758.11]:
 for x in range(1112,1125,3):box(x,y,19.282,.093,.099,4.01,0x939795,5)
save()
# Remove trees across all pavement and mass layers, not only the registered original blocks.
def keep_tree(t):
 x,y,h,k,a=t;p=Point(x,y)
 if (roadspace.contains(p) or walk0.contains(p)) and h>2.15:return False
 if any(hypot(x-X,y-Y)<.32 for X,Y in [(1124.45,880),(1271,1067.66),(1262,1067.95)]):return False
 if builtC.contains(p) or any(g.contains(p) for g in [lake]):return False
 if h>2.25 and builtC.distance(p)<min(h*.23,2.4):return False
 if Point(x,y).distance(outerhall)<6.5 or 1268<x<1412 and 350<y<558:return False
 if 1092<x<1145 and 808<y<851 and h>2.4 and abs(x-1118)<5:return False
 if 145<x<416 and 652<y<1060 and h>2.2 and (annex.distance(p)<1.1 or x<350 and k in [7,8,9]):return False
 return True
keep=[]
for t in w['trees']:
 x,y,h,k,a=t;p=Point(x,y)
 if keep_tree(t) and (h>2.15 or not roadspace.contains(p)):keep.append(t)
w['trees']=keep
from scipy.spatial import cKDTree
existing=cKDTree(np.array([[x,y] for x,y,h,k,a in keep if h>2.4]))
newpts=[]
for j,(g,W) in enumerate(paths):
 if j<44:continue
 for side in [-1,1]:
  for k in np.arange(4,g.length-3,8.3):
   p=g.interpolate(k);q=g.interpolate(k+.4);a=atan2(q.y-p.y,q.x-p.x)
   xx=p.x-side*sin(a)*(W/2+3.65);yy=p.y+side*cos(a)*(W/2+3.65)
   pos=Point(xx,yy)
   if walk0.contains(pos) or roadspace.contains(pos) or builtC.distance(pos)<3.34 or outerhall.distance(pos)<7.1 or lake.contains(pos) or (995<xx<1138 and 380<yy<422) or 921<xx<1015 and yy>380 and yy<432:continue
   if existing.query([xx,yy])[0]<5.8 or any(hypot(xx-i,yy-j)<6.8 for i,j in newpts):continue
   newpts.append((xx,yy));addtree(xx,yy,u(5.1,9.6),pick([0,1,2,3,14]))
   for di in [-1.3,.3,1.8]:
    bx=xx+di*cos(a);by=yy+di*sin(a)
    if roadspace.distance(Point(bx,by))>.46 and builtC.distance(Point(bx,by))>1.3:bush(bx,by,u(.71,1.39),pick([15,16,17]))
# Only assign cut indices after final campus tree list is stable.
exec(file('urban.inc'))
# Remove exact and near-zero area faces in input meshes. Keep object-space, material and colour indexing together.
cleanTriangles=0
for j,(_,key,_) in enumerate(parts):
 if key not in [0,6,7,8,11,16,17,19,41,61,65,66,67,116,117,118,119,122,123,124,125] and key<126:continue
 f0=ROOT/f'{key}.npz'
 with np.load(f0) as a:v,f,c=[a[n] for n in 'vfc']
 p=v[f];nf=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 mask=np.sum(nf**2,axis=1)>=1e-15
 if not np.all(mask):
  k,idx=np.unique(f[mask].ravel(),return_inverse=True)
  cleanTriangles+=int((~mask).sum())
  np.savez(f0,v=v[k],f=idx.reshape(-1,3).astype('i4'),c=c[mask]);parts[j]=[parts[j][0],key,int(mask.sum())]
print('removed degenerate faces',cleanTriangles)
