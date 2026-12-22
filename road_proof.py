from review import *
urban_lots=[Polygon(x) for x in w['urban']['footprints']]
urban=sh.union_all(urban_lots)
a.update({'校外街区建筑':len(urban_lots),'校外建筑与校内道路重叠平方米':round(urban.intersection(G).area/1.1664,6),'校外楼体与登记轮廓重叠平方米':round(urban.intersection(foot).area/1.1664,6),'校外楼体相互重叠平方米':round(abs(sum(b.area for b in urban_lots)-urban.area)/1.1664,6),'校外楼体内高于3米的树干':int(sh.contains_xy(urban,*ts.T).sum()),'高树干总数':len(ts)})
print(a)
assert len(w['roads'])==67 and len(sh.get_parts(G.buffer(.001)))==1
assert not any(v for k,v in a.items() if '重叠' in k or '缺口' in k or '高于3米的树干' in k)
Path('results.json').write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf8')

# Conservative bounds for all 4 wing / shop segments at Jiaoda Road.
from shapely.affinity import translate
gate_areas=[translate(rotate(box(x0,y0,x1,y1),-.528,(0,0),use_radians=True),482,905) for x0,y0,x1,y1 in [(-3.83,-20.46,.87,-4.37),(-3.83,4.37,.87,20.46),(-4.7,-26.92,5.2,-20.46),(-4.7,20.46,5.2,33.38)]]
gate=sh.union_all(gate_areas)
ext={'西门双翼与沿街楼覆盖路面平方米':round(gate.intersection(G).area/1.1664,6),'西门与其他建筑轮廓重叠平方米':round(gate.intersection(foot.union(urban)).area/1.1664,6),'西门处穿楼高树干':int(sh.contains_xy(gate,*ts.T).sum())}
print(ext)
assert not any(ext.values())
a.update(ext);Path('results.json').write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf8')
