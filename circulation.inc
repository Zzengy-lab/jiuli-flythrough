crop=union_all(lots).buffer(.12).union(lake.buffer(1.18)).union(Point(1118,1053).buffer(37.5))
builtC=union_all(lots);prepare(builtC)
exec(file('pathfind.inc'))
def place(p,W=5,main=False):
 g=LineString(p)
 if g.distance(crop)<W/2+.62:
  res=solve(p,W)
  if res is None and W>2.5:W=2.5;res=solve(p,W)
  if not res: print('unresolved',p[0],p[-1]);return
  p=res
 road(p,W,main=main)
for i,(p,W) in enumerate(w['roads']):
 if 26<=i<=35 or i in [49,50]:continue
 if i==13:p=[[1118,944],[1118,1015]]
 if i==14:p=[[1061,987],[1150,987]]
 if i==12:p=[[1118,882],[1118,833]]
 if i==38:p=p
 if i==2:p=[[304,633],[1200,13]]
 if i==53:continue
 main=i not in [11,12,13,14,36,41,42,43,48]
 g=LineString(p)
 if g.distance(crop)<.32:print('old clash',i,g.intersection(crop).length)
 paths.append((g,W));roads.append((p,W,main))
# Map control lines. The diagonal through 10/11, 8/9, 3/4 and 1/2 is a continuous path.
def Npath(p,W=4,main=False):place([north(*pt) for pt in p],W,main)
def Wpath(p,W=4):place([west(*pt) for pt in p],W,False)
Npath([(416,605),(537,612),(575,599),(705,615),(773,541),(877,462),(1085,468)],5.8,True)
Npath([(353,248),(452,315),(418,508),(396,616),(548,793),(661,894),(763,920)],6,True)
Npath([(468,260),(607,430),(715,568),(842,722),(978,904),(987,921)],5.3,True)
Npath([(421,515),(418,494),(580,444),(608,425),(644,266),(696,206)],4.4)
Npath([(582,444),(570,595),(544,613),(520,638),(660,787),(772,921)],4)
Npath([(706,615),(686,737),(633,789)],4)
Npath([(629,783),(686,741),(826,764),(808,912)],3.8)
Npath([(171,360),(269,487),(396,616)],5.5,True)
Npath([(452,315),(623,252),(670,260),(767,341),(811,435),(865,461)],4)
place([(745,328),(816,429),(890,570)],6,True)
place([(875,334),(931,289),(957,259),(1024,224),(1080,162),(1165,78)],5)
place([(1140,337),(1141,149),(1180,94)],5)
place([(1142,322),(1145,344),(1256,344),(1262,359),(1262,570)],5)
place([(1133,487),(1181,444),(1262,443)],4)
place([(889,570),(879,531),(873,477),(919,419)],5)
# West campus site access, oval and lab courtyard service roads
Wpath([(565,117),(467,92),(326,162),(335,234),(365,318),(422,406),(334,465),(168,548)],5.3)
Wpath([(334,232),(112,354),(142,420),(213,533)],3)
Wpath([(334,464),(237,310)],3.5)
Wpath([(424,401),(571,323),(631,287),(695,255)],4.2)
Wpath([(335,463),(401,545),(217,634)],3.5)
Wpath([(185,597),(253,677),(317,631),(287,588)],3)
Wpath([(319,137),(481,63),(559,115)],3.4)
Wpath([(322,150),(244,92),(40,210),(112,355)],3.1)
def test():
 roadarea=union_all([g.buffer(W/2) for g,W in paths]).difference(crop)
 pieces=sorted(sh.get_parts(roadarea),key=lambda g:-g.area)
 print('islands',[(round(q.area),list(map(round,q.bounds))) for q in pieces if q.area>1][:18])
 for j,g in enumerate(pieces[1:]):
  if g.area>1:print('lines', [i for i,(l,W) in enumerate(paths) if g.intersects(l)])
 return pieces
pieces=test()
for i,(g,W) in enumerate(paths):
 if g.intersection(crop).length>.01:print('clip',i,g.intersection(crop).wkt[:160])
w['roads']=[(p,W) for p,W,_ in roads]
Path('roads-check.json').write_text(json.dumps({'network':len(roads),'pieces_map_px2':[round(t.area,2) for t in pieces if t.area>1.0],'obstructions':[i for i,(g,W) in enumerate(paths) if g.intersection(crop).length>.01]},ensure_ascii=False),encoding='utf8')
if 'roads' not in sys.argv:
 begin('13 · 全区道路 / 含西区与宿舍间斜路')
 curbs();promenade()
 ids=np.asarray(V)[np.asarray(F)].mean(axis=1)
 keep=~((abs(ids[:,0]-1118)<29)&(ids[:,1]>1100)&(ids[:,1]<1159)&(ids[:,2]>.25))
 F=[f for i,f in enumerate(F) if keep[i]];C=[c for i,c in enumerate(C) if keep[i]]
 rewrite(16)
