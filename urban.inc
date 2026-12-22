# Context only. Preserve base slot 18, add the ground AFTER fixed survey slots.
def city_context():
 rr=random.Random(199608)
 campus=Polygon([(310,633),(1188,16),(1415,330),(1435,556),(1421,1164),(593,1187)]).union(Polygon([(50,675),(303,617),(453,925),(332,1090),(63,1090)]))
 keep=campus.union(builtC.buffer(3)).buffer(2).simplify(.45)
 exterior=rect(-2530,-2770,3980,3400).difference(keep)
 streets=union_all([g.buffer(W*.5+1.42) for g,W in paths]).simplify(.22)
 nohouse=keep.buffer(11).union(streets.buffer(6))
 prepare(nohouse)
 def axis(seed,d1,d2,first,last):
  a=[seed]
  while a[0]>first:a.insert(0,a[0]-rr.randint(d1,d2))
  while a[-1]<last:a.append(a[-1]+rr.randint(d1,d2))
  return a
 xs=axis(1433,132,182,-1150,3040);ys=axis(1174,109,151,-1130,2480)
 begin('14 · 成都远景 / 城市轮廓')
 homes=[];pads=[];cells=[];high=[];stats=[]
 for ix,(x0,x1) in enumerate(zip(xs,xs[1:])):
  for iy,(y0,y1) in enumerate(zip(ys,ys[1:])):
   cell=rect(x0+6,y0+6,x1-6,y1-6)
   if keep.contains(cell):continue
   cells.append(cell)
   center=cell.centroid
   distance=campus.distance(center)
   count=rr.choices([1,2,3],[2,6,2])[0]
   if distance>1120:continue
   if distance>630:count=rr.choice([1,1,2])
   if distance<150:count=3
   for j in range(count):
    x=rr.uniform(x0+37,x1-37);y=rr.uniform(y0+32,y1-32)
    if count>1:
     y=y0+32 if j==0 else y1-32
     if count>2 and j>0:x=x0+36 if j==1 else x1-36
    a=rr.choice([0,0,.06,-.09,.14,-.21])
    if count==1 and rr.random()<.5:a+=pi/2
    l=rr.uniform(38,62) if count!=3 or j==0 else rr.uniform(29,43)
    b=rr.uniform(15,23)
    foot=rotate(rect(x-l/2,y-b/2,x+l/2,y+b/2),a,origin=(x,y),use_radians=True)
    if nohouse.intersects(foot) or not cell.contains(foot.buffer(3)):continue
    gap=campus.distance(foot)/1.08
    tall=gap>570 and rr.random()<.049 and all(hypot(x-X,y-Y)>390 for X,Y in high)
    if tall:high.append((x,y))
    floors=rr.randint(12,16) if tall else rr.randint(5,8)
    h=floors*3.08
    stats.append([round(x,2),round(y,2),floors,round(gap,1)])
    homes.append(foot);pads.append(foot.buffer(4.25,join_style=2))
    wall=rr.choice([0xa59280,0x9d988d,0x958878,0xb3a897,0x9f968b,0x928e87,0x978376,0xb0a490])
    trim0=tone(wall,.81)
    B=local(x,y,a)
    B(0,0,.04,l,b,h,wall)
    B(0,0,h+.04,l+.58,b+.58,.37,trim0)
    B(0,0,h+.41,l-1,b-1,.09,rr.choice([0x787774,0x777373,0x777f80,0x8f857b]))
    B(l*rr.uniform(-.32,.32),b*.08,h+.5,l*rr.uniform(.13,.28),b*.36,rr.uniform(1.2,2.6),tone(wall,.9))
    glass0=rr.choice([0x586063,0x686866,0x535757,0x606667])
    # Separate dark window bands and piers on each elevation
    for k in range(floors):
     B(0,0,k*3.08+1.09,l+.16,b+.16,1.5,glass0)
    bays=round(l/4.1)
    for i in range(bays+1):
     B((i/bays-.5)*(l-1.2),0,.08,1.22 if i%3 else 1.96,b+.31,h-.1,wall)
    for t in [-.36,-.18,.05,.29,.43]:
     B(0,b*t,.08,l+.37,1.63,h-.1,wall)
    if rr.random()<.75:
     B(l*rr.choice([-.27,0,.27]),0,.07,rr.uniform(3.3,5.6),b+1.82,h+.61,trim0)
    if gap<320:
     for k in range(1,floors):
      B(0,0,k*3.08,l+.61,b+.76,.138,tone(wall,1.08))
     for side in [-1,1]:
      B(0,side*(b*.5+.13),.11,l+.05,.46,.74,trim0)
      for k in range(4):
       B(-l*.25+k*2.84,side*b*.31,h+.51,1.79,1.27,.83,0x888780)
 rewrite(18)
 blockunion=union_all(cells)
 road=rect(xs[0],ys[0],xs[-1],ys[-1]).difference(blockunion).intersection(exterior).difference(streets)
 ground=exterior.difference(streets)
 begin('14 · 成都远景 / 街区硬质地面')
 pv(ground,.021,0x928d83)
 pv(road,.039,0x535757,6)
 for c in cells:
  g=c.intersection(ground)
  if g.is_empty:continue
  pv(g,.043,rr.choice([0x958b80,0xa0988c,0x978f84,0x8c8983,0x9c958d]))
  pv(c.difference(c.buffer(-3.2)).intersection(g),.056,0xb0aaa0)
  for inset in (8,):
   lane=c.buffer(-inset)
   pv(lane.difference(lane.buffer(-3)).intersection(g),.059,0x777571)
 for g in pads:pv(g.intersection(ground),.068,rr.choice([0xb1a698,0xa3998d,0xada394]),7)
 for x in xs:
  pv(rect(x-.115,ys[0],x+.115,ys[-1]).intersection(road),.054,0xb6b5a5)
 for y in ys:
  pv(rect(xs[0],y-.13,xs[-1],y+.13).intersection(road),.057,0xb6b5a5)
 masses=union_all(homes)
 assert masses.intersection(streets).area<.0001 and abs(sum(g.area for g in homes)-masses.area)<.0001
 avoid=union_all([masses.buffer(2.2),road.buffer(.3)])
 prepare(avoid)
 # Preserve original tree IDs used by camera exclusions; only append additional exclusions.
 cut=set(json.load(open('flight_cuts.json')))
 prepare(ground)
 for i,(x,y,h,k,a) in enumerate(w['trees']):
  point=Point(x,y)
  if avoid.contains(point):cut.add(i)
  if abs(x-999.08)<.05 and abs(y-403.57)<.05 and h>6:cut.add(i)
  if i not in cut and h>3 and ground.contains(point) and road.distance(point)>2.1 and masses.distance(point)>2.8:
   box(x,y,.064,3.64,3.64,.057,0x746d61)
   box(x,y,.121,3.27,3.27,.051,0x535838)
 save()
 Path('clear.json').write_text(json.dumps(sorted(cut)))
 w['urban']={'context_only':True,'buildings':len(stats),'tall':len(high),'lots_xy_floors_distance_m':stats,'footprints':[list(g.exterior.coords) for g in homes],'street_area_m2':round(road.area/1.1664)}
 print('city',len(stats),len(high),len(F))
city_context()
