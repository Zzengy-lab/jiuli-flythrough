# A9907 drawings 2 to 6, grid and levels referenced to +/-0.00 = +450 mm above apron.
H0=.45
stucco=0xbbae99;shade=0xbcb6a6;sheet=0x9b9f9a;edgecol=0xd4cfbe;alu=0x636866
def panel(g,b,z,c):
 pv(g,z,c,0,z-b)
def cornice(g,z,width,thick,col):
 pv(g.difference(g.buffer(-width,join_style=2)),z,col,0,thick)
def wallaxis(p,q):
 x,y=p;X,Y=q
 return local((x+X)/2,(y+Y)/2,atan2(Y-y,X-x)),hypot(X-x,Y-y)
def cc(x,y,z,w,d,h,c,m=0,a=0):box(*ca(x,y),H0+z,w*1.08,d*1.08,h,c,m,ang+a)
def window(K,t,z,l,h,panes,shade0=0x3e4b4d):
 K(t,-.048,z,l,.115,h,0x454c4c,5)
 K(t,-.102,z+.065,l-.11,.033,h-.13,shade0,1)
 for side in [-1,1]:
  K(t+side*(l/2-.03),-.135,z,.076,.081,h,0x767872,5)
 for j in range(1,panes):K(t-l/2+j*l/panes,-.145,z,.044,.065,h,0x96968c,5)
 for dz in [.01,h*.763,h-.05]:K(t,-.151,z+dz,l,.068,.046,0x928f84,5)
 K(t,-.191,z-.104,l+.32,.49,.123,0x918471)
 K(t,-.172,z+h-.015,l+.33,.44,.138,0x877c6d)
 for e in [-1,1]:K(t+e*(l/2+.086),-.105,z-.062,.152,.26,h+.16,0xa09380)
 for j in range(2,panes,2):K(t-l/2+j*l/panes,-.189,z,.068,.095,h,0x64645e,5)
def enter(K,t,z,l):
 window(K,t,z,l,2.77,6,0x263b40)
 for s in [-1,1]:
  K(t+s*.13,-.19,z+.79,.042,.058,.59,0xabb3b2,5)
 K(t,-.99,z+2.94,l+1.14,2.03,.176,edgecol)
 K(t,-2.002,z+2.95,l+1.21,.099,.176,0x898980,5)
 for j in range(3):
  K(t,-.48-.32*j,.14,l+.49+j*.22,.96+j*.64,z-.14-j*.09,0xb9b3a8)
begin('35 · 三食堂 / 轴线外墙、入口与侧窗')
outerhall=units['三食堂']
# Low perimeter wings, a partial second storey to the north and east and raised dining hall
core=orient_polygons(plan(ca,[(-15,-15),(15,-15),(15,15),(-15,15)]))
upper=plan(ca,[(-21,-27),(21,-27),(21,-25),(25,-21),(27,-21),(27,21),(21,15),(15,15),(15,-15),(-21,-15)])
upper=orient_polygons(upper)
panel(outerhall,0,.45,0x888579)
panel(outerhall.difference(core),.45,H0+3.90,stucco)
panel(upper,H0+3.9,H0+7.8,stucco)
for g,z,rise in [(outerhall,H0+3.9,1.45),(upper,H0+7.8,.6)]:
 cornice(g,z+rise,.215,rise,stucco)
 cornice(g.buffer(.072,join_style=2),z+rise+.061,.34,.066,0xc7c4b8)
 rim(g.buffer(.02),z-.066,.055,shade)
# Openings follow the dimensioned groups of the archived elevations, no arbitrary central entrance
for i,(p,q) in enumerate(zip(list(outerhall.exterior.coords),list(outerhall.exterior.coords)[1:])):
 K,L=wallaxis(p,q)
 K(0,-.035,.42,L,.084,.14,0xb2ac9e)
 if i==8:
  for xx,ll,pan in [(-11.73,7.2,8),(-.46,11.25,12),(13,8.09,9)]:window(K,xx*1.08,1.98,ll*1.08,1.54,pan)
 elif i in [6,14,11]:
  if i==6:
   window(K,0,.45,6.24,2.82,8,0x324445)
   for step in range(3):
    K(0,-(1.66-.32*step)/2,.22+step*.077,6.96-step*.16,1.66-step*.32,.077,0x90887a if step!=1 else 0xb6a891)
   K(0,-1.76,3.48,7.95,3.59,.201,0x625e54,5)
   K(0,-1.76,3.682,8.11,3.77,.106,0xb4a890)
   K(0,-3.62,3.409,8.08,.112,.294,0x746b5c,5)
   for side in [-1,1]:
    K(3.62*side,-2.99,.216,.19,.23,3.27,0x62635d,5)
    K(3.62*side,-2.99,.216,.39,.4,.37,0x938875)
    K(.124*side,-.23,1.26,.046,.091,.68,0xc9c1b1,5)
   for t in range(-3,4):K(t,-1.77,3.35,.079,3.5,.134,0x857866)
  else:enter(K,0,H0,min(4.64,L-.97))
 elif i in (4,12,0):
  n=5 if i!=0 else 6
  for j in range(n):
   t=(j+.5-n*.5)*L/n
   if i==0 and j in (1,3):enter(K,t,H0,3.6)
   else:window(K,t,1.78,L/n*.74,1.91,max(4,round(L/n*.78)))
 for j in range(1,round(L/7.95)):
  K(-L/2+L*j/round(L/7.95),-.023,.56,.03,.06,3.75,0xbdbbb2)
 if L>25:
  K(0,-.053,.462,L,.14,.566,0x877969)
  K(0,-.109,1.028,L,.26,.088,0xa59582)
  K(0,-.106,4.036,L,.246,.186,0x948676)
  K(0,-.058,4.26,L,.144,.069,0x786e61)
  K(0,-.097,5.64,L,.22,.145,0xa89a85)
  if i==8:
   for m1 in [-17.65,-6.02,7.56,19.12]:
    K(m1,-.116,.46,.41,.25,5.18,0xab9d88)
    K(m1,-.245,.58,.122,.092,5.01,0x756d5f,5)
  for end0 in [-1,1]:K((L/2-.52)*end0,-.107,.43,.126,.162,3.92,0xaaa89e,5)
for i,(p,q) in enumerate(zip(list(upper.exterior.coords),list(upper.exterior.coords)[1:])):
 K,L=wallaxis(p,q)
 if L<12:continue
 n=max(2,round(L/8))
 for j in range(n):
  window(K,(j+.5-n*.5)*L/n,5.63,L/n*.734,2.07,6)
 K(0,-.036,4.36,L,.1,.147,edgecol)
# Terraces as seen on the roof plan
for g,z in [(outerhall.difference(core.union(upper)),4.35),(upper,8.25)]:
 surf=g.buffer(-.21,join_style=2)
 pv(surf,z+.025,0xada99d)
 for j in range(-10,11):
  for a in [0,1]:
   p,q=[ca(*(([x,j*2.7],[j*2.7,x])[a])) for x in [-27,27]]
   pv(LineString([p,q]).buffer(.022).intersection(surf),z+.032,0x928f86)
for j in range(8):
 cyl(*ca(-20.81,-11.6+j*3.2),4.36,.575,.153,0x797f7f,5,20)
 cyl(*ca(-20.81,-11.6+j*3.2),4.505,.507,.083,0x5f6e72,1,20)
rewrite(66)
begin('36 · 三食堂 / 30 米网架与高侧窗')
# 30-metre clear span, 10 x 10 upper mesh and alternating lower nodes per structural plan.
# The 2025 renovation replaced the unsafe original frame with a new 900 m² grid.
# Keep the grid above the roof skin so it reads as a real exposed space frame from
# the flight path instead of disappearing inside the roof slab.
panel(core,0,H0,0xb3aa96)
for k,(p,q) in enumerate(zip(list(core.exterior.coords),list(core.exterior.coords)[1:])):
 K,L=wallaxis(p,q)
 K(0,.125,H0,L,.25,10.126,0xc3b5a1)
 if k in (2,3):
  for j in range(4):
   window(K,(j-1.5)*8.1,H0+5.89,7.65,1.87,8,0x4c5f65)
  K(0,-.09,H0+7.52,L,.21,.24,0xe4dfd3)
 for j in range(10):
  t=(j-4.5)*3.24
  K(t,-.07,H0+7.8,.94,.152,2.86,0xb1b4b0,5)
  for z in range(7):K(t,-.171,H0+8.81+z*.143,.93,.073,.05,0x6c7472,5)
  K(t-1.62,-.05,H0+7.8,.044,.12,2.81,shade)
 for j in range(5):K((j-2)*8.01,.32,H0,.46,.46,8.25,stucco)
def truss(a,b,r=.075):
 pipe((*ca(*a[:2]),a[2]+H0),(*ca(*b[:2]),b[2]+H0),r,r,0x6f7777,5,6)
for j in range(11):
 for i in range(11):
  x=i*3-15;y=j*3-15
  if i<10:truss((x,y,11.10),(x+3,y,11.10))
  if j<10:truss((x,y,11.10),(x,y+3,11.10))
  if i==10 or j==10:continue
  pt=(x+1.5,y+1.5,10.76)
  for dx in [0,3]:
   for dy in [0,3]:truss(pt,(x+dx,y+dy,11.10))
  if i<9:truss(pt,(pt[0]+3,pt[1],10.76))
  if j<9:truss(pt,(pt[0],pt[1]+3,10.76))
cc(0,0,10.12,30.24,30.24,.57,0xcbcbc2)
cc(0,0,10.69,30.36,30.36,.077,0xb3b8b5,5)
for i in range(-12,13):cc(i*1.204,0,10.767,.044,30.1,.016,0xb0b4b2,5)
# Distinct raised perimeter ring and four corner supports make the new frame
# visible above the refurbished roof instead of reading as a flat cap.
for s in [-1,1]:
 truss((-15,s*15,11.10),(15,s*15,11.10),.065)
 truss((s*15,-15,11.10),(s*15,15,11.10),.065)
for x in [-13.5,13.5]:
 for y in [-13.5,13.5]:truss((x,y,10.78),(x,y,11.10),.075)
for s in [-1,1]:
 cc(s*15,0,10.75,.16,30.19,.064,0xd2d3c8)
 cc(0,s*15,10.75,30.19,.16,.064,0xd2d3c8)
rewrite(67)
begin('34 · 三食堂 / 周边步行铺装')
apron=outerhall.buffer(6.45,join_style=1).difference(outerhall).difference(union_all([g.buffer(r/2+.26) for g,r in paths]))
pv(apron,.219,0xb9b1a4,7,.216)
for i in range(-30,31):
 for a in [0,1]:
  p,q=[ca(*(([x,i*1.12],[i*1.12,x])[a])) for x in [-36,36]]
  pv(LineString([p,q]).buffer(.015).intersection(apron),.224,0x999380)
# Walkway coordinates referenced to actual pavement top, no H0 offset.
for j in range(-8,9):
 strip=LineString([ca(j*3.36,y) for y in [-35,35]]).buffer(.109)
 pv(strip.intersection(apron),.227,0x9d9181,7)
edge=outerhall.buffer(6.45).difference(outerhall.buffer(6.04)).intersection(apron)
pv(edge,.296,0x80796d,0,.076)
pv(outerhall.buffer(5.88).difference(outerhall.buffer(5.47)).intersection(apron),.228,0xa09481,7)
def plaza_box(x,y,z,l,d,h,col,m=5):box(*ca(x,y),z,l*1.08,d*1.08,h,col,m,ang)
for x,y in [(-16.45,31.22),(-3.52,31.22),(11.67,31.22),(31.32,14),(31.32,-4)]:
 if not apron.contains(Point(*ca(x,y)).buffer(.38)):continue
 cyl(*ca(x,y),.219,.22,.27,0x827c6f,0,12)
 cyl(*ca(x,y),.48,.087,3.26,0x4c5250,5,12)
 plaza_box(x,y,3.66,.15,.16,.21,0x5d605a)
 plaza_box(x,y,3.81,.84,.44,.137,0x484f4c)
 plaza_box(x,y,3.72,.75,.39,.09,0xe5ddbc,0)
for left,right in [(-15.45,-8.15),(-6.41,-4.12),(-2.78,3.49),(5.55,10.95),(12.56,17.65)]:
 y=31.61
 if not apron.contains(LineString([ca(left,y),ca(right,y)]).buffer(.13)):continue
 for t in np.linspace(left,right,1+ceil((right-left)/1.61)):
  plaza_box(t,y,.22,.074,.078,.94,0x565853)
  plaza_box(t,y,.22,.162,.164,.105,0x77766d)
 for z in [.55,.86,1.16]:plaza_box((left+right)/2,y,z,right-left+.08,.065,.067,0x555954)
rewrite(65)
