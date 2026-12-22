# W Street shop. SWJTU alumni visit, 2025-12-07 (C7B14 and ED516).
# Rebuild only the shop, keeping the procedural sequence of the surrounding campus unchanged.
def rebuild_shop():
 from fontTools.ttLib import TTFont
 from fontTools.pens.basePen import BasePen
 g=units['W街']
 begin('53 · W街 / 扬华创品 · 京东合作文创店')
 coords=list(g.exterior.coords)
 frame=0x968267; bronze0=0x77664f; band=0xc7b694; seal=0x474641; wall=0xd4cbb8
 # inset glazing instead of painting windows on an opaque wall
 shell=g.difference(g.buffer(-.22,join_style=2))
 storefront=[3,4]
 for i in storefront:
  p,q=coords[i:i+2];a=atan2(q[1]-p[1],q[0]-p[0]);l=dist2(p,q)
  mask=Polygon([(p[0]+s*cos(a)-d*sin(a),p[1]+s*sin(a)+d*cos(a)) for s,d in [(.37,-.35),(l-.37,-.35),(l-.37,.43),(.37,.43)]])
  shell=shell.difference(mask)
 panel(shell,.2,3.34,wall)
 panel(g,0,.279,0xa8a59b)
 panel(g,3.305,3.63,0xada99c)
 panel(g.buffer(.035,join_style=2),3.63,4.365,band)
 pv(g.buffer(-.16,join_style=2),4.371,0xaba89d)
 cornice(g,4.48,.138,.13,band)
 cornice(g.buffer(.022,join_style=2),4.504,.184,.041,0xb7b3a9)
 # The south-east side faces the dining hall. Estimate bay positions and sign spacing.
 def words(label,bx,z,H,step,tt='MaShanZheng-Regular.ttf'):
  ft=TTFont(tt);glyph=ft.getGlyphSet()
  class Pen(BasePen):
   def _moveTo(self,p):self.s=[p]
   def _lineTo(self,p):self.s.append(p)
   def _qCurveToOne(self,c,p):
    a=self.s[-1]
    for t in [.25,.5,.75,1]:self.s.append(tuple(A*(1-t)**2+2*t*(1-t)*B+t*t*C for A,B,C in zip(a,c,p)))
   def _closePath(self):
    if len(self.s)>2:self.g=self.g.symmetric_difference(Polygon(self.s).buffer(0))
  for i0,ch in enumerate(label):
   pen=Pen(glyph);pen.g=Polygon();glyph[ft.getBestCmap()[ord(ch)]].draw(pen)
   x0,y0,x1,y1=pen.g.bounds
   k=H/ft['head'].unitsPerEm
   def xyz(x,y,t):
    s=bx-((i0-(len(label)-1)/2)*step+(x-(x0+x1)/2)*k)
    return (mid[0]+s*ct-t*st,mid[1]+s*st+t*ct,z+(y-(y0+y1)/2)*k)
   for t0 in constrained_delaunay_triangles(pen.g).geoms:
    path=list(t0.exterior.coords)[:3]
    if t0.exterior.is_ccw:path.reverse()
    tri(*[xyz(x,y,-.349) for x,y in path],0xfffaf1)
   for shape in sh.get_parts(pen.g):
    for ring in [shape.exterior,*shape.interiors]:
     for r,s0 in zip(ring.coords,list(ring.coords)[1:]):
      quad(xyz(*r,-.349),xyz(*s0,-.349),xyz(*s0,-.281),xyz(*r,-.281),0x776e61,5)
  ft.close()
 for i,(p,q) in enumerate(zip(coords,coords[1:])):
  K,L=wallaxis(p,q)
  mid=LineString([p,q]).centroid.coords[0];ct=(q[0]-p[0])/L;st=(q[1]-p[1])/L
  if i not in storefront:
   K(0,-.025,.226,L,.056,.18,0x958f80)
   continue
  K(0,-.096,3.286,L+.08,.368,1.143,band)
  K(0,-.12,3.251,L+.07,.33,.035,bronze0,5)
  K(0,-.06,4.429,L+.08,.29,.069,0xd2c8b5,5)
  n=14 if i==3 else 4;step=(L-.74)/n;door=6 if i==3 else -1
  for j0 in range(n+1):
   s=(j0-n/2)*step
   K(s,.007,.268,.073,.156,3.04,frame,5)
   K(s,-.075,.27,.052,.022,3.03,0xc4ae88,5)
   if j0>0 and j0<n and j0%2==0:K(s,-.284,3.296,.012,.009,1.13,0x8f866f)
  for j0 in range(n):
   s=(j0+.5-n/2)*step
   # glass is a separate pane, with actual display depth behind the plane
   x=step/2-.035
   def pt(t,d,h):return (mid[0]+ct*t-st*d,mid[1]+st*t+ct*d,h)
   quad(pt(s-x,.041,.304),pt(s+x,.041,.304),pt(s+x,.041,3.29),pt(s-x,.041,3.29),0x84a1a6,8)
   if j0==door:
    for z0,h0 in [(.273,.125),(2.77,.091)]:K(s,-.009,z0,step,.155,h0,frame,5)
    K(s,.009,.38,.074,.089,2.43,frame,5)
    for d0 in [-.135,.135]:
     K(s+d0,-.124,1.016,.035,.035,.783,0xebdfbc,5)
     for z0 in [1.064,1.76]:K(s+d0,-.078,z0,.036,.098,.037,0xcac2ad,5)
    continue
   K(s,.023,.267,step,.126,.199,frame,5)
   K(s,.016,2.835,step,.082,.047,frame,5)
   if i==4 or j0 in [0,5,7,13]:continue
   if j0 in (10,11,12):
    K(s,1.6,.28,step-.035,.77,2.39,0x4c5557,5)
    K(s,1.19,.51,step-.132,.052,1.97,0x283641)
    for dx in [-.47,0,.47]:K(s+dx*step,1.06,.507,.035,.238,1.98,0xb1b6ae,5)
    for dx in [-.455,.455]:K(s+dx*step,.979,.522,.023,.023,1.947,0xe9f2ff,9)
    for row in range(6):
     K(s,1.089,.516+.31*row,step-.118,.245,.028,0xb0bbc1,5)
     for j1 in range(12):
      x0=s+(j1-5.5)*step*.069
      c=[0xa32220,0x386288,0x5c7047,0xb38039,0xdddcca][(row+j1//4+j0)%5]
      K(x0,1.06,.545+.31*row,.081,.081,.191,c)
      K(x0,1.06,.737+.31*row,.046,.046,.046,0xdbd6c4)
    continue
   K(s,1.64,.279,step,.133,2.63,0x5b5041)
   K(s,1.465,.28,step-.05,.46,.46,0x896d4b)
   for row in range(4):
    K(s,1.456,.74+row*.443,step-.054,.52,.04,0xcaa97d)
    K(s,1.242,.718+row*.443,step-.1,.038,.021,0xffe4a8,9)
    for slot in range(3+(j0+row)%3):
     c=[0x9f3931,0xe5dbbd,0x42637a,0xb39459,0xefe6d5,0x274455][(slot+row*3+j0)%6]
     x0=s+(slot-1.95)*.168*step
     h0=.151+.048*((row+slot+j0)%4);z0=.781+row*.443
     if (j0+row)%3==1:
      for j1 in range(3):
       K(x0+.064*j1,1.382,z0,.053,.184,h0+.022*j1,c if j1!=1 else 0xe4d4ab)
       K(x0+.064*j1,1.286,z0+.078,.045,.008,.026,0xceb889)
     else:
      K(x0,1.375,z0,step*.125,.183,h0,c)
      K(x0,1.28,z0+h0*.43,.112,.009,.036,0xece4c4)
      if slot%2:K(x0,1.375,z0+h0,.18,.17,.028,0xb58d53)
   K(s-step*.49,1.45,.278,.046,.535,2.61,0xb28c67)
  if i==3:
   words('扬华创品',1.52,3.998,.807,.861)
   words('SOUVENIRS',1.52,3.481,.202,.206,'MaShanZheng-Regular.ttf')
   # reflected light into the display, concealed above the windows
   K(-7.75,1.385,2.718,5.51,.4,.452,0xb02523)
   for j0 in range(12):K((j0-5.5)*1.84,.89,3.187,1.49,.129,.037,0xffefd6,9)
   for j0 in range(10):K(0,.17+j0*.181,3.22,L-.9,.031,.044,0xb5ad9f,5)
 # Continuous paved approach with flush threshold, trimmed to the existing sidewalk
 front=LineString(coords[3:6])
 plaza=front.buffer(4.35,quad_segs=6).difference(g).difference(roadspace.buffer(.04)).difference(outerhall)
 pv(plaza,.241,0xb4b0a6,7,.184)
 rim(plaza,.248,.104,0x99958b)
 for x0 in range(384,417,2):
  pv(LineString([(914,x0),(931,x0+2.8)]).buffer(.010).intersection(plaza),.247,0x938f84)
 rewrite(160)
rebuild_shop()
