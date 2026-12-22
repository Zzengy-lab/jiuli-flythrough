from shapely.ops import nearest_points
walklimits=union_all([g.buffer(W/2+.19) for g,W in paths])
pedestrian=[]
def threshold(p,q,t,width):
 a=atan2(q[1]-p[1],q[0]-p[0]);x=(p[0]+q[0])*.5+t*cos(a);y=(p[1]+q[1])*.5+t*sin(a)
 root=Point(x,y);off0=Point(x+2.5*sin(a),y-2.5*cos(a))
 goal=nearest_points(off0,roadspace)[1]
 if off0.distance(goal)>27:return
 line0=LineString([root,off0,goal]);pedestrian.append(line0.buffer(width*.5+.29,join_style=2,cap_style=2))
def shed(g,h):
 panel(g.buffer(.29,join_style=2),h-.19,h,0x9badae)
 pv(g,.222,0xa7a193,7,.224)
 for p,q in zip(g.exterior.coords,list(g.exterior.coords)[1:]):
  K,L=wallaxis(p,q);n=max(1,round(L/4))
  for j in range(n):K(-L/2+j*L/n,0,.21,.132,.14,h-.26,0x485759,5)
  K(0,0,h-.25,L,.27,.258,0xbac5bf)
 x,y,X,Y=g.bounds
 for i in np.arange(x,X,1.35):pv(rect(i,y-1,i+.065,Y+1).intersection(g),h+.018,0x5c7374)
 for l in np.arange(x+1,X-1,.85):
  if g.buffer(-1.2).contains(Point(l,Y-2.4)):
   for r in [-.26,.26]:pipe((l,Y-2.4+r,.22),(l,Y-2.4+r,.91),.037,.037,steel,5)
   box(l,Y-2.4,.88,.066,.583,.067,steel,5)
