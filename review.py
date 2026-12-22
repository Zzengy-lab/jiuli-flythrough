from geom import *
print('turn',max(Sp[2200:2400]),max(rates[2200:2400]),len(cam),np.isfinite(P).all(),sum(1 for q in cam if q==cam[-1]),[923-cam[j][0][1]*1.08 for j in [90,210]])
from geom import *
from PIL import Image,ImageDraw,ImageFont
from shapely.ops import substring
data=np.load(d/'mesh/16.npz');v=data['v'].astype(float);v[:,:2]=v[:,:2]*[1.08,-1.08]+[1118,923]
t=v[data['f']]
mask=np.logical_or.reduce([np.max(abs(t[:,:,2]-z),axis=1)<.0002 for z in [.086,.094]])
g=t[mask,:,:2];print('triangles',len(g));G=sh.union_all(sh.polygons(g))
print('components',[(round(q.area,1),[round(num) for num in q.bounds]) for q in sorted(sh.get_parts(G),key=lambda g:-g.area)[:4]])
allroads=sh.union_all(gs)
roadtop=G.buffer(.1)
for i,(p,W) in enumerate(w['roads']):
 l=LineString(p)
 gap=l.difference(roadtop)
 if gap.length>.25:print('road residual',i,round(gap.length/1.08,3),gap.wkt[:105])
print('road errors',[(i,g.length) for i,(p,W) in enumerate(w['roads']) if (g:=LineString(p).difference(roadtop)).length>.001])
print('area on buildings',G.intersection(allroads).area/1.1664)
print('total',len(w['roads']))


assert all(LineString(p).difference(roadtop).length<.001 for p,W in w['roads'])
assert G.intersection(allroads).area<.001

lots=[Polygon(x['outline']) for x in w['registered']]
corners=[rotate(box(1039.5,981.5,1050.5,992.5),45),box(1107,930.5,1129,935.5)]
foot=sh.union_all(gs+lots+corners)
cut=set(json.load(open('clear.json')))
ts=np.array([t[:2] for i,t in enumerate(w['trees']) if i not in cut and t[2]>3])
a={'路段':len(w['roads']),'路面连通区（1毫米容差）':len(sh.get_parts(G.buffer(.001))),'登记矩形':len(gs),'重描轮廓':len(lots),'专查楼角和入口':len(corners),'中心线缺口数量（容差约9厘米）':sum(LineString(p).difference(roadtop).length>.001 for p,W in w['roads']),'上述轮廓与道路重叠平方米':round(G.intersection(foot).area/1.1664,5),'道路内高于3米的树干':int(sh.contains_xy(G,*ts.T).sum()),'建筑轮廓内高于3米的树干':int(sh.contains_xy(foot,*ts.T).sum()),'帧数':len(cam),'最后相同机位帧数':sum(1 for q in cam if q==cam[-1])}
for i in [65]:
 data=np.load('mesh/%d.npz'%i);v=data['v'].astype(float);v[:,:2]=v[:,:2]*[1.08,-1.08]+[1118,923]
 t=v[data['f']]
 g=t[np.max(abs(t[:,:,2]-.219),axis=1)<.0002,:,:2]
 assert len(g)
 a['三食堂铺装与道路重叠平方米']=round(sh.union_all(sh.polygons(g)).intersection(G).area/1.1664,5)
print(a)
for i in np.where(sh.contains_xy(foot,*ts.T))[0][:10]:print(ts[i])
Path('results.json').write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf8')
