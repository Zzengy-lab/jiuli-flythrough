# Original campus plan 2048 x 1435, kept in the registered local coordinate system.
scale0=1752/2048
def north(x,y):return (scale0*(840+664*x/1120),scale0*(122+586*y/988))
def top(x,y):return (scale0*(646+x/1.5),scale0*y/1.5)
def west(x,y):return (scale0*(68+x*478/750),scale0*(788+y*478/750))
def plan(f,p):return Polygon([f(*q) for q in p]).buffer(0)
orig=w['blocks'];lake=Polygon(w['lake']).buffer(0)
def removeBlock(j):return 39<=j<=58 or 74<=j<=89 or j in [94,96,97,98,100,101,102,103] or 174<=j<=179
w['blocks']=[t for j,t in enumerate(orig) if not removeBlock(j)]
for n,x,y,d,l,a,h,b in w['blocks']:
 if not n.startswith('14') and b<2:lot(x,y,d,l,a)
blocks=w['blocks'][:]
for x,y,d,l in [(1187,243,69,168),(1297,272,63,57),(1350,842,88,64),(1352,772,90,38),(1360,657,94,26),(1279,1097,82,51),(1118,923,39,16),(1206,396,75,77),(1233,505,35,97),(1118,933,22,5),(1187,329,68,6.5)]:
 lot(x,y,d,l)
for x,y in [(1009,855),(1225,855),(1009,987),(1225,987),(899,859)]:
 for s,t in [(1,0),(-1,0),(0,1),(0,-1)]:
  r=27 if x==899 else 36;lot(x+s*r,y+t*r,11,11,pi/4)
lots.extend([Polygon([(1077,750),(1107,710),(1129,710),(1159,750),(1129,781),(1107,781)]),rect(1053,590,1179,696),rect(1268,357,1412,557)])
baseground=union_all(lots)
units={};w['registered']=[]
def reg(k,g,h,cat):
 assert g.is_valid and g.geom_type=='Polygon',(k,g)
 g=orient_polygons(g);units[k]=g;lots.append(g)
 w['registered'].append(dict(id=k,cat=cat,outline=list(g.exterior.coords),height=h))
# Axis dimensions in metres from A9907 drawings 2, 4, 5, 6. Original grid centred in 2023 footprint.
cx,cy=north(500,522);ang=radians(7.2)
def ca(x,y):return (cx+1.08*(x*cos(ang)-y*sin(ang)),cy+1.08*(x*sin(ang)+y*cos(ang)))
cshape=[(-21,-27),(21,-27),(21,-25),(25,-21),(27,-21),(27,21),(21,15),(15,21),(21,27),(-18,27),(-18,23),(-20,21),(-27,21),(-27,-21),(-21,-15),(-15,-21)]
# Fill both diagonal vestibules up to their recessed threshold
cshape=[(-21,-27),(21,-27),(21,-25),(25,-21),(27,-21),(27,21),(24,18),(18,24),(21,27),(-18,27),(-18,23),(-20,21),(-27,21),(-27,-21),(-24,-18),(-18,-24)]
reg('三食堂',plan(ca,cshape),11.217,'canteen')
for j,p in contours.items():
 if j!='三食堂':reg(j,plan(north,p),19.8 if j not in (15,) else 16.5,'dorm')
outer={
12:[(482,505),(616,414),(664,484),(641,499),(609,451),(577,473),(608,521),(585,537),(551,490),(520,511),(552,561),(528,575)],
13:[(642,400),(778,308),(821,371),(797,388),(769,345),(737,367),(764,406),(741,421),(714,383),(682,405),(707,443),(684,460)],
14:[(791,300),(890,231),(909,256),(808,321)],
16:[(327,606),(429,535),(446,556),(361,613),(396,664),(375,678)]}
for j,q in outer.items():reg(j,plan(top,q),23.1,'dorm')
# North end auxiliary buildings. Heights are retained estimates.
for k,q,h in [
 ('北区长楼',[(848,368),(890,326),(900,332),(992,235),(1034,273),(944,373),(911,340),(871,389)],14.2),
 ('北区三角楼',[(936,433),(1008,353),(1028,491),(1014,505)],10.65),
 ('北侧沿街楼',[(904,220),(940,196),(953,203),(983,193),(971,177),(1042,129),(1070,173),(1013,212),(994,201),(922,247)],14.2),
 ('北区综合楼',[(412,707),(514,628),(546,666),(526,684),(504,667),(439,715),(470,746),(452,765)],14.2),
 ('四号综合楼',[(392,622),(441,583),(465,614),(415,651)],14.2)]:
 reg(k,plan(top,q),h,'campus')
for k,q,h in [('分析测试中心',[(670,806),(686,807),(690,761),(795,772),(788,860),(769,859),(768,882),(657,866)],17.75),
 ('北区水电楼',[(178,663),(273,589),(297,611),(196,688)],14.2),('一食堂',[(347,849),(412,795),(435,800),(491,763),(527,819),(467,868),(422,894),(401,887)],14.2)]:
 reg(k,plan(north,q),h,'campus')
# The detached west site traced separately. Keep educational and research groups distinct.
westset={
'附中北楼':[(300,98),(426,36),(439,58),(328,116),(339,139),(317,151)],
'附中教学楼':[(328,206),(361,191),(352,175),(371,164),(379,184),(433,155),(456,181),(391,213),(395,220),(347,242)],
'附中综合楼':[(359,265),(496,196),(474,147),(507,126),(567,209),(548,224),(607,304),(583,318),(519,221),(380,303)],
'西区A座':[(338,487),(362,474),(378,498),(429,473),(446,501),(362,536)],
'西区B座':[(190,573),(309,503),(334,539),(210,611)],
'西区C座':[(171,431),(204,417),(227,460),(266,441),(287,477),(214,515)],
'西区D座':[(250,334),(315,296),(388,421),(321,460)],
'西区E座':[(210,628),(286,587),(310,624),(234,663)],
'西区F座':[(151,350),(207,318),(236,373),(162,412),(144,380),(166,370)],
'西区G座':[(398,340),(437,292),(523,249),(567,330),(544,342),(514,286),(463,311),(424,363)],
'西区实验辅楼':[(352,340),(365,334),(396,377),(383,384)]}
for k,q in westset.items():reg(k,plan(west,q),16 if k.startswith('附中') else 12,'west')
trackaxis=LineString([west(137,253),west(250,193)])
annex=trackaxis.buffer(36.4,quad_segs=32)
lots.append(annex);w['annex_field']=list(annex.exterior.coords)
for i,(k,g) in enumerate(units.items()):
 for k2,q in list(units.items())[:i]+[('prior',baseground)]:
  a=g.intersection(q).area
  if a>.15:print('OVERLAP',k,k2,round(a,2))
Path('geo.json').write_text(json.dumps(w['registered'],ensure_ascii=False),encoding='utf8')



exec(file('extra.inc'))
