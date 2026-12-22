# Units in the site plane are map units (1.08 per metre). Elevations are metres.
def real_gate():
 from shapely.affinity import affine_transform
 from fontTools.ttLib import TTFont
 from fontTools.pens.basePen import BasePen
 rr=random.Random(4899)
 def panel(g,x,t,color,edge=None,mat=0):
  # True solid, with reveals at openings. g in signed frontage / height plane.
  for piece in sh.get_parts(g):
   if piece.geom_type!='Polygon' or piece.area<1e-8:continue
   piece=orient_polygons(piece)
   for tr in constrained_delaunay_triangles(piece).geoms:
    q=list(tr.exterior.coords)[:3]
    if tr.exterior.is_ccw:q.reverse()
    tri(*(at(x,y,z) for y,z in q),color,mat)
    if t:tri(*(at(x+t,y,z) for y,z in reversed(q)),color,mat)
   if t:
    for r in [piece.exterior,*piece.interiors]:
     for (y,z),(Y,Z) in zip(r.coords,list(r.coords)[1:]):
      quad(at(x,y,z),at(x,Y,Z),at(x+t,Y,Z),at(x+t,y,z),edge or color,mat)
 def yz(y,z,w,h):return rect(y-w/2,z-h/2,y+w/2,z+h/2)
 def outline(g,x,w,c,m=0):panel(g.difference(g.buffer(-w,join_style=2)),x,.028,c,None,m)
 def tube(a,b,r,c,m=5,n=10):pipe(at(*a),at(*b),r,r,c,m,n)
 def face(a,b,c,d,col,m=0):quad(*[at(*q) for q in (a,b,c,d)],col,m)
 def paint(s,g):return affine_transform(g,[s,0,0,1,0,0])
 def cylv(x,y,z,r,h,c,m=5):cyl(*at(x,y,z),r,h,c,m)
 def fitted(g,y,z,width,height):
  a,b,c,d=g.bounds;scale=width/(c-a);k=height/(d-b)
  return affine_transform(g,[scale,0,0,k,y-scale*(a+c)/2,z-k*(b+d)/2])
 class Pen(BasePen):
  def _moveTo(self,p):self.pts=[p]
  def _lineTo(self,p):self.pts.append(p)
  def _qCurveToOne(self,b,c):
   a=self.pts[-1]
   for t in [.25,.5,.75,1]:self.pts.append(tuple(u*(1-t)**2+2*v*t*(1-t)+w*t*t for u,v,w in zip(a,b,c)))
  def _closePath(self):
   if len(self.pts)>2:self.g=self.g.symmetric_difference(Polygon(self.pts).buffer(0))
 def txt(label,x,y,z,w,h,c=0x222e36,font='MaShanZheng-Regular.ttf',thick=.06,step=0):
  ft=TTFont(font);glyph=ft.getGlyphSet()
  g=[];pos=0
  for ch in label:
   pen=Pen(glyph);pen.g=Polygon();char=glyph[ft.getBestCmap()[ord(ch)]];char.draw(pen)
   if not pen.g.is_empty:g.append(affine_transform(pen.g,[1,0,0,1,pos,0]))
   pos+=char.width+step
  panel(fitted(union_all(g),y,z,w,h),x,thick,c,0x252a2c)
  ft.close()
 stone=0xd2d0c9;red=0x743c30;edge=0x492921;silver=0xb3babc;ink=0x172835
 # Five-course honed stone. The passing lane is cut all the way through.
 for s in [-1,1]:
  solid=Polygon([(4.96,.29),(7.62,6.69),(20.46,6.42),(20.46,.29)])
  door=Polygon([(6.97,.1),(8.15,3.02),(11.92,3.02),(11.92,.1)])
  g=solid.difference(door)
  panel(paint(s,g),-3.68,3.33,0x6d7072,0x84817c)
  for i in range(22):
   for j in range(5):
    tile=rect(4.64+.735*i,.302+j*1.284,4.64+.735*(i+1)-.026,.29+(j+1)*1.284)
    sub=tile.intersection(g)
    if not sub.is_empty:
     panel(paint(s,sub),-3.786,.115,rr.choice([stone,0xd7d5cd,0xd1d0cb,0xcccac5,0xdad8d2,0xd5d3ce]),0xb9b7ae)
  panel(paint(s,g.intersection(rect(4,.29,21,.51))),-3.81,.06,0x99958d)
  panel(paint(s,Polygon([(7.59,6.67),(20.46,6.4),(20.46,6.49),(7.59,6.76)])),-3.83,3.54,0xb3afa6)
  # Folded steel fins flank (and do not bridge) the portals. Two spaced plates and a creased satin return.
  fin=Polygon([(4.53,.28),(5.73,7.96),(6.04,8.13),(9.31,7.36),(15.51,6.64),(20.45,6.32),(20.45,.28)])
  gap=Polygon([(6.77,.05),(8.02,3.13),(12.01,3.13),(12.01,.05)])
  for x in [-3.365,.62]:
   panel(paint(s,fin.difference(gap)),x,.235,0x55322b,edge)
   for j in range(7):
    for a,b in [(4.2,7.81),(7.85,10.36),(10.4,13.7),(13.74,16.85),(16.89,20.55)]:
     sub=fin.difference(gap).intersection(rect(a,.31+j*1.195,b,1.46+j*1.195))
     if not sub.is_empty:
      panel(paint(s,sub),x-.089,.1,rr.choice([0x6c3a2f,0x763f32,0x673629,0x764137]),edge)
   for j in range(1,7):
    d=4.53+j*1.195*1.2/7.68
    H(x-.105,(d+.73)*s,.286+j*1.195,.087,1.42,.042,0x43231e)
   for (a,z),(b,Z) in zip(list(fin.exterior.coords)[:4],list(fin.exterior.coords)[1:5]):
    tube((x-.1,s*a,z),(x-.1,s*b,Z),.046,edge,0)
  ridge=[(-3.135,4.53,5.73,7.96),(-1.68,4.37,6.27,7.18),(-.42,4.41,6.22,7.32),(.55,4.53,5.73,7.96)]
  for j,(A,B) in enumerate(zip(ridge,ridge[1:])):
   def P(t,f):x,y,Y,h=t;return x,s*(y+f*(Y-y)),.28+f*(h-.28)
   for l in range(7):
    k=l/7
    a,b,c,d=P(A,k),P(B,k),P(B,k+1/7),P(A,k+1/7)
    face(a,b,c,d,[0x643126,0x844737,0x592d28][j])
    tube(a,b,.021,edge,0)
   face(P(A,1),P(B,1),(B[0],s*8,6.55),(A[0],s*8,6.55),0x713a2f)
   face((A[0],s*8,6.55),(B[0],s*8,6.55),(B[0],s*17,6.51),(A[0],s*17,6.51),0x6a362a)
  face((-.37,s*17,6.51),(.61,s*17,6.51),(.61,s*20.445,6.419),(-.37,s*20.445,6.419),0x713a2f)
  face((-.368,s*20.441,.33),(.55,s*20.441,.33),(.55,s*20.441,6.419),(-.368,s*20.441,6.419),0x663029)
  # Recessed entry ceiling, timber console and slim turnstiles.
  H(-1.2,s*10,2.963,3.97,3.7,.053,0x373432)
  for i in range(4):
   H(-1.54,s*(8.1+i*1.09),.295,1.39,.165,.91,0x4c5251,5)
   H(-1.54,s*(8.1+i*1.09),1.202,1.47,.218,.09,0xc8c8bd,5)
   H(-2.12,s*(8.1+i*1.09),1.294,.27,.17,.04,0x1c2830)
   H(-2.13,s*(8.1+i*1.09),1.335,.08,.095,.016,0x4cb799)
   if i<3:H(-1.43,s*(8.62+i*1.09),.64,.074,.8,.51,0x5c8384,1)
  H(-2.94,s*11.49,.29,1.13,.76,.93,0x88502d)
  H(-2.94,s*11.49,1.22,1.18,.89,.086,0x452f26)
  H(-3.01,s*11.49,1.305,.12,.46,.33,0x19232a)
  # Blue enamel gate signs: address and flow direction.
  H(-3.85,s*6.77,2.31,.102,.84,.92,0x184b89)
  H(-3.91,s*6.77,2.757,.022,.832,.034,0xdbe0dc)
  txt('交大路',-3.925,s*6.77,3.123,.625,.128,0xe7e9e5,'MaShanZheng-Regular.ttf',.02)
  txt('99号',-3.925,s*6.77,2.91,.56,.175,0xf3f2e9,'MaShanZheng-Regular.ttf',.02)
  txt('出口' if s<0 else '入口',-3.925,s*6.77,2.535,.647,.286,0xf0f2ed,'MaShanZheng-Regular.ttf',.02)
 txt('西南交通大学',-3.88,-13.70,4.72,6.51,.99,ink,thick=.102)
 txt('唐山',-3.898,-9.764,4.49,.774,.335,ink,'MaShanZheng-Regular.ttf',.122)
 txt('1896',-3.898,-8.778,4.49,1.009,.296,ink,'MaShanZheng-Regular.ttf',.122,110)
 txt('Southwest Jiaotong University',-3.851,14.13,4.845,7.98,.509,ink,'MaShanZheng-Regular.ttf',.076,34)
 txt('TEC 1896',-3.849,17.02,4.235,2.074,.271,ink,'MaShanZheng-Regular.ttf',.074,135)
 # Brushed tubular collar faces the carriageway and the street at an angle.
 def ringpoint(phi,r,t):
  return (-1.366+r*cos(phi)*.894+t*.448,4.414-r*cos(phi)*.448+t*.894,1.568+r*sin(phi)/1.08)
 for i in range(64):
  a=i*pi/32;b=(i+1)*pi/32
  for r,t,R,T,col in [(1.14,.82,1.14,-.578,silver),(1.14,-.578,.982,-.578,0xe2e3dd),(.982,-.578,.982,.516,0x666863),(.982,.516,.001,.516,0x252829)]:
   face(ringpoint(a,r,t),ringpoint(b,r,t),ringpoint(b,R,T),ringpoint(a,R,T),col,5)
 # Neighbouring storefronts. No invented business names.
 for s in [-1,1]:
  end=33.38 if s>0 else 26.92
  mid=(20.46+end)/2;span=end-20.46
  H(.67,s*mid,.21,8.82,span-.012,3.96,0x8c8175)
  H(-3.83,s*mid,.34,.26,span-.07,2.59,0x304042,1)
  for i in range(round(span/1.09)+1):
   d=s*(20.46+i*span/round(span/1.09))
   H(-4.016,d,.327,.127,.085,2.64,0x8c8a7c,5)
  for z in [.34,2.28,2.86]:H(-4.02,s*mid,z,.094,span,.085,0x88877e)
  H(-4.36,s*mid,2.875,1.34,span,.122,0xc5bca8)
  count=3 if s>0 else 2
  for i in range(count):
   d=s*(20.46+(i+.5)*span/count)
   H(-3.945,d,3.014,.51,span/count-.038,1.077,[0x2e5880,0x345888,0xddd3b5,0x967047,0x484f4f][i if s>0 else 3+i])
   H(-4.03,d,4.116,.66,span/count,.074,0xc4bda9)
  if s<0:
   H(.67,-mid,4.17,8.99,span,.26,0xa39d91)
   H(-4.22,-mid,.29,.46,span,.97,0xb6b5ab)
   continue
  # Brick return with a raised arch, recessed fanlight and framed adjacent window bays.
  H(.67,mid,4.17,8.824,span,3.39,0x7e4536)
  H(.65,mid,7.56,9.12,span+.092,.145,0xa58e84)
  for z in [4.235,7.259]:H(-3.823,mid,z,.29,span,.115,0xb49c91)
  H(-3.814,mid,6.539,.26,span,.68,0x92756a)
  for v in [20.63,23.37,26.91,30.21,33.15]:
   H(-3.88,v,.31,.48,.34,7.26,0x793c2e)
   for j in range(54):H(-4.123,v,.39+.131*j,.019,.35,.012,0x966454)
  for v in [22.02,28.54,31.68]:
   H(-3.771,v,4.28,.16,2.297,2.2,0x463e3c)
   H(-3.86,v,4.45,.066,2.196,1.913,0x37494d,1)
   for i in range(4):H(-3.929,v+(i-1.5)*.711,4.419,.095,.066,1.979,0xc9c7b7,5)
   for z in [4.392,5.982,6.372]:H(-3.93,v,z,.089,2.227,.075,0xcdc2a8)
  def arch(r):return Polygon([(25.13-r,4.17),(25.13+r,4.17)]+[(25.13+cos(j*pi/48)*r,6.538+sin(j*pi/48)*r/1.08) for j in range(49)])
  panel(arch(1.809),-3.966,.612,0x83402e,0x643125)
  panel(arch(1.387),-3.997,.046,0x30404a,None,1)
  panel(arch(1.792).difference(arch(1.407)),-4.382,.48,0x924b38,0x633328)
  outline(arch(1.382),-4.054,.068,0xc0b9ac)
  for i in range(-2,3):H(-4.074,25.13+i*.445,4.23,.073,.046,2.36,0xd0c5ab)
  H(-4.07,25.13,6.511,.077,2.76,.082,0xd0c5ab)
  for j in range(1,6):tube((-4.066,25.13,6.532),(-4.066,25.13+1.32*cos(j*pi/6),6.532+1.222*sin(j*pi/6)),.024,0xc5b394)
  for i in range(14):tube((-4.389,25.13+1.416*cos(i*pi/13),6.538+1.31*sin(i*pi/13)),(-4.389,25.13+1.789*cos(i*pi/13),6.538+1.658*sin(i*pi/13)),.014,0x763c2d,0)
 # Paving, crossings, retractable gates, signal mast.
 for s in [-1,1]:
  H(-4.066,s*18.91,.122,15.05,28.94,.164,0xbfbcb2,7)
  H(5.633,s*8.85,.107,4.36,8.82,.174,0xb9b6ad,7)
  for j in range(23):H(-4.054,s*(4.56+j*1.282),.287,15.02,.018,.008,0x8b8b83)
  for j in range(12):H(-11.42+j*1.266,s*18.91,.295,.023,28.899,.007,0x97948c)
  H(-13.13,s*18.91,.091,3.07,28.94,.18,0xb4b4a9,7)
  H(-14.635,s*18.91,.27,.15,28.94,.049,0xcec8b8)
  H(-4.5,s*4.35,.104,20,.157,.213,0xc2bdae)
  d=4.07*s
  for i in range(7):
   H(2.55+i*.39,d,.12,.058,.18,1.185,0x9c9d96,5)
   H(2.6+i*.39,d,1.304,.26,.22,.085,0xdedbd1)
  for i in range(9):
   Y=(.21+i*.41)*s
   H(1.555,Y,.15,.165,.071,1.306,silver,5)
   H(1.555,Y,1.43,.242,.111,.109,0xd8ddd9,5)
   if i%2==0:H(1.55,Y,.127,.27,.119,.142,0x212829)
   for a in (-1,1):tube((1.43,Y,.877+a*.482),(1.43,Y+s*.41,.877-a*.482),.032,0xc9ccc5)
  H(1.522,s*.139,.107,.447,.23,1.438,0x6d726f,5)
  H(1.26,s*.139,1.09,.109,.196,.21,0xded5b7)
 for i in range(9):H(-8.73,(i-4)*.932,.105,3.59,.446,.018,0xece9da)
 for j in range(14):H(-36.84+j*1.533,-7.46,.107,.773,5.13,.012,0xf1eee4)
 for x,y in [(-12.83,-5.61),(-11.51,15.45),(-5.74,-13.013)]:
  H(x,y,.304,1.156,1.155,.119,0x87867a)
  for j in range(9):H(x,y,.422+j*.09,1.04+.041*j,1.05+.041*j,.093,0x99a49a)
  H(x,y,1.23,1.45,1.45,.073,0xb8bdb3);H(x,y,1.31,1.307,1.307,.015,0x4e402e)
  for i in range(47):
   a=i*2.399;dr=rr.uniform(.23,.61)
   ball(*at(x+cos(a)*dr,y+sin(a)*dr,1.58+rr.uniform(.0,.37)),.106,.075,.092,rr.choice([0x5a7937,0x647636,0x436038,0x713442]),2,6)
  for i in range(15):
   a=i*2.4;dr=rr.uniform(.16,.56)
   ball(*at(x+cos(a)*dr,y+sin(a)*dr,1.47+rr.uniform(.0,.24)),.283,.246,.24,rr.choice([0x395326,0x365127,0x495526,0x6c5938]),2,8)
 for x,y in [(-13.244,-17.62),(-13.54,17.01)]:
  cylv(x,y,.299,.108,4.21,0x4c5152)
  cylv(x,y,.292,.196,.443,0x515454)
  H(x,y,3.692,.316,.374,.926,0x25292a)
  for i in range(3):
   panel(Point(y,3.863+i*.284).buffer(.109,quad_segs=7),x-.221,.075,[0x23443c,0x453b22,0x993226][i])
   H(x-.26,y,3.963+i*.284,.192,.262,.044,0x21262a)
 tube((-13.244,-17.62,4.02),(-13.244,-16.34,4.02),.042,steel)
 H(-13.25,-16.48,4.06,.39,.16,.155,0x30383b)
 for j in [-1,1]:
  H(-5.05,4.959+j*.489,.287,.148,.079,1.662,silver,5)
  H(-5.05,4.959+j*.489,.296,.77,.15,.104,steel)
 H(-5.05,4.959,.544,.097,1.043,1.406,0x307caa)
 txt('入口',-5.121,4.959,1.472,.757,.301,0xffffff,'MaShanZheng-Regular.ttf',.03)
 for j in range(3):H(-5.121,4.959,.825+j*.119,.035,.653,.038,0xe5edea)
real_gate()
