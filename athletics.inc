# 2025 sports ground. Keep the existing pitch and heights, split the two stands.
begin('08 · 九里田径场 / 蓝绿跑道与分区看台')
x=1340;y=454
box(x,y,0,142,199,.16,0x537e64,3)
spine=LineString([(x,y-45),(x,y+45)])
poly(spine.buffer(50,quad_segs=52),.2,0x1b62af)
poly(spine.buffer(39.45,quad_segs=52),.22,0x5aab8a)
for k in range(8):
 r=39.55+k*1.29
 lane=spine.buffer(r+1.289,quad_segs=52).difference(spine.buffer(r,quad_segs=52))
 poly(lane,.238,[0x2077c2,0x2475bf,0x1b70c0,0x216abb,0x2268b6,0x1c61b6,0x1f5bb4,0x2356af][k])
for k in range(9):
 r=39.55+k*1.29;poly(spine.buffer(r,quad_segs=52).difference(spine.buffer(r-.089,quad_segs=52)),.245,0xf5f4ec)
for k in range(8):
 box(x-44.7,y-24+k*3,.25,10.3,.1,.022,white)
 for s in [-1,1]:
  angle=(.11+k*.157)
  line((x+s*cos(angle)*(39.55+k*1.29),y+s*(45+sin(angle)*(39.55+k*1.29))),(x+s*cos(angle)*(40.84+k*1.29),y+s*(45+sin(angle)*(40.84+k*1.29))),.253,.103,.017,white)
for s in [-1,1]:
 for j in [-71,-25,25,71]:
  X=x+s*51.8;Y=y+j
  pipe((X,Y,.16),(X,Y,23),.24,.12,steel)
  box(X,Y,22,1,5,2.25,dark)
  for i in range(6):
   for z in [22.5,23.45]:box(X-s*.55,Y-2.08+.82*i,z,.25,.69,.68,0xdfdfcd,5)
 ranges=[(-56,-26),(-23,22),(25,56)] if s==1 else [(-56,-28),(28,56)]
 for a,b in ranges:
  for k in range(11):
   X=x+s*(54+k*.87);z=.49+k*.366
   box(X,y+(a+b)*.5,.16,.875,b-a,z-.16,0x266aba)
   box(X,y+(a+b)*.5,z,.883,b-a,.08,0x317dc8)
   for m0 in [a+.74,b-.74]:box(X,y+m0,z+.08,.878,1.46,.055,0xe9dcb8)
   box(X,y+(a+b)*.5,z+.083,.07,b-a-3,.069,0x99b9da)
  box(x+s*63.35,y+(a+b)*.5,.16,.471,b-a,4.63,0xd7d1c2)
 for e in [-1,1]:
  for j in range(13):
   theta=(j+.5)*.051
   for k in range(9):
    r=54+k*.87;X=x+s*r*cos(theta);Y=y+e*(56+r*sin(theta))
    box(X,Y,.16,.902,r*.0515,.36+k*.336,0x357cc1 if 0<j<12 else 0xe0d6b8,0,e*s*theta)
# Covered central west section
for k in range(11):
 box(x-54-k*.87,y,.16,.88,51,.43+k*.366,0x387fc4)
for j in range(7):
 X=x-65;Y=y-25.5+8.5*j;box(X,Y,.16,.41,.41,8.68,white)
 pipe((X,Y,6),(X+10,Y,8.7),.166,.091,white)
 box(X+4.4,Y,8.59,14,.19,.22,0x9f9d99)
box(x-60.6,y,8.73,14.2,52.5,.35,0xdcd9cd)
for j in range(56):box(x-60.6,y-25.85+j*.94,9.079,14.19,.058,.043,0xc0beb5)
for s in [-1,1]:
 box(x+s*51.42,y,.17,1.17,99,.035,0x1f60b6)
def pitch(x,y,w,d):
 for k in range(12):box(x-w/2+w/24+k*w/12,y,.28,w/12+.005,d,.07,0x21774e if k%2 else 0x2d8359,3)
 for s in [-1,1]:
  box(x,y+s*(d/2-1),.36,w-2,.115,.03,white)
  box(x+s*(w/2-1),y,.36,.115,d-2,.03,white)
  box(x+s*(w/2-7),y,.36,.12,d*.48,.03,white)
  for t in [-1,1]:
   box(x+s*(w/2-4),y+t*d*.24,.36,6,.12,.03,white)
   box(x+s*(w/2-1),y+t*2.7,.36,.14,.14,2.14,white)
  box(x+s*(w/2-1),y,2.5,.14,5.54,.14,white)
 box(x,y,.36,.13,d-2,.024,white);ring(x,y,d*.16,.13,.4,white)
 for (a,b),(c,d0) in zip([(-1,-1),(1,-1),(1,1),(-1,1)],[(1,-1),(1,1),(-1,1),(-1,-1)]):
  pts=[(x+a*w/2,y+b*d/2),(x+c*w/2,y+d0*d/2)]
  stroke(pts,4.45,.075,.08,dark)
  for j in range(12):
   t=j/12;box(x+(a+(c-a)*t)*w/2,y+(b+(d0-b)*t)*d/2,.3,.077,.077,4.2,dark)
for s in [-1,1]:pitch(x,y+24*s,72,47);pitch(x,y+63*s,42,29)

rewrite(11)
