exec(file('walk.inc'))
# Keep auxiliary blocks that are outside the traced footprint set
def oldnorth(x,y):return (y<556)&(x>731)&(x<1214)
def oldwest(x,y):return (x<367)&(y>659)&(y<1060)
# Rebuild mesh 8 from retained registered parts without clipping old facades.
begin('05 · 北区 / 保留的教学与生活用房')
for j in [*range(59,74),*range(90,94),95,99,104,105,106,107]:
 n,x,y,l,b,a,h,z=orig[j];block(x,y,l,b,round(h/3.55),degrees(a),2,1)
rewrite(8)
modify(10,lambda x,y,z:oldwest(x,y))
modify(17,lambda x,y,z:oldwest(x,y)|oldnorth(x,y)|((z>1)&(x>940)&(x<966)&(y>797)&(y<813)))
modify(41,lambda x,y,z:oldwest(x,y))
modify(123,lambda x,y,z:oldwest(x,y)|oldnorth(x,y)|sh.contains_xy(roadspace.buffer(-1.76),x,y))
# Envelope detail: solids have independent outlines, projection follows the outward normal on every edge.
def building(g,h,j,cat):
 dorm=cat=='dorm';near=dorm and j in [1,2,3,4,5,6,7,8,9,10,11]
 # The dormitory blocks are separate buildings in the site plan. Keep their
 # measured height bands, but give each facade group a restrained, repeatable
 # distinction so the 16 buildings do not read as one duplicated asset.
 variant=(int(j)-1)%6 if dorm else 0
 dorm_walls=[0xcecabc,0xc6bba9,0xd7cfc2,0xbdbfbb,0xd2c3ae,0xc4c4bc]
 window_palettes=[
  [0x465258,0x566368,0x3f5158],[0x4b5960,0x637279,0x3d5058],
  [0x56636a,0x6a7778,0x475a60],[0x405159,0x536b70,0x3b4a52],
  [0x536067,0x68757a,0x46555d],[0x45575e,0x5f6c70,0x3e5057]
 ]
 wall=dorm_walls[variant] if dorm else 0xd0c8bb
 levels=max(1,round(h/(3.3 if dorm else 3.8)));fh=h/levels
 panel(g,0,h,wall)
 cornice(g.buffer(.133,join_style=2),.62,.17,.62,0x8c8478)
 panel(g.buffer(.26,join_style=2),h,h+.17,0xc3bfb5)
 pv(g.buffer(-.21,join_style=2),h+.186,0x948f84)
 cornice(g,h+.71,.19,.55,wall)
 cornice(g.buffer(.063,join_style=2),h+.77,.31,.066,0xb7b4a8)
 # Roof joints clipped to the actual polygon
 coords=list(g.exterior.coords);segs=list(zip(coords,coords[1:]))
 a,b=max(segs,key=lambda v:dist2(*v));theta=atan2(b[1]-a[1],b[0]-a[0])
 for i in range(-19,20):
  u0=g.centroid.x-3*i*sin(theta);v0=g.centroid.y+3*i*cos(theta)
  pts=[(u0+r*cos(theta),v0+r*sin(theta)) for r in [-92,92]]
  pv(LineString(pts).buffer(.028).intersection(g.buffer(-.29)),h+.195,0x767971)
 # Use the inner face of the long wing for access. No fabricated name plates.
 eligible=[i for i,(p,q) in enumerate(segs) if dist2(p,q)>15 and g.centroid.distance(LineString([p,q]))<18]
 ent=min(eligible or range(len(segs)),key=lambda i:LineString(segs[i]).centroid.distance(roadspace)+120/max(1,dist2(*segs[i])))
 for i,(p,q) in enumerate(segs):
  K,L=wallaxis(p,q)
  if L<4.5:continue
  n=max(1,round((L-1)/(3.68 if dorm else 4.08)));step=(L-1)/n
  diagonal=L<21 and dorm and j in [1,2,3,4,5,6,7,8,9,10,11,15] and abs(abs(p[0]-q[0])-abs(p[1]-q[1]))<8
  if diagonal and L>=10:
   diagonal=False
   n=max(3,round(L/3.45));step=(L-1)/n
  elif diagonal:n=1;step=L-1
  inside=Point((p[0]+q[0])/2+(q[1]-p[1])*3/L,(p[1]+q[1])/2-(q[0]-p[0])*3/L)
  closed=g.distance(inside)<1.6
  if closed:continue
  for f0 in range(levels):
   z=.15+fh*f0
   if f0>0:K(0,-.024,z-.12,L,.091,.098,0xc1bcad)
   for l in range(n):
    t=(l-(n-1)*.5)*step
    if i==ent and l==n//2 and f0==0:
     width=min(2.76,step*.79);enter(K,t,.35,width);threshold(p,q,t,width);continue
    if diagonal and L<7:continue
    width=min(2.64,step*.65) if not diagonal else 1.98
    window_palettes=[
     [0x465258,0x566368,0x3f5158],
     [0x4b5960,0x637279,0x3d5058],
     [0x56636a,0x6a7778,0x475a60],
     [0x405159,0x536b70,0x3b4a52],
     [0x536067,0x68757a,0x46555d],
     [0x45575e,0x5f6c70,0x3e5057]
    ]
    clr=pick(window_palettes[variant] if dorm else [0x465258,0x566368,0x3f5158,0x364752,0x627376])
    if near:bay(K,t,0,z+.836,width,1.83,-1,clr)
    else:
     K(t,-.052,z+.86,width,.14,1.82,clr,1)
     K(t,-.15,z+.814,width+.22,.32,.083,0xb0ac9c)
     K(t,-.134,z+.87,.075,.054,1.82,trim)
     K(t,-.125,z+2.21,width,.06,.061,trim)
     if dorm and not diagonal:
      # Alternating sunshade and balcony bands are based on the observed
      # differences between the dormitory blocks, rather than random detail.
      if variant in (1,4) and f0%2==0:
       K(t,-.205,z+.19,width+.18,.072,.085,0xb4aea1,5)
      if variant in (2,5) and f0 in (1,3) and l%2==0:
       K(t,-.41,z+.18,width*.78,.58,.105,0x9e978a,5)
       K(t,-.68,z+.19,width*.78,.045,.64,0x77756f,5)
      if variant==3 and f0>0 and l%3==0:
       K(t,-.18,z+.79,.11,.10,1.92,0xc2bbae,5)
    if dorm and not diagonal and l%2==0 and f0>0 and (near or i==ent or L<18):
     fan(K,t+.48*width,-.205,z+.36,-1)
    if dorm and j==8 and i==3:
     K(t,-.23,z+2.72,width+.32,.47,.105,0xbeb39e)
     for sign in (-1,1):K(t+sign*(width/2+.075),-.08,z+.81,.104,.19,1.91,0xb0a693)
    if near and f0<2:
     for l0 in range(10):K(t+(l0-4.5)*width/10,-.294,z+.87,.024,.027,1.72,0x6f726e,5)
     for z0 in [.93,2.48]:K(t,-.286,z+z0,width,.084,.034,0x6b6c69,5)
  if L>15:
   for e in [-1,1]:
    K(e*(L/2-.37),-.078,.16,.118,.167,h-.18,0x989b95)
    for f0 in range(levels):K(e*(L/2-.37),-.1,.97+fh*f0,.166,.183,.074,0x787875,5)
  # Keep the wall silhouette intact on both short and long wings
  if dorm and L>19 and i==ent:
   for f0 in range(1,levels):
    z=f0*fh
    K(0,-.638,z,L-1.1,1.32,.165,0xc2baaa)
    K(0,-1.22,z+.164,L-1.1,.148,.63,0xc7bdab)
    for y1 in [.852,1.086]:K(0,-1.22,z+y1,L-1.1,.068,.052,0x635f59,5)
    for t in np.linspace(.6-L*.5,L*.5-.6,int(L/.29)):
     K(t,-1.22,z+.77,.033,.044,.35,0x77726b,5)
   for t in np.linspace(.6-L*.5,L*.5-.6,n+1):K(t,-1.18,.21,.17,.19,h-.06,wall)
  if dorm and L>15 and variant in (0,3,5) and i in (0,1):
   # A narrow stair/service strip breaks up the long, flat end elevations.
   K(0,-.19,.32,.32,.12,h-.45,0xc1baad,5)
   for f0 in range(levels):K(0,-.265,.72+f0*fh,.36,.045,.055,0x77756e,5)
 if dorm and variant in (1,4):
  # Small roof enclosures distinguish these blocks in the oblique and top views.
  pt=g.buffer(-2.5).representative_point()
  box(pt.x,pt.y,h+.18,3.15,2.35,.72,0xbab4a9,0,theta)
  box(pt.x,pt.y,h+.90,3.32,2.5,.1,0x777975,5,theta)
def dist2(p,q):return hypot(p[0]-q[0],p[1]-q[1])
for record in w['registered']:
 j=record['id'];category=record['cat']
 if category=='canteen':continue
 if category=='dorm':label='48 · 眷诚斋 / %02d 号楼'%j
 elif category in ['campus','annex']:label='53 · 北区 / '+j
 else:label='54 · 交大路西侧 / '+j
 begin(label)
 if j=='自行车棚':shed(units[j],record['height'])
 else:building(units[j],record['height'],j,category)
 if j==1:rewrite(122)
 else:save()
# West site athletics field measured from the second crop of the university plan
begin('54 · 交大附中 / 小运动场')
pv(annex,.117,0x92544a,3,.136)
for i in range(5):
 g=trackaxis.buffer(27.8+2*i,quad_segs=40)
 rim(g,.131,.081,0xdbbfa5)
pv(trackaxis.buffer(27.5,quad_segs=40),.134,0x6f9048,3)
save()
# Eliminate the conflicting street-facing shops on the opposite bank of the road
hall_angle=ang;exec(file('gate.inc'));ang=hall_angle



begin('56 · 步行系统 / 门前连接与食堂东侧踏步')
walk0=union_all(pedestrian).difference(builtC.buffer(.015)).difference(walklimits).difference(apron)
pv(walk0,.224,0xa59e90,7,.224)
rim(walk0,.229,.081,0xc9c4b8)
for i in range(4):
 cc(27.16+i*.32,0,-.24,.32,41.69,.24-i*.06,0xbeb9ad)
save()
